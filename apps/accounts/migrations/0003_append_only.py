from django.db import migrations


class Migration(migrations.Migration):
    dependencies = [("accounts", "0002_initial")]
    operations = [
        migrations.RunSQL(
            """
            CREATE FUNCTION protect_audit() RETURNS trigger LANGUAGE plpgsql AS $$
            BEGIN
                RAISE EXCEPTION 'Nhật ký chỉ cho phép ghi thêm';
            END;
            $$;
            CREATE TRIGGER audit_append_only BEFORE UPDATE OR DELETE
            ON nhat_ky_kiem_toan FOR EACH STATEMENT EXECUTE FUNCTION protect_audit();
            """,
            """
            DROP TRIGGER audit_append_only ON nhat_ky_kiem_toan;
            DROP FUNCTION protect_audit();
            """,
        ),
    ]
