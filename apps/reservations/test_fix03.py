from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import connection, connections
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.accounts.tests import seed
from apps.orders.services import open_table
from apps.tables.forms import TableForm
from apps.tables.models import Ban
from apps.tables.services import save_table
from .services import cancel, check_in, save_ticket
from .tests import HOUR, MIN


def resize(manager):
    table = Ban.objects.get(pk="B05")
    form = TableForm({"ma_khu_vuc": table.ma_khu_vuc_id, "so_cho": 2}, instance=table)
    assert form.is_valid(), form.errors
    return save_table(manager, form)


def booking(table, when):
    return dict(ma_ban=table, ngay_gio_den=when, so_nguoi=4,
                ten_khach="Khách thử", so_dien_thoai="0900000000")


class ReservationFixes(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.lt = NhanVien.objects.get(ten_dang_nhap="le_tan")
        cls.pv = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        cls.manager = NhanVien.objects.get(ten_dang_nhap="quan_ly")
        cls.table = Ban.objects.get(pk="B05")

    def setUp(self):
        clock = patch.object(timezone, "now", return_value=HOUR - 10 * MIN)
        self.clock = clock.start()
        self.addCleanup(clock.stop)

    def test_b01_check_in_protects_capacity_until_uc04(self):
        ticket = save_ticket(self.lt, booking(self.table, HOUR))
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        for minutes in (-1, 0, 1, 16):
            self.clock.return_value = HOUR + minutes * MIN
            with self.subTest(minutes=minutes), self.assertRaisesMessage(ValidationError, "4 chỗ"):
                resize(self.manager)
        self.table.refresh_from_db()
        self.assertGreaterEqual(self.table.so_cho, 4)
        self.assertEqual(open_table(self.pv, "B05", 4, ticket.pk).so_khach, 4)

    def test_b01_used_ticket_yields_to_actual_party(self):
        ticket = save_ticket(self.lt, booking(self.table, HOUR))
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        open_table(self.pv, "B05", 2, ticket.pk)
        self.assertEqual(resize(self.manager).so_cho, 2)

    def test_b01_cancelled_and_expired_do_not_block(self):
        save_ticket(self.lt, booking(self.table, HOUR))
        later = save_ticket(self.lt, booking(self.table, HOUR + 120 * MIN))
        cancel(self.lt, later.pk, "Đổi kế hoạch")
        self.clock.return_value = HOUR + 15 * MIN
        with self.assertRaises(ValidationError):
            resize(self.manager)
        self.clock.return_value += timedelta(microseconds=1)
        self.assertEqual(resize(self.manager).so_cho, 2)

    def test_b01_c04_waiting_arrival_preserves_exact_time(self):
        open_table(self.pv, "B05", 2)
        when = HOUR + timedelta(seconds=20)
        ticket = save_ticket(self.lt, booking(self.table, when))
        self.clock.return_value = HOUR + MIN
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        self.clock.return_value = HOUR + 20 * MIN
        with self.subTest(case="B01"), self.assertRaises(ValidationError):
            resize(self.manager)
        self.client.force_login(self.lt)
        url = f"/reservations/{ticket.pk}/edit/"
        page = self.client.get(url)
        self.assertContains(page, 'name="gio_den" value="19:00:20"')
        query = {"ngay_gio_den": "2026-12-09T19:00:20", "so_nguoi": 4, "choices": 1}
        self.assertIn("A01", self.client.get(url, query).json()["tables"])
        query["ngay_gio_den"] = "2026-12-09T19:00:21"
        self.assertEqual(self.client.get(url, query).status_code, 400)
        data = dict(ma_ban="A01", ngay_den=page.context["day"], gio_den=page.context["hour"],
                    so_nguoi=4, ten_khach=ticket.ten_khach, so_dien_thoai=ticket.so_dien_thoai)
        self.assertEqual(self.client.post(url, dict(data, gio_den="19:00:21")).status_code, 200)
        self.assertEqual(self.client.post(url, data).status_code, 302)
        ticket.refresh_from_db()
        self.assertEqual((ticket.ma_ban_id, ticket.ngay_gio_den), ("A01", when))
        self.assertEqual(ticket.thoi_diem_den_thuc_te, HOUR + MIN)

    def test_c04_keep_fractional_time_on_reassignment(self):
        open_table(self.pv, "B05", 2)
        when = HOUR + timedelta(seconds=20, microseconds=123456)
        ticket = save_ticket(self.lt, booking(self.table, when))
        self.clock.return_value = HOUR + MIN
        check_in(self.lt, ticket.pk, ticket.so_dien_thoai)
        self.client.force_login(self.lt)
        url = f"/reservations/{ticket.pk}/edit/"
        page = self.client.get(url)
        data = dict(ma_ban="A01", ngay_den=page.context["day"], gio_den=page.context["hour"],
                    so_nguoi=4, ten_khach=ticket.ten_khach, so_dien_thoai=ticket.so_dien_thoai)
        self.assertEqual(self.client.post(url, data).status_code, 302)
        ticket.refresh_from_db()
        self.assertEqual(ticket.ngay_gio_den, when)

    def test_c05_uc15_past_rejected_in_all_searches(self):
        self.client.force_login(self.lt)
        url = "/reservations/new/"
        params = {"ngay_gio_den": "2020-01-01T19:00", "so_nguoi": 2}
        for method, page in [("GET", self.client.get(url, params)),
                             ("refresh", self.client.post(url, dict(params, refresh=1)))]:
            with self.subTest(method=method):
                self.assertNotContains(page, "Có thể gán")
                self.assertContains(page, "quá khứ")
        response = self.client.get(url, dict(params, choices=1))
        self.assertEqual(response.status_code, 400)
        self.assertIn("quá khứ", response.json()["error"])


class ReservationRace(TransactionTestCase):
    @patch.object(timezone, "now", return_value=HOUR + MIN)
    def test_b01_check_in_vs_resize(self, clock):
        seed()
        lt = NhanVien.objects.get(ten_dang_nhap="le_tan")
        manager = NhanVien.objects.get(ten_dang_nhap="quan_ly")
        clock.return_value = HOUR - MIN
        ticket = save_ticket(lt, booking(Ban.objects.get(pk="B05"), HOUR))
        clock.return_value = HOUR + MIN
        barrier = Barrier(2)

        def attempt(action):
            try:
                with connection.cursor() as cursor:
                    cursor.execute("SELECT pg_backend_pid()")
                    pid = cursor.fetchone()[0]
                barrier.wait(timeout=10)
                try:
                    action()
                    return pid, True
                except ValidationError:
                    return pid, False
            finally:
                connections.close_all()

        with ThreadPoolExecutor(2) as pool:
            arrive, shrink = pool.map(attempt, [
                lambda: check_in(lt, ticket.pk, ticket.so_dien_thoai),
                lambda: resize(manager),
            ])
        self.assertNotEqual(arrive[0], shrink[0])
        self.assertEqual((arrive[1], shrink[1]), (True, False))
        ticket.refresh_from_db()
        self.assertEqual(ticket.trang_thai, "DA_CHECK_IN")
        self.assertGreaterEqual(ticket.ma_ban.so_cho, 4)
