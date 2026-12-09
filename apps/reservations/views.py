from collections import defaultdict
from datetime import date

from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods

from apps.accounts.services import require_role
from apps.states import MaVaiTro
from apps.tables.models import Ban
from . import forms, services
from .models import PhieuDat


@login_required
def calendar(request):
    require_role(request.user, MaVaiTro.LE_TAN)
    query = request.GET.get("q", "").strip()
    try:
        day = date.fromisoformat(request.GET.get("day", ""))
    except ValueError:
        day = timezone.localdate()
    scheduled = list(PhieuDat.objects.filter(ngay_gio_den__date=day).order_by("ngay_gio_den", "pk"))
    slots = sorted({timezone.localtime(t.ngay_gio_den).strftime("%H:%M") for t in scheduled})
    cells = defaultdict(list)
    for ticket in scheduled:
        slot = timezone.localtime(ticket.ngay_gio_den).strftime("%H:%M")
        cells[ticket.ma_ban_id, slot].append(ticket)
    grid = [(key, [cells[key, slot] for slot in slots])
            for key in Ban.objects.order_by("pk").values_list("pk", flat=True)]
    tickets = scheduled
    if query:
        tickets = PhieuDat.objects.filter(
            Q(pk__icontains=query) | Q(ten_khach__icontains=query) | Q(so_dien_thoai__icontains=query)
        ).order_by("-ngay_gio_den")
    request.session.modified = True
    return render(request, "calendar.html", {"tickets": tickets, "q": query, "grid": grid,
                  "slots": slots, "day": day})


@login_required
@require_http_methods(["GET", "POST"])
def ticket(request, key=None, action="save"):
    actor = require_role(request.user, MaVaiTro.LE_TAN)
    obj = get_object_or_404(PhieuDat, pk=key) if key else None
    initial = {field: getattr(obj, field) for field in forms.Ticket.base_fields} if obj else {}
    search = forms.Availability(request.GET or None, auto_id="filter_%s")
    kind, title = {
        "save": (forms.Ticket, "Sửa phiếu" if obj else "Đặt bàn mới"),
        "cancel": (forms.Cancellation, "Hủy phiếu"),
        "arrive": (forms.Identity, "Check-in khách đặt"),
    }[action]
    available = None
    if kind == forms.Ticket and search.is_valid():
        values = search.cleaned_data
        initial.update({field: values[field] for field in ("ngay_gio_den", "so_nguoi")})
        available = forms.Ticket.base_fields["ma_ban"].queryset.filter(
            so_cho__gte=values["so_nguoi"]
        ).exclude(pk__in=services.conflicts(values["ngay_gio_den"], key).values("ma_ban"))
        if values["khu_vuc"]:
            available = available.filter(ma_khu_vuc=values["khu_vuc"])
    if kind == forms.Ticket and request.GET.get("choices"):
        if available is None:
            return JsonResponse({"error": "Kiểm tra giờ hẹn và số khách."}, status=400)
        field = forms.Ticket.base_fields["ma_ban"]
        return JsonResponse({"tables": {
            table.pk: field.label_from_instance(table) for table in available
        }})
    form = kind(request.POST if request.method == "POST" else None, initial=initial)
    if available is not None and request.method == "GET":
        form.fields["ma_ban"].queryset = available
    request.session.modified = True
    message = ""
    if request.method == "POST" and form.is_valid():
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
    return render(request, "ticket.html", {"form": form, "title": title, "ticket": obj,
                  "search": search if kind == forms.Ticket else None, "message": message,
                  "no_tables": available is not None and not available.exists()})


@login_required
def detail(request, key):
    require_role(request.user, MaVaiTro.LE_TAN)
    return render(request, "ticket_detail.html", {"ticket": get_object_or_404(PhieuDat, pk=key)})
