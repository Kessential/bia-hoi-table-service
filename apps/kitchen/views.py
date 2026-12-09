import json
from collections import defaultdict

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db.models import Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.views.decorators.http import require_http_methods, require_POST
from http.client import HTTPException

from apps.accounts.models import NhatKyKiemToan
from apps.accounts.services import require_role
from apps.approvals.services import decide
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder, LuotGuiBep, Order, TacVuDongMon
from apps.states import ChiTietOrder as State
from apps.tables.models import Ban, KhuVuc
from .forms import Decision, Operation, Stock
from .printer import print_slip
from .services import operate, stock


def board_context(actor, order_id=None, filters=None):
    role = actor.ma_vai_tro_id
    lines = ChiTietOrder.objects.select_related("ma_order__ma_ban", "ma_mon").filter(
        ma_order__trang_thai="DANG_MO").order_by("thoi_gian_goi", "pk")
    ops = TacVuDongMon.objects.select_related("ma_yeu_cau__nguoi_duyet", "ma_chi_tiet__ma_mon",
                                             "ma_order", "nguoi_gui").order_by("-ma_yeu_cau_id")
    closed = False
    if order_id:
        closed = get_object_or_404(Order, pk=order_id).trang_thai != "DANG_MO"
        lines = ChiTietOrder.objects.select_related("ma_order", "ma_mon").filter(ma_order_id=order_id).order_by("pk")
        ops = ops.filter(ma_order_id=order_id)
    if role == "QUAN_LY":
        lines = lines.none()
        ops = ops.exclude(ma_yeu_cau=None)
    if filters:
        if filters.get("area"):
            lines = lines.filter(ma_order__ma_ban__ma_khu_vuc__ten_khu_vuc=filters["area"])
        if filters.get("table"):
            lines = lines.filter(ma_order__ma_ban_id=filters["table"])
    if role == "BEP":
        ops = ops.filter(ma_chi_tiet_id__in=lines.values("pk"), ma_yeu_cau__isnull=False)
    else:
        ops = ops.exclude(ma_yeu_cau=None) | ops.filter(nguoi_gui=actor)
    history = []
    for op in ops:
        data = json.loads(op.noi_dung)
        if data["action"] not in ("exchange", "cancel", "free") or json.loads(op.ket_qua).get("duplicate"):
            continue
        op.data = data
        op.can_replace = (actor.pk == op.nguoi_gui_id and not op.ma_dong_thay_the_id
                          and op.ma_order.trang_thai == "DANG_MO"
                          and (not op.ma_yeu_cau_id or op.ma_yeu_cau.trang_thai == "DA_DUYET")
                          and (data["action"], op.ma_chi_tiet.trang_thai) in
                          [("exchange", "DA_HUY"), ("free", "MIEN_PHI")])
        history.append(op)
    pending = {op.ma_chi_tiet_id: op for op in history
               if op.ma_yeu_cau_id and op.ma_yeu_cau.trang_thai == "CHO_DUYET"}
    groups = defaultdict(list)
    for line in lines:
        line.pending = pending.get(line.pk)
        groups[line.trang_thai].append(line)
    return dict(actor=actor, order_id=order_id, closed=closed, history=history,
                groups=[(label, groups[key]) for key, label in State.choices if groups[key]],
                dishes=MonAn.objects.filter(dang_ban=True, ma_danh_muc__dang_ban=True).order_by("pk"),
                alerts=NhatKyKiemToan.objects.filter(thao_tac="BAO_THIEU").order_by("-pk")[:30]
                if role == "QUAN_LY" else [],
                batches=LuotGuiBep.objects.filter(Q(ma_order_id=order_id) | Q(ma_order__ma_order_gop_id=order_id)) if order_id else [])


