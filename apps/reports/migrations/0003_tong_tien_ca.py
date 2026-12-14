from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("reports", "0002_hoan_khac_ca")]
    # Tối đa 10 chữ số mã hóa đơn AutoField, mỗi hóa đơn tối đa 12 chữ số.
    operations = [
        migrations.AlterField(
            "bienbanchotca", name, models.DecimalField(max_digits=22, decimal_places=0)
        )
        for name in ("tien_mat_he_thong", "tong_chuyen_khoan", "tong_giam_gia")
    ]
