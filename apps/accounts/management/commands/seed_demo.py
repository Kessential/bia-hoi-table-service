import json
import sys
from datetime import date

from django.core.management.base import BaseCommand, CommandError
from django.db import connection, transaction

from apps.accounts.demo_scenario import seed_scenario
from apps.accounts.models import NhanVien, VaiTro
from apps.billing.models import KhuyenMai, Voucher
from apps.menu.models import DanhMuc, MonAn
from apps.states import MaVaiTro
from apps.tables.models import Ban, KhuVuc


class Command(BaseCommand):
    help = "Tạo dữ liệu giả. Truyền JSON mật khẩu qua stdin khi tạo tài khoản."

    def add_arguments(self, parser):
        parser.add_argument("--scenario", action="store_true", help="Tạo thêm ca phục vụ mẫu D01–D07.")

    @transaction.atomic
    def handle(self, **options):
        with connection.cursor() as cursor:
            cursor.execute("SELECT pg_advisory_xact_lock(21002)")
        passwords = None
        for code, label in MaVaiTro.choices:
            role, _ = VaiTro.objects.get_or_create(
                pk=code, defaults={"ten_vai_tro": label}
            )
            name = code.lower()
            if NhanVien.objects.filter(ten_dang_nhap=name).exists():
                continue
            if passwords is None:
                if sys.stdin.isatty():
                    raise CommandError("Cần chuyển .env.demo vào stdin.")
                try:
                    passwords = json.load(sys.stdin)
                except ValueError:
                    raise CommandError("Thiếu JSON hợp lệ.") from None
            if (
                not isinstance(passwords, dict)
                or not isinstance(passwords.get(name), str)
                or len(passwords[name]) < 8
            ):
                raise CommandError("Thiếu mật khẩu hợp lệ cho " + name)
            user = NhanVien(
                ten_dang_nhap=name,
                ho_ten="Demo " + label,
                ma_vai_tro=role,
                trang_thai="HOAT_DONG",
            )
            user.set_password(passwords[name])
            user.save()
        for prefix, title in [("A", "Sân"), ("B", "Trong nhà")]:
            area, _ = KhuVuc.objects.get_or_create(ten_khu_vuc=title)
            tables = [(1, 4), (2, 6), (3, 10)]
            if prefix == "B":
                tables.extend([(5, 10), (6, 4)])
            for i, seats in tables:
                Ban.objects.get_or_create(
                    pk=f"{prefix}{i:02}",
                    defaults={
                        "ma_khu_vuc": area,
                        "so_cho": seats,
                        "trang_thai": "TRONG",
                    },
                )
        for i, (title, items) in enumerate(
            [
                (
                    "Món ăn",
                    [("Đậu chiên", 40000), ("Gà rang", 160000), ("Rau xào", 35000)],
                ),
                ("Nước uống", [("Nước suối", 10000), ("Trà đá", 5000)]),
            ],
            1,
        ):
            category, _ = DanhMuc.objects.get_or_create(
                ten_danh_muc=title,
                defaults={
                    "thu_tu_hien_thi": i,
                    "dang_ban": True,
                },
            )
            for name, price in items:
                MonAn.objects.get_or_create(
                    ma_danh_muc=category,
                    ten_mon=name,
                    defaults={
                        "don_vi_tinh": "phần" if i == 1 else "ly",
                        "don_gia": price,
                        "dang_ban": True,
                        "het_mon": False,
                    },
                )
        promo, _ = KhuyenMai.objects.get_or_create(ma_chuong_trinh="KM10", defaults={
            "ten_khuyen_mai": "Giảm 10% cho nhóm từ 4 khách", "tu_ngay": date(2026, 1, 1),
            "so_khach_toi_thieu": 4, "kieu_giam": "PHAN_TRAM", "gia_tri": 10, "dung_mot_lan": False})
        Voucher.objects.get_or_create(pk="KM10", defaults={"ma_khuyen_mai": promo})
        if options["scenario"]:
            seed_scenario()
        self.stdout.write("Đã chuẩn bị dữ liệu demo.")
