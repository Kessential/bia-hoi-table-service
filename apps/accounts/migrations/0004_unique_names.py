from django.db import migrations, models
from django.db.models.functions import Trim, Upper


def check_duplicates(apps, schema_editor):
    # Giữ khóa ghi đến khi tạo xong chỉ mục trong cùng giao dịch.
    with schema_editor.connection.cursor() as cursor:
        cursor.execute("LOCK TABLE nhan_vien IN SHARE MODE")
        cursor.execute("""
            SELECT array_agg(ma_nhan_vien ORDER BY ma_nhan_vien)
            FROM nhan_vien
            GROUP BY UPPER(TRIM(ten_dang_nhap))
            HAVING count(*) > 1
        """)
        groups = [row[0] for row in cursor.fetchall()]
    if groups:
        raise RuntimeError(
            f"Trùng tên trong nhan_vien, các nhóm ma_nhan_vien {groups}. "
            "Dừng nâng cấp để nhóm duyệt cách xử lý, giữ nguyên dữ liệu."
        )


class Migration(migrations.Migration):
    dependencies = [("accounts", "0003_append_only")]

    operations = [
        migrations.RunPython(check_duplicates, migrations.RunPython.noop),
        migrations.AddConstraint(
            model_name="nhanvien",
            constraint=models.UniqueConstraint(
                Upper(Trim("ten_dang_nhap")),
                name="nhan_vien_ten_ci_uniq",
                violation_error_message="Tên đăng nhập đã thuộc tài khoản khác. Chọn tên khác.",
            ),
        ),
    ]
