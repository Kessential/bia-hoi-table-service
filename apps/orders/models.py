from django.db import models
from django.db.models import Q

from apps import states


class Order(models.Model):
    ma_order = models.AutoField(primary_key=True)
    ma_ban = models.ForeignKey(
        "tables.Ban", models.PROTECT, db_column="ma_ban", related_name="+"
    )
    so_khach = models.IntegerField()
    thoi_gian_mo = models.DateTimeField()
    thoi_gian_dong = models.DateTimeField(null=True, blank=True)
    trang_thai = models.CharField(max_length=20, choices=states.Orders.choices)
    nguoi_mo = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="nguoi_mo", related_name="+"
    )
    ma_order_gop = models.ForeignKey(
        "orders.Order",
        models.PROTECT,
        db_column="ma_order_gop",
        related_name="+",
        null=True,
        blank=True,
    )
    ma_phieu = models.ForeignKey(
        "reservations.PhieuDat",
        models.PROTECT,
        db_column="ma_phieu",
        related_name="+",
        null=True,
        blank=True,
    )
    tien_that_thu = models.DecimalField(
        null=True, blank=True, max_digits=12, decimal_places=0
    )

    class Meta:
        db_table = "orders"
        constraints = [
            models.CheckConstraint(
                condition=(
                    Q(trang_thai="DA_GOP", ma_order_gop__isnull=False)
                    | (~Q(trang_thai="DA_GOP") & Q(ma_order_gop__isnull=True))
                )
                & ~Q(ma_order_gop=models.F("pk")),
                name="orders_check_0",
            ),
            models.CheckConstraint(condition=Q(so_khach__gt=0), name="orders_check_1"),
            models.CheckConstraint(
                condition=Q(trang_thai__in=states.Orders.values), name="orders_check_2"
            ),
            models.CheckConstraint(
                condition=Q(tien_that_thu__gt=0), name="orders_check_3"
            ),
            models.UniqueConstraint(
                fields=["ma_ban"],
                condition=Q(trang_thai="DANG_MO"),
                name="one_open_order",
            ),
        ]


class LuotGuiBep(models.Model):
    ma_order = models.ForeignKey(
        "orders.Order", models.PROTECT, db_column="ma_order", related_name="+"
    )
    ma_gui = models.CharField(max_length=36)
    nguoi_gui = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="nguoi_gui", related_name="+"
    )
    noi_dung_gui = models.TextField()
    ket_qua = models.TextField()
    pk = models.CompositePrimaryKey("ma_order", "ma_gui")

    class Meta:
        db_table = "luot_gui_bep"


class ChiTietOrder(models.Model):
    ma_order_nguon = models.ForeignKey(
        "orders.Order", models.PROTECT, db_column="ma_order_nguon",
        related_name="+", null=True, blank=True,
    )
    ma_chi_tiet = models.AutoField(primary_key=True)
    ma_order = models.ForeignKey(
        "orders.Order", models.PROTECT, db_column="ma_order", related_name="+"
    )
    ma_mon = models.ForeignKey(
        "menu.MonAn", models.PROTECT, db_column="ma_mon", related_name="+"
    )
    so_luong = models.IntegerField()
    don_gia = models.DecimalField(max_digits=12, decimal_places=0)
    ghi_chu = models.CharField(null=True, blank=True, max_length=255)
    trang_thai = models.CharField(max_length=20, choices=states.ChiTietOrder.choices)
    nguoi_goi = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="nguoi_goi", related_name="+"
    )
    thoi_gian_goi = models.DateTimeField()
    nguoi_bat_dau = models.ForeignKey(
        "accounts.NhanVien",
        models.PROTECT,
        db_column="nguoi_bat_dau",
        related_name="+",
        null=True,
        blank=True,
    )
    thoi_gian_bat_dau = models.DateTimeField(null=True, blank=True)
    nguoi_hoan_tat = models.ForeignKey(
        "accounts.NhanVien",
        models.PROTECT,
        db_column="nguoi_hoan_tat",
        related_name="+",
        null=True,
        blank=True,
    )
    thoi_gian_hoan_tat = models.DateTimeField(null=True, blank=True)
    ly_do_huy = models.CharField(null=True, blank=True, max_length=255)
    nguoi_giao = models.ForeignKey(
        "accounts.NhanVien",
        models.PROTECT,
        db_column="nguoi_giao",
        related_name="+",
        null=True,
        blank=True,
    )
    thoi_gian_giao = models.DateTimeField(null=True, blank=True)
    ma_chi_tiet_cu = models.ForeignKey(
        "orders.ChiTietOrder",
        models.PROTECT,
        db_column="ma_chi_tiet_cu",
        related_name="+",
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "chi_tiet_order"
        constraints = [
            models.CheckConstraint(
                condition=Q(so_luong__gt=0), name="chi_tiet_order_check_0"
            ),
            models.CheckConstraint(
                condition=Q(don_gia__gte=0), name="chi_tiet_order_check_1"
            ),
            models.CheckConstraint(
                condition=Q(trang_thai__in=states.ChiTietOrder.values),
                name="chi_tiet_order_check_2",
            ),
        ]


class TacVuDongMon(models.Model):
    ma_tac_vu = models.CharField(max_length=36, primary_key=True)
    ma_order = models.ForeignKey(
        "orders.Order", models.PROTECT, db_column="ma_order", related_name="+"
    )
    ma_chi_tiet = models.ForeignKey(
        "orders.ChiTietOrder", models.PROTECT, db_column="ma_chi_tiet", related_name="+"
    )
    nguoi_gui = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="nguoi_gui", related_name="+"
    )
    noi_dung = models.TextField()
    ket_qua = models.TextField()
    ma_yeu_cau = models.ForeignKey(
        "approvals.YeuCauDuyet",
        models.PROTECT,
        db_column="ma_yeu_cau",
        related_name="+",
        null=True,
        blank=True,
    )
    ma_dong_thay_the = models.ForeignKey(
        "orders.ChiTietOrder",
        models.PROTECT,
        db_column="ma_dong_thay_the",
        related_name="+",
        null=True,
        blank=True,
    )

    class Meta:
        db_table = "tac_vu_dong_mon"
