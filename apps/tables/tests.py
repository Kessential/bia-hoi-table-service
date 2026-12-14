from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connections
from django.test import TestCase, TransactionTestCase

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.tests import seed
from apps.approvals.services import decide
from apps.kitchen.services import operate
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder, Order
from apps.orders.services import open_table, send_items
from .models import Ban
from .services import change_tables, closing_group


class Rules(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.actor = NhanVien.objects.get(ma_vai_tro_id="PHUC_VU")
        cls.order = open_table(cls.actor, "B03", 4)
        for key, seats in [("B04", 4), ("B07", 6), ("B09", 2), ("B10", 6),
                           ("B11", 6), ("B15", 6)]:
            Ban.objects.create(pk=key, ma_khu_vuc_id=cls.order.ma_ban.ma_khu_vuc_id,
                               so_cho=seats, trang_thai="TRONG")

    def change(self, action, selections):
        change_tables(self.actor, action, "B03", self.order.pk, selections)

    def test_tc05_1_move_and_lost_response(self):
        dest = [("B07", None)]
        token = uuid4()
        for _ in range(2):
            change_tables(self.actor, "move", "B03", self.order.pk, dest, token)
        with self.assertRaises(ValidationError):
            self.change("move", dest)
        self.order.refresh_from_db()
        self.assertEqual((self.order.ma_ban_id, self.order.so_khach), ("B07", 4))
        self.assertEqual(Ban.objects.get(pk="B03").trang_thai, "DANG_DON")
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="CHUYEN_BAN").count(), 1)

    def test_mh41_two_seat_fixture_and_stale_snapshot(self):
        Ban.objects.filter(pk="B07").update(so_cho=2)
        self.client.force_login(self.actor)
        url = "/tables/B03/move/"
        page = self.client.get(url)
        choices = {t.pk: t.enabled for t in page.context["choices"]}
        self.assertFalse(choices["B07"])
        self.assertTrue(choices["A02"])
        open_table(self.actor, "A02", 1)
        response = self.client.post(url, {"snapshot": page.context["snapshot"], "table": "A02"})
        self.assertContains(response, "A02 không còn Trống", status_code=409)
        self.assertFalse(next(t.enabled for t in response.context["choices"] if t.pk == "A02"))

    def test_tc05_2_to_5(self):
        open_table(self.actor, "B10", 2)
        Ban.objects.filter(pk="B11").update(trang_thai="DA_DAT")
        for key in ["B09", "B10", "B11"]:
            with self.assertRaisesMessage(ValidationError, key):
                self.change("move", [(key, None)])
        pending = open_table(self.actor, "B15", 2)
        Ban.objects.filter(pk="B15").update(trang_thai="CHO_THANH_TOAN")
        with self.assertRaisesMessage(ValidationError, "B15"):
            change_tables(self.actor, "move", "B15", pending.pk, [("B07", None)])

    def test_tc06_1_all_five_lines_and_additional_table(self):
        sub = open_table(self.actor, "B04", 2)
        dish = MonAn.objects.first()
        expected = []
        for order, count in [(self.order, 3), (sub, 2)]:
            items = [(dish.pk, str(i), 1) for i in range(count)]
            expected.extend(send_items(self.actor, order.pk, str(uuid4()), items)["lines"])
        self.change("merge", [("B04", sub.pk)])
        self.assertCountEqual(ChiTietOrder.objects.filter(ma_order=self.order)
                              .values_list("pk", flat=True), expected)
        other = open_table(self.actor, "B06", 1)
        with self.assertRaisesMessage(ValidationError, "nhóm khác"):
            change_tables(self.actor, "merge", "B06", other.pk, [("B03", self.order.pk)])
        self.change("merge", [("B06", other.pk)])
        self.order.refresh_from_db()
        self.assertEqual(self.order.so_khach, 7)
        self.assertEqual(Ban.objects.filter(ma_ban_chinh_id="B03").count(), 2)

    def test_tc06_pending_close_blocks_entire_merge(self):
        from apps.billing.services import decide as decide_close, request_close

        manager = NhanVien.objects.get(ma_vai_tro_id="QUAN_LY")
        first = open_table(self.actor, "B04", 2)
        last = open_table(self.actor, "B06", 3)
        self.client.force_login(self.actor)
        url = "/tables/B03/merge/"
        snapshot = self.client.get(url).context["snapshot"]
        data = {"snapshot": snapshot, "table": ["B04", "B06"]}
        for order in (self.order, last):
            request = request_close(self.actor, order.pk, "Khách rời bàn")
            response = self.client.post(url, data)
            self.assertContains(response, "chờ duyệt đóng", status_code=409)
            request.refresh_from_db()
            self.assertEqual(request.trang_thai, "CHO_DUYET")
            for original, guests in [(self.order, 4), (first, 2), (last, 3)]:
                original.refresh_from_db()
                self.assertEqual(original.trang_thai, "DANG_MO")
                self.assertEqual(original.so_khach, guests)
                self.assertIsNone(original.ma_order_gop_id)
                self.assertEqual(original.ma_ban.trang_thai, "CO_KHACH")
                self.assertIsNone(original.ma_ban.ma_ban_chinh_id)
            self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="GOP_BAN").exists())
            decide_close(manager, request.pk, False, "Khách ở lại")
        self.assertEqual(self.client.post(url, data).status_code, 302)
        self.order.refresh_from_db()
        self.assertEqual(self.order.so_khach, 9)

    def test_tc06_preserves_exchange_and_release(self):
        sub = open_table(self.actor, "B06", 1)
        dish = MonAn.objects.first()
        items = [(dish.pk, "", 1)]
        line = send_items(self.actor, sub.pk, str(uuid4()), items)["lines"][0]
        token = str(uuid4())
        operate(self.actor, sub.pk, line, token, dict(action="exchange", expected="CHO",
                quantity=1, original=1, reason="Khách đổi", dish=dish.pk))
        self.change("merge", [("B06", sub.pk)])
        self.order.refresh_from_db()
        self.assertEqual(self.order.so_khach, 5)
        row = ChiTietOrder.objects.get(pk=line)
        self.assertEqual((row.ma_order_id, row.ma_order_nguon_id, row.trang_thai),
                         (self.order.pk, sub.pk, "DA_HUY"))
        replacement = send_items(self.actor, self.order.pk, str(uuid4()), items, token, line)
        self.assertEqual(ChiTietOrder.objects.get(pk=replacement["lines"][0]).ma_chi_tiet_cu_id, line)
        with self.assertRaisesMessage(ValidationError, "bàn chính B03"):
            send_items(self.actor, sub.pk, str(uuid4()), items)
        with self.assertRaises(ValidationError):
            self.change("merge", [("B06", sub.pk)])
        with self.assertRaises(ValidationError):
            self.change("move", [("A02", None)])
        with self.assertRaises(ValidationError):
            with closing_group(self.order.pk):
                pass
        with closing_group(self.order.pk) as locked:
            locked.trang_thai = "DA_THANH_TOAN"
            locked.save(update_fields=["trang_thai"])
        self.assertEqual(Ban.objects.filter(pk__in=["B03", "B06"], ma_ban_chinh=None,
                         trang_thai="DANG_DON").count(), 2)
        sub.refresh_from_db()
        self.assertEqual((sub.ma_order_gop_id, sub.trang_thai), (self.order.pk, "DA_GOP"))

    def test_pending_remake_after_merge(self):
        sub = open_table(self.actor, "B04", 2)
        dish = MonAn.objects.first()
        items = [(dish.pk, "", 1)]
        line = send_items(self.actor, sub.pk, str(uuid4()), items)["lines"][0]
        cook = NhanVien.objects.get(ma_vai_tro_id="BEP")
        for action, expected in [("start", "CHO"), ("finish", "DANG_LAM")]:
            operate(cook, sub.pk, line, str(uuid4()), dict(action=action, expected=expected, original=1))
        token = str(uuid4())
        data = dict(action="free", expected="XONG", quantity=1, original=1, reason="Món lỗi")
        result = operate(self.actor, sub.pk, line, token, data)
        self.change("merge", [("B04", sub.pk)])
        manager = NhanVien.objects.get(ma_vai_tro_id="QUAN_LY")
        self.client.force_login(manager)
        self.assertContains(self.client.get("/approvals/"), f"B03 · Order #{self.order.pk}")
        decide(manager, result["approval"], True, "Đã kiểm tra")
        self.client.force_login(self.actor)
        page = self.client.get(f"/orders/{self.order.pk}/board/?fragment=1")
        self.assertContains(page, f'action="/orders/{self.order.pk}/items/" data-replacement')
        sent = send_items(self.actor, self.order.pk, str(uuid4()), items, token, line)
        self.assertEqual(ChiTietOrder.objects.get(pk=sent["lines"][0]).ma_chi_tiet_cu_id, line)
        retry = operate(self.actor, sub.pk, line, token, data)
        self.assertEqual(retry["decision"], "DA_DUYET")
        self.assertEqual(retry["replacement"], sent["lines"][0])

    def test_duplicate_stale_and_cyclic_selection(self):
        sub = open_table(self.actor, "B04", 2)
        for choices in [[("B04", sub.pk)] * 2, [("B04", self.order.pk)], [("B03", self.order.pk)]]:
            with self.assertRaises(ValidationError):
                self.change("merge", choices)
        self.assertFalse(Ban.objects.filter(trang_thai="DA_GOP").exists())

    def test_tc06_2_group_rejected_and_audit_failure_rolls_back(self):
        sub = open_table(self.actor, "B06", 1)
        with self.assertRaisesMessage(ValidationError, "A01"):
            self.change("merge", [("B06", sub.pk), ("A01", None)])
        with patch("apps.tables.services.record_event", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.change("merge", [("B06", sub.pk)])
        self.assertEqual(Order.objects.filter(trang_thai="DANG_MO").count(), 2)
        self.assertEqual(Ban.objects.get(pk="B06").trang_thai, "CO_KHACH")
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="GOP_BAN").exists())

    def test_role(self):
        cook = NhanVien.objects.get(ma_vai_tro_id="BEP")
        self.client.force_login(cook)
        for action in ["move", "merge"]:
            self.assertEqual(self.client.post(f"/tables/B03/{action}/").status_code, 403)
            with self.assertRaises(PermissionDenied):
                change_tables(cook, action, "B03", self.order.pk, [("A02", None)])


