from django.db import migrations, models


def snapshot_existing(apps, schema_editor):
    # Hóa đơn cũ chỉ có tên thực đơn tại thời điểm nâng cấp.
    rows = apps.get_model("billing", "ChiTietHoaDon")
    lines = apps.get_model("orders", "ChiTietOrder")
    names = lines.objects.filter(pk=models.OuterRef("ma_chi_tiet_id"))
    rows.objects.using(schema_editor.connection.alias).filter(
        ma_hoa_don__thoi_gian_tt__isnull=False
    ).update(ten_mon_khi_thu=models.Subquery(names.values("ma_mon__ten_mon")))


class Migration(migrations.Migration):
    dependencies = [("billing", "0002_tien_khach_dua")]
    operations = [
        migrations.AddField(
            "chitiethoadon", "ten_mon_khi_thu",
            models.CharField(max_length=100, blank=True, default=""),
        ),
        migrations.RunPython(snapshot_existing, migrations.RunPython.noop),
    ]
