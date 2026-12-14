from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("tables", "0003_ban_dang_su_dung")]

    operations = [
        migrations.AddField(
            model_name="khuvuc",
            name="dang_su_dung",
            field=models.BooleanField(default=True),
        ),
    ]
