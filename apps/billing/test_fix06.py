from datetime import timedelta

from django.db import connection
from django.test import TestCase
from django.test.utils import CaptureQueriesContext
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.accounts.tests import seed
from apps.reports.models import BienBanChotCa


class ShiftHistoryTests(TestCase):
    """E03 · FR20 · MH34, lịch sử chốt ca sau FIX-01."""

    url = "/billing/shifts/"

    @classmethod
    def setUpTestData(cls):
        seed()
        cls.manager = NhanVien.objects.get(ma_vai_tro_id="QUAN_LY")
        cls.cashier = NhanVien.objects.get(ma_vai_tro_id="THU_NGAN")
        cls.end = timezone.now().replace(second=0, microsecond=0)

    def add_records(self, cashier, start, stop):
        return BienBanChotCa.objects.bulk_create([
            BienBanChotCa(
                thu_ngan=cashier,
                quan_ly=self.manager,
                bat_dau_ca=self.end - timedelta(hours=i + 1),
                ket_thuc_ca=self.end - timedelta(hours=i),
                thoi_diem_chot=self.end,
                quy_dau_ca=0,
                tien_mat_he_thong=20000,
                tien_mat_thuc_dem=20000,
                tong_chuyen_khoan=0,
                tong_giam_gia=0,
                so_hoa_don_da_thu=1,
                chenh_lech=0,
            )
            for i in range(start, stop)
        ])

    def test_query_count_stays_constant_as_history_grows(self):
        self.add_records(self.cashier, 0, 1)
        budgets = {}
        for actor in (self.manager, self.cashier):
            self.client.force_login(actor)
            with CaptureQueriesContext(connection) as queries:
                response = self.client.get(self.url)
            self.assertContains(response, 'href="?id=', count=1)
            budgets[actor.pk] = len(queries)

        self.add_records(self.cashier, 1, 11)
        for actor in (self.manager, self.cashier):
            with self.subTest(role=actor.ma_vai_tro_id):
                self.client.force_login(actor)
                with self.assertNumQueries(budgets[actor.pk]):
                    response = self.client.get(self.url)
                self.assertContains(response, 'href="?id=', count=11)

    def test_history_after_cashier_changes_role(self):
        saved, = self.add_records(self.cashier, 0, 1)
        self.cashier.ma_vai_tro_id = "PHUC_VU"
        self.cashier.save(update_fields=["ma_vai_tro"])
        current = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        current.ma_vai_tro_id = "THU_NGAN"
        current.save(update_fields=["ma_vai_tro"])
        own, = self.add_records(current, 0, 1)

        self.client.force_login(self.manager)
        history = self.client.get(self.url)
        self.assertContains(history, f'href="?id={saved.pk}"')
        self.assertContains(history, f"{self.cashier.ho_ten} ·")
        self.assertContains(history, f'href="?id={own.pk}"')
        detail = self.client.get(self.url, {"id": saved.pk})
        self.assertContains(detail, f"Biên bản #{saved.pk} đã chốt")

        self.client.force_login(current)
        history = self.client.get(self.url)
        self.assertContains(history, f'href="?id={own.pk}"')
        self.assertNotContains(history, f'href="?id={saved.pk}"')
        self.assertEqual(self.client.get(self.url, {"id": saved.pk}).status_code, 404)
        self.client.force_login(self.cashier)
        self.assertEqual(self.client.get(self.url, {"id": saved.pk}).status_code, 403)
