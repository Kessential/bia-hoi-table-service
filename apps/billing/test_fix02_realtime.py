"""FIX-02 D02 · UC19/22/24 · Hai phiên MH30, BR08/14."""

from copy import deepcopy
from uuid import uuid4

from asgiref.sync import async_to_sync, sync_to_async
from channels.testing import WebsocketCommunicator
from django.conf import settings
from django.db import transaction
from django.test import Client, TransactionTestCase
from django.urls import reverse

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.tests import seed
from apps.billing import services as svc
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder
from apps.orders.services import open_table, send_items
from config.asgi import application


class DiscountRefresh(TransactionTestCase):
    def setUp(self):
        seed()
        waiter, self.cashier, self.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role)
            for role in ("PHUC_VU", "THU_NGAN", "QUAN_LY")
        ]
        order = open_table(waiter, "B03", 2)
        (line,) = send_items(
            waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)]
        )["lines"]
        ChiTietOrder.objects.filter(pk=line).update(trang_thai="DA_PHUC_VU", don_gia=50000)
        svc.queue(waiter, order.pk)
        self.bill = svc.draft(self.cashier, order.pk)
        self.url = reverse("bill", args=[self.bill.pk])
        self.second = Client()
        for client in (self.client, self.second):
            client.force_login(self.cashier)

    def expected(self, client):
        page = client.get(self.url)
        self.assertEqual(page.status_code, 200)
        return page.context["payment"]["expected"].value()

    def approve(self):
        req = svc.discount(self.cashier, self.bill.pk, 6000)
        svc.decide(self.manager, req.pk, True, "Đồng ý")

    def test_remove_only_refreshes_after_commit(self):
        self.approve()
        old = self.expected(self.second)
        self.assertEqual(old, 50220)
        headers = [
            (b"origin", b"http://localhost"),
            (b"cookie", f"sessionid={self.second.session.session_key}".encode()),
        ]

        def rollback():
            with transaction.atomic():
                svc.remove_discount(self.cashier, self.bill.pk)
                self.bill.refresh_from_db()
                self.assertEqual(self.bill.tong_tien, 56700)
                transaction.set_rollback(True)
            self.bill.refresh_from_db()
            self.assertEqual(self.bill.tong_tien, old)

        async def watch():
            socket = WebsocketCommunicator(application, "/ws/billing/THU_NGAN/", headers)
            self.assertTrue((await socket.connect())[0])
            try:
                await sync_to_async(rollback)()
                self.assertTrue(await socket.receive_nothing(timeout=0.2))
                response = await sync_to_async(self.client.post)(self.url, {"action": "remove"})
                self.assertEqual(response.status_code, 302)
                self.assertFalse(await socket.receive_nothing(timeout=1))
                self.assertEqual(await socket.receive_json_from(), {"type": "refresh"})
                self.assertTrue(await socket.receive_nothing(timeout=0.2))
            finally:
                await socket.disconnect()

        # Tách nhóm kitchen khỏi các phiên khác cùng chạy trên Redis.
        layers = deepcopy(settings.CHANNEL_LAYERS)
        layers["default"]["CONFIG"]["prefix"] = f"d02-{uuid4()}"
        with self.settings(ALLOWED_HOSTS=["localhost", "testserver"], CHANNEL_LAYERS=layers):
            async_to_sync(watch)()
        for client in (self.client, self.second):
            self.assertEqual(self.expected(client), 56700)
        self.assertEqual(self.second.post(self.url, {
            "action": "pay", "expected": old, "method": "TIEN_MAT",
            "cash": 56700, "transfer": 0,
        }).status_code, 409)

    def test_reopen_after_approval_then_pay_once(self):
        old = self.expected(self.second)
        self.assertEqual(old, 56700)
        self.approve()
        data = {
            "action": "pay", "expected": old, "method": "CHUYEN_KHOAN",
            "cash": 0, "transfer": 50220,
        }
        for _ in range(2):
            stale = self.second.post(self.url, data)
            self.assertContains(stale, "Tổng vừa thay đổi", status_code=409)
            self.assertContains(stale, f'href="{self.url}">Mở lại hóa đơn</a>', status_code=409)
            self.assertContains(stale, "data-pay disabled", status_code=409)
        data["expected"] = self.expected(self.second)
        self.assertEqual(data["expected"], 50220)
        data["transfer"] -= 1
        self.assertEqual(self.second.post(self.url, data).status_code, 409)
        journal = NhatKyKiemToan.objects.filter(thao_tac="THU_TIEN")
        self.assertFalse(journal.exists())
        data.update(method="KET_HOP", cash=20000, transfer=30220)
        for client in (self.second, self.client):
            self.assertEqual(client.post(self.url, data).status_code, 302)
        self.bill.refresh_from_db()
        self.assertEqual((self.bill.tien_mat, self.bill.chuyen_khoan), (20000, 30220))
        self.assertEqual(journal.count(), 1)
