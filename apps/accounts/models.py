from django.contrib.auth.base_user import AbstractBaseUser, BaseUserManager
from django.db import models
from django.db.models import Q
from django.db.models.functions import Trim, Upper

from apps import states


class VaiTro(models.Model):
    ma_vai_tro = models.CharField(
        max_length=10, primary_key=True, choices=states.MaVaiTro.choices
    )
    ten_vai_tro = models.CharField(max_length=50)

    class Meta:
        db_table = "vai_tro"
        constraints = [
            models.CheckConstraint(
                condition=Q(ma_vai_tro__in=states.MaVaiTro.values),
                name="vai_tro_check_0",
            ),
        ]


class NhanVien(AbstractBaseUser):
    ma_nhan_vien = models.AutoField(primary_key=True)
    ma_vai_tro = models.ForeignKey(
        "accounts.VaiTro", models.PROTECT, db_column="ma_vai_tro", related_name="+"
    )
    ho_ten = models.CharField(max_length=100)
    so_dien_thoai = models.CharField(null=True, blank=True, max_length=15)
    ten_dang_nhap = models.CharField(max_length=50, unique=True)
    password = models.CharField(max_length=255, db_column="mat_khau_bam")
    trang_thai = models.CharField(max_length=20, choices=states.NhanVien.choices)
    so_lan_sai = models.IntegerField(default=0)
    khoa_den = models.DateTimeField(null=True, blank=True)
    last_login = None
    objects = BaseUserManager()
    USERNAME_FIELD = "ten_dang_nhap"

    @property
    def is_active(self):
        return self.trang_thai == states.NhanVien.HOAT_DONG

    class Meta:
        db_table = "nhan_vien"
        constraints = [
            models.UniqueConstraint(
                Upper(Trim("ten_dang_nhap")),
                name="nhan_vien_ten_ci_uniq",
                violation_error_message="Tên đăng nhập đã thuộc tài khoản khác. Chọn tên khác.",
            ),
            models.CheckConstraint(
                condition=Q(so_lan_sai__range=(0, 4), khoa_den__isnull=True)
                | Q(so_lan_sai=5, khoa_den__isnull=False),
                name="nhan_vien_check_0",
            ),
            models.CheckConstraint(
                condition=Q(trang_thai__in=states.NhanVien.values),
                name="nhan_vien_check_1",
            ),
        ]


class NhatKyKiemToan(models.Model):
    ma_nhat_ky = models.BigAutoField(primary_key=True)
    nguoi_thuc_hien = models.ForeignKey(
        "accounts.NhanVien",
        models.PROTECT,
        db_column="nguoi_thuc_hien",
        related_name="+",
    )
    thoi_diem = models.DateTimeField(auto_now_add=True, db_index=True)
    thao_tac = models.CharField(max_length=40)
    loai_doi_tuong = models.CharField(max_length=30)
    ma_doi_tuong = models.CharField(max_length=50)
    ma_yeu_cau = models.ForeignKey(
        "approvals.YeuCauDuyet",
        models.PROTECT,
        db_column="ma_yeu_cau",
        related_name="+",
        null=True,
        blank=True,
    )
    ly_do = models.CharField(null=True, blank=True, max_length=255)

    class Meta:
        db_table = "nhat_ky_kiem_toan"
        indexes = [models.Index(fields=["loai_doi_tuong", "ma_doi_tuong"])]
        constraints = [
            models.CheckConstraint(
                condition=~Q(thao_tac__in=["DUYET", "TU_CHOI", "HUY"])
                | Q(ly_do__isnull=False, ly_do__regex=r"\S"),
                name="nhat_ky_kiem_toan_check_0",
            ),
        ]
