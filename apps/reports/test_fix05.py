"""FR19 · UC29 · BR09/14 · bổ sung TC09-4/5."""

from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

from django.test import TestCase
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.accounts.tests import seed
from apps.billing import services
from apps.billing.models import HoaDon
from apps.kitchen.services import operate
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder
from apps.orders.services import open_table, send_items


class RevenueTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.waiter, cls.cashier, cls.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role)
            for role in ("PHUC_VU", "THU_NGAN", "QUAN_LY")
        ]
        order = open_table(cls.waiter, "B03", 2)
        (line,) = send_items(
            cls.waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 2)]
        )["lines"]
        ChiTietOrder.objects.filter(pk=line).update(trang_thai="DA_PHUC_VU")
        services.queue(cls.waiter, order.pk)
        cls.bill = services.draft(cls.cashier, order.pk)

    def report(self, days=0):
        day = timezone.localdate() + timedelta(days=days)
        return self.client.get("/billing/revenue/", {"start": day, "end": day})

    def test_mixed_and_same_day_void(self):
        self.client.force_login(self.cashier)
        self.assertEqual(self.report().status_code, 403)
        self.client.force_login(self.manager)
        transfer = self.bill.tong_tien - 10000
        for _ in range(2):
            services.pay(self.cashier, self.bill.pk, "KET_HOP", 10000, transfer)
        ctx = self.report().context
        self.assertEqual((ctx["cash"], ctx["transfer"]), (10000, transfer))
        self.assertEqual(ctx["revenue"], ctx["cash"] + ctx["transfer"])
        self.void()
        ctx = self.report().context
        self.assertEqual((ctx["revenue"], ctx["cash"], ctx["transfer"]), (0, 0, 0))
        self.assertEqual(ctx["void_count"], 1)

    def void(self):
        req = services.request_void(self.cashier, self.bill.pk, "Sai chứng từ")
        services.decide(self.manager, req.pk, True, "Đã đối chiếu")

    def test_later_void_and_change(self):
        self.client.force_login(self.manager)
        services.pay(self.cashier, self.bill.pk, "TIEN_MAT", self.bill.tong_tien + 5000, 0)
        HoaDon.objects.filter(pk=self.bill.pk).update(
            thoi_gian_tt=timezone.now() - timedelta(days=1)
        )
        self.assertEqual(self.report(-1).context["cash"], self.bill.tong_tien)
        self.void()
        for offset, count in [(-1, 0), (0, 1), (1, 0)]:
            ctx = self.report(offset).context
            self.assertEqual(ctx["void_count"], count)
            self.assertEqual((ctx["cash"], ctx["transfer"], ctx["revenue"]), (0, 0, 0))

    def test_partial_cancellation_by_ordered_quantity_and_date(self):
        self.client.force_login(self.manager)
        order = open_table(self.waiter, "B06", 2)
        (line,) = send_items(
            self.waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 3)]
        )["lines"]
        ChiTietOrder.objects.filter(pk=line).update(
            thoi_gian_goi=timezone.now() - timedelta(days=1)
        )
        token = str(uuid4())
        cancel = {
            "action": "cancel", "expected": "CHO", "original": 3,
            "quantity": 1, "reason": "Khách đổi ý",
        }
        for _ in range(2):
            operate(self.waiter, order.pk, line, token, cancel)
        yesterday = self.report(-1)
        ctx = yesterday.context
        self.assertEqual((ctx["cancelled_qty"], ctx["ordered_qty"]), (1, 3))
        self.assertEqual(ctx["cancel_ratio"], Decimal("33.33"))
        self.assertContains(yesterday, "1/3")
        self.assertFalse(ctx["reasons"].exists())
        today = self.report().context
        self.assertEqual((today["cancelled_qty"], today["ordered_qty"]), (0, 2))
        self.assertEqual(today["cancel_ratio"], 0)
        self.assertEqual(today["reasons"].get()["quantity"], 1)

    def test_no_orders_in_period(self):
        self.client.force_login(self.manager)
        empty = self.report(1)
        self.assertIsNone(empty.context["cancel_ratio"])
        self.assertContains(empty, "Chưa có món gọi trong kỳ")
