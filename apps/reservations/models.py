from django.db import models
from django.db.models import Q

from apps import states


class PhieuDat(models.Model):
    ma_phieu = models.CharField(max_length=20, primary_key=True)
    ma_ban = models.ForeignKey(
        "tables.Ban", models.PROTECT, db_column="ma_ban", related_name="+"
    )
    ten_khach = models.CharField(max_length=100)
    so_dien_thoai = models.CharField(max_length=15)
    ngay_gio_den = models.DateTimeField()
    so_nguoi = models.IntegerField()
    khu_vuc_mong_muon = models.CharField(null=True, blank=True, max_length=100)
    ghi_chu = models.CharField(null=True, blank=True, max_length=255)
    trang_thai = models.CharField(max_length=20, choices=states.PhieuDat.choices)
    nguoi_lap = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="nguoi_lap", related_name="+"
    )
    thoi_gian_lap = models.DateTimeField()
    thoi_diem_den_thuc_te = models.DateTimeField(null=True, blank=True)

    class Meta:
        db_table = "phieu_dat"
        indexes = [models.Index(fields=["ma_ban", "ngay_gio_den"])]
        constraints = [
            models.CheckConstraint(
                condition=Q(so_nguoi__gt=0), name="phieu_dat_check_0"
            ),
            models.CheckConstraint(
                condition=Q(trang_thai__in=states.PhieuDat.values),
                name="phieu_dat_check_1",
            ),
        ]
