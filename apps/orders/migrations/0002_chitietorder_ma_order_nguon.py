from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("orders", "0001_initial")]
    operations = [
        migrations.AddField(
            model_name="chitietorder", name="ma_order_nguon",
            field=models.ForeignKey(to="orders.order", on_delete=models.PROTECT,
                                    db_column="ma_order_nguon", related_name="+",
                                    null=True, blank=True),
        ),
    ]
