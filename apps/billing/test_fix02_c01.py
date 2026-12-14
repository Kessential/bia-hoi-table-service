"""C01 · UC06 4b, UC19 3a/7c, FR17 và BR14."""

from unittest.mock import patch
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.test import TransactionTestCase

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.services import record_event
from apps.accounts.tests import seed
from apps.approvals.models import YeuCauDuyet
from apps.approvals.services import decide as decide_line
from apps.billing import services as svc
from apps.billing import test_fix01
from apps.billing.views import queue_orders
from apps.kitchen.services import operate
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder
from apps.orders.services import open_table, send_items
from apps.tables.models import Ban
from apps.tables.services import change_tables


class FreeAndLoss(TransactionTestCase):
    # Dùng lại phép đo pg_blocking_pids trên hai kết nối từ FIX-01.
    contend = test_fix01.PaymentRights.contend

    def setUp(self):
        seed()
        self.waiter, self.cashier, self.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role)
            for role in ("PHUC_VU", "THU_NGAN", "QUAN_LY")
        ]
        self.order = open_table(self.waiter, "B03", 2)
        sub = open_table(self.waiter, "B06", 1)
        change_tables(self.waiter, "merge", "B03", self.order.pk, [("B06", sub.pk)])
        dish = MonAn.objects.first().pk
        self.lines = send_items(
            self.waiter, self.order.pk, str(uuid4()), [(dish, "A", 1), (dish, "B", 1)]
        )["lines"]
        ChiTietOrder.objects.filter(ma_order=self.order).update(
            trang_thai="DA_PHUC_VU", don_gia=200_000
        )
        svc.queue(self.waiter, self.order.pk)
        self.bill = svc.draft(self.cashier, self.order.pk)

    def free(self, line):
        return operate(
            self.waiter, self.order.pk, line, str(uuid4()),
            dict(action="free", expected="DA_PHUC_VU", original=1, quantity=1, reason="Lỗi"),
        )["approval"]

    def loss(self):
        return svc.request_close(self.cashier, self.order.pk, "Khách rời quán", loss=True)

    def assert_pending(self, *ids):
        order = next(o for o in queue_orders() if o.pk == self.order.pk)
        self.assertCountEqual([req.pk for req in order.pending], ids)
        self.assertCountEqual(svc.payment_blockers(order.pk).values_list("pk", flat=True), ids)
        self.assertIsNone(order.tien_that_thu)
        self.assertEqual(order.draft.pk, self.bill.pk)
        self.assertEqual(Ban.objects.get(pk="B06").trang_thai, "DA_GOP")

    def assert_closed(self, state, loss):
        self.order.refresh_from_db()
        self.assertEqual((self.order.trang_thai, self.order.tien_that_thu), (state, loss))
        self.assertFalse(svc.payment_blockers(self.order.pk).exists())
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="THU_TIEN").exists())
        for key in ("B03", "B06"):
            self.assertEqual(Ban.objects.get(pk=key).trang_thai, "DANG_DON")

    def assert_cancelled(self, key, loss):
        req = YeuCauDuyet.objects.get(pk=key)
        self.assertEqual(req.trang_thai, "DA_HUY")
        self.assertEqual(req.nguoi_duyet, self.manager)
        self.assertIsNotNone(req.thoi_gian_duyet)
        self.assertIn("Bỏ về", req.ly_do_quyet_dinh)
        self.assertIn(f"#{loss.pk}", req.ly_do_quyet_dinh)
        event = NhatKyKiemToan.objects.get(ma_yeu_cau=req)
        self.assertEqual((event.thao_tac, event.nguoi_thuc_hien), ("HUY", self.manager))
        self.assertEqual(event.ly_do, req.ly_do_quyet_dinh)
        self.assertEqual(req.ma_chi_tiet.trang_thai, "DA_PHUC_VU")

    def test_loss_first(self):
        loss = self.loss()
        free = [self.free(line) for line in self.lines]
        self.assert_pending(*free, loss.pk)
        self.client.force_login(self.manager)
        for _ in range(2):
            response = self.client.post(
                f"/billing/requests/{loss.pk}/approve/", {"reason": "X" * 255}
            )
            self.assertEqual(response.status_code, 302)
        self.assert_closed("BO_VE", 453_600)
        for key in free:
            self.assert_cancelled(key, loss)
        self.assertEqual(NhatKyKiemToan.objects.get(ma_yeu_cau=loss).thao_tac, "DUYET")

    def test_free_first_reprice_then_loss(self):
        svc.discount(self.cashier, self.bill.pk, amount=10_000)
        free = self.free(self.lines[0])
        loss = self.loss()
        result = self.contend(
            lambda: decide_line(self.manager, free, True, "Món lỗi"),
            lambda: svc.decide(self.manager, loss.pk, True, "Khách đã đi"),
        )
        with self.assertRaisesMessage(ValidationError, "Lập lại tạm tính"):
            result.result()
        self.assert_pending(loss.pk)
        updated = svc.draft(self.cashier, self.order.pk)
        self.assertEqual((updated.tong_tien, updated.giam_gia), (226_800, 0))
        loss.refresh_from_db()
        self.assertEqual(loss.trang_thai, "DA_HUY")
        self.assertTrue(NhatKyKiemToan.objects.filter(ma_yeu_cau=loss, thao_tac="HUY").exists())
        svc.discount(self.cashier, updated.pk, amount=5_000)
        svc.decide(self.manager, self.loss().pk, True, "Đã kiểm tra lại")
        self.assert_closed("BO_VE", 221_400)

    def test_loss_locks_first(self):
        free = self.free(self.lines[0])
        loss = self.loss()

        result = self.contend(
            lambda: svc.decide(self.manager, loss.pk, True, "Khách đã đi"),
            lambda: decide_line(self.manager, free, True, "Món lỗi"),
        )
        self.assertEqual(result.result().trang_thai, "DA_HUY")
        self.assert_closed("BO_VE", 453_600)
        self.assert_cancelled(free, loss)

    def test_reject_loss_or_resume_keeps_free_pending(self):
        free = self.free(self.lines[0])
        svc.decide(self.manager, self.loss().pk, False, "Khách còn ở bàn")
        self.assert_pending(free)
        svc.resume(self.cashier, self.order.pk)
        self.assertTrue(svc.payment_blockers(self.order.pk).filter(pk=free).exists())
        self.assertEqual(decide_line(self.manager, free, True, "Lỗi").trang_thai, "DA_DUYET")

    def test_all_free_no_loss(self):
        free = [self.free(line) for line in self.lines]
        loss = self.loss()
        for key in free:
            decide_line(self.manager, key, True, "Món lỗi")
        with self.assertRaises(ValidationError):
            svc.decide(self.manager, loss.pk, True, "Khách đã đi")
        self.assert_pending(loss.pk)
        close = svc.request_close(self.cashier, self.order.pk, "Toàn món miễn phí")
        svc.decide(self.manager, close.pk, True, "Không thu tiền")
        self.assert_closed("DONG_KHONG_THU_TIEN", None)

    def test_journal_failure_rolls_back_then_replay(self):
        free = self.free(self.lines[0])
        loss = self.loss()
        self.assertEqual(self.loss().pk, loss.pk)

        def fail_approval(actor, action, *args):
            if action == "DUYET":
                self.assertTrue(
                    NhatKyKiemToan.objects.filter(ma_yeu_cau_id=free, thao_tac="HUY").exists()
                )
                raise RuntimeError("Không ghi được quyết định")
            return record_event(actor, action, *args)

        with patch("apps.orders.events.get_channel_layer") as layer:
            with patch("apps.billing.services.record_event", side_effect=fail_approval):
                with self.assertRaises(RuntimeError):
                    svc.decide(self.manager, loss.pk, True, "Khách đã đi")
        layer.assert_not_called()
        self.assert_pending(free, loss.pk)
        self.assertFalse(NhatKyKiemToan.objects.filter(ma_yeu_cau_id__in=[free, loss.pk]).exists())
        decide_line(self.manager, free, False, "Món đúng")
        for _ in range(2):
            svc.decide(self.manager, loss.pk, True, "Khách đã đi")
        self.assert_closed("BO_VE", 453_600)
        self.bill.refresh_from_db()
        self.assertEqual(self.bill.trang_thai, "DA_HUY")
        for key, action in [(free, "TU_CHOI"), (loss.pk, "DUYET")]:
            req = YeuCauDuyet.objects.get(pk=key)
            event = NhatKyKiemToan.objects.get(ma_yeu_cau=req)
            self.assertEqual((event.thao_tac, event.nguoi_thuc_hien), (action, self.manager))
            self.assertEqual(req.nguoi_duyet, self.manager)
            self.assertIsNotNone(req.thoi_gian_duyet)
            self.assertEqual(event.ly_do, req.ly_do_quyet_dinh)
