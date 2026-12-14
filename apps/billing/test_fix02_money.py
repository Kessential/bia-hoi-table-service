"""FIX-02 · C02 (BR07/10, TC07-1) và B06 (FR20, BR14, TC09-5)."""

from datetime import timedelta
from itertools import permutations
from uuid import uuid4

from django.test import TestCase
from django.utils import timezone

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.tests import seed
from apps.billing import services as svc
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder
from apps.orders.services import open_table, send_items
from apps.reports.models import BienBanChotCa, HoaDonHuyTrongCa
from apps.reports.services import shift


class MoneyTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        waiter, cls.cashier, cls.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role)
            for role in ("PHUC_VU", "THU_NGAN", "QUAN_LY")
        ]
        order = open_table(waiter, "B03", 2)
        cls.groups = []
        for amount in (5011, 1001, 93990):
            (pk,) = send_items(
                waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)]
            )["lines"]
            ChiTietOrder.objects.filter(pk=pk).update(trang_thai="DA_PHUC_VU", don_gia=amount)
            cls.groups.append([(pk, 1)])
        svc.queue(waiter, order.pk)
        cls.bill = svc.draft(cls.cashier, order.pk)

    def test_c02_near_full_discount(self):
        req = svc.discount(self.cashier, self.bill.pk, 105001)
        svc.decide(self.manager, req.pk, True, "Đồng ý")
        self.bill.refresh_from_db()
        self.assertEqual(self.bill.tong_tien, 1)
        for reduction in (105001, 105002, 104995, 0):
            svc.price(self.bill, reduction)
            for a, b, c in permutations(self.groups):
                for groups in ([a, b, c], [a, b + c]):
                    parts = svc.split_items(self.bill, groups)
                    for part in parts:
                        self.assertTrue(all(v >= 0 for v in part.values()), parts)
                        self.assertLessEqual(part["discount"], part["base"] + part["fee"])
                        self.assertEqual(
                            part["total"],
                            part["base"] + part["fee"] - part["discount"] + part["vat"],
                        )
                    for column, field in (
                        ("base", "tien_mon"), ("fee", "phi_phuc_vu"),
                        ("discount", "giam_gia"), ("vat", "vat"), ("total", "tong_tien"),
                    ):
                        self.assertEqual(sum(p[column] for p in parts), getattr(self.bill, field))

    def check_shift_limit(self, refund):
        start = timezone.now() - timedelta(minutes=1)
        cash = int(self.bill.tong_tien)
        svc.pay(self.cashier, self.bill.pk, "TIEN_MAT", cash, 0)
        if refund:
            start = timezone.now()
            req = svc.request_void(self.cashier, self.bill.pk, "Lập sai")
            svc.decide(self.manager, req.pk, True, "Đồng ý")
        end = timezone.now()
        limit = 999_999_999_999
        field = "counted" if refund else "opening"
        data = dict(action="confirm", cashier=self.cashier.pk, start=start.isoformat(),
                    end=end.isoformat(), opening=0, counted=0, note="Đã kiểm đếm")
        self.client.force_login(self.manager)
        for amount in (limit - cash + 1, limit):
            data[field] = amount
            response = self.client.post("/billing/shifts/", data)
            self.assertContains(response, "Chênh lệch két vượt giới hạn")
            self.assertFalse(BienBanChotCa.objects.exists())
            self.assertFalse(HoaDonHuyTrongCa.objects.exists())
            self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").exists())
        data[field] = limit - cash
        report = shift(self.manager, self.cashier.pk, start, end, data["opening"],
                       data["counted"], confirm=True, note=data["note"])
        report.refresh_from_db()
        self.assertEqual(report.chenh_lech, limit if refund else -limit)
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").count(), 1)

    def test_b06_negative_limit_after_payment(self):
        self.check_shift_limit(False)

    def test_b06_positive_limit_after_refund(self):
        self.check_shift_limit(True)

    def test_split_reprice_collect_and_reconcile(self):
        """D2 · MH31 → MH30 → MH34, chỉ thu một hóa đơn sau khi bỏ giảm."""
        start = timezone.now()
        req = svc.discount(self.cashier, self.bill.pk, 105001)
        svc.decide(self.manager, req.pk, True, "Đồng ý")
        self.bill.refresh_from_db()
        before = svc.split_items(self.bill, self.groups)
        self.assertEqual(sum(part["total"] for part in before), 1)
        self.assertTrue(all(part["total"] >= 0 for part in before))
        svc.remove_discount(self.cashier, self.bill.pk)
        self.bill.refresh_from_db()
        parts = svc.split_items(self.bill, self.groups)
        cash = parts[0]["total"]
        transfer = sum(part["total"] for part in parts[1:])
        self.assertEqual(cash + transfer, 113402)
        for _ in range(2):
            svc.pay(self.cashier, self.bill.pk, "KET_HOP", cash, transfer, expected=113402)
        args = (self.manager, self.cashier.pk, start, timezone.now(), 0, cash)
        report = shift(*args, confirm=True)
        self.assertEqual(shift(*args, confirm=True).pk, report.pk)
        self.assertEqual(report.so_hoa_don_da_thu, 1)
        self.assertEqual(report.tien_mat_he_thong, cash)
        self.assertEqual(report.tong_chuyen_khoan, transfer)
        self.assertEqual(report.tong_giam_gia, 0)
        self.assertEqual(report.chenh_lech, 0)
        for action in ("THU_TIEN", "CHOT_CA"):
            self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac=action).count(), 1)
