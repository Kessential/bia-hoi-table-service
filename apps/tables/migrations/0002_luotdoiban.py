from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("tables", "0001_initial"), ("accounts", "0001_initial")]
    operations = [
        migrations.CreateModel(
            name="LuotDoiBan",
            fields=[
                ("ma_luot", models.UUIDField(primary_key=True, serialize=False)),
                ("nguoi_gui", models.ForeignKey(to="accounts.nhanvien", on_delete=models.PROTECT,
                                                db_column="nguoi_gui")),
                ("noi_dung", models.JSONField()),
            ],
            options={"db_table": "luot_doi_ban"},
        ),
    ]
