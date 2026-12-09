"""TC-NFR06. Chạy qua manage.py shell trên DB thử p7_fault đã seed, B05/B06 trống."""

from unittest.mock import patch
from uuid import uuid4

from django.db import DatabaseError, connection

from apps.accounts.models import NhanVien
from apps.billing import services as billing
from apps.billing.models import HoaDon
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder, Order
from apps.orders.services import open_table, send_items
from apps.tables.models import Ban
from apps.tables.services import change_tables


def interrupt_connection(*args):
    connection.connection.close()
    raise DatabaseError("P7 ngắt kết nối tại bước ghi nhật ký")


def run_interrupted(audit_path, operation):
    with patch(audit_path, side_effect=interrupt_connection) as interrupted:
        try:
            operation()
        except DatabaseError:
            interrupted.assert_called_once()
        else:
            raise AssertionError("Giao dịch phải thất bại khi mất kết nối")
        finally:
            connection.close()


if connection.settings_dict["NAME"] != "p7_fault":
    raise RuntimeError("Ca ngắt kết nối yêu cầu DB riêng p7_fault")

waiter = NhanVien.objects.get(ma_vai_tro_id="PHUC_VU")
cashier = NhanVien.objects.get(ma_vai_tro_id="THU_NGAN")
main = open_table(waiter, "B05", 2)
sub = open_table(waiter, "B06", 2)
token = uuid4()


def merge():
    change_tables(waiter, "merge", "B05", main.pk, [("B06", sub.pk)], token)


run_interrupted("apps.tables.services.record_event", merge)
assert Order.objects.filter(pk__in=[main.pk, sub.pk], trang_thai="DANG_MO").count() == 2
assert Ban.objects.get(pk="B06").trang_thai == "CO_KHACH"
merge()

dish = MonAn.objects.get(ten_mon="Đậu chiên")
result = send_items(waiter, main.pk, str(uuid4()), [(dish.pk, "NFR06", 1)])
ChiTietOrder.objects.filter(pk=result["lines"][0]).update(trang_thai="DA_PHUC_VU")
billing.queue(waiter, main.pk)
bill = billing.draft(cashier, main.pk)
assert bill.tong_tien == 45360


def pay():
    billing.pay(cashier, bill.pk, "TIEN_MAT", 50000, 0)


run_interrupted("apps.billing.services.record_event", pay)
bill.refresh_from_db()
assert bill.trang_thai == "TAM_TINH"
assert Ban.objects.get(pk="B06").trang_thai == "DA_GOP"

pay()
pay()
bill.refresh_from_db()
assert bill.tien_mat == 45360
assert HoaDon.objects.filter(ma_order=main, trang_thai="DA_THANH_TOAN").count() == 1
assert Ban.objects.filter(pk__in=["B05", "B06"], trang_thai="DANG_DON").count() == 2
print("2/2 lần ngắt kết nối đã rollback, thử lại gộp/thu thành công, 1 hóa đơn, sai số 0 đồng.")
