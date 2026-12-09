from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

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


@login_required
def floor(request, error="", status=200):
    actor = require_role(request.user, MaVaiTro.LE_TAN, MaVaiTro.PHUC_VU)
    tables = Ban.objects.select_related("ma_khu_vuc").order_by("ma_khu_vuc", "pk")
    area = request.GET.get("area", "")
    if area:
        tables = tables.filter(ma_khu_vuc__ten_khu_vuc=area)
    orders = dict(Order.objects.filter(trang_thai="DANG_MO").values_list("ma_ban_id", "pk"))
    ready = dict(ChiTietOrder.objects.filter(ma_order_id__in=orders.values(), trang_thai="XONG")
                 .values_list("ma_order_id").annotate(Count("pk")))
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
    heads = set(Ban.objects.exclude(ma_ban_chinh=None).values_list("ma_ban_chinh_id", flat=True))
    for table in tables:
        table.group_head = table.pk in heads
        table.held = held.get(table.pk)
        table.ticket = table.held if table.held and table.held.trang_thai == "DA_CHECK_IN" else None
        table.order_id = orders.get(table.pk)
        table.close_request = latest.get(table.pk)
        table.ready = ready.get(table.order_id, 0)
        table.can_open = table.trang_thai == State.TRONG or (
            table.trang_thai == State.DA_DAT and table.ticket)
        counts[table.trang_thai] += 1
    if not request.GET.get("fragment"):
        request.session.modified = True
    return render(request, "floor_grid.html" if request.GET.get("fragment") else "floor.html", {
        "notice": request.session.pop("uc08_result", "") if not request.GET.get("fragment") else "",
        "tables": tables, "areas": KhuVuc.objects.order_by("pk"), "area": area,
        "counts": [(label, counts[key]) for key, label in State.choices],
        "waiter": actor.ma_vai_tro_id == MaVaiTro.PHUC_VU, "error": error,
    }, status=status)


@login_required
@require_POST
def opening(request, table_id):
    require_role(request.user, MaVaiTro.PHUC_VU)
    get_object_or_404(Ban, pk=table_id)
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
    request.session.modified = True
    if order.ma_order_gop_id:
        return redirect("menu-order", order_id=order.ma_order_gop_id)
    dishes = MonAn.objects.select_related("ma_danh_muc").filter(
        dang_ban=True, ma_danh_muc__dang_ban=True).order_by("ma_danh_muc__thu_tu_hien_thi", "pk")
    context = board_context(actor, order_id)
    context.update(order=order, dishes=dishes)
    return render(request, "menu.html", context)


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
    request.session.modified = True
    return JsonResponse(result)
