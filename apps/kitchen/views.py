import json
from collections import defaultdict

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db.models import Q
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404, render
from django.utils import timezone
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
                                             "ma_chi_tiet__ma_order", "nguoi_gui").order_by("-ma_yeu_cau_id")
    closed = False
    if order_id:
        order = get_object_or_404(Order, pk=order_id)
        closed = order.trang_thai != "DANG_MO"
        lines = ChiTietOrder.objects.select_related("ma_order", "ma_mon").filter(ma_order_id=order_id).order_by("pk")
        ops = ops.filter(ma_chi_tiet__ma_order_id=order_id)
    if role == "QUAN_LY":
        lines = lines.none()
        ops = ops.exclude(ma_yeu_cau=None)
    if filters:
        if filters.get("area"):
            lines = lines.filter(ma_order__ma_ban__ma_khu_vuc__ten_khu_vuc=filters["area"])
        if filters.get("table"):
            lines = lines.filter(ma_order__ma_ban_id=filters["table"])
        if filters.get("sort") == "table" and not order_id:
            lines = lines.order_by("ma_order__ma_ban_id", "thoi_gian_goi", "pk")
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
                          and op.ma_chi_tiet.ma_order.trang_thai == "DANG_MO"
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
    labels = dict(State.choices)
    # MH20: ba cột Chờ / Đang làm / Xong; dòng đã kết thúc gom riêng.
    lanes = [(key, labels[key], groups[key]) for key in ("CHO", "DANG_LAM", "XONG")]
    settled = [line for key in ("DA_PHUC_VU", "MIEN_PHI", "DA_HUY", "HET_MON") for line in groups[key]]
    if role == "BEP":
        reports = {}
        for event in NhatKyKiemToan.objects.filter(
            thao_tac="BAO_HET", ma_doi_tuong__in=[str(l.ma_mon_id) for l in groups["DANG_LAM"] if l.ma_mon.het_mon]
        ).order_by("-pk"):
            reports.setdefault(str(event.ma_doi_tuong), event)
        for line in groups["DANG_LAM"]:
            line.report = reports.get(str(line.ma_mon_id))
    batches = []
    if order_id:
        times = {row.pk: row.thoi_gian_goi for row in lines}
        batches = list(LuotGuiBep.objects.filter(
            Q(ma_order_id=order_id) | Q(ma_order__ma_order_gop_id=order_id)
        ).order_by("ma_order_id", "ma_gui"))
        for batch in batches:
            sent = json.loads(batch.ket_qua).get("rows", [])
            batch.sent_at = min((times[r["line"]] for r in sent if r.get("line") in times), default=None)
        batches.sort(key=lambda b: (b.sent_at is None, b.sent_at))
    return dict(actor=actor, order_id=order_id, table=order.ma_ban_id if order_id else None, closed=closed, history=history,
                groups=[(label, groups[key]) for key, label in State.choices if groups[key]],
                lanes=lanes, settled=settled,
                **(manager_context(history) if role == "QUAN_LY" and not order_id else {}),
                dishes=MonAn.objects.filter(dang_ban=True, ma_danh_muc__dang_ban=True).order_by("pk"),
                alerts=NhatKyKiemToan.objects.filter(thao_tac="BAO_THIEU").order_by("-pk")[:30]
                if role == "QUAN_LY" else [],
                batches=batches)


REQUEST_KIND = {"exchange": "Hủy để đổi món", "cancel": "Hủy món", "free": "Miễn phí món lỗi"}
APPROVE_LABEL = {"exchange": "Duyệt hủy", "cancel": "Duyệt hủy", "free": "Duyệt miễn phí"}
LINE_CHIP = {"CHO": "Chờ bếp làm", "DANG_LAM": "Bếp đang làm", "XONG": "Xong, chờ giao",
             "DA_PHUC_VU": "Đã giao"}


