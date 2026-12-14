from django.db import models
from django.db.models import Q
from django.db.models.functions import Trim, Upper


class DanhMuc(models.Model):
    ma_danh_muc = models.AutoField(primary_key=True)
    ten_danh_muc = models.CharField(max_length=100)
    thu_tu_hien_thi = models.IntegerField()
    dang_ban = models.BooleanField()

    class Meta:
        db_table = "danh_muc"
        constraints = [
            models.CheckConstraint(
                condition=Q(thu_tu_hien_thi__gt=0), name="danh_muc_check_0"
            ),
        ]


class MonAn(models.Model):
    ma_mon = models.AutoField(primary_key=True)
    ma_danh_muc = models.ForeignKey(
        "menu.DanhMuc", models.PROTECT, db_column="ma_danh_muc", related_name="+"
    )
    ten_mon = models.CharField(max_length=100)
    don_vi_tinh = models.CharField(max_length=30)
    don_gia = models.DecimalField(max_digits=12, decimal_places=0)
    mo_ta = models.CharField(null=True, blank=True, max_length=255)
    dang_ban = models.BooleanField()
    het_mon = models.BooleanField()

    class Meta:
        db_table = "mon_an"
        constraints = [
            models.UniqueConstraint(
                "ma_danh_muc",
                Upper(Trim(models.Func(
                    "ten_mon", models.Value("[[:space:]]+"),
                    models.Value(" "), models.Value("g"), function="REGEXP_REPLACE",
                ))),
                name="mon_an_danh_muc_ten_ci_uniq",
                violation_error_message="Danh mục đã có món cùng tên.",
            ),
            models.CheckConstraint(condition=Q(don_gia__gt=0), name="mon_an_check_0"),
        ]
