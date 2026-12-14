import json

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from uuid import uuid4

from apps.kitchen.forms import Operation
from apps.kitchen.services import operate
from apps.kitchen.views import board_context
from apps.accounts.services import require_role
from apps.approvals.models import YeuCauDuyet
from apps.menu.models import MonAn
from apps.reservations.models import PhieuDat
from apps.reservations.services import HOLD
from django.utils import timezone
from apps.states import Ban as State, MaVaiTro
from apps.tables.models import Ban, KhuVuc
from .forms import Batch, Opening
from .models import ChiTietOrder, Order
from .services import open_table, send_items


# Thứ tự chú giải trên MH10 theo canvas đã chốt.
FLOOR_LEGEND = [State.TRONG, State.DA_DAT, State.CO_KHACH, State.CHO_THANH_TOAN, State.DA_GOP, State.DANG_DON]


def floor_locks(table):
    """Thao tác phục vụ đang khóa trên MH10, mỗi thao tác kèm lý do bằng lời."""
    if table.trang_thai == State.TRONG:
        return [("Gọi món", "Mở bàn trước"), ("Yêu cầu thanh toán", "Bàn chưa có order")]
    if table.trang_thai == State.DA_DAT:
        locks = [] if table.ticket else [("Mở bàn", "Chờ lễ tân check-in khách đặt")]
        return locks + [("Gọi món", "Mở bàn trước")]
    if table.trang_thai == State.CO_KHACH:
        locks = [("Mở bàn", "Bàn đang có khách"), ("Báo đã dọn xong", "Bàn chưa thanh toán")]
        if table.group_head:
            locks.append(("Chuyển bàn", "Bàn chính của nhóm gộp không chuyển riêng"))
        return locks
    if table.trang_thai == State.CHO_THANH_TOAN:
        return [("Gọi thêm món", "Thu ngân cần chọn Quay lại phục vụ"),
                ("Chuyển hoặc gộp bàn", "Bàn đang chờ thu")]
    if table.trang_thai == State.DA_GOP:
        return [("Gọi món riêng", f"Gọi trên bàn chính {table.ma_ban_chinh_id}"),
                ("Mở bàn", "Bàn thuộc nhóm gộp")]
    if table.trang_thai == State.DANG_DON:
        return [("Mở bàn", "Bàn đang được dọn")]
    return []