def manager_context(history):
    """MH22: yêu cầu chờ duyệt (cũ nhất trước) và hoạt động đã xử lý trong ngày."""
    names = dict(MonAn.objects.values_list("pk", "ten_mon"))
    waiting, activity = [], []
    today = timezone.localdate()
    for op in history:
        req = op.ma_yeu_cau
        if req is None:
            continue
        op.kind = REQUEST_KIND[op.data["action"]]
        op.approve_label = APPROVE_LABEL[op.data["action"]]
        op.line_chip = LINE_CHIP.get(op.ma_chi_tiet.trang_thai, op.ma_chi_tiet.get_trang_thai_display())
        op.target = names.get(op.data.get("dish")) if op.data["action"] == "exchange" else None
        if req.trang_thai == "CHO_DUYET":
            waiting.append(op)
        elif req.thoi_gian_duyet and timezone.localtime(req.thoi_gian_duyet).date() == today:
            activity.append(dict(
                title=f"{op.ma_chi_tiet.ma_order.ma_ban_id} · {op.kind} {op.ma_chi_tiet.ma_mon.ten_mon} ×{op.data['quantity']}",
                status=req.get_trang_thai_display(), tone=req.trang_thai,
                detail=req.ly_do_quyet_dinh or "", who=req.nguoi_duyet.ho_ten if req.nguoi_duyet_id else "",
                time=req.thoi_gian_duyet))
    events = NhatKyKiemToan.objects.select_related("nguoi_thuc_hien").filter(
        thao_tac__in=["BAO_HET", "BAO_THIEU"], thoi_diem__date=today).order_by("-pk")[:30]
    lines = dict(ChiTietOrder.objects.filter(pk__in=[
        e.ma_doi_tuong for e in events if e.thao_tac == "BAO_THIEU"]).values_list("pk", "ma_mon__ten_mon"))
    for event in events:
        if event.thao_tac == "BAO_HET":
            title, status = names.get(int(event.ma_doi_tuong), "Món"), "Bếp báo hết"
        else:
            title, status = lines.get(int(event.ma_doi_tuong), "Món"), "Bếp báo thiếu"
        activity.append(dict(title=title, status=status, tone=event.thao_tac, detail=event.ly_do or "",
                             who=event.nguoi_thuc_hien.ho_ten, time=event.thoi_diem))
    waiting.sort(key=lambda op: (op.ma_yeu_cau.thoi_gian_yeu_cau, op.ma_yeu_cau_id))
    activity.sort(key=lambda item: item["time"], reverse=True)
    return dict(waiting=waiting, activity=activity[:30])


def filter_tables():
    """Bàn cho bộ lọc: bỏ bàn ngừng sử dụng (UC27) trừ khi bàn đó còn món chờ hoặc đang làm."""
    busy = ChiTietOrder.objects.filter(trang_thai__in=["CHO", "DANG_LAM"]).values("ma_order__ma_ban_id")
    return Ban.objects.filter(Q(dang_su_dung=True, ma_khu_vuc__dang_su_dung=True) | Q(pk__in=busy)).order_by("pk")


def delivery_wait(completed, now):
    if completed is None:
        return "Chưa có giờ hoàn thành"
    minutes = int((now - completed).total_seconds() // 60)
    if minutes < 1:
        return "Vừa xong"
    hours, minutes = divmod(minutes, 60)
    parts = [f"{hours} giờ"] if hours else []
    if minutes:
        parts.append(f"{minutes} phút")
    return "Chờ " + " ".join(parts)


@login_required
def delivery(request):
    actor = require_role(request.user, "PHUC_VU")
    lines = ChiTietOrder.objects.filter(
        ma_order__trang_thai="DANG_MO", trang_thai="XONG"
    ).select_related("ma_order", "ma_mon").order_by("thoi_gian_hoan_tat", "pk")
    tables = {}
    now = timezone.now()
    for line in lines:
        line.wait_label = delivery_wait(line.thoi_gian_hoan_tat, now)
        tables.setdefault(line.ma_order.ma_ban_id, []).append(line)
    template = "board_rows.html" if request.GET.get("fragment") else "delivery.html"
    return render(request, template, {
        "actor": actor, "delivery": True, "tables": tables, "ready_tables": len(tables),
        "line_count": len(lines),
    })


@login_required
def board(request, role, order_id=None):
    actor = require_role(request.user, role)
    ctx = board_context(actor, order_id, request.GET)
    if not request.GET.get("fragment"):
        ctx.update(tables=filter_tables(), areas=KhuVuc.objects.filter(dang_su_dung=True).order_by("pk"))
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
    original = result.get("table", batch.ma_order.ma_ban_id)
    current = batch.ma_order
    while current.ma_order_gop_id:
        current = current.ma_order_gop
    table = current.ma_ban_id
    printer = settings.KITCHEN_PRINTER_URI
    message, status = "", 200
    if request.method == "POST":
        require_role(request.user, "PHUC_VU")
        title = f"Phiếu bếp dự phòng · Bàn {table} · Order #{order_id}"
        content = [title, f"Giao tại bàn {table} · Order chính #{current.pk}", f"Mã gửi {token}"]
        if original != table:
            content.append(f"Bàn ban đầu: {original}")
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
    return render(request, "slip.html", dict(batch=batch, rows=rows, table=table, original=original, current=current,
                  printer=bool(printer), message=message), status=status)
