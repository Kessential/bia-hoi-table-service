import json

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.accounts.services import record_event, require_role
from apps.kitchen.services import cancel_quantity
from apps.orders.events import notify
from apps.orders.models import ChiTietOrder, Order, TacVuDongMon
from .models import YeuCauDuyet


@transaction.atomic
def decide(actor, request_id, approve, reason):
    actor = require_role(actor, "QUAN_LY")
    requests = YeuCauDuyet.objects.filter(loai__in=["HUY_MON", "MIEN_PHI"])
    order_id = requests.values_list("ma_order_id", flat=True).get(pk=request_id)
    order = Order.objects.select_for_update().get(pk=order_id)
    req = requests.select_for_update().get(pk=request_id)
    if req.ma_order_id != order.pk:
        raise ValidationError("Order vừa gộp bàn. Tải lại yêu cầu trước khi quyết định.")
    if req.trang_thai != "CHO_DUYET":
        return req
    if not reason.strip():
        raise ValidationError("Nhập lý do quyết định.")
    if approve:
        apply_line_decision(order, req, actor, reason)
    req.trang_thai = "DA_DUYET" if approve else "TU_CHOI"
    req.nguoi_duyet = actor
    req.thoi_gian_duyet = timezone.now()
    req.ly_do_quyet_dinh = reason
    req.save(update_fields=["trang_thai", "nguoi_duyet", "thoi_gian_duyet", "ly_do_quyet_dinh"])
    record_event(actor, "DUYET" if approve else "TU_CHOI", "yeu_cau_duyet",
                 req.pk, reason, req)
    notify(order.pk)
    return req


def apply_line_decision(order, req, actor, reason):
    line = ChiTietOrder.objects.select_for_update().get(pk=req.ma_chi_tiet_id)
    op = next((op for op in TacVuDongMon.objects.filter(ma_yeu_cau=req)
               if not json.loads(op.ket_qua).get("duplicate")), None)
    if op is None:
        raise ValidationError("Thiếu thao tác gốc để đối chiếu yêu cầu.")
    data = json.loads(op.noi_dung)
    if (order.trang_thai != "DANG_MO" or line.ma_order_id != order.pk
            or line.so_luong != data["original"]):
        raise ValidationError("Order hoặc số lượng đã thay đổi. Có thể từ chối kèm lý do.")
    if req.loai == "HUY_MON" and line.trang_thai == "DANG_LAM":
        result = json.loads(op.ket_qua)
        result.update(cancel_quantity(line, data["quantity"], req.ly_do))
        op.ket_qua = json.dumps(result)
        op.save(update_fields=["ket_qua"])
        record_event(actor, "HUY", "chi_tiet_order", line.pk, reason, req)
    elif req.loai == "MIEN_PHI" and line.trang_thai in ("XONG", "DA_PHUC_VU"):
        line.trang_thai = "MIEN_PHI"
        line.save(update_fields=["trang_thai"])
    else:
        raise ValidationError("Trạng thái hiện tại không cho phép duyệt. Có thể từ chối kèm lý do.")
