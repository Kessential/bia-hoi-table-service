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
    options = {}
    choices = list(Ban.objects.exclude(pk=table_id).order_by("pk"))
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
    snapshot = signing.dumps(dict(token=str(uuid4()), context=[actor.pk, table_id, action], order=main.pk, options=options), salt="uc08")
    return render(request, "table_change.html", dict(main=main, action=action, choices=choices,
                  snapshot=snapshot, available=bool(options), error=error), status=409 if error else 200)
