from uuid import uuid4

from django.contrib.auth.decorators import login_required
from django.core import signing
from django.core.exceptions import ValidationError
from django.db.models import Count
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.accounts.services import require_role
from apps.orders.models import ChiTietOrder, Order
from apps.orders.views import floor
from .models import Ban
from .services import change_tables


@login_required
@require_http_methods(["GET", "POST"])
def change(request, table_id, action):
    actor = require_role(request.user, "PHUC_VU")
    table = get_object_or_404(Ban, pk=table_id)
    error = ""
    if request.method == "POST":
        try:
            snapshot = signing.loads(request.POST.get("snapshot", ""), salt="uc08")
            if snapshot["context"] != [actor.pk, table_id, action]:
                raise signing.BadSignature()
            selections = [(key, snapshot["options"][key]) for key in request.POST.getlist("table")]
            change_tables(actor, action, table_id, snapshot["order"], selections, snapshot["token"])
        except (signing.BadSignature, KeyError):
            error = "Lựa chọn không hợp lệ. Kiểm tra lại danh sách."
        except ValidationError as exc:
            error = exc.messages[0]
        else:
            request.session["uc08_result"] = "Đã chuyển bàn." if action == "move" else "Đã gộp bàn."
            return redirect("floor")
        table.refresh_from_db()
    orders = {o.ma_ban_id: o for o in Order.objects.filter(trang_thai="DANG_MO")}
    main = orders.get(table_id)
    heads = set(Ban.objects.exclude(ma_ban_chinh=None).values_list("ma_ban_chinh_id", flat=True))
    if not main or table.trang_thai != "CO_KHACH" or (action == "move" and table_id in heads):
        return floor(request, error or f"{table_id} không đủ điều kiện. Kiểm tra lại sơ đồ.", 409)
    counts = dict(ChiTietOrder.objects.filter(ma_order__trang_thai="DANG_MO")
                  .values_list("ma_order_id").annotate(Count("pk")))
    # Sau lỗi, giữ các bàn vẫn hợp lệ trong lựa chọn cũ và bỏ chọn bàn vừa đổi trạng thái.
    picked = request.POST.getlist("table") if error else []
    options = {}
    backdrop = list(Ban.in_service().select_related("ma_khu_vuc").order_by("ma_khu_vuc", "pk"))
    choices = [candidate for candidate in backdrop if candidate.pk != table_id]
    for candidate in choices:
        order = orders.get(candidate.pk)
        candidate.guests = order.so_khach if order else 0
        candidate.lines = counts.get(order.pk, 0) if order else 0
        if action == "move":
            candidate.enabled = candidate.trang_thai == "TRONG" and not order and candidate.so_cho >= main.so_khach
        else:
            candidate.enabled = candidate.trang_thai == "CO_KHACH" and order and candidate.pk not in heads
        if candidate.enabled:
            options[candidate.pk] = order.pk if order else None
        candidate.checked = bool(candidate.enabled) and candidate.pk in picked
        candidate.dropped = not candidate.enabled and candidate.pk in picked
        candidate.reason = "" if candidate.enabled else blocked_reason(action, candidate, order, main, heads)
    snapshot = signing.dumps(dict(token=str(uuid4()), context=[actor.pk, table_id, action], order=main.pk, options=options), salt="uc08")
    blocked = sorted((c for c in choices if not c.enabled), key=lambda c: not c.dropped)
    return render(request, "table_change.html", dict(
        main=main, action=action, choices=choices, snapshot=snapshot, available=bool(options), error=error,
        main_lines=counts.get(main.pk, 0), group_head=table_id in heads, backdrop=backdrop,
        ready=[c for c in choices if c.enabled], blocked=blocked,
        dropped=[c.pk for c in blocked if c.dropped], picked=[c.pk for c in choices if c.checked],
    ), status=409 if error else 200)


def blocked_reason(action, table, order, main, heads):
    """Lý do bằng lời khi một bàn không thể làm đích chuyển hoặc bàn phụ gộp."""
    state = table.trang_thai
    if state == "DA_GOP":
        return f"Đã gộp vào {main.ma_ban_id}" if table.ma_ban_chinh_id == main.ma_ban_id else f"Thuộc nhóm {table.ma_ban_chinh_id}"
    if state == "CHO_THANH_TOAN":
        return "Đang chờ thanh toán"
    if state == "DANG_DON":
        return "Đang dọn"
    if state == "DA_DAT":
        return "Đang giữ cho khách đặt"
    if action == "move":
        if state != "TRONG" or order:
            return "Đang có khách"
        return f"Chỉ {table.so_cho} chỗ, không đủ {main.so_khach} khách"
    if table.pk in heads:
        return "Đã là bàn chính nhóm khác"
    if state == "TRONG":
        return "Bàn trống, chưa có order"
    return "Chưa có order mở"


# ---------------------------------------------------------------------------
# Màn Bàn và khu vực trong khu Quản trị (UC27).

def _admin_url(**query):
    from urllib.parse import urlencode
    from django.urls import reverse

    query = {key: value for key, value in query.items() if value not in (None, "")}
    return reverse("admin-tables") + ("?" + urlencode(query) if query else "")


