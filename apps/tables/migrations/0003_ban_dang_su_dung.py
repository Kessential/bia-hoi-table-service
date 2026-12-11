# UC27: ngừng sử dụng bàn và vị trí theo lưới (Khánh chốt 11/12/2026).
# Bàn hiện có nhận dang_su_dung = True; vi_tri_x/vi_tri_y đang để trống nên không vướng ràng buộc ô.

from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('tables', '0002_luotdoiban'),
    ]

    operations = [
        migrations.AddField(
            model_name='ban',
            name='dang_su_dung',
            field=models.BooleanField(default=True),
        ),
        migrations.AddConstraint(
            model_name='ban',
            constraint=models.UniqueConstraint(fields=('ma_khu_vuc', 'vi_tri_x', 'vi_tri_y'), name='ban_unique_o'),
        ),
    ]
