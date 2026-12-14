"""UC26 Quản lý thực đơn: mọi thao tác chạy trong giao dịch và ghi nhật ký (BR14)."""

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import Max

from apps.accounts.services import record_event, require_role
from apps.billing.templatetags.billing_ui import vnd
from apps.orders.models import ChiTietOrder
from apps.states import MaVaiTro

from .models import DanhMuc, MonAn


def dish_code(pk):
    return f"MN{pk:02d}"


def delete_block(dish):
    """Lý do bằng lời khi không xóa được món; chuỗi rỗng nếu món chưa từng được gọi."""
    lines = ChiTietOrder.objects.filter(ma_mon=dish)
    open_tables = sorted(set(lines.filter(ma_order__trang_thai="DANG_MO")
                             .values_list("ma_order__ma_ban_id", flat=True)))
    return deletion_reason(open_tables, lines.values("ma_order").distinct().count())


def deletion_reason(open_tables, orders):
    if open_tables:
        return (f"Không xóa được vì món đang có trong order mở của {', '.join(open_tables)}. "
                "Ngừng bán để chặn các lượt gọi sau.")
    if orders:
        return (f"Không xóa được vì món đã có trong {orders} order trước đây, cần giữ cho hóa đơn. "
                "Ngừng bán để ẩn khỏi thực đơn gọi món.")
    return ""


@transaction.atomic
def save_dish(actor, form):
    """Thêm hoặc sửa món. Giá mới chỉ áp cho lượt gọi sau vì ChiTietOrder.don_gia đã lưu giá lúc gọi."""
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    dish = form.instance
    old = None
    if dish.pk:
        # Khóa FOR UPDATE xung đột với khóa FOR NO KEY UPDATE của gửi món, nên giá không đổi giữa lượt gửi.
        old = MonAn.objects.select_for_update().get(pk=dish.pk)
        dish.dang_ban, dish.het_mon = old.dang_ban, old.het_mon
    else:
        dish.dang_ban, dish.het_mon = True, False
    try:
        dish.save()
    except IntegrityError as exc:
        if exc.__cause__.diag.constraint_name != "mon_an_danh_muc_ten_ci_uniq":
            raise
        raise ValidationError(
            f"Danh mục {dish.ma_danh_muc.ten_danh_muc} đã có món “{dish.ten_mon}”."
        ) from None
    if old:
        record_event(actor, "SUA_MON", "mon_an", dish.pk)
        if old.don_gia != dish.don_gia:
            record_event(actor, "DOI_GIA", "mon_an", dish.pk, f"{vnd(old.don_gia)} → {vnd(dish.don_gia)} đ")
    else:
        record_event(actor, "THEM_MON", "mon_an", dish.pk)
    return dish


@transaction.atomic
def toggle_dish(actor, pk):
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    dish = MonAn.objects.select_for_update().get(pk=pk)
    dish.dang_ban = not dish.dang_ban
    dish.save(update_fields=["dang_ban"])
    record_event(actor, "BAN_LAI" if dish.dang_ban else "NGUNG_BAN", "mon_an", dish.pk)
    return dish


@transaction.atomic
def delete_dish(actor, pk):
    """Chỉ xóa món chưa từng được gọi; món đã có trong order chỉ được ngừng bán (UC26 2a)."""
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    dish = MonAn.objects.select_for_update().get(pk=pk)
    reason = delete_block(dish)
    if reason:
        raise ValidationError(reason)
    name = dish.ten_mon
    dish.delete()
    record_event(actor, "XOA_MON", "mon_an", pk, name)
    return name


@transaction.atomic
def save_category(actor, form):
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    category = form.instance
    if category.pk:
        DanhMuc.objects.select_for_update().get(pk=category.pk)
        category.save(update_fields=["ten_danh_muc"])
        record_event(actor, "SUA_DANH_MUC", "danh_muc", category.pk)
    else:
        # Khóa toàn bộ danh mục để thứ tự mới không trùng khi hai quản lý cùng thêm.
        list(DanhMuc.objects.select_for_update().order_by("pk"))
        top = DanhMuc.objects.aggregate(v=Max("thu_tu_hien_thi"))["v"] or 0
        category.thu_tu_hien_thi, category.dang_ban = top + 1, True
        category.save()
        record_event(actor, "THEM_DANH_MUC", "danh_muc", category.pk)
    return category


@transaction.atomic
def set_category_visible(actor, pk, visible):
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    category = DanhMuc.objects.select_for_update().get(pk=pk)
    if category.dang_ban != visible:
        category.dang_ban = visible
        category.save(update_fields=["dang_ban"])
        record_event(actor, "HIEN_DANH_MUC" if visible else "AN_DANH_MUC", "danh_muc", pk)
    return category


@transaction.atomic
def move_category(actor, pk, step):
    """Đổi chỗ danh mục với danh mục liền trước (step = -1) hoặc liền sau (step = 1), đánh số lại 1..n."""
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    list(DanhMuc.objects.select_for_update().order_by("pk"))
    ordered = list(DanhMuc.objects.order_by("thu_tu_hien_thi", "pk"))
    index = next(i for i, each in enumerate(ordered) if each.pk == pk)
    other = index + step
    if not 0 <= other < len(ordered):
        raise ValidationError("Danh mục đã ở đầu hoặc cuối danh sách.")
    ordered[index], ordered[other] = ordered[other], ordered[index]
    for position, each in enumerate(ordered, 1):
        if each.thu_tu_hien_thi != position:
            each.thu_tu_hien_thi = position
            each.save(update_fields=["thu_tu_hien_thi"])
    record_event(actor, "DOI_THU_TU", "danh_muc", pk, "lên" if step < 0 else "xuống")
