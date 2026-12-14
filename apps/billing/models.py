from django.db import models
from django.db.models import Q

from apps import states


class KhuyenMai(models.Model):
    ma_khuyen_mai = models.AutoField(primary_key=True)
    ma_chuong_trinh = models.CharField(max_length=30, unique=True)
    ten_khuyen_mai = models.CharField(max_length=100)
    tu_ngay = models.DateField()
    den_ngay = models.DateField(null=True, blank=True)
    so_khach_toi_thieu = models.IntegerField(null=True, blank=True)
    kieu_giam = models.CharField(max_length=20, choices=states.KieuGiam.choices)
    gia_tri = models.DecimalField(max_digits=12, decimal_places=2)
    don_toi_thieu = models.DecimalField(
        null=True, blank=True, max_digits=12, decimal_places=0
    )
    gio_ap_dung = models.CharField(null=True, blank=True, max_length=30)
    so_luot_toi_da = models.IntegerField(null=True, blank=True)
    dung_mot_lan = models.BooleanField()

    class Meta:
        db_table = "khuyen_mai"
        constraints = [
            models.CheckConstraint(
                condition=Q(den_ngay__gte=models.F("tu_ngay")),
                name="khuyen_mai_check_0",
            ),
            models.CheckConstraint(
                condition=Q(so_khach_toi_thieu__gt=0), name="khuyen_mai_check_1"
            ),
            models.CheckConstraint(
                condition=Q(kieu_giam__in=states.KieuGiam.values),
                name="khuyen_mai_check_2",
            ),
            models.CheckConstraint(
                condition=Q(gia_tri__gt=0), name="khuyen_mai_check_3"
            ),
            models.CheckConstraint(
                condition=Q(don_toi_thieu__gte=0), name="khuyen_mai_check_4"
            ),
            models.CheckConstraint(
                condition=Q(so_luot_toi_da__gt=0), name="khuyen_mai_check_5"
            ),
        ]


class Voucher(models.Model):
    ma_voucher = models.CharField(max_length=50, primary_key=True)
    ma_khuyen_mai = models.ForeignKey(
        "billing.KhuyenMai", models.PROTECT, db_column="ma_khuyen_mai", related_name="+"
    )

    class Meta:
        db_table = "voucher"


class HoaDon(models.Model):
    ma_hoa_don = models.AutoField(primary_key=True)
    ma_order = models.ForeignKey(
        "orders.Order", models.PROTECT, db_column="ma_order", related_name="+"
    )
    ma_khuyen_mai = models.ForeignKey(
        "billing.KhuyenMai",
        models.PROTECT,
        db_column="ma_khuyen_mai",
        related_name="+",
        null=True,
        blank=True,
    )
    ma_voucher = models.ForeignKey(
        "billing.Voucher",
        models.PROTECT,
        db_column="ma_voucher",
        related_name="+",
        null=True,
        blank=True,
    )
    ma_hoa_don_goc = models.ForeignKey(
        "billing.HoaDon",
        models.PROTECT,
        db_column="ma_hoa_don_goc",
        related_name="+",
        null=True,
        blank=True,
    )
    tien_mon = models.DecimalField(max_digits=12, decimal_places=0)
    phi_phuc_vu = models.DecimalField(max_digits=12, decimal_places=0)
    giam_gia = models.DecimalField(max_digits=12, decimal_places=0)
    vat = models.DecimalField(max_digits=12, decimal_places=0)
    tong_tien = models.DecimalField(max_digits=12, decimal_places=0)
    hinh_thuc_tt = models.CharField(
        null=True, blank=True, max_length=20, choices=states.HinhThucTt.choices
    )
    tien_mat = models.DecimalField(
        null=True, blank=True, max_digits=12, decimal_places=0
    )
    tien_khach_dua = models.PositiveBigIntegerField(null=True, blank=True)
    chuyen_khoan = models.DecimalField(
        null=True, blank=True, max_digits=12, decimal_places=0
    )
    ma_so_thue = models.CharField(null=True, blank=True, max_length=30)
    ten_doanh_nghiep = models.CharField(null=True, blank=True, max_length=255)
    dia_chi_doanh_nghiep = models.CharField(null=True, blank=True, max_length=255)
    email_nhan = models.CharField(null=True, blank=True, max_length=254)
    trang_thai = models.CharField(max_length=20, choices=states.HoaDon.choices)
    thu_ngan = models.ForeignKey(
        "accounts.NhanVien",
        models.PROTECT,
        db_column="thu_ngan",
        related_name="+",
        null=True,
        blank=True,
    )
    thoi_gian_tt = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "hoa_don"
        constraints = [
            models.CheckConstraint(
                condition=Q(tien_mon__gte=0), name="hoa_don_check_0"
            ),
            models.CheckConstraint(
                condition=Q(phi_phuc_vu__gte=0), name="hoa_don_check_1"
            ),
            models.CheckConstraint(
                condition=Q(giam_gia__gte=0), name="hoa_don_check_2"
            ),
            models.CheckConstraint(condition=Q(vat__gte=0), name="hoa_don_check_3"),
            models.CheckConstraint(
                condition=Q(tong_tien__gte=0), name="hoa_don_check_4"
            ),
            models.CheckConstraint(
                condition=Q(hinh_thuc_tt__in=states.HinhThucTt.values),
                name="hoa_don_check_5",
            ),
            models.CheckConstraint(
                condition=Q(tien_mat__gte=0), name="hoa_don_check_6"
            ),
            models.CheckConstraint(
                condition=Q(chuyen_khoan__gte=0), name="hoa_don_check_7"
            ),
            models.CheckConstraint(
                condition=Q(trang_thai__in=states.HoaDon.values), name="hoa_don_check_8"
            ),
            models.UniqueConstraint(
                fields=["ma_order"],
                condition=Q(trang_thai__in=["TAM_TINH", "DA_THANH_TOAN"]),
                name="one_live_bill",
            ),
        ]


class ChiTietHoaDon(models.Model):
    ma_hoa_don = models.ForeignKey(
        "billing.HoaDon", models.PROTECT, db_column="ma_hoa_don", related_name="+"
    )
    ma_chi_tiet = models.ForeignKey(
        "orders.ChiTietOrder", models.PROTECT, db_column="ma_chi_tiet", related_name="+"
    )
    so_luong = models.IntegerField()
    thanh_tien = models.DecimalField(max_digits=12, decimal_places=0)
    ten_mon_khi_thu = models.CharField(max_length=100, blank=True, default="")
    pk = models.CompositePrimaryKey("ma_hoa_don", "ma_chi_tiet")

    @property
    def ten_mon(self):
        return self.ten_mon_khi_thu or self.ma_chi_tiet.ma_mon.ten_mon

    class Meta:
        db_table = "chi_tiet_hoa_don"
        constraints = [
            models.CheckConstraint(
                condition=Q(so_luong__gt=0), name="chi_tiet_hoa_don_check_0"
            ),
            models.CheckConstraint(
                condition=Q(thanh_tien__gte=0), name="chi_tiet_hoa_don_check_1"
            ),
        ]
