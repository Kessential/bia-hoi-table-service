import asyncio
from uuid import uuid4

from asgiref.sync import sync_to_async
from channels.layers import get_channel_layer
from django.contrib.auth.views import LogoutView
from django.db import DatabaseError, connection
from django.shortcuts import render
from django.urls import path
from django.views.decorators.cache import never_cache
from redis.exceptions import RedisError

from apps.accounts import views
from apps.billing import views as billing
from apps.kitchen import views as kitchen
from apps.orders import views as orders
from apps.reports.views import revenue
from apps.reservations import views as reservations
from apps.menu.views import catalog
from apps.tables.views import change, layout


def database_ready():
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone() == (1,)
    except DatabaseError:
        return False


async def channel_ready():
    layer = get_channel_layer()
    channel = "health." + uuid4().hex
    message = {"type": "health.check"}
    try:
        async with asyncio.timeout(3):
            await layer.send(channel, message)
            return await layer.receive(channel) == message
    except (RedisError, OSError):
        return False


@never_cache
async def health(request):
    db, events = await asyncio.gather(sync_to_async(database_ready)(), channel_ready())
    return render(request, "health.html", {"db": db, "events": events},
                  status=200 if db and events else 503)



urlpatterns = [
    path("billing/revenue/", revenue, name="revenue"),
    path("manage/menu/", catalog, name="admin-menu"),
    path("manage/tables/", layout, name="admin-tables"),
    path("manage/staff/", views.staff, name="admin-staff"),
    path("billing/requests/", billing.desk, name="billing-requests"),
    path("billing/history/", billing.desk, name="billing-history"),
    path("billing/", billing.desk, name="billing"),
    path("billing/shifts/", billing.shifts, name="shifts"),
    path("billing/orders/<int:order_id>/<str:action>/", billing.order_action, name="billing-order"),
    path("billing/clean/<str:table>/", billing.clean, name="clean"),
    path("billing/requests/<int:pk>/<str:action>/", billing.decision, name="billing-decision"),
    path("billing/bills/<int:pk>/", billing.bill, name="bill"),
    path("billing/bills/<int:pk>/qr/", billing.qr, name="bill-qr"),
    path("billing/bills/<int:pk>/xml/", billing.invoice_xml, name="invoice-xml"),
    path("billing/bills/<int:pk>/print/", billing.receipt, name="receipt"),
    path("", health),
    path("kitchen/history/", kitchen.board, {"role": "BEP"}, name="kitchen-history"),
    path("kitchen/", kitchen.board, {"role": "BEP"}, name="kitchen"),
    path("approvals/", kitchen.board, {"role": "QUAN_LY"}, name="approvals"),
    path("orders/<int:order_id>/board/", kitchen.board, {"role": "PHUC_VU"}, name="service-board"),
    path("orders/<int:order_id>/lines/<int:key>/", kitchen.update, {"kind": "line"}, name="line-action"),
    path("kitchen/menu/<int:key>/", kitchen.update, {"kind": "stock"}, name="stock"),
    path("approvals/<int:key>/", kitchen.update, {"kind": "decision"}, name="decision"),
    path("orders/<int:order_id>/slips/<slug:token>/", kitchen.slip, name="slip"),
    path("login/", views.Login.as_view(), name="login"),
    path("activity/", views.activity, name="activity"),
    path("logout/", LogoutView.as_view(next_page="/login/"), name="logout"),
    path("password/", views.Change.as_view(), name="password"),
    path("work/", views.work, name="work"),
    path("work/<str:role>/", views.work, name="role"),
    path("reservations/", reservations.calendar, name="calendar"),
    path("reservations/new/", reservations.ticket, name="ticket-new"),
    path("reservations/<str:key>/", reservations.detail, name="calendar-ticket"),
    path("reservations/<str:key>/edit/", reservations.ticket, name="ticket-edit"),
    path("reservations/<str:key>/cancel/", reservations.ticket, {"action": "cancel"}, name="ticket-cancel"),
    path("reservations/<str:key>/arrive/", reservations.ticket, {"action": "arrive"}, name="ticket-arrive"),
    path("tables/<str:table_id>/move/", change, {"action": "move"}, name="table-move"),
    path("tables/<str:table_id>/merge/", change, {"action": "merge"}, name="table-merge"),
    path("delivery/", kitchen.delivery, name="delivery"),
    path("tables/", orders.floor, name="floor"),
    path("tables/<str:table_id>/menu/", orders.table_menu, name="table-menu"),
    path("tables/<str:table_id>/open/", orders.opening, name="table-open"),
    path("orders/<int:order_id>/", orders.menu, name="menu-order"),
    path("orders/<int:order_id>/items/", orders.send, name="send-items"),
]