@login_required
def board(request, role, order_id=None):
    actor = require_role(request.user, role)
    ctx = board_context(actor, order_id, request.GET)
    if not request.GET.get("fragment"):
        ctx.update(tables=Ban.objects.order_by("pk"), areas=KhuVuc.objects.order_by("pk"))
        request.session.modified = True
    return render(request, "board_rows.html" if request.GET.get("fragment") else "board.html", ctx)


@login_required
@require_POST
def update(request, kind, key, order_id=None):
    if kind == "stock":
        role, form = "BEP", Stock(request.POST)
    elif kind == "decision":
        role, form = "QUAN_LY", Decision(request.POST)
    else:
        role = "BEP" if request.POST.get("action") in ("start", "finish", "shortage") else "PHUC_VU"
        form = Operation(request.POST)
    actor = require_role(request.user, role)
    if not form.is_valid():
        return JsonResponse({"error": "Kiểm tra thông tin. " + " ".join(
            msg for errors in form.errors.values() for msg in errors)}, status=400)
    request.session.modified = True
    data = form.cleaned_data
    try:
        if kind == "stock":
            stock(actor, key, data["choice"] == "out", data["reason"])
        elif kind == "decision":
            req = decide(actor, key, data["choice"] == "approve", data["reason"])
            return JsonResponse({"message": req.get_trang_thai_display() + " · " + req.ly_do_quyet_dinh})
        else:
            token = str(data.pop("token"))
            result = operate(actor, order_id, key, token, data)
            message = "Đã ghi nhận."
            if result.get("approval"):
                message = f"Yêu cầu #{result['approval']} · {result['decision']}."
            if result.get("duplicate"):
                message = "Đã có yêu cầu chờ duyệt. " + message
            return JsonResponse({**result, "message": message})
    except ObjectDoesNotExist as error:
        raise Http404 from error
    except ValidationError as error:
        return JsonResponse({"error": error.messages[0]}, status=409)
    return JsonResponse({"message": "Đã cập nhật thực đơn."})


@login_required
@require_http_methods(["GET", "POST"])
def slip(request, order_id, token):
    require_role(request.user, "PHUC_VU", "BEP")
    batch = get_object_or_404(LuotGuiBep.objects.select_related("ma_order"), ma_order_id=order_id, ma_gui=token)
    result = json.loads(batch.ket_qua)
    rows = [row for row in result["rows"] if "line" in row]
    # Lượt P3 chỉ lưu mã dòng. Lấy số lượng ban đầu từ nội dung gửi bất biến.
    if any("quantity" not in row for row in rows):
        quantities = defaultdict(int)
        for dish, note, count in json.loads(batch.noi_dung_gui):
            quantities[dish, note] += count
        names = dict(MonAn.objects.values_list("pk", "ten_mon"))
        for row, ((dish, note), count) in zip(result["rows"], quantities.items()):
            if "line" in row:
                row.update(name=names[dish], quantity=count, note=note)
    table = result.get("table", batch.ma_order.ma_ban_id)
    printer = settings.KITCHEN_PRINTER_URI
    message, status = "", 200
    if request.method == "POST":
        require_role(request.user, "PHUC_VU")
        title = f"Phiếu bếp dự phòng · Bàn {table} · Order #{order_id}"
        content = [title, f"Mã gửi {token}"]
        content.extend(f"#{r['line']} · {r['name']} × {r['quantity']} · {r['note']}" for r in rows)
        content.append("Đối chiếu mã dòng trước khi chế biến.")
        try:
            if not printer or not rows:
                raise ValidationError("Cần cấu hình máy in và chọn lượt có dòng món.")
            print_slip(printer, title, "\n".join(content))
            message = "Hàng đợi máy in bếp đã nhận phiếu."
        except ValidationError as error:
            message, status = error.messages[0], 409
        except (OSError, HTTPException):
            message, status = "Mất phản hồi. Kiểm tra hàng đợi máy in trước khi in lại.", 503
    return render(request, "slip.html", dict(batch=batch, rows=rows, table=table,
                  printer=bool(printer), message=message), status=status)
