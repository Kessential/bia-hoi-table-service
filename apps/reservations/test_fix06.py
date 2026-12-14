from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from unittest.mock import patch

from django.core.management import call_command
from django.db import connections
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.accounts.tests import seed
from apps.orders.services import open_table
from apps.tables.models import Ban, KhuVuc
from apps.tables.services import change_tables
from .services import check_in, save_ticket, sweep
from .test_fix03 import booking
from .tests import HOUR, MIN


class SweepTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.actor = NhanVien.objects.get(ten_dang_nhap="le_tan")
        cls.table = Ban.objects.get(pk="B05")

    def test_idle_sweep_has_one_query_even_with_future_bookings(self):
        with patch.object(timezone, "now", return_value=HOUR - 31 * MIN):
            save_ticket(self.actor, booking(self.table, HOUR))
            with self.assertNumQueries(1):
                sweep()

    def test_br03_restart_after_downtime_and_rollback(self):
        with patch.object(timezone, "now", return_value=HOUR - MIN):
            ticket = save_ticket(self.actor, booking(self.table, HOUR))
        with patch.object(timezone, "now", return_value=HOUR + 120 * MIN):
            with patch.object(Ban, "save", side_effect=RuntimeError("rollback")):
                with self.assertRaisesMessage(RuntimeError, "rollback"):
                    sweep()
            ticket.refresh_from_db()
            self.assertEqual(ticket.trang_thai, "DA_XAC_NHAN")
            self.assertEqual(ticket.ma_ban.trang_thai, "DA_DAT")
            call_command("sync_reservations")
            ticket.refresh_from_db()
            self.assertEqual(ticket.trang_thai, "KHONG_DEN")
            self.assertEqual(ticket.ma_ban.trang_thai, "TRONG")

    def test_br03_repair_hold_and_release_orphan_in_inactive_area(self):
        with patch.object(timezone, "now", return_value=HOUR - MIN):
            ticket = save_ticket(self.actor, booking(self.table, HOUR))
            check_in(self.actor, ticket.pk, ticket.so_dien_thoai)
        Ban.objects.filter(pk="B05").update(trang_thai="TRONG")
        Ban.objects.filter(pk="A01").update(trang_thai="DA_DAT")
        KhuVuc.objects.filter(ten_khu_vuc="Sân").update(dang_su_dung=False)
        with patch.object(timezone, "now", return_value=HOUR + 120 * MIN):
            sweep()
        ticket.refresh_from_db()
        self.assertEqual(ticket.trang_thai, "DA_CHECK_IN")
        self.assertEqual(ticket.ma_ban.trang_thai, "DA_DAT")
        self.assertEqual(Ban.objects.get(pk="A01").trang_thai, "TRONG")
        self.assertFalse(Ban.in_service().filter(pk="A01").exists())


class SweepRaceTests(TransactionTestCase):
    def race_expiry(self, action):
        seed()
        actor = NhanVien.objects.get(ten_dang_nhap="le_tan")
        waiter = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        table = Ban.objects.get(pk="B05")

        def race(job):
            barrier = Barrier(2, timeout=10)

            def run(action):
                try:
                    barrier.wait()
                    return action()
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(2) as pool:
                worker = pool.submit(run, sweep)
                result = pool.submit(run, job).result(timeout=20)
                worker.result(timeout=20)
                return result

        main = open_table(waiter, "B03", 2) if action in ("move", "merge") else None
        sub = open_table(waiter, "B05", 2) if action == "merge" else None
        with patch.object(timezone, "now", return_value=HOUR - MIN):
            expired = save_ticket(actor, booking(table, HOUR))
        with patch.object(timezone, "now", return_value=HOUR + 16 * MIN):
            if action == "book":
                new = race(lambda: save_ticket(actor, booking(table, HOUR + 20 * MIN)))
                self.assertEqual(new.trang_thai, "DA_XAC_NHAN")
            elif action == "open":
                race(lambda: open_table(waiter, "B05", 2))
            else:
                if action == "move":
                    Ban.objects.filter(pk="B05").update(trang_thai="TRONG")
                race(lambda: change_tables(waiter, action, "B03", main.pk,
                                           [("B05", sub.pk if sub else None)]))
        expired.refresh_from_db()
        self.assertEqual(expired.trang_thai, "KHONG_DEN")
        expected = {"book": "DA_DAT", "merge": "DA_GOP"}.get(action, "CO_KHACH")
        self.assertEqual(expired.ma_ban.trang_thai, expected)

    def test_sweep_with_book(self):
        self.race_expiry("book")

    def test_sweep_with_open(self):
        self.race_expiry("open")

    def test_sweep_with_move(self):
        self.race_expiry("move")

    def test_sweep_with_merge(self):
        self.race_expiry("merge")
