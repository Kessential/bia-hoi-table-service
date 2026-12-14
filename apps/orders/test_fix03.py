import json
from uuid import uuid4

from django.test import Client, TestCase

from apps.accounts.models import NhanVien
from apps.accounts.tests import seed
from apps.billing import services as billing
from apps.menu.models import DanhMuc, MonAn
from apps.tables.services import change_tables

from .models import ChiTietOrder, TacVuDongMon
from .services import open_table, send_items


class DishIdentity(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.waiter, cls.cook, cls.cashier, cls.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role)
            for role in ("PHUC_VU", "BEP", "THU_NGAN", "QUAN_LY")
        ]
        cls.order = open_table(cls.waiter, "B06", 2)
        cls.first, cls.second = [
            MonAn.objects.create(
                ma_danh_muc=category, ten_mon="Món trùng tên", don_gia=price,
                don_vi_tinh="phần", dang_ban=True, het_mon=False,
            )
            for category, price in zip(
                DanhMuc.objects.filter(dang_ban=True).order_by("pk")[:2],
                (10000, 20000),
            )
        ]

    def test_b05_uc29_rank_by_dish_across_batches(self):
        for items in [
            [(self.first.pk, "", 1), (self.second.pk, "", 2)],
            [(self.first.pk, "", 3)],
        ]:
            send_items(self.waiter, self.order.pk, str(uuid4()), items)
        ChiTietOrder.objects.filter(ma_order=self.order).update(trang_thai="DA_PHUC_VU")
        billing.queue(self.waiter, self.order.pk)
        bill = billing.draft(self.cashier, self.order.pk)
        billing.pay(self.cashier, bill.pk, "TIEN_MAT", bill.tong_tien, 0)
        self.client.force_login(self.manager)
        report = self.client.get("/billing/revenue/")
        self.assertEqual(report.context["revenue"], bill.tong_tien)
        rows = list(report.context["dishes"])
        self.assertEqual([row["quantity"] for row in rows], [4, 2])
        for row, dish in zip(rows, (self.first, self.second)):
            self.assertEqual(row["ma_chi_tiet__ma_mon_id"], dish.pk)
            self.assertContains(report, f"Món trùng tên · #{dish.pk}")

    def test_c03_uc13_retry_keeps_original_order_and_time(self):
        line, = send_items(self.waiter, self.order.pk, str(uuid4()),
                           [(self.first.pk, "", 1)])["lines"]
        main = open_table(self.waiter, "B03", 1)
        self.client.force_login(self.cook)
        url = f"/orders/{self.order.pk}/lines/{line}/"
        current = f"/orders/{main.pk}/lines/{line}/"
        data = dict(action="start", original=1, expected="CHO", token=str(uuid4()))
        first = self.client.post(url, data)
        self.assertEqual(first.status_code, 200)
        change_tables(self.waiter, "merge", "B03", main.pk, [("B06", self.order.pk)])
        retry = self.client.post(url, data)
        self.assertEqual(retry.status_code, 200)
        self.assertEqual(retry.json(), first.json())
        self.assertEqual(self.client.post(current, data).status_code, 409)
        self.assertEqual(self.client.post(url, data | {"original": 2}).status_code, 409)
        self.assertEqual(self.client.post(url, data | {"token": uuid4()}).status_code, 409)
        op = TacVuDongMon.objects.get()
        self.assertEqual((op.ma_order_id, op.nguoi_gui_id), (self.order.pk, self.cook.pk))
        self.assertEqual(op.ma_chi_tiet.ma_order_id, main.pk)
        self.assertEqual(op.ma_chi_tiet.thoi_gian_bat_dau.isoformat(), first.json()["time"])
        finish = dict(action="finish", original=1, expected="DANG_LAM", token=uuid4())
        self.assertEqual(self.client.post(current, finish).status_code, 200)
        self.assertEqual(self.client.post(url, data).json(), first.json() | {"state": "XONG"})
        other = NhanVien.objects.create(
            ma_vai_tro_id="BEP", ten_dang_nhap="bep_khac", ho_ten="Bếp khác",
            trang_thai="HOAT_DONG",
        )
        self.client.force_login(other)
        self.assertEqual(self.client.post(url, data).status_code, 409)
        self.assertEqual(TacVuDongMon.objects.count(), 2)

    def test_c06_mh11_two_sessions_use_line_prices(self):
        peer = Client()
        url = f"/orders/{self.order.pk}/"
        for client in (self.client, peer):
            client.force_login(self.waiter)
            self.assertContains(client.get(url), "0 món · 0 đ")
        for client, dish, quantity, total in [
            (self.client, self.first, 1, "10.000"),
            (peer, self.second, 2, "50.000"),
        ]:
            result = client.post(url + "items/", {
                "token": uuid4(),
                "items": json.dumps([{"dish": dish.pk, "quantity": quantity}]),
            })
            line, = result.json()["lines"]
            MonAn.objects.filter(pk=dish.pk).update(don_gia=30000)
            for viewer in (peer, self.client):
                fragment = viewer.get(url + "board/?fragment=1")
                self.assertContains(
                    fragment, f'data-line="{line}" data-state="CHO" data-dish-id="{dish.pk}" '
                    f'data-unit="{dish.don_gia}" data-quantity="{quantity}"',
                )
                self.assertContains(viewer.get(url), f"món · {total} đ")
