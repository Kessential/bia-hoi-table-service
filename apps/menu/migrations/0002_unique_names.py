from django.db import migrations, models
from django.db.models.functions import Trim, Upper


def check_duplicates(apps, schema_editor):
    # Giữ khóa ghi đến khi tạo xong chỉ mục trong cùng giao dịch.
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE mon_an IN SHARE MODE")
        cursor.execute("""
            SELECT array_agg(ma_mon ORDER BY ma_mon)
            FROM mon_an
            GROUP BY ma_danh_muc, UPPER(TRIM(REGEXP_REPLACE(ten_mon, '[[:space:]]+', ' ', 'g')))
            HAVING count(*) > 1
        """)
        groups = [row[0] for row in cursor.fetchall()]
    if groups:
        raise RuntimeError(
            f"Trùng tên trong mon_an, các nhóm ma_mon {groups}. "
            "Dừng nâng cấp để nhóm duyệt cách xử lý, giữ nguyên dữ liệu."
        )


class Migration(migrations.Migration):
    dependencies = [("menu", "0001_initial")]

    operations = [
        migrations.RunPython(check_duplicates, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="monan",
            constraint=models.UniqueConstraint(
                "ma_danh_muc",
                Upper(Trim(models.Func(
                    "ten_mon", models.Value("[[:space:]]+"),
                    models.Value(" "), models.Value("g"), function="REGEXP_REPLACE",
                ))),
                name="mon_an_danh_muc_ten_ci_uniq",
                violation_error_message="Danh mục đã có món cùng tên.",
            ),
        ),
    ]
