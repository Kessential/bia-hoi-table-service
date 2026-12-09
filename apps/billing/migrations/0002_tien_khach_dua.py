from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("billing", "0001_initial")]
    operations = [
        migrations.AddField(
            "hoadon", "tien_khach_dua", models.PositiveBigIntegerField(null=True, blank=True)
        ),
    ]
