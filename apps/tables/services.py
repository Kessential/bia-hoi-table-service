from contextlib import contextmanager

from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.accounts.services import record_event, require_role
from apps.approvals.models import YeuCauDuyet
from apps.orders.events import notify
from apps.orders.models import ChiTietOrder, Order, TacVuDongMon
from apps.reservations.services import reconcile
from .models import Ban, LuotDoiBan


@transaction.atomic
def change_tables(actor, action, source, order_id, selections, token=None):
    """Mỗi lựa chọn chứa mã bàn và mã order khi mở hộp thoại."""
    actor = require_role(actor, "PHUC_VU")
    keys = [key for key, expected in selections]
    if (not keys or source in keys or len(set(keys)) != len(keys)
            or action not in ("move", "merge") or (action == "move" and len(keys) != 1)):
        raise ValidationError("Danh sách bàn chuyển/gộp không hợp lệ.")
    keys.append(source)
    tables = {t.pk: t for t in Ban.objects.select_for_update().filter(pk__in=keys).order_by("pk")}
    orders = {o.ma_ban_id: o for o in Order.objects.select_for_update()
              .filter(ma_ban_id__in=keys, trang_thai="DANG_MO").order_by("pk")}
    payload = [action, source, order_id, sorted([key, expected] for key, expected in selections)]
    if token:
        previous = LuotDoiBan.objects.filter(pk=token).first()
        if previous:
            if previous.nguoi_gui_id != actor.pk or previous.noi_dung != payload:
                raise ValidationError("Mã xác nhận đã dùng cho lựa chọn khác.")
            return
    heads = set(Ban.objects.filter(ma_ban_chinh_id__in=keys)
                .values_list("ma_ban_chinh_id", flat=True))
    main = orders.get(source)
    if not main or main.pk != order_id or tables[source].trang_thai != "CO_KHACH":
        raise ValidationError(f"{source} đã đổi bàn hoặc order. Kiểm tra lại sơ đồ.")
    if action == "move":
        if source in heads:
            raise ValidationError(f"{source} là bàn chính, chỉ được gộp thêm.")
        target = tables.get(keys[0])
        if not target or target.trang_thai != "TRONG" or target.pk in orders:
            raise ValidationError(f"{keys[0]} không còn Trống.")
        if reconcile(target, timezone.now()):
            raise ValidationError(f"{target.pk} đang được giữ cho phiếu đặt.")
        if target.so_cho < main.so_khach:
            raise ValidationError(f"{target.pk} không đủ chỗ.")
        main.ma_ban = target
        main.save(update_fields=["ma_ban"])
        Ban.objects.filter(pk=source).update(trang_thai="DANG_DON")
        Ban.objects.filter(pk=target.pk).update(trang_thai="CO_KHACH")
        record_event(actor, "CHUYEN_BAN", "orders", main.pk, f"{source} → {target.pk}")
    else:
        for key, expected in selections:
            sub = orders.get(key)
            if not sub or sub.pk != expected or tables[key].trang_thai != "CO_KHACH":
                raise ValidationError(f"{key} cần Có khách và đúng order mở đã chọn.")
            if key in heads:
                raise ValidationError(f"{key} đang là bàn chính của nhóm khác.")
        if YeuCauDuyet.objects.filter(
            ma_order_id__in=[order.pk for order in orders.values()],
            loai__in=["DONG_KHONG_THU_TIEN", "BO_VE"],
            trang_thai="CHO_DUYET",
        ).exists():
            raise ValidationError("Có order đang chờ duyệt đóng. Xử lý yêu cầu trước khi gộp bàn.")
        for key, expected in selections:
            sub = orders[key]
            lines = ChiTietOrder.objects.filter(ma_order=sub)
            lines.filter(ma_order_nguon=None).update(ma_order_nguon=sub)
            lines.update(ma_order=main)
            TacVuDongMon.objects.filter(ma_order=sub).update(ma_order=main)
            YeuCauDuyet.objects.filter(ma_order=sub, ma_chi_tiet__isnull=False).update(ma_order=main)
            sub.ma_order_gop = main
            sub.trang_thai = "DA_GOP"
            sub.thoi_gian_dong = timezone.now()
            sub.save(update_fields=["ma_order_gop", "trang_thai", "thoi_gian_dong"])
            Ban.objects.filter(pk=key).update(trang_thai="DA_GOP", ma_ban_chinh_id=source)
            main.so_khach += sub.so_khach
            record_event(actor, "GOP_BAN", "orders", main.pk, f"{key} (#{sub.pk}) → {source}")
        main.save(update_fields=["so_khach"])
    if token:
        LuotDoiBan.objects.create(pk=token, nguoi_gui=actor, noi_dung=payload)
    notify()


@contextmanager
def closing_group(order_id):
    """P6 đóng order và ghi chứng từ trong khối with, cùng giao dịch với cả nhóm."""
    with transaction.atomic():
        source = Order.objects.values_list("ma_ban_id", flat=True).get(pk=order_id)
        members = Ban.objects.filter(ma_ban_chinh_id=source)
        keys = {source, *members.values_list("pk", flat=True)}
        tables = {t.pk: t for t in Ban.objects.select_for_update().filter(pk__in=keys).order_by("pk")}
        order = Order.objects.select_for_update().get(pk=order_id)
        if (order.ma_ban_id != source or order.trang_thai != "DANG_MO"
                or tables[source].trang_thai not in ("CO_KHACH", "CHO_THANH_TOAN")
                or keys != {source, *members.values_list("pk", flat=True)}):
            raise ValidationError("Order hoặc nhóm bàn vừa thay đổi. Kiểm tra lại sơ đồ.")
        yield order
        order.refresh_from_db()
        if order.trang_thai not in ("DA_THANH_TOAN", "DONG_KHONG_THU_TIEN", "BO_VE"):
            raise ValidationError("Cần đóng order trước khi giải phóng nhóm.")
        Ban.objects.filter(pk__in=keys).update(trang_thai="DANG_DON", ma_ban_chinh=None)
        notify()
