from uuid import uuid4

from django.core.exceptions import PermissionDenied, ValidationError
from django.test import TestCase, TransactionTestCase

from apps.accounts.models import NhanVien
from apps.accounts.tests import seed
from apps.billing import services as svc
from apps.billing.models import HoaDon
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder
from apps.orders.services import open_table, send_items
from apps.tables.models import Ban
from apps.tables.services import change_tables


class DecisionTable(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.waiter, cls.cashier, cls.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role) for role in ("PHUC_VU", "THU_NGAN", "QUAN_LY")
        ]
        cls.order = open_table(cls.waiter, "B03", 2)
        sub = open_table(cls.waiter, "B06", 1)
        change_tables(cls.waiter, "merge", "B03", cls.order.pk, [("B06", sub.pk)])

    def line(self, state):
        (pk,) = send_items(
            self.waiter, self.order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)]
        )["lines"]
        ChiTietOrder.objects.filter(pk=pk).update(trang_thai=state, don_gia=1007000)
        return pk

    def test_over_limit_order_does_not_block_other_tables(self):
        key = self.line("DA_PHUC_VU")
        ChiTietOrder.objects.filter(pk=key).update(don_gia=500_000_000_000, so_luong=2)
        with self.assertRaises(ValidationError):
            svc.queue(self.waiter, self.order.pk)
        table = Ban.objects.get(pk=self.order.ma_ban_id)
        self.assertEqual(table.trang_thai, "CO_KHACH")
        # Dữ liệu đã vào hàng chờ trước khi có kiểm tra giới hạn.
        table.trang_thai = "CHO_THANH_TOAN"
        table.save()
        self.client.force_login(self.cashier)
        self.assertContains(self.client.get("/billing/"), "vượt giới hạn")
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get("/billing/").status_code, 200)

    def draft(self):
        self.line("DA_PHUC_VU")
        svc.queue(self.waiter, self.order.pk)
        return svc.draft(self.cashier, self.order.pk)

    def test_r1(self):
        line = self.line("CHO")
        for state in ("CHO", "DANG_LAM", "XONG"):
            ChiTietOrder.objects.filter(pk=line).update(trang_thai=state)
            with self.assertRaises(ValidationError):
                svc.queue(self.waiter, self.order.pk)
        ChiTietOrder.objects.filter(pk=line).update(trang_thai="DA_PHUC_VU")
        svc.queue(self.waiter, self.order.pk)
        bill = svc.draft(self.cashier, self.order.pk)
        ChiTietOrder.objects.filter(pk=line).update(trang_thai="XONG")
        for operation in (
            lambda: svc.draft(self.cashier, self.order.pk),
            lambda: svc.pay(self.cashier, bill.pk, "TIEN_MAT", 2000000, 0),
        ):
            with self.assertRaises(ValidationError):
                operation()
        bill.refresh_from_db()
        self.assertEqual(bill.trang_thai, "TAM_TINH")

    def test_r2_tc10_1(self):
        self.assertEqual((svc.dong("12.49"), svc.dong("12.50")), (12, 13))
        bill = self.draft()
        svc.discount(self.cashier, bill.pk, 100700)
        bill.refresh_from_db()
        self.assertEqual(
            (bill.phi_phuc_vu, bill.giam_gia, bill.vat, bill.tong_tien),
            (50350, 100700, 76532, 1033182),
        )
        self.assertEqual(svc.divide(bill, 4), [258295] * 3 + [258297])

    def test_r3(self):
        bill = self.draft()
        req = svc.discount(self.cashier, bill.pk, 100701)
        bill.refresh_from_db()
        self.assertEqual(bill.giam_gia, 0)
        svc.decide(self.manager, req.pk, False, "Không đủ điều kiện")
        bill.refresh_from_db()
        self.assertEqual(bill.giam_gia, 0)
        req = svc.discount(self.cashier, bill.pk, 100701)
        svc.decide(self.manager, req.pk, True, "Đồng ý")
        bill.refresh_from_db()
        self.assertEqual(bill.giam_gia, 100701)

    def test_r4_tc06_4(self):
        bill = self.draft()
        with self.assertRaises(PermissionDenied):
            svc.pay(self.waiter, bill.pk, "TIEN_MAT", 2000000, 0)
        for _ in range(2):
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", 2000000, 0)
        self.assertEqual(HoaDon.objects.filter(trang_thai="DA_THANH_TOAN").count(), 1)
        with self.assertRaises(ValidationError):
            svc.discount(self.cashier, bill.pk, 100)
        req = svc.request_void(self.cashier, bill.pk, "Sai phương thức")
        svc.decide(self.manager, req.pk, True, "Đã kiểm tra")
        bill.refresh_from_db()
        self.assertEqual(bill.trang_thai, "DA_HUY")
        self.clean_group()

    def clean_group(self):
        for table in ["B03", "B06"]:
            self.assertEqual(Ban.objects.get(pk=table).trang_thai, "DANG_DON")
            self.client.force_login(self.waiter)
            self.assertEqual(self.client.post(f"/billing/clean/{table}/").status_code, 302)
            self.assertEqual(Ban.objects.get(pk=table).trang_thai, "TRONG")

    def no_charge(self, actor):
        for approve in (False, True):
            req = svc.request_close(actor, self.order.pk, "Đóng không thu")
            svc.decide(self.manager, req.pk, approve, "Đã kiểm tra")
            self.order.refresh_from_db()
            self.assertEqual(self.order.trang_thai, "DONG_KHONG_THU_TIEN" if approve else "DANG_MO")
            if not approve:
                expected = "CO_KHACH" if actor == self.waiter else "CHO_THANH_TOAN"
                self.assertEqual(self.order.ma_ban.trang_thai, expected)
                self.assertEqual(Ban.objects.get(pk="B06").trang_thai, "DA_GOP")
        self.assertIsNone(self.order.tien_that_thu)
        self.assertFalse(HoaDon.objects.exists())
        self.clean_group()

    def test_r5(self):
        for state in ("DA_HUY", "HET_MON", "MIEN_PHI"):
            self.line(state)
        svc.queue(self.waiter, self.order.pk)
        self.no_charge(self.cashier)

    def test_r6(self):
        self.no_charge(self.waiter)

    def test_hand_calculation_and_split_quantities(self):
        prices = [85000, 165000, 320000, 28000, 95000, 45000, 45000]
        quantities = [1, 1, 1, 4, 2, 1, 2]
        assigned = [0, 0, 1, 2, 2, 0, 1]
        groups = [[], []]
        for price, quantity, first in zip(prices, quantities, assigned):
            key = self.line("DA_PHUC_VU")
            ChiTietOrder.objects.filter(pk=key).update(don_gia=price, so_luong=quantity)
            for group, count in zip(groups, (first, quantity - first)):
                if count:
                    group.append((key, count))
        self.line("DA_HUY")
        self.line("MIEN_PHI")
        self.order.so_khach = 4
        self.order.save(update_fields=["so_khach"])
        svc.queue(self.waiter, self.order.pk)
        bill = svc.draft(self.cashier, self.order.pk)
        svc.discount(self.cashier, bill.pk, code="KM10")
        bill.refresh_from_db()
        self.assertEqual(bill.tong_tien, 1033182)
        self.assertEqual(svc.divide_items(bill, groups), [626886, 406296])
        with self.assertRaises(ValidationError):
            svc.divide_items(bill, groups[:1])
        # MH31 theo món: mỗi phần có tiền món, phí 5%, giảm KM10 và VAT 8%; phần cuối lấy phần còn lại.
        first, second = svc.split_items(bill, groups)
        self.assertEqual(
            [first[k] for k in ("units", "base", "fee", "discount", "vat", "total")],
            [6, 611000, 30550, 61100, 46436, 626886],
        )
        self.assertEqual(
            [second[k] for k in ("units", "base", "fee", "discount", "vat", "total")],
            [6, 396000, 19800, 39600, 30096, 406296],
        )
        # TC07-3: còn món chưa phân bổ thì không áp dụng được cách chia.
        self.assertEqual(groups[1][-1][1], 1)
        short = [groups[0], groups[1][:-1]]
        with self.assertRaisesMessage(ValidationError, "Còn 1 phần món chưa được phân bổ."):
            svc.split_items(bill, short)
        self.assertEqual(svc.allocate(10, [1, 1, 1]), [3, 4, 3])
        with self.assertRaises(ValidationError):
            svc.pay(self.cashier, bill.pk, "KET_HOP", 500001, 533182)
        paid = svc.pay(self.cashier, bill.pk, "KET_HOP", 500000, 533182)
        self.assertEqual((paid.tien_mat, paid.chuyen_khoan), (500000, 533182))

    def test_rollback_retry_and_reprint(self):
        from unittest.mock import patch

        bill = self.draft()
        with (
            patch("apps.billing.services.record_event", side_effect=RuntimeError("Lỗi ghi nhật ký")),
            self.assertRaises(RuntimeError),
        ):
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", 2000000, 0)
        bill.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual((self.order.trang_thai, bill.trang_thai), ("DANG_MO", "TAM_TINH"))
        self.assertEqual(Ban.objects.get(pk="B06").trang_thai, "DA_GOP")
        self.client.force_login(self.waiter)
        url = f"/billing/bills/{bill.pk}/"
        self.assertEqual(self.client.post(url, {"action": "pay"}).status_code, 403)
        self.client.force_login(self.cashier)
        data = {
            "action": "pay",
            "method": "TIEN_MAT",
            "cash": 2000000,
            "transfer": 0,
            "expected": bill.tong_tien,
        }
        for _ in range(2):
            self.assertRedirects(self.client.post(url, data), url + "print/")
            self.assertContains(self.client.get(url + "print/"), "Tiền thừa")
        with self.assertRaises(ValidationError):
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", 2000001, 0)

    def test_loss_and_return_to_service(self):
        bill = self.draft()
        svc.resume(self.cashier, self.order.pk)
        bill.refresh_from_db()
        self.assertEqual(bill.trang_thai, "DA_HUY")
        svc.queue(self.waiter, self.order.pk)
        req = svc.request_close(self.waiter, self.order.pk, "Khách rời quán", loss=True)
        svc.decide(self.manager, req.pk, True, "Đã xác minh")
        self.order.refresh_from_db()
        self.assertEqual(
            (self.order.trang_thai, self.order.tien_that_thu), ("BO_VE", bill.tong_tien)
        )
        self.clean_group()

    def test_void_refund_next_shift_and_replace(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.billing.models import KhuyenMai
        from apps.reports.models import BienBanChotCa, HoaDonHuyTrongCa
        from apps.reports.services import shift

        start = timezone.now() - timedelta(minutes=5)
        promo = KhuyenMai.objects.get(ma_chuong_trinh="KM10")
        promo.so_khach_toi_thieu, promo.so_luot_toi_da, promo.dung_mot_lan = 1, 1, True
        promo.save()
        bill = self.draft()
        svc.discount(self.cashier, bill.pk, code="KM10")
        svc.pay(self.cashier, bill.pk, "TIEN_MAT", 1100000, 0)
        end = timezone.now()
        args = (self.cashier.pk, start, end, 2000000, 3033182)
        with self.assertRaises(PermissionDenied):
            shift(self.cashier, *args, confirm=True)
        first = shift(self.manager, *args, confirm=True)
        self.assertEqual(first.chenh_lech, 0)
        self.assertEqual(shift(self.manager, *args, confirm=True).pk, first.pk)
        req = svc.request_void(self.cashier, bill.pk, "Sai phương thức")
        with self.assertRaises(ValidationError):
            svc.decide(self.manager, req.pk, True, "")
        svc.decide(self.manager, req.pk, False, "Chưa xác minh")
        bill.refresh_from_db()
        self.assertEqual(bill.trang_thai, "DA_THANH_TOAN")
        req = svc.request_void(self.cashier, bill.pk, "Đã xác minh")
        for _ in range(2):
            svc.decide(self.manager, req.pk, True, "Hủy để lập thay")
        second = shift(
            self.manager, self.cashier.pk, end, timezone.now(), 3033182, 2000000, confirm=True
        )
        self.assertEqual((second.hoan_tien_mat, second.chenh_lech), (1033182, 0))
        self.assertEqual(HoaDonHuyTrongCa.objects.filter(ma_bien_ban=second).count(), 1)
        self.assertEqual(BienBanChotCa.objects.get(pk=first.pk).tien_mat_he_thong, 1033182)
        self.clean_group()
        new = open_table(self.waiter, "B03", 1)
        replacement = svc.replace(self.cashier, bill.pk)
        self.assertEqual(svc.replace(self.cashier, bill.pk).pk, replacement.pk)
        svc.discount(self.cashier, replacement.pk, code="KM10")
        svc.pay(self.cashier, replacement.pk, "CHUYEN_KHOAN", 0, 1033182)
        new.refresh_from_db()
        self.assertEqual((new.trang_thai, new.ma_ban.trang_thai), ("DANG_MO", "CO_KHACH"))

    def test_c08_uc22_select_program_or_enter_voucher(self):
        from apps.billing.models import KhuyenMai

        bill = self.draft()
        url = f"/billing/bills/{bill.pk}/"
        promo = KhuyenMai.objects.get(ma_chuong_trinh="KM10")
        promo.so_khach_toi_thieu = 3
        promo.save()
        data = {"action": "discount", "program": "KM10"}
        self.client.force_login(self.manager)
        self.assertEqual(self.client.post(url, data).status_code, 403)
        self.client.force_login(self.cashier)
        page = self.client.get(url)
        self.assertContains(page, 'name="program"')
        self.assertContains(page, promo.ten_khuyen_mai)
        self.assertContains(page, 'name="code"')
        mixed = {"action": "discount", "code": "KM10", "amount": "5000"}
        self.assertEqual(self.client.post(url, mixed).status_code, 409)
        for extra in ({"code": "KM10"}, {"amount": "1000"}, {"program": "SAI"}):
            self.assertEqual(self.client.post(url, data | extra).status_code, 409)
        self.assertRedirects(self.client.post(url, data), url)
        self.assertEqual(self.client.post(url, data).status_code, 409)
        bill.refresh_from_db()
        self.assertEqual((bill.giam_gia, bill.ma_khuyen_mai, bill.ma_voucher_id), (100700, promo, None))
        svc.remove_discount(self.cashier, bill.pk)
        self.assertRedirects(self.client.post(url, {"action": "discount", "code": "KM10"}), url)
        bill.refresh_from_db()
        self.assertEqual(bill.ma_voucher_id, "KM10")

    def test_c08_uc22_stale_program(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.billing.models import KhuyenMai

        bill = self.draft()
        self.client.force_login(self.cashier)
        url = f"/billing/bills/{bill.pk}/"
        promo = KhuyenMai.objects.get(ma_chuong_trinh="KM10")
        data = {"action": "discount", "program": "KM10"}
        for override in (
            {"so_khach_toi_thieu": 4}, {"don_toi_thieu": 1007001},
            {"tu_ngay": timezone.localdate() + timedelta(days=1)},
            {"gio_ap_dung": "sai giờ"}, {"dung_mot_lan": True},
        ):
            KhuyenMai.objects.filter(pk=promo.pk).update(**override)
            self.assertNotContains(self.client.get(url), promo.ten_khuyen_mai)
            self.assertEqual(self.client.post(url, data).status_code, 409)
            promo.so_khach_toi_thieu = 3
            promo.save()
        self.assertRedirects(self.client.post(url, data), url)
        promo.den_ngay = timezone.localdate() - timedelta(days=1)
        promo.save()
        with self.assertRaises(ValidationError):
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", 2000000, 0)
        bill.refresh_from_db()
        self.assertEqual(bill.trang_thai, "TAM_TINH")

    def test_c08_uc24_recheck_program_before_approval(self):
        from apps.billing.models import KhuyenMai

        bill = self.draft()
        promo = KhuyenMai.objects.get(ma_chuong_trinh="KM10")
        promo.so_khach_toi_thieu, promo.gia_tri = 3, 15
        promo.save()
        req = svc.discount(self.cashier, bill.pk, program="KM10", reason="Khách đoàn")
        promo.so_khach_toi_thieu = 4
        promo.save()
        with self.assertRaisesMessage(ValidationError, "Chưa đủ số khách"):
            svc.decide(self.manager, req.pk, True, "Duyệt đoàn")
        req.refresh_from_db()
        bill.refresh_from_db()
        self.assertEqual((req.trang_thai, bill.giam_gia), ("CHO_DUYET", 0))
        promo.so_khach_toi_thieu = 3
        promo.save()
        svc.decide(self.manager, req.pk, True, "Duyệt đoàn")
        bill.refresh_from_db()
        self.assertEqual((bill.giam_gia, bill.ma_khuyen_mai), (151050, promo))

    def test_uc23_reprint_preserves_name_at_payment(self):
        from apps.accounts.models import NhatKyKiemToan

        bill = self.draft()
        dish = MonAn.objects.first()
        dish.ten_mon = "Tên lúc thu"
        dish.save()
        company = {
            "ma_so_thue": "0100000000", "ten_doanh_nghiep": "Công ty thử",
            "dia_chi_doanh_nghiep": "Hà Nội", "email_nhan": "demo@example.invalid",
        }

        def pay():
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", bill.tong_tien, 0, company=company)

        pay()
        dish.ten_mon = "Tên sau thu"
        dish.save()
        pay()
        self.client.force_login(self.cashier)
        for path in ("print/?print=1", "xml/", ""):
            response = self.client.get(f"/billing/bills/{bill.pk}/{path}")
            self.assertContains(response, "Tên lúc thu")
            self.assertNotContains(response, "Tên sau thu")
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="THU_TIEN").count(), 1)

    def test_fr20_shift_total_exceeds_single_bill_limit(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.accounts.models import NhatKyKiemToan
        from apps.reports.models import BienBanChotCa

        start = timezone.now() - timedelta(minutes=1)
        for order in (self.order, open_table(self.waiter, "A01", 1)):
            line, = send_items(
                self.waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)]
            )["lines"]
            ChiTietOrder.objects.filter(pk=line).update(
                trang_thai="DA_PHUC_VU", don_gia=500_000_000_000
            )
            svc.queue(self.waiter, order.pk)
            bill = svc.draft(self.cashier, order.pk)
            svc.pay(self.cashier, bill.pk, "CHUYEN_KHOAN", 0, 567_000_000_000)
        data = dict(action="confirm", cashier=self.cashier.pk, start=start.isoformat(),
                    end=timezone.now().isoformat(), opening=0, counted=0)
        self.client.force_login(self.manager)
        for _ in range(2):
            response = self.client.post("/billing/shifts/", data)
            self.assertEqual(response.status_code, 302)
        report = BienBanChotCa.objects.get()
        self.assertEqual(report.tong_chuyen_khoan, 1_134_000_000_000)
        self.assertEqual(report.chenh_lech, 0)
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").count(), 1)

    def test_b10_tc10_3_demo_xml(self):
        from xml.etree import ElementTree

        from apps.billing.models import ChiTietHoaDon

        bill = self.draft()
        url = f"/billing/bills/{bill.pk}/xml/"
        self.client.force_login(self.cashier)
        self.assertEqual(self.client.get(url).status_code, 404)
        company = {
            "ma_so_thue": "0100000000", "ten_doanh_nghiep": "Công ty A & B",
            "dia_chi_doanh_nghiep": "Hà Nội", "email_nhan": "demo@example.invalid",
        }
        svc.pay(self.cashier, bill.pk, "KET_HOP", 500000, bill.tong_tien - 500000, company=company)
        bill.refresh_from_db()
        root = ElementTree.fromstring(self.client.get(url).content)
        self.assertEqual((root.tag, root.get("ma")), ("HoaDonDemo", str(bill.pk)))
        for field, value in company.items():
            self.assertEqual(root.findtext(field), value)
        for field in (
            "ma_order_id", "tien_mon", "phi_phuc_vu", "giam_gia", "vat", "tong_tien",
            "hinh_thuc_tt", "tien_mat", "chuyen_khoan",
        ):
            self.assertEqual(root.findtext(field), str(getattr(bill, field)))
        row = ChiTietHoaDon.objects.get(ma_hoa_don=bill)
        line, = root.findall("DongMon")
        self.assertEqual(line.text, row.ma_chi_tiet.ma_mon.ten_mon)
        self.assertEqual(line.attrib, {"soLuong": str(row.so_luong), "thanhTien": str(row.thanh_tien)})
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get(url).status_code, 403)
        req = svc.request_void(self.cashier, bill.pk, "Sai phương thức")
        svc.decide(self.manager, req.pk, True, "Đã kiểm tra")
        self.client.force_login(self.cashier)
        self.assertEqual(self.client.get(url).status_code, 404)

    def test_c09_uc25_void_permissions_and_audit(self):
        from unittest.mock import patch

        from apps.accounts.models import NhatKyKiemToan

        bill = self.draft()
        svc.pay(self.cashier, bill.pk, "TIEN_MAT", bill.tong_tien, 0)
        reason = "Sai phương thức"
        for actor in NhanVien.objects.filter(ma_vai_tro_id__in=["BEP", "PHUC_VU", "LE_TAN"]):
            with self.assertRaises(PermissionDenied):
                svc.request_void(actor, bill.pk, reason)
        req = svc.request_void(self.cashier, bill.pk, reason)
        self.assertEqual(svc.request_void(self.cashier, bill.pk, reason).pk, req.pk)
        for actor in NhanVien.objects.exclude(ma_vai_tro_id="QUAN_LY"):
            with self.assertRaises(PermissionDenied):
                svc.decide(actor, req.pk, True, reason)
        with self.assertRaises(ValidationError):
            svc.decide(self.manager, req.pk, True, " ")
        with patch("apps.billing.services.record_event", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                svc.decide(self.manager, req.pk, True, reason)
        req.refresh_from_db()
        bill.refresh_from_db()
        self.assertEqual((req.trang_thai, bill.trang_thai), ("CHO_DUYET", "DA_THANH_TOAN"))
        for _ in range(2):
            svc.decide(self.manager, req.pk, True, reason)
        req.refresh_from_db()
        self.assertEqual((req.nguoi_yeu_cau, req.nguoi_duyet), (self.cashier, self.manager))
        self.assertIsNotNone(req.thoi_gian_duyet)
        event = NhatKyKiemToan.objects.get(ma_yeu_cau=req, thao_tac="DUYET")
        self.assertEqual((event.nguoi_thuc_hien, event.ly_do), (self.manager, reason))

    def test_c09_uc25_requester_cannot_decide_after_role_change(self):
        from apps.accounts.models import NhatKyKiemToan

        bill = self.draft()
        svc.pay(self.cashier, bill.pk, "TIEN_MAT", bill.tong_tien, 0)
        with self.assertRaises(PermissionDenied):
            svc.request_void(self.manager, bill.pk, "Sai phương thức")
        req = svc.request_void(self.cashier, bill.pk, "Sai phương thức")
        NhanVien.objects.filter(pk=self.cashier.pk).update(ma_vai_tro_id="QUAN_LY")
        self.cashier.refresh_from_db()
        self.client.force_login(self.cashier)
        url = f"/billing/requests/{req.pk}/"
        for action in ("approve", "deny"):
            result = self.client.post(url + action + "/", {"reason": "Tự quyết định"})
            self.assertEqual(result.status_code, 403)
        page = self.client.get("/billing/", {"review": req.pk})
        self.assertContains(page, "Cần quản lý khác xử lý đề nghị này.")
        self.assertNotContains(page, "data-approve")
        self.assertNotContains(page, "data-deny")
        req.refresh_from_db()
        bill.refresh_from_db()
        self.assertEqual((req.trang_thai, bill.trang_thai), ("CHO_DUYET", "DA_THANH_TOAN"))
        events = NhatKyKiemToan.objects.filter(ma_yeu_cau=req)
        self.assertFalse(events.exists())
        self.client.force_login(self.manager)
        page = self.client.get("/billing/", {"review": req.pk})
        self.assertContains(page, "data-approve")
        self.assertContains(page, "data-deny")
        reason = "Đã đối chiếu"
        self.assertRedirects(self.client.post(url + "deny/", {"reason": reason}), "/billing/")
        event = events.get()
        self.assertEqual((event.thao_tac, event.nguoi_thuc_hien, event.ly_do),
                         ("TU_CHOI", self.manager, reason))

    def test_c10_uc23_reprint_without_payment(self):
        from apps.accounts.models import NhatKyKiemToan

        bill = self.draft()
        self.client.force_login(self.cashier)
        url = f"/billing/bills/{bill.pk}/print/?print=1"
        svc.pay(self.cashier, bill.pk, "TIEN_MAT", 2000000, 0)
        snapshot = HoaDon.objects.filter(pk=bill.pk).values().get()
        for _ in range(2):
            page = self.client.get(url)
            self.assertContains(page, "data-autoprint")
            self.assertContains(page, "Bản sao")
            self.assertContains(page, "kiểm tra giấy và kết nối")
        self.assertEqual(HoaDon.objects.filter(pk=bill.pk).values().get(), snapshot)
        self.assertEqual(NhatKyKiemToan.objects.filter(
            thao_tac="THU_TIEN", loai_doi_tuong="hoa_don", ma_doi_tuong=str(bill.pk)
        ).count(), 1)
        self.client.force_login(self.waiter)
        self.assertEqual(self.client.get(url).status_code, 403)

    def test_voucher_conditions_and_final_recheck(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.billing.models import KhuyenMai

        promo = KhuyenMai.objects.get(ma_chuong_trinh="KM10")
        bill = self.draft()
        today = timezone.localdate()
        for field, invalid, reset in (
            ("so_khach_toi_thieu", 10, 1),
            ("don_toi_thieu", 2000000, 0),
            ("tu_ngay", today + timedelta(days=1), today - timedelta(days=2)),
            ("den_ngay", today - timedelta(days=1), None),
            (
                "gio_ap_dung",
                "00:01–00:02" if timezone.localtime().hour != 0 else "14:00–17:00",
                None,
            ),
        ):
            setattr(promo, field, invalid)
            promo.save()
            with self.assertRaises(ValidationError):
                svc.discount(self.cashier, bill.pk, code="KM10")
            setattr(promo, field, reset)
            promo.save()
        svc.discount(self.cashier, bill.pk, code="KM10")
        with self.assertRaises(ValidationError):
            svc.discount(self.cashier, bill.pk, code="KM10")
        promo.den_ngay = today - timedelta(days=1)
        promo.save()
        with self.assertRaises(ValidationError):
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", 1100000, 0)
        bill.refresh_from_db()
        self.assertEqual(bill.trang_thai, "TAM_TINH")
        svc.remove_discount(self.cashier, bill.pk)
        bill.refresh_from_db()
        self.assertEqual(bill.giam_gia, 0)

    def test_last_voucher_refund_and_withdraw(self):
        from unittest.mock import patch

        from apps.billing.models import KhuyenMai

        promo = KhuyenMai.objects.get(ma_chuong_trinh="KM10")
        promo.so_khach_toi_thieu, promo.so_luot_toi_da, promo.dung_mot_lan = 1, 1, True
        promo.save()
        bill = self.draft()
        req = svc.discount(self.cashier, bill.pk, 200000)
        svc.withdraw(self.cashier, req.pk, "Khách đổi ý")
        self.assertEqual(svc.decide(self.manager, req.pk, True, "Đồng ý").trang_thai, "DA_HUY")
        svc.discount(self.cashier, bill.pk, code="KM10")
        svc.pay(self.cashier, bill.pk, "TIEN_MAT", 1100000, 0)
        other = open_table(self.waiter, "A02", 2)
        (key,) = send_items(
            self.waiter, other.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)]
        )["lines"]
        ChiTietOrder.objects.filter(pk=key).update(trang_thai="DA_PHUC_VU")
        svc.queue(self.waiter, other.pk)
        second = svc.draft(self.cashier, other.pk)
        req = svc.request_void(self.cashier, bill.pk, "Sai phương thức")
        with (
            patch("apps.billing.services.record_event", side_effect=RuntimeError),
            self.assertRaises(RuntimeError),
        ):
            svc.decide(self.manager, req.pk, True, "Xác nhận")
        with self.assertRaisesMessage(ValidationError, "hết lượt"):
            svc.discount(self.cashier, second.pk, code="KM10")
        svc.decide(self.manager, req.pk, True, "Xác nhận")
        svc.discount(self.cashier, second.pk, code="KM10")

    def request_free(self, line):
        from apps.kitchen.services import operate

        result = operate(
            self.waiter, self.order.pk, line, str(uuid4()),
            dict(action="free", expected="DA_PHUC_VU", original=1, quantity=1, reason="Món lỗi"),
        )
        return result["approval"]

    def test_uc19_pending_free_blocks_payment_until_denied(self):
        from apps.accounts.models import NhatKyKiemToan
        from apps.approvals.services import decide

        bill = self.draft()
        line = ChiTietOrder.objects.get(ma_order=self.order)
        self.client.force_login(self.cashier)
        url = f"/billing/bills/{bill.pk}/"
        data = dict(action="pay", method="TIEN_MAT", cash=1200000, transfer=0,
                    expected=bill.tong_tien)
        request_id = self.request_free(line.pk)
        page = self.client.get(url)
        self.assertContains(page, f"Yêu cầu #{request_id}")
        self.assertContains(page, 'data-blocked="1"')
        self.assertEqual(self.client.post(url, data).status_code, 409)
        bill.refresh_from_db()
        self.order.refresh_from_db()
        self.assertEqual(bill.trang_thai, "TAM_TINH")
        self.assertIsNone(bill.thoi_gian_tt)
        self.assertEqual(self.order.trang_thai, "DANG_MO")
        self.assertEqual(self.order.ma_ban.trang_thai, "CHO_THANH_TOAN")
        self.assertEqual(Ban.objects.get(pk="B06").trang_thai, "DA_GOP")
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="THU_TIEN").exists())
        decide(self.manager, request_id, False, "Đã đối chiếu")
        self.assertNotContains(self.client.get(url), 'data-blocked="1"')
        self.assertEqual(self.client.post(url, data).status_code, 302)
        bill.refresh_from_db()
        self.assertEqual(bill.trang_thai, "DA_THANH_TOAN")

    def test_uc19_approved_free_requires_repricing(self):
        from apps.approvals.services import decide

        line = self.line("DA_PHUC_VU")
        bill = self.draft()
        request_id = self.request_free(line)
        with self.assertRaises(ValidationError):
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", 3000000, 0)
        decide(self.manager, request_id, True, "Xác nhận lỗi")
        with self.assertRaises(ValidationError):
            svc.pay(self.cashier, bill.pk, "TIEN_MAT", 3000000, 0)
        updated = svc.draft(self.cashier, self.order.pk)
        self.assertEqual(updated.tong_tien, 1141938)
        paid = svc.pay(self.cashier, updated.pk, "TIEN_MAT", 1200000, 0)
        self.assertEqual(paid.tien_mat, 1141938)

    def test_tc09_5_shift_difference_requires_note_only_on_confirmation(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.accounts.models import NhatKyKiemToan
        from apps.reports.models import BienBanChotCa
        from apps.reports.services import shift

        end = timezone.now()
        args = (self.manager, self.cashier.pk, end - timedelta(hours=1), end, 100000)
        for counted in (80000, 120000):
            preview = shift(*args, counted)
            self.assertEqual(preview.chenh_lech, counted - 100000)
            with self.assertRaisesMessage(ValidationError, "ghi chú"):
                shift(*args, counted, confirm=True, note="   ")
        self.client.force_login(self.manager)
        response = self.client.post(
            "/billing/shifts/",
            dict(action="confirm", cashier=self.cashier.pk, start=args[2].isoformat(),
                 end=end.isoformat(), opening=100000, counted=80000, note=" "),
        )
        self.assertContains(response, "Cần ghi chú giải thích chênh lệch két")
        self.assertFalse(BienBanChotCa.objects.exists())
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").exists())
        report = shift(*args, 80000, confirm=True, note="Thiếu tiền khi bàn giao")
        self.assertEqual(report.chenh_lech, -20000)
        self.assertEqual(shift(*args, 80000, confirm=True).pk, report.pk)
        self.assertEqual(NhatKyKiemToan.objects.get(thao_tac="CHOT_CA").ly_do, report.ghi_chu)

    def test_tc06_4_http_no_charge(self):
        from apps.approvals.models import YeuCauDuyet

        self.line("DA_HUY")
        order_url = f"/billing/orders/{self.order.pk}/"
        self.client.force_login(self.waiter)
        self.assertEqual(self.client.post(order_url + "queue/").status_code, 302)
        self.client.force_login(self.cashier)
        self.assertEqual(
            self.client.post(order_url + "close/", {"reason": "Đã hủy hết"}).status_code, 302
        )
        req = YeuCauDuyet.objects.get(ma_order=self.order)
        self.client.force_login(self.manager)
        for _ in range(2):
            self.assertEqual(
                self.client.post(
                    f"/billing/requests/{req.pk}/approve/", {"reason": "Đã kiểm tra"}
                ).status_code,
                302,
            )
        self.client.force_login(self.waiter)
        for table in ["B03", "B06"]:
            self.assertEqual(self.client.post(f"/billing/clean/{table}/").status_code, 302)
            self.assertEqual(Ban.objects.get(pk=table).trang_thai, "TRONG")
        self.assertFalse(HoaDon.objects.exists())

    def test_qr_company_and_statistics(self):
        from apps.billing.vietqr import payload

        bill = self.draft()
        self.client.force_login(self.cashier)
        url = f"/billing/bills/{bill.pk}/"
        with self.settings(VIETQR_BANK_BIN="000000", VIETQR_ACCOUNT="0000000000"):
            result = self.client.get(url + "qr/", {"amount": 533182})
            self.assertEqual(result["Content-Type"], "image/svg+xml")
            self.assertContains(result, "<svg")
            data = payload("000000", "0000000000", 533182, "SENVIET HD0042 B05")
            self.assertIn("5406533182", data)
            self.assertIn("SENVIET HD0042 B05", data)
        data = {
            "action": "pay",
            "method": "TIEN_MAT",
            "cash": 2000000,
            "transfer": 0,
            "expected": bill.tong_tien,
            "ma_so_thue": "0100000000",
            "ten_doanh_nghiep": "Công ty demo",
            "dia_chi_doanh_nghiep": "Hà Nội",
            "email_nhan": "demo@example.invalid",
        }
        self.assertRedirects(self.client.post(url, data), url + "print/")
        self.assertContains(self.client.get(url + "print/"), "Bản sao")
        self.assertContains(self.client.get(url + "xml/"), "HoaDonDemo")
        self.assertEqual(self.client.get("/billing/revenue/").status_code, 403)
        self.client.force_login(self.manager)
        self.assertEqual(self.client.get("/billing/revenue/").context["revenue"], bill.tong_tien)
        req = svc.request_void(self.cashier, bill.pk, "Sai số")
        svc.decide(self.manager, req.pk, True, "Đã kiểm tra")
        self.assertEqual(self.client.get("/billing/revenue/").context["revenue"], 0)

    def test_tc09_5_shift_example(self):
        from datetime import timedelta

        from django.utils import timezone

        from apps.orders.models import Order
        from apps.reports.services import shift

        now = timezone.now()
        draft = self.draft()
        svc.discount(self.cashier, draft.pk, 100700)
        svc.pay(self.cashier, draft.pk, "TIEN_MAT", 1100000, 0)
        original = HoaDon.objects.get(ma_order=self.order)
        req = svc.request_void(self.cashier, original.pk, "Sai phương thức")
        svc.decide(self.manager, req.pk, True, "Đã xác minh")
        for i in range(28):
            order = Order.objects.create(
                ma_ban_id="B03",
                nguoi_mo=self.waiter,
                so_khach=2,
                thoi_gian_mo=now,
                thoi_gian_dong=now,
                trang_thai="DA_THANH_TOAN",
            )
            cash = 500000 if i < 27 else 1150000
            transfer = 650000 if i < 27 else 1370000
            discount = 50000 if i < 27 else 70000
            HoaDon.objects.create(
                ma_order=order,
                thu_ngan=self.cashier,
                thoi_gian_tt=now,
                tien_mat=cash,
                chuyen_khoan=transfer,
                giam_gia=discount,
                tong_tien=cash + transfer,
                tien_mon=cash + transfer + discount,
                phi_phuc_vu=0,
                vat=0,
                hinh_thuc_tt="KET_HOP",
                trang_thai="DA_THANH_TOAN",
            )
        report = shift(
            self.manager,
            self.cashier.pk,
            now - timedelta(seconds=1),
            timezone.now(),
            2000000,
            16650000,
            confirm=True,
        )
        self.assertEqual(
            (
                report.so_hoa_don_da_thu,
                report.tien_mat_he_thong,
                report.tong_chuyen_khoan,
                report.tong_giam_gia,
                report.chenh_lech,
            ),
            (28, 14650000, 18920000, 1420000, 0),
        )
        self.assertEqual(report.void_ids, [original.pk])
        self.client.force_login(self.manager)
        saved = self.client.get("/billing/shifts/", {"id": report.pk})
        # MH34 hiển thị tiền VND có dấu chấm ngăn cách: ô "Hủy sau khi thu" và dòng "Cần có trong két".
        self.assertContains(saved, '<strong class="mh34-void">1.033.182 đ</strong>', html=False)
        self.assertContains(saved, 'data-expected="16650000"')
        self.assertContains(saved, "<strong>16.650.000 đ</strong>")


class CashierContention(TransactionTestCase):
    def test_c08_uc22_last_program_use(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        from django.db import connections

        from apps.billing.models import KhuyenMai

        seed()
        waiter = NhanVien.objects.get(ma_vai_tro_id="PHUC_VU")
        first = NhanVien.objects.get(ma_vai_tro_id="THU_NGAN")
        second = NhanVien.objects.create(
            ma_vai_tro_id="THU_NGAN", ten_dang_nhap="tn2", ho_ten="TN hai", trang_thai="HOAT_DONG"
        )
        KhuyenMai.objects.filter(ma_chuong_trinh="KM10").update(
            so_khach_toi_thieu=2, so_luot_toi_da=1
        )
        drafts = []
        for cashier, table in ((first, "B03"), (second, "A02")):
            order = open_table(waiter, table, 2)
            line, = send_items(
                waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)]
            )["lines"]
            ChiTietOrder.objects.filter(pk=line).update(trang_thai="DA_PHUC_VU")
            svc.queue(waiter, order.pk)
            bill = svc.draft(cashier, order.pk)
            svc.discount(cashier, bill.pk, program="KM10")
            drafts.append((cashier, bill.pk))
        barrier = Barrier(2)

        def attempt(pair):
            cashier, pk = pair
            try:
                barrier.wait(timeout=10)
                svc.pay(cashier, pk, "TIEN_MAT", 2000000, 0)
                return "Đã thu"
            except ValidationError as error:
                return error.messages[0]
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(attempt, drafts), ["Đã thu", "Chương trình đã hết lượt."])
        self.assertEqual(HoaDon.objects.filter(trang_thai="DA_THANH_TOAN").count(), 1)
        draft = HoaDon.objects.get(trang_thai="TAM_TINH")
        svc.remove_discount(first, draft.pk)
        draft.refresh_from_db()
        self.assertFalse(svc.available_programs(draft))

    def test_two_cashiers_one_receipt(self):
        from concurrent.futures import ThreadPoolExecutor
        from threading import Barrier

        from django.db import connections

        seed()
        waiter = NhanVien.objects.get(ma_vai_tro_id="PHUC_VU")
        cashier = NhanVien.objects.get(ma_vai_tro_id="THU_NGAN")
        other = NhanVien.objects.create(
            ma_vai_tro_id="THU_NGAN", ten_dang_nhap="tn2", ho_ten="TN hai", trang_thai="HOAT_DONG"
        )
        order = open_table(waiter, "B03", 2)
        (line,) = send_items(waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)])[
            "lines"
        ]
        ChiTietOrder.objects.filter(pk=line).update(trang_thai="DA_PHUC_VU")
        svc.queue(waiter, order.pk)
        bill = svc.draft(cashier, order.pk)
        barrier = Barrier(2)

        def attempt(actor):
            try:
                barrier.wait(timeout=10)
                svc.pay(actor, bill.pk, "TIEN_MAT", 2000000, 0)
                return True
            except ValidationError:
                return False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            self.assertCountEqual(pool.map(attempt, [cashier, other]), [False, True])
        self.assertEqual(HoaDon.objects.filter(trang_thai="DA_THANH_TOAN").count(), 1)


