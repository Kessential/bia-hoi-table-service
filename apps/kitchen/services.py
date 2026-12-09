import json
from copy import copy

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.services import record_event, require_role
from apps.approvals.models import YeuCauDuyet
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder, Order, TacVuDongMon
from apps.orders.events import notify

STEPS = {
    "start": ("BEP", "CHO", "DANG_LAM", "nguoi_bat_dau", "thoi_gian_bat_dau"),
    "finish": ("BEP", "DANG_LAM", "XONG", "nguoi_hoan_tat", "thoi_gian_hoan_tat"),
    "serve": ("PHUC_VU", "XONG", "DA_PHUC_VU", "nguoi_giao", "thoi_gian_giao"),
}


def cancel_quantity(line, quantity, reason):
    result = {"original": line.so_luong, "cancelled": quantity, "line": line.pk}
    if quantity < line.so_luong:
        remainder = copy(line)
        remainder.pk = None
        remainder.so_luong -= quantity
        remainder.save(force_insert=True)
        result["remaining_line"] = remainder.pk
    line.so_luong = quantity
    line.trang_thai = "DA_HUY"
    line.ly_do_huy = reason
    line.save(update_fields=["so_luong", "trang_thai", "ly_do_huy"])
    return result


def operation_result(op):
    result = json.loads(op.ket_qua)
    result.update(state=op.ma_chi_tiet.trang_thai, replacement=op.ma_dong_thay_the_id)
    if op.ma_yeu_cau_id:
        req = op.ma_yeu_cau
        result.update(approval=req.pk, decision=req.trang_thai, reason=req.ly_do_quyet_dinh)
    return result


@transaction.atomic
def operate(actor, order_id, line_id, token, data):
    action = data["action"]
    step = STEPS.get(action)
    role = "BEP" if action == "shortage" else step[0] if step else "PHUC_VU"
    actor = require_role(actor, role)
    order = Order.objects.select_for_update().get(pk=order_id)
    payload = json.dumps(data, sort_keys=True)
    previous = TacVuDongMon.objects.filter(pk=token).first()
    if previous:
        if (previous.ma_order_id, previous.ma_chi_tiet_id, previous.nguoi_gui_id,
                previous.noi_dung) != (order.pk, line_id, actor.pk, payload):
            raise ValidationError("Mã thao tác đã dùng cho nội dung khác.")
        return operation_result(previous)
    if order.trang_thai != "DANG_MO":
        raise ValidationError("Order đã đóng.")
    replacement = data.get("dish") if action == "exchange" else None
    dish_id = ChiTietOrder.objects.values_list("ma_mon_id", flat=True).get(pk=line_id, ma_order=order)
    # Khóa món trước dòng, cùng thứ tự với UC14, kể cả khi UC06 sắp tách dòng Chờ.
    dishes = {dish.pk: dish for dish in MonAn.objects.select_for_update(of=("self",), no_key=True)
              .select_related("ma_danh_muc").filter(pk__in=[dish_id, replacement]).order_by("pk")}
    if replacement:
        dish = dishes.get(replacement)
        if not dish or dish.het_mon or not dish.dang_ban or not dish.ma_danh_muc.dang_ban:
            raise ValidationError("Món thay thế đã hết hoặc ngừng bán.")
    line = ChiTietOrder.objects.select_for_update().get(pk=line_id, ma_order=order)
    if line.trang_thai != data["expected"] or line.so_luong != data["original"]:
        raise ValidationError(f"Dòng món hiện {line.get_trang_thai_display()}, số lượng {line.so_luong}. Kiểm tra lại.")
    req = None
    result = {}
    if action == "shortage":
        if line.trang_thai != "DANG_LAM" or not data["reason"].strip():
            raise ValidationError("Chỉ báo thiếu cho món Đang làm và phải ghi lý do.")
        record_event(actor, "BAO_THIEU", "chi_tiet_order", line.pk, data["reason"])
    elif step:
        if line.trang_thai != step[1]:
            raise ValidationError("Sai trạng thái chuyển món.")
        line.trang_thai = step[2]
        setattr(line, step[3], actor)
        now = timezone.now()
        setattr(line, step[4], now)
        result["time"] = now.isoformat()
        line.save(update_fields=["trang_thai", step[3], step[4]])
    else:
        quantity, reason = data["quantity"], data["reason"]
        if not reason.strip() or quantity is None or not 1 <= quantity <= line.so_luong:
            raise ValidationError("Kiểm tra lý do và số lượng.")
        if action == "free":
            if line.trang_thai not in ("XONG", "DA_PHUC_VU") or quantity != line.so_luong:
                raise ValidationError("Chỉ đề nghị miễn phí cả dòng Xong hoặc Đã phục vụ.")
            kind = "MIEN_PHI"
        elif action in ("cancel", "exchange") and line.trang_thai in ("CHO", "DANG_LAM"):
            if action == "exchange" and not replacement:
                raise ValidationError("Chọn món dự kiến thay thế.")
            kind = "HUY_MON"
        else:
            raise ValidationError("Dòng món không đủ điều kiện hủy.")
        if line.trang_thai == "CHO":
            result = cancel_quantity(line, quantity, reason)
            record_event(actor, "HUY", "chi_tiet_order", line.pk, reason)
        else:
            req = YeuCauDuyet.objects.filter(ma_chi_tiet=line, loai=kind, trang_thai="CHO_DUYET").first()
            if req:
                result["duplicate"] = True
            else:
                req = YeuCauDuyet.objects.create(
                    loai=kind, ma_order=order, ma_chi_tiet=line, nguoi_yeu_cau=actor,
                    ly_do=reason, trang_thai="CHO_DUYET", thoi_gian_yeu_cau=timezone.now())
    result["recorded_state"] = line.trang_thai
    try:
        with transaction.atomic():
            op = TacVuDongMon.objects.create(
                pk=token, ma_order=order, ma_chi_tiet=line, nguoi_gui=actor,
                noi_dung=payload, ket_qua=json.dumps(result), ma_yeu_cau=req)
    except IntegrityError:
        if TacVuDongMon.objects.filter(pk=token).exists():
            raise ValidationError("Mã thao tác đã dùng cho nội dung khác.")
        raise
    notify(order.pk)
    return operation_result(op)


@transaction.atomic
def stock(actor, dish_id, sold_out, reason):
    actor = require_role(actor, "BEP")
    dish = MonAn.objects.select_for_update(no_key=True).get(pk=dish_id)
    if dish.het_mon == sold_out:
        return
    if sold_out and not reason.strip():
        raise ValidationError("Nhập lý do báo hết.")
    dish.het_mon = sold_out
    dish.save(update_fields=["het_mon"])
    if sold_out:
        lines = ChiTietOrder.objects.select_for_update(of=("self",)).filter(
            ma_mon=dish, ma_order__trang_thai="DANG_MO",
            trang_thai__in=["CHO", "DANG_LAM"]).order_by("pk")
        for line in lines:
            if line.trang_thai == "CHO":
                line.trang_thai = "HET_MON"
                line.save(update_fields=["trang_thai"])
            else:
                record_event(actor, "BAO_THIEU", "chi_tiet_order", line.pk, reason)
    record_event(actor, "BAO_HET" if sold_out else "MO_LAI", "mon_an", dish.pk, reason)
    notify()
