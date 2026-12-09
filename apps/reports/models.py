from django.db import models
from django.db.models import Q


class BienBanChotCa(models.Model):
    ma_bien_ban = models.AutoField(primary_key=True)
    bat_dau_ca = models.DateTimeField()
    ket_thuc_ca = models.DateTimeField()
    thu_ngan = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="thu_ngan", related_name="+"
    )
    quan_ly = models.ForeignKey(
        "accounts.NhanVien", models.PROTECT, db_column="quan_ly", related_name="+"
    )
    thoi_diem_chot = models.DateTimeField()
    quy_dau_ca = models.DecimalField(max_digits=12, decimal_places=0)
    tien_mat_he_thong = models.DecimalField(max_digits=12, decimal_places=0)
    tong_chuyen_khoan = models.DecimalField(max_digits=12, decimal_places=0)
    tong_giam_gia = models.DecimalField(max_digits=12, decimal_places=0)
    so_hoa_don_da_thu = models.IntegerField()
    tien_mat_thuc_dem = models.DecimalField(max_digits=12, decimal_places=0)
    hoan_tien_mat = models.PositiveBigIntegerField(default=0)
    hoan_chuyen_khoan = models.PositiveBigIntegerField(default=0)
    hoan_giam_gia = models.PositiveBigIntegerField(default=0)
    chenh_lech = models.DecimalField(max_digits=12, decimal_places=0)
    ghi_chu = models.CharField(null=True, blank=True, max_length=255)

    class Meta:
        db_table = "bien_ban_chot_ca"
        constraints = [
            models.CheckConstraint(
                condition=Q(ket_thuc_ca__gt=models.F("bat_dau_ca")),
                name="bien_ban_chot_ca_check_0",
            ),
            models.CheckConstraint(
                condition=Q(quy_dau_ca__gte=0), name="bien_ban_chot_ca_check_1"
            ),
            models.CheckConstraint(
                condition=Q(tien_mat_he_thong__gte=0), name="bien_ban_chot_ca_check_2"
            ),
            models.CheckConstraint(
                condition=Q(tong_chuyen_khoan__gte=0), name="bien_ban_chot_ca_check_3"
            ),
            models.CheckConstraint(
                condition=Q(tong_giam_gia__gte=0), name="bien_ban_chot_ca_check_4"
            ),
            models.CheckConstraint(
                condition=Q(so_hoa_don_da_thu__gte=0), name="bien_ban_chot_ca_check_5"
            ),
            models.CheckConstraint(
                condition=Q(tien_mat_thuc_dem__gte=0), name="bien_ban_chot_ca_check_6"
            ),
            models.UniqueConstraint(
                fields=["bat_dau_ca", "ket_thuc_ca", "thu_ngan"], name="unique_shift"
            ),
        ]


class HoaDonHuyTrongCa(models.Model):
    ma_bien_ban = models.ForeignKey(
        "reports.BienBanChotCa",
        models.PROTECT,
        db_column="ma_bien_ban",
        related_name="+",
    )
    ma_hoa_don = models.ForeignKey(
        "billing.HoaDon", models.PROTECT, db_column="ma_hoa_don", related_name="+"
    )
    pk = models.CompositePrimaryKey("ma_bien_ban", "ma_hoa_don")

    class Meta:
        db_table = "hoa_don_huy_trong_ca"