class SplitBill(TestCase):
    """MH31 chia hóa đơn (BR07, D2) trên dữ liệu B05 của TC10-1: tổng 1.033.182 đ."""

    MENU = [("Nộm ngó sen tôm thịt", 85000, 1), ("Bò lúc lắc khoai tây", 165000, 1),
            ("Lẩu riêu cua bắp bò sườn sụn", 320000, 1), ("Bia Trúc Bạch lon", 28000, 4),
            ("Ba chỉ bò Mỹ nhúng thêm", 95000, 2), ("Rau tổng hợp và váng đậu", 45000, 1),
            ("Trà đào cam sả tươi", 45000, 2)]

    @classmethod
    def setUpTestData(cls):
        from apps.menu.models import DanhMuc

        seed()
        cls.waiter, cls.cashier, cls.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role) for role in ("PHUC_VU", "THU_NGAN", "QUAN_LY")
        ]
        category = DanhMuc.objects.first()
        cls.order = open_table(cls.waiter, "B05", 4)
        items = []
        for name, price, quantity in cls.MENU:
            dish = MonAn.objects.create(ma_danh_muc=category, ten_mon=name, don_vi_tinh="phần",
                                        don_gia=price, dang_ban=True, het_mon=False)
            items.append((dish.pk, "", quantity))
        cls.lines = dict(zip([name for name, _, _ in cls.MENU],
                             send_items(cls.waiter, cls.order.pk, str(uuid4()), items)["lines"]))
        ChiTietOrder.objects.filter(ma_order=cls.order).update(trang_thai="DA_PHUC_VU")
        svc.queue(cls.waiter, cls.order.pk)
        cls.bill = svc.draft(cls.cashier, cls.order.pk)
        svc.discount(cls.cashier, cls.bill.pk, 100700)
        cls.bill.refresh_from_db()

    def key(self, name):
        return self.lines[name]

    def test_tc10_1_fixture(self):
        self.assertEqual((self.bill.tien_mon, self.bill.phi_phuc_vu, self.bill.giam_gia, self.bill.vat, self.bill.tong_tien),
                         (1007000, 50350, 100700, 76532, 1033182))

    def test_tc07_1_split_items_by_dish(self):
        first = [(self.key("Lẩu riêu cua bắp bò sườn sụn"), 1), (self.key("Bia Trúc Bạch lon"), 2),
                 (self.key("Ba chỉ bò Mỹ nhúng thêm"), 2), (self.key("Trà đào cam sả tươi"), 1)]
        second = [(self.key("Nộm ngó sen tôm thịt"), 1), (self.key("Bò lúc lắc khoai tây"), 1),
                  (self.key("Bia Trúc Bạch lon"), 2), (self.key("Rau tổng hợp và váng đậu"), 1),
                  (self.key("Trà đào cam sả tươi"), 1)]
        parts = svc.split_items(self.bill, [first, second])
        self.assertEqual([p["total"] for p in parts], [626886, 406296])
        self.assertEqual(sum(p["total"] for p in parts), self.bill.tong_tien)
        self.assertEqual([p["base"] for p in parts], [611000, 396000])
        for column, name in (("base", "tien_mon"), ("fee", "phi_phuc_vu"), ("discount", "giam_gia"), ("vat", "vat")):
            self.assertEqual(sum(p[column] for p in parts), getattr(self.bill, name))
        self.assertEqual(svc.divide_items(self.bill, [first, second]), [626886, 406296])

    def test_tc07_2_divide_equally_for_four(self):
        self.assertEqual(svc.divide(self.bill, 4), [258295, 258295, 258295, 258297])
        self.assertEqual(sum(svc.divide(self.bill, 4)), 1033182)

    def test_tc07_3_unallocated_items_rejected(self):
        first = [(self.key("Lẩu riêu cua bắp bò sườn sụn"), 1), (self.key("Bia Trúc Bạch lon"), 2)]
        second = [(self.key("Nộm ngó sen tôm thịt"), 1)]
        # Tổng 12 phần món, mới phân bổ 4.
        with self.assertRaisesMessage(ValidationError, "Còn 8 phần món chưa được phân bổ."):
            svc.split_items(self.bill, [first, second])
        self.client.force_login(self.cashier)
        response = self.client.post(f"/billing/bills/{self.bill.pk}/", {
            "action": "items",
            f"group_{self.key('Lẩu riêu cua bắp bò sườn sụn')}": "1",
            f"group_{self.key('Bia Trúc Bạch lon')}": "1:2",
            f"group_{self.key('Nộm ngó sen tôm thịt')}": "2",
        })
        self.assertEqual(response.context["error"], "Còn 8 phần món chưa được phân bổ.")
        self.assertEqual(response.context["parts"], [])
        self.bill.refresh_from_db()
        self.assertEqual((self.bill.trang_thai, self.bill.tong_tien), ("TAM_TINH", 1033182))

    def test_allocate_sum_and_round_half_up(self):
        from decimal import Decimal

        for total, weights in [(1033182, [611000, 396000]), (100, [1, 1, 1]), (7, [3, 5, 2, 9]), (0, [1, 2])]:
            parts = svc.allocate(total, [Decimal(w) for w in weights])
            self.assertEqual(sum(parts), total)
        # 25 × 0,4996 = 12,49 → 12; 25 × 0,5 = 12,50 → 13 (ROUND_HALF_UP, phần sau nhận phần còn lại).
        self.assertEqual(svc.allocate(25, [Decimal("0.4996"), Decimal("0.5004")]), [12, 13])
        self.assertEqual(svc.allocate(25, [Decimal(1), Decimal(1)]), [13, 12])
        self.assertEqual((svc.dong("12.49"), svc.dong("12.50")), (12, 13))

    def test_decision_reason_source_request_only_for_discount(self):
        from apps.accounts.models import NhatKyKiemToan
        from apps.approvals.models import YeuCauDuyet

        svc.remove_discount(self.cashier, self.bill.pk)
        req = svc.discount(self.cashier, self.bill.pk, 200000, reason="Khách quen, đặt tiệc tuần sau")
        self.assertEqual(req.trang_thai, "CHO_DUYET")
        self.client.force_login(self.manager)
        response = self.client.post(f"/billing/requests/{req.pk}/approve/", {"reason_source": "request"})
        self.assertEqual(response.status_code, 302)
        req.refresh_from_db()
        self.assertEqual((req.trang_thai, req.nguoi_duyet_id, req.ly_do_quyet_dinh),
                         ("DA_DUYET", self.manager.pk, "Khách quen, đặt tiệc tuần sau"))
        self.assertIsNotNone(req.thoi_gian_duyet)
        log = NhatKyKiemToan.objects.get(thao_tac="DUYET", ma_yeu_cau=req)
        self.assertEqual((log.nguoi_thuc_hien_id, log.ly_do), (self.manager.pk, "Khách quen, đặt tiệc tuần sau"))

        other = svc.request(self.cashier, self.order, "DONG_KHONG_THU_TIEN", "Lý do của thu ngân")
        response = self.client.post(f"/billing/requests/{other.pk}/approve/", {"reason_source": "request"})
        self.assertEqual(response.status_code, 404)
        other.refresh_from_db()
        self.assertEqual((other.trang_thai, other.ly_do_quyet_dinh, other.nguoi_duyet_id), ("CHO_DUYET", None, None))
        self.assertFalse(NhatKyKiemToan.objects.filter(ma_yeu_cau=other).exists())
