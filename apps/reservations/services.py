from datetime import time, timedelta
from uuid import uuid4

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.utils import timezone

from apps import states
from apps.accounts.services import record_event, require_role
from apps.orders.models import Order
from apps.tables.models import Ban
from .models import PhieuDat

R = states.PhieuDat
B = states.Ban
GAP = timedelta(hours=2)
HOLD = timedelta(minutes=30)
GRACE = timedelta(minutes=15)


def within_opening_hours(when):
    return time(10) <= timezone.localtime(when).time() <= time(22, 30)


def conflicts(when, exclude=None):
    return PhieuDat.objects.filter(
        trang_thai__in=[R.DA_XAC_NHAN, R.DA_CHECK_IN],
        ngay_gio_den__gt=when - GAP, ngay_gio_den__lt=when + GAP,
    ).exclude(pk=exclude)


def pending_reservations(table, now):
    """Phiếu còn cần chỗ, kể cả khách đã đến và phiếu tương lai ngoài mốc giữ bàn."""
    return pending_for_tables([table.pk], now)


def _used_tickets():
    return Order.objects.filter(ma_phieu__isnull=False).values("ma_phieu")


def pending_for_tables(keys, now):
    return PhieuDat.objects.filter(
        Q(trang_thai=R.DA_CHECK_IN)
        | Q(trang_thai=R.DA_XAC_NHAN, thoi_diem_den_thuc_te__isnull=False)
        | Q(trang_thai=R.DA_XAC_NHAN, ngay_gio_den__gte=now - GRACE),
        ma_ban_id__in=keys,
    ).exclude(pk__in=_used_tickets())


def reconcile(table, now):
    """Bên gọi giữ khóa bàn cho tới khi hoàn tất giao dịch."""
    reservations = PhieuDat.objects.filter(ma_ban=table)
    confirmed = reservations.filter(trang_thai=R.DA_XAC_NHAN)
    confirmed.filter(
        thoi_diem_den_thuc_te=None, ngay_gio_den__lt=now - GRACE,
    ).update(trang_thai=R.KHONG_DEN)
    owner = pending_reservations(table, now).filter(ngay_gio_den__lte=now + HOLD)
    # Ưu tiên khách đã check-in, tiếp theo là phiếu hẹn sớm nhất.
    owner = owner.filter(trang_thai=R.DA_CHECK_IN).first() or owner.order_by(
        "ngay_gio_den", "pk"
    ).first()
    desired = B.DA_DAT if owner else B.TRONG
    if table.trang_thai in (B.TRONG, B.DA_DAT) and table.trang_thai != desired:
        table.trang_thai = desired
        table.save(update_fields=["trang_thai"])
    return owner


def sweep():
    # Không giới hạn dưới để xử lý cả phiếu quá hạn sau khi worker ngừng.
    due = PhieuDat.objects.filter(
        Q(trang_thai=R.DA_XAC_NHAN)
        | (Q(trang_thai=R.DA_CHECK_IN) & ~Q(pk__in=_used_tickets())),
        ngay_gio_den__lte=timezone.now() + HOLD,
    )
    # Bàn giữ vẫn cần đối chiếu khi mất phiếu hoặc khu đã ngừng sử dụng.
    candidates = Ban.objects.filter(
        Q(trang_thai=B.DA_DAT) | Q(pk__in=due.values("ma_ban_id"))
    )
    for key in candidates.order_by("pk").values_list("pk", flat=True):
        with transaction.atomic():
            table = Ban.objects.select_for_update().get(pk=key)
            reconcile(table, timezone.now())


def lock_context(key, destination=None):
    old = PhieuDat.objects.values_list("ma_ban_id", flat=True).get(pk=key) if key else None
    tables = Ban.objects.select_for_update().filter(pk__in=[old, destination]).order_by("pk")
    locked = {table.pk: table for table in tables}
    ticket = PhieuDat.objects.select_for_update().get(pk=key) if key else None
    if ticket and ticket.ma_ban_id != old:
        raise ValidationError("Phiếu vừa đổi bàn. Hãy tải lại.")
    return ticket, locked


