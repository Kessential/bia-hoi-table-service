"""Mở bàn (UC04) với bàn ngừng sử dụng (UC27)."""

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.accounts.models import NhanVien
from apps.accounts.tests import seed
from apps.tables.models import Ban

from .models import Order
from .services import open_table


class OpenInactiveTable(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.waiter = NhanVien.objects.get(ma_vai_tro_id="PHUC_VU")

    def test_uc27_open_table_rejects_inactive_table_after_lock(self):
        Ban.objects.filter(pk="B02").update(dang_su_dung=False)
        with self.assertRaisesMessage(ValidationError, "Bàn đã ngừng sử dụng."):
            open_table(self.waiter, "B02", 2)
        self.assertFalse(Order.objects.filter(ma_ban_id="B02").exists())
        self.assertEqual(Ban.objects.get(pk="B02").trang_thai, "TRONG")
        Ban.objects.filter(pk="B02").update(dang_su_dung=True)
        self.assertEqual(open_table(self.waiter, "B02", 2).ma_ban_id, "B02")
