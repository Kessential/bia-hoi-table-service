import json
from collections import defaultdict

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps import states
from apps.accounts.services import require_role
from apps.menu.models import MonAn
from apps.reservations.services import reconcile
from apps.tables.models import Ban
from .events import notify
from .models import ChiTietOrder, LuotGuiBep, Order, TacVuDongMon


@transaction.atomic
def open_table(actor, table_id, guests, ticket_id=""):
    actor = require_role(actor, states.MaVaiTro.PHUC_VU)
    table = Ban.objects.select_for_update().get(pk=table_id)
    now = timezone.now()
    # Kiểm tra lại sau khi khóa dòng: quản lý có thể vừa ngừng sử dụng bàn (UC27).
    if not table.dang_su_dung or not table.ma_khu_vuc.dang_su_dung:
        raise ValidationError("Bàn đã ngừng sử dụng. Chọn bàn khác trên sơ đồ.")
    if table.ma_ban_chinh_id:
        raise ValidationError(f"Bàn đã gộp. Gọi món tại bàn chính {table.ma_ban_chinh_id}.")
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
def send_items(actor, order_id, token, items, operation=None, source=None):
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
    if bool(operation) != (source is not None):
        raise ValidationError("Lượt thay thế cần cả mã thao tác và mã dòng gốc.")
    payload = json.dumps({"items": items, "operation": operation, "source": source} if operation else items)
    previous = LuotGuiBep.objects.filter(ma_order=order, ma_gui=token).first()
    if previous:
        if previous.nguoi_gui_id != actor.pk or previous.noi_dung_gui != payload:
            raise ValidationError("Mã gửi đã dùng cho người hoặc nội dung khác.")
        return json.loads(previous.ket_qua)
    if order.ma_order_gop_id:
        raise ValidationError(f"Bàn đã gộp. Gọi món tại bàn chính {order.ma_order_gop.ma_ban_id}.", code="closed")
    if (order.ma_ban_id != table.pk or order.trang_thai != states.Orders.DANG_MO
            or table.trang_thai != states.Ban.CO_KHACH):
        raise ValidationError("Xung đột: order đã đóng hoặc bàn không còn phục vụ. Kiểm tra lại lượt gửi.", code="closed")
    op = None
    if operation:
        op = TacVuDongMon.objects.select_related("ma_chi_tiet").filter(
            pk=operation, ma_chi_tiet__ma_order=order, ma_chi_tiet_id=source,
            nguoi_gui=actor).first()
        if not op or len(items) != 1:
            raise ValidationError("Liên kết thao tác và dòng gốc không hợp lệ.")
        data = json.loads(op.noi_dung)
        state = op.ma_chi_tiet.trang_thai
        if (json.loads(op.ket_qua).get("duplicate")
                or not ((data["action"] == "exchange" and state == "DA_HUY")
                        or (data["action"] == "free" and state == "MIEN_PHI"))
                or (op.ma_yeu_cau_id and op.ma_yeu_cau.trang_thai != "DA_DUYET")
                or items[0][2] != data["quantity"]):
            raise ValidationError("Thao tác chưa đủ điều kiện gửi món thay thế.")
    dishes = MonAn.objects.select_related("ma_danh_muc").select_for_update(no_key=True).filter(
        pk__in=[dish for dish, note in quantities]
    ).order_by("pk")
    menu = {dish.pk: dish for dish in dishes}
    result = {"lines": [], "warnings": [], "rows": [], "table": table.pk}
    now = timezone.now()
    for (key, note), count in quantities.items():
        dish = menu.get(key)
        if op and op.ma_dong_thay_the_id:
            result["rows"].append({"dish": key, "existing": op.ma_dong_thay_the_id})
            continue
        if not dish or dish.het_mon or not dish.dang_ban or not dish.ma_danh_muc.dang_ban:
            name = dish.ten_mon if dish else str(key)
            warning = f"{name} đã hết hoặc ngừng bán."
            result["warnings"].append(warning)
            result["rows"].append({"dish": key, "warning": warning})
            continue
        line = ChiTietOrder.objects.create(
            ma_order=order, ma_mon=dish, ma_chi_tiet_cu_id=source if op else None, don_gia=dish.don_gia, so_luong=count,
            ghi_chu=note, nguoi_goi=actor, thoi_gian_goi=now, trang_thai=states.ChiTietOrder.CHO,
        )
        if op:
            op.ma_dong_thay_the = line
            op.save(update_fields=["ma_dong_thay_the"])
        result["lines"].append(line.pk)
        result["rows"].append({"dish": key, "line": line.pk, "name": dish.ten_mon, "quantity": count, "note": note})
    LuotGuiBep.objects.create(ma_order=order, ma_gui=token, nguoi_gui=actor,
                              noi_dung_gui=payload, ket_qua=json.dumps(result))
    if result["lines"]:
        notify(order.pk, result["lines"])
    return result
