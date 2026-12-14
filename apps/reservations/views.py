from collections import defaultdict
from datetime import date, timedelta

from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import JsonResponse
from django.views.decorators.clickjacking import xframe_options_sameorigin
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps import states
from apps.accounts.models import NhatKyKiemToan
from apps.accounts.services import require_role
from apps.states import MaVaiTro
from apps.tables.models import KhuVuc
from . import forms, services
from .models import PhieuDat


WEEKDAYS = ["Thứ Hai", "Thứ Ba", "Thứ Tư", "Thứ Năm", "Thứ Sáu", "Thứ Bảy", "Chủ Nhật"]
QUARTER = timedelta(minutes=15)
BLOCK = 6  # Khối phiếu trên lịch dài 6 ô 15 phút như canvas, không phải thời gian giữ bàn.
PROCESSED = (states.PhieuDat.KHONG_DEN, states.PhieuDat.DA_HUY)


def schedule(day, tickets):
    """Lưới 15 phút cho các bàn có phiếu trong ngày, mỗi tiêu đề cột là 30 phút."""
    if not tickets:
        return None
    times = [timezone.localtime(t.ngay_gio_den) for t in tickets]
    first = min(times).replace(minute=min(times).minute // 30 * 30, second=0, microsecond=0)
    end = max(times) + BLOCK * QUARTER
    halves = max(7, -(-int((end - first).total_seconds()) // 1800))
    rows = defaultdict(list)
    for ticket, when in zip(tickets, times):
        start = int((when - first) / QUARTER) + 1
        rows[ticket.ma_ban_id].append((ticket, start))
    return {
        "heads": [(first + i * 2 * QUARTER).strftime("%H:%M") for i in range(halves)],
        "halves": halves,
        "quarters": halves * 2,
        "rows": sorted(rows.items()),
    }


@login_required
@xframe_options_sameorigin
def calendar(request):
    require_role(request.user, MaVaiTro.LE_TAN)
    query = request.GET.get("q", "").strip()
    try:
        day = date.fromisoformat(request.GET.get("day", ""))
    except ValueError:
        day = timezone.localdate()
    scheduled = list(PhieuDat.objects.filter(ngay_gio_den__date=day).order_by("ngay_gio_den", "pk"))
    reasons = dict(NhatKyKiemToan.objects.filter(
        loai_doi_tuong="PHIEU_DAT", thao_tac="HUY",
        ma_doi_tuong__in=[t.pk for t in scheduled if t.trang_thai == states.PhieuDat.DA_HUY],
    ).values_list("ma_doi_tuong", "ly_do"))
    for ticket in scheduled:
        ticket.cancel_reason = reasons.get(ticket.pk, "")
        ticket.released_at = ticket.ngay_gio_den + services.GRACE
    upcoming = [t for t in scheduled if t.trang_thai == states.PhieuDat.DA_XAC_NHAN]
    arrived = [t for t in scheduled if t.trang_thai == states.PhieuDat.DA_CHECK_IN]
    processed = [t for t in scheduled if t.trang_thai in PROCESSED]
    selected = request.GET.get("ticket", "")
    if not any(t.pk == selected for t in scheduled):
        selected = upcoming[0].pk if upcoming and not query else ""
    matches = None
    if query:
        matches = list(PhieuDat.objects.filter(
            Q(pk__icontains=query) | Q(ten_khach__icontains=query) | Q(so_dien_thoai__icontains=query)
        ).order_by("-ngay_gio_den"))
        for ticket in matches:
            ticket.released_at = ticket.ngay_gio_den + services.GRACE
    return render(request, "calendar.html", {
        "q": query, "day": day, "weekday": WEEKDAYS[day.weekday()],
        "previous": day - timedelta(days=1) if day > date.min else None,
        "next": day + timedelta(days=1) if day < date.max else None,
        "today": timezone.localdate(), "grid": schedule(day, scheduled), "span": BLOCK,
        "tickets": scheduled, "upcoming": upcoming, "arrived": arrived, "processed": processed,
        "matches": matches, "selected": selected,
    })


def merge_when(data):
    """Form tách ngày và giờ để hiển thị. Ghép lại thành ngay_gio_den khi trình duyệt chưa ghép."""
    if data.get("ngay_gio_den") or not (data.get("ngay_den") and data.get("gio_den")):
        return data
    data = data.copy()
    data["ngay_gio_den"] = f"{data['ngay_den']}T{data['gio_den']}"
    return data


def table_options(when, guests, key=None, area=""):
    """Bàn gán được và bàn bị khóa kèm lý do, cùng điều kiện với bộ lọc bàn trống.

    Dùng lại services.conflicts (phiếu trong vòng 2 giờ) và số chỗ; không thêm quy tắc mới.
    """
    tables = forms.Ticket.base_fields["ma_ban"].queryset
    if area:
        tables = tables.filter(ma_khu_vuc__ten_khu_vuc=area)
    clashes = {}
    for clash in services.conflicts(when, key).order_by("ngay_gio_den", "pk"):
        clashes.setdefault(clash.ma_ban_id, clash)
    ready, booked, small = [], [], []
    for table in tables:
        clash = clashes.get(table.pk)
        if table.so_cho < guests:
            table.reason = f"Chỉ {table.so_cho} chỗ, không đủ {guests} người"
            small.append(table)
        elif clash:
            hour = timezone.localtime(clash.ngay_gio_den).strftime("%H:%M")
            table.reason = (f"{clash.ten_khach} đang ngồi, phiếu {hour}"
                            if clash.trang_thai == states.PhieuDat.DA_CHECK_IN
                            else f"Phiếu {hour} · {clash.ten_khach}")
            booked.append(table)
        else:
            ready.append(table)
    return ready, booked + small


def when_parts(value):
    """Tách giá trị ngay_gio_den (datetime hoặc chuỗi ISO) thành ngày và giờ cho hai ô nhập."""
    if not value:
        return "", ""
    if hasattr(value, "hour"):
        value = timezone.localtime(value) if timezone.is_aware(value) else value
        return value.date().isoformat(), value.time().isoformat(timespec="seconds")
    day, _, hour = str(value).replace(" ", "T").partition("T")
    return day, hour


@login_required
@require_http_methods(["GET", "POST"])
@xframe_options_sameorigin
def ticket(request, key=None, action="save"):
    actor = require_role(request.user, MaVaiTro.LE_TAN)
    obj = get_object_or_404(PhieuDat, pk=key) if key else None
    initial = {field: getattr(obj, field) for field in forms.Ticket.base_fields} if obj else {}
    query = merge_when(request.GET)
    waiting_at = (obj.ngay_gio_den if obj and obj.trang_thai == states.PhieuDat.DA_XAC_NHAN
                  and obj.thoi_diem_den_thuc_te else None)
    search = forms.Availability(query or None, auto_id="filter_%s", waiting_at=waiting_at)
    kind, title = {
        "save": (forms.Ticket, f"Sửa phiếu đặt · {obj.ten_khach}" if obj else "Phiếu đặt bàn mới"),
        "cancel": (forms.Cancellation, f"Hủy phiếu · {obj.ten_khach}" if obj else "Hủy phiếu"),
        "arrive": (forms.Identity, f"Check-in · {obj.ten_khach}" if obj else "Check-in khách đặt"),
    }[action]
    areas = list(KhuVuc.objects.filter(dang_su_dung=True).order_by("pk").values_list("ten_khu_vuc", flat=True))
    available = None
    if kind == forms.Ticket and search.is_valid():
        values = search.cleaned_data
        initial.update({field: values[field] for field in ("ngay_gio_den", "so_nguoi")})
        if "khu_vuc_mong_muon" in query:
            initial["khu_vuc_mong_muon"] = query["khu_vuc_mong_muon"]
        available = forms.Ticket.base_fields["ma_ban"].queryset.filter(
            so_cho__gte=values["so_nguoi"]
        ).exclude(pk__in=services.conflicts(values["ngay_gio_den"], key).values("ma_ban"))
        if values["khu_vuc"]:
            available = available.filter(ma_khu_vuc=values["khu_vuc"])
    elif kind == forms.Ticket and "ngay_gio_den" in query:
        # Khi sửa phiếu, không dùng lại giờ cũ để gợi ý bàn cho giờ mới không hợp lệ.
        initial.update({key: query.get(key, "") for key in ("ngay_gio_den", "so_nguoi")})
    if kind == forms.Ticket and request.GET.get("choices"):
        if available is None:
            error = search.errors.get("ngay_gio_den", ["Kiểm tra giờ hẹn và số khách."])[0]
            return JsonResponse({"error": error}, status=400)
        field = forms.Ticket.base_fields["ma_ban"]
        return JsonResponse({"tables": {
            table.pk: field.label_from_instance(table) for table in available
        }})
    data = merge_when(request.POST) if request.method == "POST" else None
    # Nút "Xem bàn trống" khi không có JS: giữ nội dung đã nhập, chưa kiểm tra và chưa lưu.
    refresh = kind == forms.Ticket and data is not None and "refresh" in data
    if refresh:
        initial.update({name: data.get(name, "") for name in forms.Ticket.base_fields})
        form = kind(initial=initial, waiting_at=waiting_at)
    elif kind == forms.Ticket:
        form = kind(data, initial=initial, waiting_at=waiting_at)
    else:
        form = kind(data, initial=initial)
    if available is not None and request.method == "GET":
        form.fields["ma_ban"].queryset = available
    message = ""
    if request.method == "POST" and not refresh and form.is_valid():
        try:
            if action == "save":
                obj = services.save_ticket(actor, form.cleaned_data, key)
                return redirect("calendar-ticket", key=obj.pk)
            if action == "cancel":
                services.cancel(actor, key, form.cleaned_data["reason"])
                return redirect("calendar")
            message = services.check_in(actor, key, form.cleaned_data["phone"])
            obj.refresh_from_db()
        except ValidationError as error:
            form.add_error(None, error)
    context = {"form": form, "title": title, "ticket": obj, "action": action, "message": message,
               "search": search if kind == forms.Ticket else None,
               "no_tables": available is not None and not available.exists()}
    if kind == forms.Ticket:
        context.update(ticket_panel(form, obj, key, areas))
    return render(request, "ticket.html", context)


def ticket_panel(form, obj, key, areas):
    """Dữ liệu cho form hai cột và panel "Bàn được gán" của phiếu đặt bàn."""
    day, hour = when_parts(form["ngay_gio_den"].value())
    area = form["khu_vuc_mong_muon"].value() or ""
    picked = form["ma_ban"].value()
    picked = getattr(picked, "pk", picked) or ""
    schedule = forms.Schedule({
        "ngay_gio_den": form["ngay_gio_den"].value(),
        "so_nguoi": form["so_nguoi"].value(),
    }, waiting_at=form.waiting_at)
    panel = {"day": day, "hour": hour, "area": area, "picked": str(picked),
             "areas": areas if not area or area in areas else areas + [area]}
    if schedule.is_valid():
        when, guests = schedule.cleaned_data["ngay_gio_den"], schedule.cleaned_data["so_nguoi"]
        ready, blocked = table_options(when, guests, key, area if area in areas else "")
        for table in ready:
            table.own = obj is not None and table.pk == obj.ma_ban_id
        local = timezone.localtime(when)
        panel.update(when=local, guests=guests, ready=ready, blocked=blocked,
                     window=(local - services.GAP, local + services.GAP),
                     picked_ok=any(table.pk == panel["picked"] for table in ready))
    elif day and hour:
        panel["time_errors"] = schedule.errors.get("ngay_gio_den")
    return panel


@login_required
@xframe_options_sameorigin
def detail(request, key):
    require_role(request.user, MaVaiTro.LE_TAN)
    return render(request, "ticket_detail.html", {"ticket": get_object_or_404(PhieuDat, pk=key)})
