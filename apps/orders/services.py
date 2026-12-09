import json
from collections import defaultdict

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps import states
from apps.accounts.services import require_role
from apps.menu.models import MonAn
from apps.reservations.services import reconcile
from apps.tables.models import Ban
from .models import ChiTietOrder, LuotGuiBep, Order


@transaction.atomic
def open_table(actor, table_id, guests, ticket_id=""):
    actor = require_role(actor, states.MaVaiTro.PHUC_VU)
    table = Ban.objects.select_for_update().get(pk=table_id)
    now = timezone.now()
    owner = reconcile(table, now)
    if Order.objects.filter(ma_ban=table, trang_thai=states.Orders.DANG_MO).exists():
        raise ValidationError("Bàn đang có order mở. Xem order trên sơ đồ bàn.")
    if ticket_id or table.trang_thai == states.Ban.DA_DAT:
        if (table.trang_thai != states.Ban.DA_DAT or not owner or owner.pk != ticket_id
                or owner.trang_thai != states.PhieuDat.DA_CHECK_IN):
            raise ValidationError("Cần đúng phiếu đã check-in của bàn đang giữ.")
    elif table.trang_thai != states.Ban.TRONG:
        raise ValidationError("Chưa thể mở bàn ở trạng thái " + table.get_trang_thai_display())
    if not 1 <= guests <= table.so_cho:
        raise ValidationError("Số khách phải nằm trong sức chứa của bàn.")
    order = Order.objects.create(ma_ban=table, so_khach=guests, thoi_gian_mo=now,
                                 trang_thai=states.Orders.DANG_MO, nguoi_mo=actor, ma_phieu=owner)
    table.trang_thai = states.Ban.CO_KHACH
    table.save(update_fields=["trang_thai"])
    return order


@transaction.atomic
def send_items(actor, order_id, token, items):
    actor = require_role(actor, states.MaVaiTro.PHUC_VU)
    table_id = Order.objects.values_list("ma_ban_id", flat=True).get(pk=order_id)
    table = Ban.objects.select_for_update().get(pk=table_id)
    order = Order.objects.select_for_update().get(pk=order_id)
    quantities = defaultdict(int)
    for dish, note, quantity in items:
        quantities[dish, note] += quantity
        if quantity < 1 or quantities[dish, note] > 2147483647:
            raise ValidationError("Số lượng không hợp lệ.")
    if not quantities:
        raise ValidationError("Chọn ít nhất một món.")
    payload = json.dumps(items)
    previous = LuotGuiBep.objects.filter(ma_order=order, ma_gui=token).first()
    if previous:
        if previous.nguoi_gui_id != actor.pk or previous.noi_dung_gui != payload:
            raise ValidationError("Mã gửi đã dùng cho người hoặc nội dung khác.")
        return json.loads(previous.ket_qua)
    if (order.ma_ban_id != table.pk or order.trang_thai != states.Orders.DANG_MO
            or table.trang_thai != states.Ban.CO_KHACH):
        raise ValidationError("Cần mở bàn trước khi gọi món.")
    dishes = MonAn.objects.select_related("ma_danh_muc").select_for_update().filter(
        pk__in=[dish for dish, note in quantities]
    ).order_by("ma_danh_muc_id", "pk")
    menu = {dish.pk: dish for dish in dishes}
    result = {"lines": [], "warnings": [], "rows": []}
    now = timezone.now()
    for (key, note), count in quantities.items():
        dish = menu.get(key)
        if not dish or dish.het_mon or not dish.dang_ban or not dish.ma_danh_muc.dang_ban:
            name = dish.ten_mon if dish else str(key)
            warning = f"{name} đã hết hoặc ngừng bán."
            result["warnings"].append(warning)
            result["rows"].append({"dish": key, "warning": warning})
            continue
        line = ChiTietOrder.objects.create(
            ma_order=order, ma_mon=dish, don_gia=dish.don_gia, so_luong=count,
            ghi_chu=note, nguoi_goi=actor, thoi_gian_goi=now, trang_thai=states.ChiTietOrder.CHO,
        )
        result["lines"].append(line.pk)
        result["rows"].append({"dish": key, "line": line.pk})
    LuotGuiBep.objects.create(ma_order=order, ma_gui=token, nguoi_gui=actor,
                              noi_dung_gui=payload, ket_qua=json.dumps(result))
    if result["lines"]:
        transaction.on_commit(lambda: async_to_sync(get_channel_layer().group_send)(
            "kitchen", {"type": "order.items", "lines": result["lines"], "order": order.pk}
        ), robust=True)
    return result