class Contention(TransactionTestCase):
    def test_two_waiters_one_target(self):
        seed()
        a = NhanVien.objects.get(ma_vai_tro_id="PHUC_VU")
        b = NhanVien.objects.create(ma_vai_tro_id="PHUC_VU", trang_thai="HOAT_DONG",
                                    ho_ten="Phục vụ hai", ten_dang_nhap="pv2")
        orders = [open_table(a, "B03", 2), open_table(b, "B06", 1)]
        barrier = Barrier(2)

        def attempt(pair):
            actor, order = pair
            try:
                barrier.wait(timeout=5)
                change_tables(actor, "move", order.ma_ban_id, order.pk, [("A02", None)])
                return True
            except ValidationError:
                return False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(attempt, zip([a, b], orders)), [True, False])
        self.assertEqual(Order.objects.filter(trang_thai="DANG_MO").count(), 2)
        self.assertEqual(Order.objects.filter(ma_ban_id="A02").count(), 1)


class TableAdmin(TestCase):
    """UC27 Quản lý bàn và khu vực (MH04): ngừng sử dụng, vị trí lưới và quyền. BR01, BR02, BR05, BR14."""

    URL = "/manage/tables/"

    @classmethod
    def setUpTestData(cls):
        seed()
        cls.manager = NhanVien.objects.get(ten_dang_nhap="quan_ly")
        cls.waiter = NhanVien.objects.get(ten_dang_nhap="phuc_vu")

    def setUp(self):
        self.client.force_login(self.manager)

    def off(self, key):
        return self.client.post(self.URL, {"action": "table-off", "table": key})

    def test_uc27_br14_wrong_role_denied(self):
        for name in ("phuc_vu", "le_tan", "thu_ngan"):
            self.client.force_login(NhanVien.objects.get(ten_dang_nhap=name))
            self.assertEqual(self.client.get(self.URL).status_code, 403)
            self.assertEqual(self.off("B01").status_code, 403)
        self.assertTrue(Ban.objects.get(pk="B01").dang_su_dung)

    def test_uc27_2a_deactivate_blocked_while_serving(self):
        open_table(self.waiter, "B05", 2)
        page = self.client.get(self.URL, {"table": "B05"})
        self.assertEqual(page.context["picked"].block, "Bàn đang phục vụ khách nên chưa thể ngừng sử dụng.")
        self.assertContains(self.off("B05"), "đang phục vụ khách", status_code=409)
        Ban.objects.filter(pk="B05").update(trang_thai="CHO_THANH_TOAN")
        self.assertContains(self.off("B05"), "chờ thanh toán", status_code=409)
        self.assertTrue(Ban.objects.get(pk="B05").dang_su_dung)

    def test_uc27_2a_deactivate_blocked_by_upcoming_reservation(self):
        from datetime import timedelta
        from django.utils import timezone
        from apps.reservations.models import PhieuDat

        receptionist = NhanVien.objects.get(ten_dang_nhap="le_tan")
        ticket = PhieuDat.objects.create(
            ma_phieu="PD-UC27", ma_ban_id="B01", ten_khach="Anh Nam", so_dien_thoai="0900000000",
            ngay_gio_den=timezone.now() + timedelta(days=1), so_nguoi=2, trang_thai="DA_XAC_NHAN",
            nguoi_lap=receptionist, thoi_gian_lap=timezone.now())
        self.assertContains(self.off("B01"), "phiếu đặt", status_code=409)
        PhieuDat.objects.filter(pk=ticket.pk).update(trang_thai="DA_CHECK_IN")
        self.assertContains(self.off("B01"), "Anh Nam", status_code=409)
        # Phiếu đã qua giờ hẹn hoặc đã hủy không chặn.
        PhieuDat.objects.filter(pk=ticket.pk).update(trang_thai="DA_HUY")
        self.assertEqual(self.off("B01").status_code, 302)

    def test_uc27_2a_deactivate_blocked_for_merged_group(self):
        head = open_table(self.waiter, "B05", 2)
        sub = open_table(self.waiter, "B06", 2)
        change_tables(self.waiter, "merge", "B05", head.pk, [("B06", sub.pk)])
        self.assertContains(self.off("B06"), "gộp vào B05", status_code=409)
        # Bàn chính đang Có khách nên lý do đầu tiên là đang phục vụ; kiểm tra riêng nhánh bàn chính.
        Ban.objects.filter(pk="B05").update(trang_thai="DANG_DON")
        self.assertContains(self.off("B05"), "bàn chính của nhóm gộp với B06", status_code=409)
        self.assertEqual(Ban.objects.filter(dang_su_dung=False).count(), 0)

    def test_uc27_deactivated_table_hidden_from_service_lists(self):
        from apps.reservations.forms import Ticket

        self.assertEqual(self.off("B02").status_code, 302)
        self.assertFalse(Ban.objects.get(pk="B02").dang_su_dung)
        self.assertEqual(Ban.objects.get(pk="B02").trang_thai, "TRONG")
        self.assertTrue(NhatKyKiemToan.objects.filter(thao_tac="NGUNG_SU_DUNG_BAN", ma_doi_tuong="B02").exists())
        self.client.force_login(self.waiter)
        floor = self.client.get("/tables/")
        self.assertNotIn("B02", [t.pk for t in floor.context["tables"]])
        self.assertEqual(self.client.post("/tables/B02/open/", {"guests": 2}).status_code, 404)
        self.assertNotIn("B02", Ticket.base_fields["ma_ban"].queryset.values_list("pk", flat=True))
        order = open_table(self.waiter, "B05", 2)
        move = self.client.get("/tables/B05/move/")
        self.assertNotIn("B02", [t.pk for t in move.context["choices"]])
        with self.assertRaisesMessage(ValidationError, "ngừng sử dụng"):
            change_tables(self.waiter, "move", "B05", order.pk, [("B02", None)])
        self.client.force_login(self.manager)
        self.client.post(self.URL, {"action": "table-on", "table": "B02"})
        self.assertTrue(Ban.objects.get(pk="B02").dang_su_dung)

    def test_uc27_swap_rechecks_target_and_persists_both_positions(self):
        data = {"action": "table-move", "ma_ban": "B02", "vi_tri_y": 1, "vi_tri_x": 1, "swap": "B01"}
        self.assertEqual(self.client.post(self.URL, data).status_code, 302)
        self.assertEqual(self.client.post(self.URL, data).status_code, 409)
        self.assertEqual(Ban.objects.get(pk="B01").vi_tri_x, 2)
        self.assertEqual(Ban.objects.get(pk="B02").vi_tri_x, 1)
        data.update(vi_tri_x=2)
        self.assertEqual(self.client.post(self.URL, data).status_code, 302)
        self.assertEqual(Ban.objects.get(pk="B01").vi_tri_x, 1)

    def test_uc27_grid_cell_cannot_hold_two_tables(self):
        area = Ban.objects.get(pk="B01").ma_khu_vuc_id
        page = self.client.get(self.URL, {"area": area})
        spots = {t.pk: (t.col, t.row) for t in page.context["tables"]}
        self.assertEqual(spots["B01"], (1, 1))
        response = self.client.post(self.URL, {"action": "table-save", "ma_ban": "B13", "ma_khu_vuc": area,
                                               "so_cho": 4, "vi_tri_y": 1, "vi_tri_x": 1})
        self.assertContains(response, "đã có bàn B01", status_code=409)
        self.assertFalse(Ban.objects.filter(pk="B13").exists())
        response = self.client.post(self.URL, {"action": "table-move", "ma_ban": "B02", "vi_tri_y": 1, "vi_tri_x": 1})
        self.assertContains(response, "đã có bàn B01", status_code=409)
        response = self.client.post(self.URL, {"action": "table-move", "ma_ban": "B02", "vi_tri_y": 3, "vi_tri_x": 2})
        self.assertEqual(response.status_code, 302)
        b02 = Ban.objects.get(pk="B02")
        self.assertEqual((b02.vi_tri_x, b02.vi_tri_y), (2, 3))
        # Bàn chưa có vị trí được ghi theo vị trí đang hiển thị khi đổi chỗ bàn khác.
        self.assertEqual(Ban.objects.get(pk="B01").vi_tri_x, 1)
        response = self.client.post(self.URL, {"action": "table-save", "ma_ban": "b13", "ma_khu_vuc": area,
                                               "so_cho": 4, "vi_tri_y": "", "vi_tri_x": ""})
        self.assertEqual(response.status_code, 302)
        created = Ban.objects.get(pk="B13")
        self.assertEqual((created.trang_thai, created.dang_su_dung), ("TRONG", True))
        self.assertNotIn((created.vi_tri_x, created.vi_tri_y), [(1, 1), (2, 3)])

    def test_uc27_2b_duplicate_code_and_edit_keeps_service_state(self):
        area = Ban.objects.get(pk="B01").ma_khu_vuc_id
        response = self.client.post(self.URL, {"action": "table-save", "ma_ban": "B05", "ma_khu_vuc": area, "so_cho": 4})
        self.assertEqual(response.status_code, 400)
        self.assertIn("ma_ban", response.context["table_form"].errors)
        open_table(self.waiter, "B05", 3)
        response = self.client.post(self.URL, {"action": "table-save", "table": "B05", "ma_khu_vuc": area, "so_cho": 2})
        self.assertContains(response, "3 khách", status_code=409)
        self.client.post(self.URL, {"action": "table-save", "table": "B05", "ma_khu_vuc": area, "so_cho": 8})
        table = Ban.objects.get(pk="B05")
        self.assertEqual((table.so_cho, table.trang_thai), (8, "CO_KHACH"))

    def test_uc27_edit_area(self):
        from .models import KhuVuc

        area = KhuVuc.objects.get(ten_khu_vuc="Sân")
        self.client.post(self.URL, {"action": "area-save", "area": area.pk, "ten_khu_vuc": "Sân vườn", "mo_ta": "Ngoài trời"})
        area.refresh_from_db()
        self.assertEqual((area.ten_khu_vuc, area.mo_ta), ("Sân vườn", "Ngoài trời"))
        response = self.client.post(self.URL, {"action": "area-save", "area": area.pk, "ten_khu_vuc": "trong nhà"})
        self.assertEqual(response.status_code, 400)
