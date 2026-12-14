"""FIX-03 · UC28 2a, UC26 3a và BR14 trên hai kết nối PostgreSQL."""

import secrets
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, connections, transaction
from django.db.migrations.executor import MigrationExecutor
from django.test import TransactionTestCase

from apps.menu.forms import DishForm
from apps.menu.models import DanhMuc, MonAn
from apps.menu.services import save_dish

from .forms import StaffForm
from .models import NhanVien, NhatKyKiemToan, VaiTro
from .services import create_staff, update_staff


class UniqueNames(TransactionTestCase):
    def setUp(self):
        self.role = VaiTro.objects.create(pk="QUAN_LY", ten_vai_tro="Quản lý")
        self.actor = self.staff("quan_ly")
        self.category = self.new_category("Món chính")

    def staff(self, name):
        return NhanVien.objects.create(
            ma_vai_tro=self.role, ten_dang_nhap=name, ho_ten="Quản lý",
            trang_thai="HOAT_DONG",
        )

    def new_category(self, name):
        return DanhMuc.objects.create(
            ten_danh_muc=name, thu_tu_hien_thi=1, dang_ban=True,
        )

    def dish(self, category, name):
        return MonAn.objects.create(
            ten_mon=name, ma_danh_muc=category, don_gia=10000,
            don_vi_tinh="phần", dang_ban=True, het_mon=False,
        )

    def staff_form(self, name, instance=None):
        password = secrets.token_urlsafe()
        return StaffForm({
            "ho_ten": "Quản lý", "ma_vai_tro": self.role.pk,
            "ten_dang_nhap": name, "password1": password, "password2": password,
        }, instance=instance)

    def dish_form(self, name, instance=None, category=None):
        return DishForm({
            "ten_mon": name, "ma_danh_muc": (category or self.category).pk,
            "don_vi_tinh": "phần", "don_gia": 10000,
        }, instance=instance)

    def race(self, save, forms, action, message):
        ready = Barrier(2, timeout=10)

        def submit(form):
            try:
                self.assertTrue(form.is_valid(), form.errors)
                ready.wait()
                try:
                    save(self.actor, form)
                except ValidationError as error:
                    self.assertIn(message, str(error))
                    return False
                return True
            finally:
                connections.close_all()

        with ThreadPoolExecutor(max_workers=2) as pool:
            self.assertCountEqual(pool.map(submit, forms), [True, False])
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac=action).count(), 1)

    def test_b02_create(self):
        forms = [self.staff_form(name) for name in (" NhanVien ", "nhanvien")]
        self.race(create_staff, forms, "TAO_NHAN_VIEN", "Tên đăng nhập")
        self.assertEqual(NhanVien.objects.filter(ten_dang_nhap__iexact="nhanvien").count(), 1)

    def test_b02_rename(self):
        forms = [
            self.staff_form("TenMoi", self.staff("ten1")),
            self.staff_form("tenmoi", self.staff("ten2")),
        ]
        self.race(update_staff, forms, "DOI_TEN_DANG_NHAP", "Tên đăng nhập")
        self.assertEqual(NhanVien.objects.filter(ten_dang_nhap__iexact="tenmoi").count(), 1)
        self.assertEqual(NhanVien.objects.filter(ten_dang_nhap__in=["ten1", "ten2"]).count(), 1)

    def test_b02_direct_update(self):
        other = self.staff("ten_khac")
        with self.assertRaises(IntegrityError), transaction.atomic():
            NhanVien.objects.filter(pk=other.pk).update(ten_dang_nhap=" QUAN_LY ")

    def test_b03_create(self):
        forms = [self.dish_form(name) for name in (" Cá   kho ", "cá KHO")]
        self.race(save_dish, forms, "THEM_MON", "đã có món")
        self.assertEqual(MonAn.objects.filter(ten_mon__iexact="cá kho").count(), 1)

    def test_b03_rename(self):
        forms = [
            self.dish_form("Cá kho", self.dish(self.category, "Món 1")),
            self.dish_form("cá KHO", self.dish(self.category, "Món 2")),
        ]
        self.race(save_dish, forms, "SUA_MON", "đã có món")
        self.assertEqual(MonAn.objects.filter(ten_mon__iexact="cá kho").count(), 1)
        self.assertEqual(MonAn.objects.filter(ten_mon__in=["Món 1", "Món 2"]).count(), 1)

    def test_b03_move_from_distinct_categories(self):
        forms = [
            self.dish_form("Cá kho", self.dish(self.new_category(label), "Cá kho"))
            for label in ("Món sáng", "Món chiều")
        ]
        self.race(save_dish, forms, "SUA_MON", "đã có món")
        self.assertEqual(MonAn.objects.filter(ma_danh_muc=self.category).count(), 1)
        self.assertEqual(MonAn.objects.filter(ten_mon="Cá kho").count(), 2)

    def test_b03_direct_write(self):
        self.dish(self.category, "Cá kho")
        with self.assertRaises(IntegrityError), transaction.atomic():
            self.dish(self.category, " CÁ\t  KHO ")

    def test_upgrade_stops_on_conflicts_and_preserves_rows(self):
        # PostgreSQL hoàn tác cả DDL sau bài thử, kể cả khi assertion thất bại.
        with transaction.atomic():
            previous = [("accounts", "0003_append_only"), ("menu", "0001_initial")]
            MigrationExecutor(connection).migrate(previous)
            self.dish(self.category, "Cá kho")
            self.dish(self.new_category("Món tối"), "Cá kho")
            targets = [("accounts", "0004_unique_names"), ("menu", "0002_unique_names")]

            def snapshot():
                return [
                    list(model.objects.order_by("pk").values())
                    for model in (NhanVien, MonAn)
                ]

            before = snapshot()
            with transaction.atomic():
                self.staff("QUAN_LY")
                self.dish(self.category, " CÁ  KHO ")
                conflicts = snapshot()
                for target, table in zip(targets, ("nhan_vien", "mon_an")):
                    with self.assertRaisesMessage(RuntimeError, f"Trùng tên trong {table}"):
                        MigrationExecutor(connection).migrate([target])
                    self.assertEqual(snapshot(), conflicts)
                transaction.set_rollback(True)

            with connection.cursor() as cursor:
                cursor.execute("SET CONSTRAINTS ALL IMMEDIATE")
            MigrationExecutor(connection).migrate(targets)
            self.assertEqual(snapshot(), before)
            transaction.set_rollback(True)
