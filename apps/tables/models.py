from django.db import models
from django.db.models import Q

from apps import states


class KhuVuc(models.Model):
    ma_khu_vuc = models.AutoField(primary_key=True)
    ten_khu_vuc = models.CharField(max_length=100)
    mo_ta = models.CharField(null=True, blank=True, max_length=255)
    dang_su_dung = models.BooleanField(default=True)

    class Meta:
        db_table = "khu_vuc"


class Ban(models.Model):
    ma_ban = models.CharField(max_length=10, primary_key=True)
    ma_khu_vuc = models.ForeignKey(
        "tables.KhuVuc", models.PROTECT, db_column="ma_khu_vuc", related_name="+"
    )
    so_cho = models.IntegerField()
    vi_tri_x = models.IntegerField(null=True, blank=True)
    vi_tri_y = models.IntegerField(null=True, blank=True)
    trang_thai = models.CharField(max_length=20, choices=states.Ban.choices)
    ma_ban_chinh = models.ForeignKey(
        "tables.Ban",
        models.PROTECT,
        db_column="ma_ban_chinh",
        related_name="+",
        null=True,
        blank=True,
    )
    # Ngừng sử dụng (UC27) chỉ ẩn bàn khỏi phục vụ và đặt bàn; trạng thái phục vụ giữ nguyên.
    dang_su_dung = models.BooleanField(default=True)

    @classmethod
    def in_service(cls):
        return cls.objects.filter(dang_su_dung=True, ma_khu_vuc__dang_su_dung=True)

    class Meta:
        db_table = "ban"
        constraints = [
            # Vị trí theo lưới: vi_tri_x là cột, vi_tri_y là hàng; mỗi ô trong một khu chỉ một bàn.
            models.UniqueConstraint(
                fields=["ma_khu_vuc", "vi_tri_x", "vi_tri_y"], name="ban_unique_o"
            ),
            models.CheckConstraint(
                condition=(
                    Q(trang_thai="DA_GOP", ma_ban_chinh__isnull=False)
                    | (~Q(trang_thai="DA_GOP") & Q(ma_ban_chinh__isnull=True))
                )
                & ~Q(ma_ban_chinh=models.F("pk")),
                name="ban_check_0",
            ),
            models.CheckConstraint(condition=Q(so_cho__gt=0), name="ban_check_1"),
            models.CheckConstraint(
                condition=Q(trang_thai__in=states.Ban.values), name="ban_check_2"
            ),
        ]


class LuotDoiBan(models.Model):
    ma_luot = models.UUIDField(primary_key=True)
    nguoi_gui = models.ForeignKey("accounts.NhanVien", models.PROTECT, db_column="nguoi_gui")
    noi_dung = models.JSONField()

    class Meta:
        db_table = "luot_doi_ban"