@login_required
def floor(request, error="", status=200):
    actor = require_role(request.user, MaVaiTro.LE_TAN, MaVaiTro.PHUC_VU)
    # Bàn ngừng sử dụng (UC27) không hiện trên sơ đồ phục vụ.
    tables = Ban.in_service().select_related("ma_khu_vuc").order_by("ma_khu_vuc", "pk")
    areas = list(KhuVuc.objects.filter(dang_su_dung=True).order_by("pk"))
    area = request.GET.get("area", "")
    if area and not any(item.ten_khu_vuc == area for item in areas):
        area = ""
    if area:
        tables = tables.filter(ma_khu_vuc__ten_khu_vuc=area)
    open_orders = {order.ma_ban_id: order for order in Order.objects.filter(trang_thai="DANG_MO")}
    orders = {table_id: order.pk for table_id, order in open_orders.items()}
    with_lines = set(ChiTietOrder.objects.filter(ma_order_id__in=orders.values())
                     .values_list("ma_order_id", flat=True).distinct())
    ready = dict(ChiTietOrder.objects.filter(ma_order_id__in=orders.values(), trang_thai="XONG")
                 .values_list("ma_order_id").annotate(Count("pk")))
    unavailable = ChiTietOrder.objects.filter(
        ma_order_id__in=orders.values(), trang_thai="HET_MON"
    ).select_related("ma_mon", "ma_order").order_by("pk") if actor.ma_vai_tro_id == MaVaiTro.PHUC_VU else []
    used = Order.objects.exclude(ma_phieu=None).values("ma_phieu")
    active = PhieuDat.objects.filter(
        trang_thai__in=["DA_XAC_NHAN", "DA_CHECK_IN"], ngay_gio_den__lte=timezone.now() + HOLD,
    ).exclude(pk__in=used).order_by("ngay_gio_den", "pk")
    held = {}
    for ticket in active:
        if ticket.ma_ban_id not in held or ticket.trang_thai == "DA_CHECK_IN":
            held[ticket.ma_ban_id] = ticket
    latest = {}
    if actor.ma_vai_tro_id == "PHUC_VU":
        history = YeuCauDuyet.objects.filter(nguoi_yeu_cau=actor,
            ma_order_id__in=orders.values(), loai__in=["DONG_KHONG_THU_TIEN","BO_VE"]).select_related("ma_order").order_by("-pk")
        for req in history:
            latest.setdefault(req.ma_order.ma_ban_id,req)
    counts = dict.fromkeys(State.values, 0)
    members = {}
    capacity = {}
    for member, head, seats in Ban.objects.exclude(ma_ban_chinh=None).order_by("pk").values_list("pk", "ma_ban_chinh_id", "so_cho"):
        capacity[head] = capacity.get(head, 0) + seats
        members.setdefault(head, []).append(member)
    heads = set(members)
    now = timezone.now()
    for table in tables:
        table.group_head = table.pk in heads
        table.capacity = table.so_cho + capacity.get(table.pk, 0)
        table.members = members.get(table.pk, [])
        table.order = open_orders.get(table.pk)
        table.minutes = int((now - table.order.thoi_gian_mo).total_seconds() // 60) if table.order else None
        table.held = held.get(table.pk)
        table.ticket = table.held if table.held and table.held.trang_thai == "DA_CHECK_IN" else None
        table.order_id = orders.get(table.pk)
        table.has_lines = table.order_id in with_lines
        table.close_request = latest.get(table.pk)
        table.ready = ready.get(table.order_id, 0)
        table.can_open = table.trang_thai == State.TRONG or (
            table.trang_thai == State.DA_DAT and table.ticket)
        table.locks = floor_locks(table)
        counts[table.trang_thai] += 1
    sizes = dict(Ban.in_service().values_list("ma_khu_vuc").annotate(Count("pk")))
    for each in areas:
        each.size = sizes.get(each.pk, 0)
    return render(request, "floor_grid.html" if request.GET.get("fragment") else "floor.html", {
        "notice": request.session.pop("uc08_result", "") if not request.GET.get("fragment") else "",
        "tables": tables, "areas": areas, "area": area, "total": sum(sizes.values()),
        "counts": [(key, State(key).label, counts[key]) for key in FLOOR_LEGEND],
        "unavailable": unavailable,
        "ready_tables": sum(1 for table in tables if table.ready),
        "waiter": actor.ma_vai_tro_id == MaVaiTro.PHUC_VU, "error": error,
    }, status=status)


@login_required
@require_POST
def opening(request, table_id):
    require_role(request.user, MaVaiTro.PHUC_VU)
    get_object_or_404(Ban.in_service(), pk=table_id)
    form = Opening(request.POST)
    if form.is_valid():
        try:
            order = open_table(request.user, table_id, form.cleaned_data["guests"], form.cleaned_data["ticket"])
            return redirect("menu-order", order_id=order.pk)
        except ValidationError as error:
            return floor(request, error.messages[0], 409)
    return floor(request, "Kiểm tra số khách và mã phiếu.", 400)


@login_required
def table_menu(request, table_id):
    require_role(request.user, MaVaiTro.PHUC_VU)
    table = get_object_or_404(Ban, pk=table_id)
    if table.ma_ban_chinh_id:
        return redirect("table-menu", table_id=table.ma_ban_chinh_id)
    order = Order.objects.filter(ma_ban=table, trang_thai="DANG_MO").first()
    if table.trang_thai != State.CO_KHACH or not order:
        return floor(request, "Cần mở bàn trước khi gọi món.", 409)
    return redirect("menu-order", order_id=order.pk)


@login_required
def menu(request, order_id):
    actor = require_role(request.user, MaVaiTro.PHUC_VU)
    order = get_object_or_404(Order.objects.select_related("ma_ban"), pk=order_id)
    if order.ma_order_gop_id:
        return redirect("menu-order", order_id=order.ma_order_gop_id)
    change_error, change_values = "", {}
    if request.method == "POST":
        # Hộp thoại hủy hoặc đổi món gửi thẳng khi không có JS; cùng service với bảng trực tiếp.
        form = Operation(request.POST)
        key = request.POST.get("line", "")
        if (form.is_valid() and len(key) <= 19 and key.isdecimal() and form.cleaned_data["action"] in ("cancel", "exchange")
                and ChiTietOrder.objects.filter(pk=key, ma_order_id=order_id).exists()):
            data = form.cleaned_data
            token = str(data.pop("token"))
            if data["action"] == "cancel":
                data["dish"] = None
            try:
                result = operate(actor, order_id, int(key), token, data)
                request.session["mh21_result"] = change_message(data["action"], result)
                return redirect("menu-order", order_id=order_id)
            except ValidationError as error:
                change_error = error.messages[0]
        else:
            change_error = ("Kiểm tra lý do và số lượng." if "quantity" in form.errors
                            else "Nhập lý do và chọn món thay thế khi đổi món.")
        change_values = request.POST
    dishes = list(MonAn.objects.select_related("ma_danh_muc").filter(
        dang_ban=True, ma_danh_muc__dang_ban=True).order_by("ma_danh_muc__thu_tu_hien_thi", "pk"))
    categories = {}
    for dish in dishes:
        dish.price_text = vnd(dish.don_gia)
        categories.setdefault(dish.ma_danh_muc_id, dish.ma_danh_muc.ten_danh_muc)
    context = board_context(actor, order_id)
    ordered = sorted((line for _, lines in context["groups"] for line in lines), key=lambda line: line.pk)
    total = 0
    for line in ordered:
        line.chip = ORDERED_CHIPS.get(line.trang_thai, line.get_trang_thai_display())
        line.amount = 0 if line.trang_thai in NOT_CHARGED else line.so_luong * line.don_gia
        total += line.amount
    # Lý do khóa yêu cầu thanh toán phía server; phần "còn lượt chưa gửi" do menu.js thêm.
    bill_lock = ""
    if order.trang_thai != "DANG_MO" or order.ma_ban.trang_thai not in (State.CO_KHACH, State.CHO_THANH_TOAN):
        bill_lock = "Bàn không còn phục vụ."
    elif order.ma_ban.trang_thai == State.CHO_THANH_TOAN:
        bill_lock = "Đã gửi thu ngân, đang chờ thanh toán."
    elif not ordered:
        bill_lock = "Chưa có món nào gửi bếp."
    key = request.POST.get("line") if request.method == "POST" else request.GET.get("line")
    change = change_context(context, ordered, dishes, key, change_error, change_values)
    context.update(change=change, notice=request.session.pop("mh21_result", ""))
    # Lượt bị từ chối vẫn được lưu để trả lại kết quả khi gửi lại cùng mã.
    batch_count = sum(bool(json.loads(batch.ket_qua).get("lines")) for batch in context["batches"])
    context.update(order=order, dishes=dishes, categories=list(categories.items()), ordered=ordered,
                   ordered_total=vnd(total), ordered_count=sum(1 for line in ordered if line.amount),
                   batch_count=batch_count, bill_lock=bill_lock)
    return render(request, "menu.html", context)


# Nhãn chip trạng thái món trên MH11; trạng thái khác dùng nhãn gốc.
ORDERED_CHIPS = {"CHO": "Chờ", "DANG_LAM": "Đang làm", "XONG": "Xong chờ giao", "DA_PHUC_VU": "Đã giao"}
NOT_CHARGED = ("DA_HUY", "HET_MON", "MIEN_PHI")


# Hủy hoặc đổi món chỉ áp dụng cho dòng Chờ hoặc Đang làm.
CHANGEABLE = ("CHO", "DANG_LAM")


def change_message(action, result):
    if result.get("duplicate"):
        return "Món này đã có yêu cầu chờ quản lý duyệt."
    if result.get("approval"):
        return "Đã gửi quản lý duyệt. Món vẫn Đang làm cho đến khi có quyết định."
    if action == "exchange":
        return "Đã hủy món. Xác nhận gửi món thay thế ở mục theo dõi bên dưới."
    return "Đã hủy món."


def change_context(context, ordered, dishes, key, error="", values=None):
    """Dữ liệu hộp thoại hủy hoặc đổi món cho một dòng đã gọi (tham số ?line=)."""
    line = next((line for line in ordered if str(line.pk) == str(key or "")), None)
    if line is None:
        return None
    values = values or {}
    mode = values.get("action") if values.get("action") in ("cancel", "exchange") else "cancel"
    if line.trang_thai not in CHANGEABLE:
        locked = f"Món đang ở trạng thái {line.chip}. Chỉ hủy hoặc đổi được món Chờ hoặc Đang làm."
    elif context["closed"]:
        locked = "Order đã đóng."
    elif line.pending:
        locked = "Món này đã có yêu cầu chờ quản lý duyệt."
    else:
        locked = ""
    options = [dish for dish in dishes if not dish.het_mon and dish.pk != line.ma_mon_id]
    picked = str(values.get("dish", ""))
    return dict(line=line, mode=mode, locked=locked, error=error, token=uuid4(),
                reason=values.get("reason", ""), options=options, picked=picked,
                quantity=values.get("quantity", line.so_luong),
                amount=vnd(line.so_luong * line.don_gia), approval=line.trang_thai == "DANG_LAM")


def vnd(amount):
    """Số tiền VND nguyên, dấu chấm ngăn cách hàng nghìn: 185000 → 185.000."""
    return f"{int(amount):,}".replace(",", ".")


@login_required
@require_POST
def send(request, order_id):
    require_role(request.user, MaVaiTro.PHUC_VU)
    get_object_or_404(Order, pk=order_id)
    form = Batch(request.POST)
    if not form.is_valid():
        return JsonResponse({"error": " ".join(msg for errors in form.errors.values() for msg in errors)}, status=400)
    try:
        result = send_items(request.user, order_id, str(form.cleaned_data["token"]), form.cleaned_data["items"],
                            str(form.cleaned_data["operation"] or ""), form.cleaned_data["source"])
    except ValidationError as error:
        return JsonResponse({"error": error.messages[0], "code": error.code}, status=409)
    return JsonResponse(result)
