from django.db import models
from django.db.models import Q

from apps import states


class YeuCauDuyet(models.Model):
    ma_yeu_cau = models.AutoField(primary_key=True)
    loai = models.CharField(max_length=20, choices=states.Loai.choices)
    ma_order = models.ForeignKey(
        "orders.Order",
        models.PROTECT,
        db_column="ma_order",
        related_name="+",
        null=True,
        blank=True,
    )
    ma_chi_tiet = models.ForeignKey(
        "orders.ChiTietOrder",
        models.PROTECT,
        db_column="ma_chi_tiet",
        related_name="+",
        null=True,
        blank=True,
    )
    ma_hoa_don = models.ForeignKey(
        "billing.HoaDon",
        models.PROTECT,
        db_column="ma_hoa_don",
        related_name="+",
        null=True,
        blank=True,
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
    tien_giam_de_xuat = models.DecimalField(
        null=True, blank=True, max_digits=12, decimal_places=0
    )
    nguoi_yeu_cau = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="nguoi_yeu_cau", related_name="+"
    )
    nguoi_duyet = models.ForeignKey(
        "accounts.NhanVien",
        models.PROTECT,
        db_column="nguoi_duyet",
        related_name="+",
        null=True,
        blank=True,
    )
    ly_do = models.CharField(max_length=255)
    ly_do_quyet_dinh = models.CharField(null=True, blank=True, max_length=255)
    trang_thai = models.CharField(max_length=20, choices=states.YeuCauDuyet.choices)
    thoi_gian_yeu_cau = models.DateTimeField()
    thoi_gian_duyet = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "yeu_cau_duyet"
        constraints = [
            models.CheckConstraint(
                condition=Q(loai__in=states.Loai.values), name="yeu_cau_duyet_check_0"
            ),
            models.CheckConstraint(
                condition=Q(tien_giam_de_xuat__gt=0), name="yeu_cau_duyet_check_1"
            ),
            models.CheckConstraint(
                condition=Q(trang_thai__in=states.YeuCauDuyet.values),
                name="yeu_cau_duyet_check_2",
            ),
        ]
