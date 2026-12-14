"""B08 · UC27, BR01/02/05/14. Ngừng khu vực mà vẫn giữ cờ riêng từng bàn."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from unittest.mock import patch

from django.core.exceptions import ValidationError
from django.db import connections
from django.test import TestCase, TransactionTestCase
from django.utils import timezone

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.tests import seed
from apps.kitchen.views import filter_tables
from apps.orders.services import open_table
from apps.reservations.forms import Availability, Ticket
from apps.reservations.models import PhieuDat
from apps.reservations.services import save_ticket

from . import services
from .forms import AreaForm, TableForm
from .models import Ban, KhuVuc

URL = "/manage/tables/"


def booking(table):
    tomorrow = timezone.localtime() + timedelta(days=1)
    return {
        "ma_ban": table, "ten_khach": "Khách thử", "so_dien_thoai": "0900000000",
        "ngay_gio_den": tomorrow.replace(hour=12), "so_nguoi": 2,
    }


class AreaAdmin(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.manager = NhanVien.objects.get(ten_dang_nhap="quan_ly")
        cls.waiter = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        cls.host = NhanVien.objects.get(ten_dang_nhap="le_tan")
        cls.area = KhuVuc.objects.create(ten_khu_vuc="Hiên")
        cls.table = Ban.objects.create(pk="H01", ma_khu_vuc=cls.area, so_cho=4, trang_thai="TRONG")
        cls.other = Ban.objects.create(pk="H02", ma_khu_vuc=cls.area, so_cho=2, trang_thai="TRONG",
                                       dang_su_dung=False)

    def setUp(self):
        self.client.force_login(self.manager)

    def toggle(self, action="area-off"):
        return self.client.post(URL, {"action": action, "area": self.area.pk})

    def test_b08_hide_resume_stale_service_requests(self):
        order = open_table(self.waiter, "B05", 2)
        for _ in range(2):
            self.assertEqual(self.toggle().status_code, 302)
        self.assertContains(self.client.get(URL, {"area": self.area.pk}), "Dùng lại khu vực")
        self.client.force_login(self.waiter)
        page = self.client.get("/tables/")
        self.assertNotIn(self.table, page.context["tables"])
        self.assertNotIn(self.area, page.context["areas"])
        self.assertEqual(self.client.post("/tables/H01/open/", {"guests": 2}).status_code, 404)
        self.assertNotIn(self.table, self.client.get("/tables/B05/move/").context["choices"])
        self.assertNotIn(self.table, Ticket().fields["ma_ban"].queryset)
        self.assertNotIn(self.area.pk, dict(Availability().fields["khu_vuc"].choices))
        self.assertNotIn(self.table, filter_tables())
        with self.assertRaises(ValidationError):
            open_table(self.waiter, self.table.pk, 2)
        with self.assertRaises(ValidationError):
            save_ticket(self.host, booking(self.table))
        with self.assertRaises(ValidationError):
            services.change_tables(self.waiter, "move", "B05", order.pk, [(self.table.pk, None)])
        self.assertFalse(PhieuDat.objects.filter(ma_ban=self.table).exists())
        self.client.force_login(self.manager)
        for _ in range(2):
            self.assertEqual(self.toggle("area-on").status_code, 302)
        self.assertIn(self.table, Ticket().fields["ma_ban"].queryset)
        self.assertNotIn(self.other, Ticket().fields["ma_ban"].queryset)
        self.assertEqual(open_table(self.waiter, "H01", 2).ma_ban, self.table)
        events = NhatKyKiemToan.objects.filter(loai_doi_tuong="khu_vuc", ma_doi_tuong=str(self.area.pk),
                                                nguoi_thuc_hien=self.manager)
        self.assertCountEqual(events.values_list("thao_tac", flat=True), ["NGUNG_SU_DUNG_KHU", "DUNG_LAI_KHU"])

    def test_b08_floor_fragment_refreshes_active_area_and_totals(self):
        self.client.force_login(self.host)
        query = {"fragment": "1", "area": self.area.ten_khu_vuc}
        before = self.client.get("/tables/", query)
        self.assertContains(before, "Hiên 1")
        services.set_area_active(self.manager, self.area.pk, False)
        after = self.client.get("/tables/", query)
        self.assertNotContains(after, "Hiên")
        self.assertContains(after, f"Tất cả {before.context['total'] - 1}")
        self.assertEqual(after.context["area"], "")
        self.assertNotIn(self.table, after.context["tables"])

    def test_b08_reject_occupied_reserved_cleaning_and_merged(self):
        for state in ("CO_KHACH", "CHO_THANH_TOAN", "DA_DAT", "DANG_DON", "DA_GOP"):
            with self.subTest(state=state):
                Ban.objects.filter(pk="H01").update(trang_thai=state, ma_ban_chinh_id="B05" if state == "DA_GOP" else None)
                self.assertContains(self.toggle(), "H01", status_code=409)
        Ban.objects.filter(pk="H01").update(trang_thai="TRONG", ma_ban_chinh=None)
        Ban.objects.filter(pk="B05").update(trang_thai="DA_GOP", ma_ban_chinh_id="H01")
        self.assertContains(self.toggle(), "H01", status_code=409)
        self.area.refresh_from_db()
        self.assertTrue(self.area.dang_su_dung)
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="NGUNG_SU_DUNG_KHU").exists())

    def test_b08_reject_future_and_waiting_even_after_appointment(self):
        ticket = save_ticket(self.host, booking(self.table))
        self.assertContains(self.toggle(), "H01", status_code=409)
        now = timezone.now()
        rows = PhieuDat.objects.filter(pk=ticket.pk)
        rows.update(ngay_gio_den=now - timedelta(hours=1), thoi_diem_den_thuc_te=now - timedelta(hours=1))
        self.assertContains(self.toggle(), "H01", status_code=409)
        rows.update(trang_thai="DA_CHECK_IN")
        self.assertContains(self.toggle(), "H01", status_code=409)
        rows.update(trang_thai="DA_HUY")
        self.assertEqual(self.toggle().status_code, 302)

    def test_b08_role_and_rollback(self):
        self.client.force_login(self.waiter)
        self.assertEqual(self.toggle().status_code, 403)
        self.client.force_login(self.manager)
        with patch("apps.tables.services.record_event", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.toggle()
        self.area.refresh_from_db()
        self.assertTrue(self.area.dang_su_dung)

    def test_b08_stale_admin_forms_cannot_reopen_area_or_change_membership(self):
        rename = AreaForm({"ten_khu_vuc": "Hiên mới"}, instance=self.area)
        create = TableForm({"ma_ban": "H03", "ma_khu_vuc": self.area.pk, "so_cho": 4})
        self.assertTrue(rename.is_valid())
        self.assertTrue(create.is_valid())
        self.assertEqual(self.toggle().status_code, 302)
        services.save_area(self.manager, rename)
        self.area.refresh_from_db()
        self.assertFalse(self.area.dang_su_dung)
        with self.assertRaises(ValidationError):
            services.save_table(self.manager, create)
        with self.assertRaises(ValidationError):
            services.set_active(self.manager, self.other.pk, True)
        self.assertFalse(Ban.objects.filter(pk="H03").exists())


class AreaRace(TransactionTestCase):
    def test_b08_closing_races_with_opening_and_booking(self):
        seed()
        manager = NhanVien.objects.get(ten_dang_nhap="quan_ly")
        waiter = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        host = NhanVien.objects.get(ten_dang_nhap="le_tan")
        for index, operation in enumerate((lambda: open_table(waiter, table.pk, 2),
                                           lambda: save_ticket(host, booking(table)))):
            area = KhuVuc.objects.create(ten_khu_vuc=f"Hiên {index}")
            table = Ban.objects.create(pk=f"H0{index}", ma_khu_vuc=area, so_cho=4, trang_thai="TRONG")
            ready = Barrier(2, timeout=10)

            def attempt(action):
                try:
                    ready.wait()
                    action()
                    return True
                except ValidationError:
                    return False
                finally:
                    connections.close_all()

            with ThreadPoolExecutor(max_workers=2) as pool:
                close = pool.submit(attempt, lambda: services.set_area_active(manager, area.pk, False))
                other = pool.submit(attempt, operation)
                self.assertCountEqual([close.result(), other.result()], [True, False])
            area.refresh_from_db()
            self.assertEqual(area.dang_su_dung, other.result())
