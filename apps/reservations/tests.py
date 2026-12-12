import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4
from zoneinfo import ZoneInfo

from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import connection, connections
from django.test import Client, TestCase, TransactionTestCase
from django.utils import timezone

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.tests import seed
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder, LuotGuiBep, Order
from apps.orders.services import open_table, send_items
from apps.tables.models import Ban
from .models import PhieuDat
from .services import cancel, check_in, save_ticket, sweep

HOUR = datetime(2026, 12, 9, 19, tzinfo=ZoneInfo("Asia/Ho_Chi_Minh"))
MIN = timedelta(minutes=1)


class P3(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.lt = NhanVien.objects.get(ten_dang_nhap="le_tan")
        cls.pv = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        cls.a = Ban.objects.get(pk="A01")
        cls.b = Ban.objects.get(pk="B05")
        cls.dish = MonAn.objects.first()

    def setUp(self):
        clock = patch.object(timezone, "now", return_value=HOUR - 10 * MIN)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

    def data(self, table=None, when=HOUR):
        return dict(ma_ban=table or self.b, ngay_gio_den=when, so_nguoi=3,
                    ten_khach="Khách thử", so_dien_thoai="0900000000")

    def ticket(self, table=None, when=HOUR):
        return save_ticket(self.lt, self.data(table, when))

    def state(self, obj):
        obj.refresh_from_db()
        return obj.trang_thai

    def test_br12_create_edit_and_move(self):
        self.ticket()
        with self.assertRaises(ValidationError):
            self.ticket(when=HOUR + 119 * MIN)
        later = self.ticket(when=HOUR + 120 * MIN)
        with self.assertRaises(ValidationError):
            save_ticket(self.lt, self.data(when=HOUR + 119 * MIN), later.pk)
        later.refresh_from_db()
        self.assertEqual(later.ngay_gio_den, HOUR + 120 * MIN)
        self.assertEqual(self.ticket(self.a).ma_ban_id, self.a.pk)
        with self.assertRaises(ValidationError):
            save_ticket(self.lt, self.data(self.a, HOUR + 119 * MIN), later.pk)
        later.refresh_from_db()
        self.assertEqual(later.ma_ban_id, self.b.pk)
        save_ticket(self.lt, self.data(self.a, HOUR + 120 * MIN), later.pk)
        self.assertTrue(NhatKyKiemToan.objects.filter(thao_tac="SUA", ma_doi_tuong=later.pk).exists())

    def test_br03_hold_grace_and_sweep_restart(self):
        self.clock.return_value = HOUR - 31 * MIN
        ticket = self.ticket()
        self.assertEqual(self.state(self.b), "TRONG")
        self.clock.return_value = HOUR - 30 * MIN
        call_command("sync_reservations")
        self.assertEqual(self.state(self.b), "DA_DAT")
        self.clock.return_value = HOUR + 15 * MIN
        sweep()
        self.assertEqual(self.state(ticket), "DA_XAC_NHAN")
        self.clock.return_value += timedelta(microseconds=1)
        for _ in range(2):
            call_command("sync_reservations")
        self.assertEqual(self.state(self.b), "TRONG")
        self.assertEqual(self.state(ticket), "KHONG_DEN")
        self.assertIn("quá hạn", check_in(self.lt, ticket.pk, ticket.so_dien_thoai))

    def test_d1_arrived_while_busy_then_reassign(self):
        walk_in = open_table(self.pv, self.b.pk, 2)
        ticket = self.ticket()
        self.clock.return_value = HOUR + 15 * MIN
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        self.clock.return_value += MIN
        sweep()
        self.assertEqual(self.state(self.b), "CO_KHACH")
        self.assertEqual(self.state(ticket), "DA_XAC_NHAN")
        self.assertEqual(ticket.thoi_diem_den_thuc_te, HOUR + 15 * MIN)
        save_ticket(self.lt, self.data(self.a), ticket.pk)
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        self.assertEqual(self.state(ticket), "DA_CHECK_IN")
        order = open_table(self.pv, self.a.pk, 3, ticket.pk)
        self.assertEqual(order.ma_phieu_id, ticket.pk)
        self.assertEqual(self.state(walk_in), "DANG_MO")

    def test_cancel_release_and_audit_atomic(self):
        ticket = self.ticket()
        future = self.ticket(when=HOUR + 120 * MIN)
        cancel(self.lt, future.pk, "Khách đổi lịch")
        self.assertEqual(self.state(self.b), "DA_DAT")
        with patch("apps.reservations.services.record_event", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            cancel(self.lt, ticket.pk, "Khách báo hủy")
        self.assertEqual(self.state(ticket), "DA_XAC_NHAN")
        cancel(self.lt, ticket.pk, "Khách báo hủy")
        self.assertEqual(self.state(self.b), "TRONG")
        self.assertEqual(self.state(ticket), "DA_HUY")
        with self.assertRaises(ValidationError):
            cancel(self.lt, ticket.pk, "Lặp")
        audit = NhatKyKiemToan.objects.get(ma_doi_tuong=ticket.pk)
        self.assertEqual((audit.nguoi_thuc_hien_id, audit.ly_do), (self.lt.pk, "Khách báo hủy"))

    def test_wrong_customer_blocked_open_and_checkin(self):
        ticket = self.ticket()
        with self.assertRaises(ValidationError):
            check_in(self.lt, ticket.pk, "0900000001")
        with self.assertRaises(ValidationError):
            open_table(self.pv, self.b.pk, 2, ticket.pk)
        with self.assertRaises(ValidationError):
            open_table(self.pv, self.b.pk, 2)
        for _ in range(2):
            check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        self.assertEqual(self.state(self.b), "DA_DAT")
        self.assertFalse(Order.objects.exists())
        with self.assertRaises(ValidationError):
            open_table(self.pv, self.b.pk, 2, "khac")
        with self.assertRaises(ValidationError):
            cancel(self.lt, ticket.pk, "Khách báo hủy")

    def test_br02_other_states(self):
        self.client.force_login(self.pv)
        self.assertContains(self.client.get("/tables/B05/menu/"), "Cần mở bàn", status_code=409)
        for state in ["DANG_DON", "CHO_THANH_TOAN", "DA_GOP"]:
            Ban.objects.filter(pk=self.b.pk).update(
                trang_thai=state, ma_ban_chinh=self.a if state == "DA_GOP" else None)
            with self.assertRaises(ValidationError):
                open_table(self.pv, self.b.pk, 1)
        self.assertFalse(Order.objects.exists())

    def test_br11_partial_all_sold_replay_price(self):
        order = open_table(self.pv, self.b.pk, 2)
        other = MonAn.objects.exclude(pk=self.dish.pk).first()
        MonAn.objects.filter(pk=other.pk).update(het_mon=True)
        token = str(uuid4())
        items = [(self.dish.pk, "", 2), (other.pk, "", 1), (self.dish.pk, "", 1),
                 (self.dish.pk, "Ít cay", 1)]
        result = send_items(self.pv, order.pk, token, items)
        self.assertEqual((len(result["lines"]), len(result["warnings"])), (2, 1))
        line = ChiTietOrder.objects.get(pk=result["lines"][0])
        self.assertEqual((line.so_luong, line.don_gia, line.nguoi_goi_id, line.thoi_gian_goi),
                         (3, self.dish.don_gia, self.pv.pk, self.clock.return_value))
        MonAn.objects.filter(pk=self.dish.pk).update(don_gia=100, het_mon=True)
        self.assertFalse(send_items(self.pv, order.pk, str(uuid4()), items)["lines"])
        Ban.objects.filter(pk=self.b.pk).update(trang_thai="CHO_THANH_TOAN")
        self.assertEqual(send_items(self.pv, order.pk, token, items), result)
        with self.assertRaises(ValidationError):
            send_items(self.pv, order.pk, token, items[:1])
        with self.assertRaises(ValidationError):
            send_items(self.pv, order.pk, str(uuid4()), items)
        second = NhanVien.objects.create(ten_dang_nhap="pv_khac", ho_ten="Phục vụ thử",
                                          trang_thai="HOAT_DONG", ma_vai_tro_id="PHUC_VU")
        with self.assertRaises(ValidationError):
            send_items(second, order.pk, token, items)
        line.refresh_from_db()
        self.assertEqual(line.don_gia, self.dish.don_gia)
        self.assertEqual(LuotGuiBep.objects.count(), 2)

    def test_arrived_wait_for_original_table(self):
        order = open_table(self.pv, self.b.pk, 2)
        ticket = self.ticket()
        self.clock.return_value = HOUR + 14 * MIN
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        self.clock.return_value = HOUR + 20 * MIN
        sweep()
        self.assertEqual(self.state(ticket), "DA_XAC_NHAN")
        # Mô phỏng khách trước đã thanh toán và bàn đã dọn (ngoài P3).
        Order.objects.filter(pk=order.pk).update(trang_thai="DA_THANH_TOAN")
        Ban.objects.filter(pk=self.b.pk).update(trang_thai="TRONG")
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        self.assertEqual(self.state(ticket), "DA_CHECK_IN")
        self.assertEqual(self.state(self.b), "DA_DAT")

    def test_uc15_opening_hours_for_table_search(self):
        self.client.force_login(self.lt)
        url = "/reservations/new/"
        for hour in ("07:00", "09:59", "22:31"):
            with self.subTest(hour=hour):
                params = {"ngay_gio_den": f"2026-12-10T{hour}", "so_nguoi": 4}
                self.assertNotContains(self.client.get(url, params), "Có thể gán")
                self.assertEqual(self.client.get(url, dict(params, choices="1")).status_code, 400)
                self.assertNotContains(self.client.post(url, dict(params, refresh="1")), "Có thể gán")
        for hour in ("10:00", "22:30"):
            params = {"ngay_gio_den": f"2026-12-10T{hour}", "so_nguoi": 4}
            self.assertContains(self.client.get(url, params), "Có thể gán")

    def test_uc15_search_validation_and_calendar(self):
        self.client.force_login(self.lt)
        ticket = self.ticket()
        params = {"ngay_gio_den": "2026-12-09T19:00", "so_nguoi": 4}
        page = self.client.get("/reservations/new/", params)
        choices = page.context["form"].fields["ma_ban"].queryset
        self.assertFalse(choices.filter(pk=self.b.pk).exists())
        self.assertTrue(choices.filter(pk=self.a.pk).exists())
        later = dict(params, choices="1", ngay_gio_den="2026-12-09T21:00")
        refreshed = self.client.get("/reservations/new/", later).json()["tables"]
        self.assertIn(self.b.pk, refreshed[self.b.pk])
        for overrides in [{"so_nguoi": 30}, {"so_dien_thoai": "sai"},
                          {"ngay_gio_den": "2026-12-09T09:00"},
                          {"ngay_gio_den": "2026-12-09T23:00"}]:
            data = dict(self.data(self.a), ma_ban=self.a.pk, **params)
            data.update(overrides)
            self.assertTrue(self.client.post("/reservations/new/", data).context["form"].errors)
        self.assertEqual(PhieuDat.objects.count(), 1)
        self.assertContains(self.client.get("/reservations/", {"day":"2026-12-09"}), ticket.ten_khach)
        self.assertContains(self.client.get("/reservations/", {"q":ticket.pk}), ticket.pk)

    def test_batch_rollback_retry(self):
        order = open_table(self.pv, self.b.pk, 1)
        token = str(uuid4())
        args = self.pv, order.pk, token, [(self.dish.pk, "Ít cay", 2)]
        with patch.object(LuotGuiBep.objects, "create", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            send_items(*args)
        self.assertFalse(ChiTietOrder.objects.exists())
        self.assertFalse(LuotGuiBep.objects.exists())
        self.assertEqual(len(send_items(*args)["lines"]), 1)

    def test_http_reserved_and_walkin_to_waiting(self):
        self.client.force_login(self.lt)
        floor = self.client.get("/tables/")
        self.assertNotContains(floor, ">Mở bàn<")
        form = dict(self.data(), ma_ban=self.b.pk, ngay_gio_den="2026-12-09T19:00")
        response = self.client.post("/reservations/new/", form, follow=True)
        ticket = PhieuDat.objects.get()
        self.assertContains(response, ticket.pk)
        self.assertContains(self.client.post(f"/reservations/{ticket.pk}/arrive/",
                            {"phone": ticket.so_dien_thoai}), "Đã check-in")
        self.assertFalse(Order.objects.exists())
        self.client.force_login(self.pv)
        self.assertContains(self.client.get("/tables/"), ">Mở bàn<")
        for table, reservation in [(self.b, ticket.pk), (self.a, "")]:
            page = self.client.post(f"/tables/{table.pk}/open/", {"guests": 2, "ticket": reservation}, follow=True)
            self.assertContains(page, self.dish.ten_mon)
            order = Order.objects.get(ma_ban=table)
            for _ in range(2):
                data = {"token": str(uuid4()), "items": json.dumps([{"dish": self.dish.pk, "quantity": 1}])}
                url = f"/orders/{order.pk}/items/"
                first = self.client.post(url, data)
                self.assertEqual(first.status_code, 200)
                self.assertEqual(self.client.post(url, data).json(), first.json())
            self.assertEqual(ChiTietOrder.objects.filter(ma_order=order, trang_thai="CHO").count(), 2)
        self.assertEqual(Order.objects.count(), 2)

    def test_http_roles_validation_csrf(self):
        ticket = self.ticket()
        order = open_table(self.pv, self.a.pk, 2)
        self.client.force_login(self.pv)
        self.assertEqual(self.client.get("/reservations/").status_code, 403)
        self.assertEqual(self.client.post(f"/reservations/{ticket.pk}/cancel/", {"reason":"x"}).status_code, 403)
        self.client.force_login(self.lt)
        self.assertEqual(self.client.post("/tables/B05/open/", {"guests":1}).status_code, 403)
        self.assertEqual(self.client.post(f"/orders/{order.pk}/items/").status_code, 403)
        for role in ["bep", "quan_ly", "thu_ngan"]:
            self.client.force_login(NhanVien.objects.get(ten_dang_nhap=role))
            self.assertEqual(self.client.get("/tables/").status_code, 403)
            self.assertEqual(self.client.get(f"/orders/{order.pk}/").status_code, 403)
        client = Client(enforce_csrf_checks=True)
        client.force_login(self.pv)
        self.assertEqual(client.post("/tables/B05/open/", {"guests":1}).status_code, 403)
        self.assertEqual(self.state(ticket), "DA_XAC_NHAN")
        self.assertFalse(LuotGuiBep.objects.exists())


class OpeningRace(TransactionTestCase):
    def test_br01_independent_postgresql_sessions(self):
        seed()
        first = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        second = NhanVien.objects.create(ten_dang_nhap="pv_thu", ho_ten="Phục vụ thử",
                                          trang_thai="HOAT_DONG", ma_vai_tro_id="PHUC_VU")
        barrier = Barrier(2)

        def attempt(actor):
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pid = cursor.fetchone()[0]
                barrier.wait(timeout=10)
                try:
                    open_table(actor, "B05", 2)
                    return pid, True
                except ValidationError:
                    return pid, False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            result = list(pool.map(attempt, [first, second]))
        self.assertNotEqual(result[0][0], result[1][0])
        self.assertCountEqual([ok for pid, ok in result], [True, False])
        self.assertEqual(Order.objects.filter(ma_ban_id="B05", trang_thai="DANG_MO").count(), 1)
        self.assertEqual(Ban.objects.get(pk="B05").trang_thai, "CO_KHACH")


class ClockRestart(TransactionTestCase):
    def test_worker_catches_up_after_process_restart(self):
        seed()
        actor = NhanVien.objects.get(ten_dang_nhap="le_tan")
        ticket = PhieuDat.objects.create(
            ma_phieu="PD-TEST", ma_ban_id="B05", ten_khach="Khách thử", so_dien_thoai="0900000000",
            ngay_gio_den=timezone.now() + 10 * MIN, so_nguoi=2, trang_thai="DA_XAC_NHAN",
            nguoi_lap=actor, thoi_gian_lap=timezone.now(),
        )
        # Truyền đúng tên DB do Django test runner cấp cho tiến trình con.
        env = dict(os.environ, POSTGRES_DB=connection.settings_dict["NAME"])
        for expected in ("DA_DAT", "TRONG"):
            process = subprocess.Popen(
                [sys.executable, "manage.py", "sync_reservations", "--watch"], env=env)
            try:
                deadline = time.monotonic() + 10
                while not Ban.objects.filter(pk="B05", trang_thai=expected).exists():
                    self.assertIsNone(process.poll())
                    self.assertLess(time.monotonic(), deadline)
                    time.sleep(0.1)
            finally:
                process.terminate()
                process.wait(timeout=10)
            if expected == "DA_DAT":
                PhieuDat.objects.filter(pk=ticket.pk).update(ngay_gio_den=timezone.now() - 16 * MIN)
        ticket.refresh_from_db()
        self.assertEqual(ticket.trang_thai, "KHONG_DEN")