@transaction.atomic
def save_ticket(actor, data, key=None):
    actor = require_role(actor, states.MaVaiTro.LE_TAN)
    destination = data["ma_ban"].pk
    ticket, tables = lock_context(key, destination)
    now = timezone.now()
    for table in tables.values():
        reconcile(table, now)
    if ticket:
        ticket.refresh_from_db()
        if ticket.trang_thai != R.DA_XAC_NHAN:
            raise ValidationError("Chỉ sửa được phiếu Đã xác nhận.")
    when = data["ngay_gio_den"]
    waiting = ticket and ticket.thoi_diem_den_thuc_te
    if waiting and (data["ten_khach"], data["so_dien_thoai"]) != (ticket.ten_khach, ticket.so_dien_thoai):
        raise ValidationError("Thông tin khách phải khớp với khách đã trình diện.")
    if waiting and when != ticket.ngay_gio_den:
        raise ValidationError("Khách đã trình diện. Hãy giữ giờ hẹn khi xếp lại bàn.")
    if (when < now and not waiting) or not within_opening_hours(when):
        raise ValidationError("Chọn giờ hẹn sắp tới trong khoảng 10:00–22:30.")
    if not tables[destination].dang_su_dung or not tables[destination].ma_khu_vuc.dang_su_dung:
        raise ValidationError("Bàn đã ngừng sử dụng. Hãy chọn bàn khác.")
    if not 1 <= data["so_nguoi"] <= tables[destination].so_cho:
        raise ValidationError("Chọn bàn đủ chỗ cho số khách.")
    clash = conflicts(when, key).filter(ma_ban_id=destination).order_by("ngay_gio_den").first()
    if clash:
        hour = timezone.localtime(clash.ngay_gio_den).strftime("%H:%M")
        raise ValidationError(f"Bàn đã có phiếu đặt lúc {hour}, cách dưới 2 giờ. Hãy đổi giờ hoặc bàn.")
    if waiting and destination != ticket.ma_ban_id and tables[destination].trang_thai != B.TRONG:
        raise ValidationError("Cần bàn trống để xếp lại cho khách đang chờ.")
    if not ticket:
        ticket = PhieuDat(ma_phieu="PD-" + uuid4().hex[:16].upper(), nguoi_lap=actor,
                          thoi_gian_lap=now, trang_thai=R.DA_XAC_NHAN)
    for field, value in data.items():
        setattr(ticket, field, value)
    ticket.save()
    if key:
        record_event(actor, "SUA", "PHIEU_DAT", key)
    for table in tables.values():
        reconcile(table, now)
    return ticket


@transaction.atomic
def cancel(actor, key, reason):
    actor = require_role(actor, states.MaVaiTro.LE_TAN)
    ticket, tables = lock_context(key)
    now = timezone.now()
    table = tables[ticket.ma_ban_id]
    reconcile(table, now)
    ticket.refresh_from_db()
    if ticket.trang_thai != R.DA_XAC_NHAN or not reason.strip():
        raise ValidationError("Cần phiếu Đã xác nhận và lý do hủy.")
    ticket.trang_thai = R.DA_HUY
    ticket.save(update_fields=["trang_thai"])
    record_event(actor, "HUY", "PHIEU_DAT", key, reason)
    reconcile(table, now)


@transaction.atomic
def check_in(actor, key, phone):
    require_role(actor, states.MaVaiTro.LE_TAN)
    ticket, tables = lock_context(key)
    if ticket.so_dien_thoai != phone:
        raise ValidationError("Số điện thoại không khớp với phiếu.")
    now = timezone.now()
    table = tables[ticket.ma_ban_id]
    owner = reconcile(table, now)
    ticket.refresh_from_db()
    if ticket.trang_thai == R.KHONG_DEN:
        return "Khách quá hạn. Có thể xếp bàn như khách vãng lai."
    if ticket.trang_thai == R.DA_CHECK_IN:
        return "Phiếu đã check-in."
    if ticket.trang_thai != R.DA_XAC_NHAN or now < ticket.ngay_gio_den - HOLD:
        raise ValidationError("Phiếu chưa đến giờ giữ bàn hoặc đã hủy.")
    if not table.dang_su_dung or not table.ma_khu_vuc.dang_su_dung:
        raise ValidationError("Bàn đã ngừng sử dụng. Hãy chọn bàn khác.")
    if not ticket.thoi_diem_den_thuc_te:
        ticket.thoi_diem_den_thuc_te = now
        ticket.save(update_fields=["thoi_diem_den_thuc_te"])
    if table.trang_thai != B.DA_DAT or not owner or owner.pk != key:
        return "Đã ghi nhận khách trình diện. Mời khách chờ hoặc xếp bàn trống khác."
    ticket.trang_thai = R.DA_CHECK_IN
    ticket.save(update_fields=["trang_thai"])
    return "Đã check-in. Bàn sẵn sàng để phục vụ mở order."