@login_required
@require_http_methods(["GET", "POST"])
def layout(request):
    from apps.states import Ban as State

    from . import services
    from .forms import AreaForm, MoveForm, TableForm
    from .models import KhuVuc

    actor = require_role(request.user, "QUAN_LY")
    source = request.POST if request.method == "POST" else request.GET
    area_key = source.get("area", "")
    picked_key = source.get("table", "")
    edit = request.GET.get("edit", "")
    table_form = area_form = None
    error, status = "", 200

    if request.method == "POST":
        action = request.POST.get("action", "")
        table = Ban.objects.filter(pk=picked_key).first() if picked_key else None
        area = KhuVuc.objects.filter(pk=area_key).first() if len(area_key) <= 19 and area_key.isdecimal() else None
        try:
            if action == "table-save":
                table_form = TableForm(request.POST, instance=table or Ban())
                edit = "table" if table else "new"
                if table_form.is_valid():
                    saved = services.save_table(actor, table_form)
                    request.session["admin_notice"] = f"Đã lưu bàn {saved.pk}."
                    return redirect(_admin_url(area=saved.ma_khu_vuc_id, table=saved.pk))
                status = 400
            elif action == "table-move":
                move = MoveForm(request.POST)
                if not move.is_valid():
                    raise ValidationError("Chọn ô trong sơ đồ để đổi vị trí.")
                data = move.cleaned_data
                saved = services.move_table(actor, data["ma_ban"], data["vi_tri_x"], data["vi_tri_y"], swap=request.POST.get("swap"))
                request.session["admin_notice"] = f"Đã chuyển {saved.pk} tới hàng {saved.vi_tri_y}, cột {saved.vi_tri_x}."
                return redirect(_admin_url(area=saved.ma_khu_vuc_id, table=saved.pk))
            elif action in ("table-off", "table-on") and table:
                saved = services.set_active(actor, table.pk, action == "table-on")
                request.session["admin_notice"] = (f"Đã dùng lại bàn {saved.pk}." if saved.dang_su_dung else
                                                   f"Đã ngừng sử dụng bàn {saved.pk}. Bàn không còn trên sơ đồ phục vụ và đặt bàn.")
                return redirect(_admin_url(area=saved.ma_khu_vuc_id, table=saved.pk))
            elif action in ("area-off", "area-on") and area:
                saved = services.set_area_active(actor, area.pk, action == "area-on")
                request.session["admin_notice"] = (
                    f"Đã dùng lại khu vực {saved.ten_khu_vuc}. Bàn ngừng riêng vẫn được ẩn."
                    if saved.dang_su_dung else f"Đã ngừng sử dụng khu vực {saved.ten_khu_vuc}."
                )
                return redirect(_admin_url(area=saved.pk))
            elif action == "area-save":
                area_form = AreaForm(request.POST, instance=area or KhuVuc())
                edit = "area" if area else "newarea"
                if area_form.is_valid():
                    saved = services.save_area(actor, area_form)
                    request.session["admin_notice"] = f"Đã lưu khu vực {saved.ten_khu_vuc}."
                    return redirect(_admin_url(area=saved.pk))
                status = 400
            else:
                error, status = "Thao tác không hợp lệ. Tải lại trang rồi thử lại.", 400
        except ValidationError as exc:
            error, status = " ".join(exc.messages), 409
        except Ban.DoesNotExist:
            error, status = "Không tìm thấy bàn. Tải lại trang.", 404

    areas = list(KhuVuc.objects.order_by("pk"))
    picked = Ban.objects.select_related("ma_khu_vuc").filter(pk=picked_key).first() if picked_key else None
    current = next((a for a in areas if str(a.pk) == str(area_key)), None)
    if current is None and picked:
        current = next((a for a in areas if a.pk == picked.ma_khu_vuc_id), None)
    if current is None and areas:
        current = areas[0]
    tables = list(Ban.objects.filter(ma_khu_vuc=current).order_by("pk")) if current else []
    spots = services.place(tables)
    labels = dict(State.choices)
    for table in tables:
        table.col, table.row = spots[table.pk]
        table.label = labels[table.trang_thai]
    columns = max([services.GRID_COLUMNS, *(t.col for t in tables)])
    rows = max([1, *(t.row for t in tables)])
    taken = {(t.col, t.row) for t in tables}
    # Thêm một hàng trống cuối để kéo bàn xuống.
    slots = [(x, y) for y in range(1, rows + 2) for x in range(1, columns + 1) if (x, y) not in taken]
    active = [t for t in tables if t.dang_su_dung]
    if picked:
        picked.label = labels[picked.trang_thai]
        picked.col, picked.row = spots.get(picked.pk, (picked.vi_tri_x, picked.vi_tri_y))
        picked.block = services.deactivate_block(picked) if picked.dang_su_dung else ""
        picked.order = Order.objects.filter(ma_ban=picked, trang_thai="DANG_MO").first()
    if table_form is None and edit == "table" and picked:
        table_form = TableForm(instance=picked, initial={"vi_tri_x": picked.col, "vi_tri_y": picked.row})
    elif table_form is None and edit == "new":
        table_form = TableForm(initial={"ma_khu_vuc": current.pk if current else None, "so_cho": 4})
    if area_form is None and edit in ("area", "newarea"):
        area_form = AreaForm(instance=current if edit == "area" and current else KhuVuc())
    return render(request, "admin_tables.html", {
        "tab": "tables",
        "notice": request.session.pop("admin_notice", "") if request.method == "GET" else "",
        "error": error, "areas": areas, "current": current, "tables": tables, "picked": picked,
        "columns": columns, "rows": rows + 1, "slots": slots,
        "active_count": len(active), "seats": sum(t.so_cho for t in active),
        "edit": edit, "table_form": table_form, "area_form": area_form,
    }, status=status)
