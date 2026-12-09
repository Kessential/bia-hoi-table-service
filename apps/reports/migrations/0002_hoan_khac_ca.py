from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("reports", "0001_initial")]
    operations = [
        migrations.AddField("bienbanchotca", name, models.PositiveBigIntegerField(default=0))
        for name in ("hoan_tien_mat", "hoan_chuyen_khoan", "hoan_giam_gia")
    ]
