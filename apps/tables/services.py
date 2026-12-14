from contextlib import contextmanager

from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounts.services import record_event, require_role
from apps.approvals.models import YeuCauDuyet
from apps.orders.events import notify
from apps.orders.models import ChiTietOrder, Order
from apps.reservations.services import pending_for_tables, pending_reservations, reconcile
from .models import Ban, KhuVuc, LuotDoiBan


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
    if Ban.in_service().filter(pk__in=keys).count() != len(tables):
        raise ValidationError("Có bàn đã ngừng sử dụng. Kiểm tra lại sơ đồ.")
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
            # Bảng 3.19 giữ order lúc gửi tác vụ. Order hiện tại tra qua dòng món.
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


# ---------------------------------------------------------------------------
# UC27 Quản lý bàn và khu vực (màn Quản trị). Vị trí lưới: vi_tri_x là cột, vi_tri_y là hàng.

GRID_COLUMNS = 4


def place(tables):
    """Trả về {mã bàn: (cột, hàng)}; bàn chưa có vị trí được xếp vào ô trống đầu tiên theo hàng."""
    spots = {t.pk: (t.vi_tri_x, t.vi_tri_y) for t in tables if t.vi_tri_x and t.vi_tri_y}
    taken = set(spots.values())
    width = max([GRID_COLUMNS, *(x for x, _ in taken)])
    cell = 0
    for table in sorted(tables, key=lambda t: t.pk):
        if table.pk in spots:
            continue
        while (cell % width + 1, cell // width + 1) in taken:
            cell += 1
        spots[table.pk] = (cell % width + 1, cell // width + 1)
        taken.add(spots[table.pk])
    return spots


def deactivate_block(table, now=None):
    """Lý do bằng lời khi chưa ngừng sử dụng được bàn (UC27 2a); chuỗi rỗng nếu được phép."""
    from apps.reservations.models import PhieuDat

    now = now or timezone.now()
    if table.trang_thai == "CO_KHACH":
        return "Bàn đang phục vụ khách nên chưa thể ngừng sử dụng."
    if table.trang_thai == "CHO_THANH_TOAN":
        return "Bàn đang chờ thanh toán nên chưa thể ngừng sử dụng."
    if table.trang_thai == "DA_GOP":
        return f"Bàn đang gộp vào {table.ma_ban_chinh_id} nên chưa thể ngừng sử dụng."
    members = list(Ban.objects.filter(ma_ban_chinh=table).order_by("pk").values_list("pk", flat=True))
    if members:
        return f"Bàn là bàn chính của nhóm gộp với {', '.join(members)} nên chưa thể ngừng sử dụng."
    ticket = (PhieuDat.objects.filter(ma_ban=table, trang_thai__in=["DA_XAC_NHAN", "DA_CHECK_IN"],
                                      ngay_gio_den__gte=now).order_by("ngay_gio_den", "pk").first())
    if ticket:
        when = timezone.localtime(ticket.ngay_gio_den).strftime("%H:%M ngày %d/%m")
        return (f"Bàn có phiếu đặt lúc {when} của {ticket.ten_khach}. "
                "Chuyển phiếu sang bàn khác hoặc hủy phiếu trước.")
    if table.trang_thai == "DA_DAT":
        return "Bàn đang được giữ cho khách đặt nên chưa thể ngừng sử dụng."
    return ""


@transaction.atomic
def set_active(actor, key, active):
    actor = require_role(actor, "QUAN_LY")
    # Cùng khóa dòng bàn với mở bàn, đặt bàn và chuyển/gộp nên điều kiện không đổi tới khi commit.
    table = Ban.objects.select_for_update().get(pk=key)
    if not table.ma_khu_vuc.dang_su_dung:
        raise ValidationError("Cần dùng lại khu vực trước khi thay đổi bàn.")
    if not active:
        reason = deactivate_block(table)
        if reason:
            raise ValidationError(reason)
    if table.dang_su_dung != active:
        table.dang_su_dung = active
        table.save(update_fields=["dang_su_dung"])
        record_event(actor, "DUNG_LAI_BAN" if active else "NGUNG_SU_DUNG_BAN", "ban", key)
        notify()
    return table


def _lock_area(area_id, extra=()):
    # Cùng thứ tự với ngừng khu. Khi chuyển bàn, khóa cả khu nguồn và đích.
    sources = dict(Ban.objects.filter(pk__in=extra).values_list("pk", "ma_khu_vuc_id"))
    areas = KhuVuc.objects.select_for_update(no_key=True).filter(pk__in={area_id, *sources.values()})
    if any(not area.dang_su_dung for area in areas.order_by("pk")):
        raise ValidationError("Cần dùng lại khu vực trước khi thay đổi bàn.")
    keys = set(Ban.objects.filter(ma_khu_vuc_id=area_id).values_list("pk", flat=True)) | set(extra)
    locked = {t.pk: t for t in Ban.objects.select_for_update().filter(pk__in=keys).order_by("pk")}
    if any(locked[key].ma_khu_vuc_id != source for key, source in sources.items()):
        raise ValidationError("Bàn vừa đổi khu vực. Tải lại trang.")
    return locked


def _settle(locked, area_id, moving):
    """Ghi vị trí tự xếp cho các bàn chưa có vị trí trong khu, trừ bàn đang đặt chỗ."""
    others = [t for t in locked.values() if t.ma_khu_vuc_id == area_id and t.pk != moving]
    for key, (x, y) in place(others).items():
        table = locked[key]
        if (table.vi_tri_x, table.vi_tri_y) != (x, y):
            Ban.objects.filter(pk=key).update(vi_tri_x=x, vi_tri_y=y)
            table.vi_tri_x, table.vi_tri_y = x, y
    return others


def _free_cell(others, x, y, key):
    clash = next((t for t in others if (t.vi_tri_x, t.vi_tri_y) == (x, y)), None)
    if clash:
        raise ValidationError(f"Ô hàng {y}, cột {x} đã có bàn {clash.pk}. Chọn ô trống khác.")


@transaction.atomic
def save_table(actor, form):
    actor = require_role(actor, "QUAN_LY")
    table = form.instance
    area_id = table.ma_khu_vuc_id
    adding = table._state.adding  # Mã bàn là khóa chính nhập tay nên bàn mới đã có pk.
    locked = _lock_area(area_id, [] if adding else [table.pk])
    if not adding:
        current = locked[table.pk]
        order = Order.objects.filter(ma_ban_id=table.pk, trang_thai="DANG_MO").first()
        if order and table.so_cho < order.so_khach:
            raise ValidationError(f"Bàn đang phục vụ {order.so_khach} khách, chưa giảm sức chứa dưới mức này.")
        ticket = (pending_reservations(current, timezone.now())
                  .filter(so_nguoi__gt=table.so_cho).order_by("ngay_gio_den", "pk").first())
        if ticket:
            raise ValidationError(f"Phiếu đặt của {ticket.ten_khach} cần {ticket.so_nguoi} chỗ. Chuyển phiếu trước khi giảm sức chứa.")
        # Giữ trạng thái phục vụ và nhóm gộp; màn này chỉ sửa khu vực, số chỗ và vị trí.
        table.trang_thai, table.ma_ban_chinh_id, table.dang_su_dung = (
            current.trang_thai, current.ma_ban_chinh_id, current.dang_su_dung)
    else:
        table.trang_thai, table.dang_su_dung = "TRONG", True
    others = _settle(locked, area_id, table.pk)
    if table.vi_tri_x and table.vi_tri_y:
        _free_cell(others, table.vi_tri_x, table.vi_tri_y, table.pk)
    else:
        table.vi_tri_x, table.vi_tri_y = place([*others, table])[table.pk]
    try:
        with transaction.atomic():
            table.save(force_insert=adding)
    except IntegrityError:
        raise ValidationError("Mã bàn hoặc ô vừa được dùng cho bàn khác. Tải lại trang rồi thử lại.") from None
    record_event(actor, "THEM_BAN" if adding else "SUA_BAN", "ban", table.pk,
                 f"{table.so_cho} chỗ, hàng {table.vi_tri_y} cột {table.vi_tri_x}")
    notify()
    return table


@transaction.atomic
def move_table(actor, key, x, y, *, swap=None):
    """Kéo thả trên sơ đồ: đổi vị trí cùng khu, kiểm tra lại bàn đích dưới khóa."""
    actor = require_role(actor, "QUAN_LY")
    area_id = Ban.objects.values_list("ma_khu_vuc_id", flat=True).get(pk=key)
    locked = _lock_area(area_id, [key])
    table = locked[key]
    if table.ma_khu_vuc_id != area_id:
        raise ValidationError("Bàn vừa đổi khu vực. Tải lại trang.")
    spots = place([t for t in locked.values() if t.ma_khu_vuc_id == area_id])
    target = next((k for k, pos in spots.items() if pos == (x, y) and k != key), None)
    if target and not swap:
        raise ValidationError(f"Ô hàng {y}, cột {x} đã có bàn {target}. Chọn ô trống khác.")
    if (swap or None) != target:
        raise ValidationError("Vị trí đã có bàn hoặc vừa thay đổi. Tải lại sơ đồ.")
    if target:
        # Giải phóng ô nguồn trong cùng giao dịch trước khi ghi bàn đích.
        Ban.objects.filter(pk=key).update(vi_tri_x=None, vi_tri_y=None)
        spots[target] = spots[key]
        record_event(actor, "DOI_VI_TRI_BAN", "ban", target, f"Đổi chỗ với {key}")
    for other, (col, row) in spots.items():
        item = locked[other]
        if other != key and (item.vi_tri_x, item.vi_tri_y) != (col, row):
            Ban.objects.filter(pk=other).update(vi_tri_x=col, vi_tri_y=row)
    table.vi_tri_x, table.vi_tri_y = x, y
    table.save(update_fields=["vi_tri_x", "vi_tri_y"])
    record_event(actor, "DOI_VI_TRI_BAN", "ban", key, f"hàng {y} cột {x}")
    notify()
    return table


@transaction.atomic
def save_area(actor, form):
    actor = require_role(actor, "QUAN_LY")
    area = form.instance
    created = area.pk is None
    area.save(update_fields=None if created else ["ten_khu_vuc", "mo_ta"])
    record_event(actor, "THEM_KHU_VUC" if created else "SUA_KHU_VUC", "khu_vuc", area.pk)
    return area


@transaction.atomic
def set_area_active(actor, area_id, active):
    actor = require_role(actor, "QUAN_LY")
    area = KhuVuc.objects.select_for_update(no_key=True).get(pk=area_id)
    if area.dang_su_dung == active:
        return area
    # Các luồng phục vụ và giữ chỗ đọc lại cờ khu sau khi khóa bàn.
    tables = list(Ban.objects.select_for_update().filter(ma_khu_vuc=area).order_by("pk"))
    if not active:
        for table in tables:
            if table.trang_thai != "TRONG":
                raise ValidationError(f"Bàn {table.pk} đang ở trạng thái {table.get_trang_thai_display()}. "
                                      "Chỉ ngừng khu vực khi tất cả bàn đều trống.")
        keys = [table.pk for table in tables]
        head = Ban.objects.filter(ma_ban_chinh_id__in=keys).values_list("ma_ban_chinh_id", flat=True).first()
        if head:
            raise ValidationError(f"Bàn {head} là bàn chính của nhóm gộp.")
        occupied = Order.objects.filter(ma_ban_id__in=keys, trang_thai="DANG_MO").first()
        if occupied:
            raise ValidationError(f"Bàn {occupied.ma_ban_id} còn order mở.")
        ticket = pending_for_tables(keys, timezone.now()).order_by("ngay_gio_den", "pk").first()
        if ticket:
            raise ValidationError(f"Bàn {ticket.ma_ban_id} còn phiếu đặt {ticket.pk}. "
                                  "Xử lý phiếu trước khi ngừng khu vực.")
    area.dang_su_dung = active
    area.save(update_fields=["dang_su_dung"])
    record_event(actor, "DUNG_LAI_KHU" if active else "NGUNG_SU_DUNG_KHU", "khu_vuc", area.pk)
    notify()
    return area
