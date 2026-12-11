"""Ca phục vụ mẫu dành cho thành viên kiểm tra các màn hình."""
from datetime import timedelta
from uuid import uuid4

from django.core.management.base import CommandError
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.billing import services as billing
from apps.kitchen.services import operate
from apps.menu.models import MonAn
from apps.orders.models import LuotGuiBep
from apps.orders.services import open_table, send_items
from apps.reports.services import shift
from apps.reservations.models import PhieuDat
from apps.reservations.services import reconcile
from apps.tables.models import Ban, KhuVuc


def seed_scenario():
    # Lượt gửi bếp được lưu cả sau khi đóng order. Lệnh gọi giữ khóa seed
    # và một giao dịch chung, nên dấu này chỉ xuất hiện khi tạo đủ cả ca.
    marker = "ca-mau-D01-v1"
    if LuotGuiBep.objects.filter(ma_gui=marker).exists():
        return
    keys = [f"D{i:02}" for i in range(1, 8)]
    if Ban.objects.filter(pk__in=keys).exists():
        raise CommandError("Mã bàn D01–D07 đã được sử dụng. Hãy chạy trên DB demo riêng.")
    area, _ = KhuVuc.objects.get_or_create(ten_khu_vuc="Khu demo")
    for key in keys:
        Ban.objects.create(pk=key, ma_khu_vuc=area, so_cho=6, trang_thai="TRONG")

    users = {u.ten_dang_nhap: u for u in NhanVien.objects.filter(
        ten_dang_nhap__in=["le_tan", "phuc_vu", "bep", "thu_ngan", "quan_ly"])}
    waiter, cook, cashier = users["phuc_vu"], users["bep"], users["thu_ngan"]
    dishes = []
    for name in ["Đậu chiên", "Gà rang", "Rau xào"]:
        dish = MonAn.objects.filter(ten_mon=name, ma_danh_muc__ten_danh_muc="Món ăn",
                                    dang_ban=True, het_mon=False, ma_danh_muc__dang_ban=True).first()
        if not dish:
            raise CommandError(f"Món mẫu chưa sẵn sàng để bán: {name}.")
        dishes.append(dish.pk)

    def prepare(key, stages):
        order = open_table(waiter, key, 4)
        items = [(dish, "", 2) for dish in dishes[:len(stages)]]
        lines = send_items(waiter, order.pk, marker if key == "D01" else str(uuid4()), items)["lines"]
        steps = [(cook, "start", "CHO"), (cook, "finish", "DANG_LAM"), (waiter, "serve", "XONG")]
        for line, count in zip(lines, stages, strict=True):
            for actor, action, state in steps[:count]:
                operate(actor, order.pk, line, str(uuid4()), {
                    "action": action, "expected": state, "original": 2})
        return order

    prepare("D01", [0, 1, 2])
    for key in ["D02", "D03", "D04", "D05"]:
        order = prepare(key, [3, 3])
        billing.queue(waiter, order.pk)
        bill = billing.draft(cashier, order.pk)
        if key == "D03":
            billing.discount(cashier, bill.pk, amount=bill.tien_mon // 5,
                             reason="Nhóm khách demo chờ món lâu")
        elif key == "D04":
            start = timezone.now()
            cash = bill.tong_tien - 100000
            billing.pay(cashier, bill.pk, "KET_HOP", cash, 100000)
            shift(users["quan_ly"], cashier.pk, start, timezone.now(), 0, cash,
                  confirm=True, note="Ca minh họa có một hóa đơn thu kết hợp")
        elif key == "D05":
            req = billing.request_close(cashier, order.pk, "Khách demo rời bàn", loss=True)
            billing.decide(users["quan_ly"], req.pk, True, "Đã xác minh tại bàn demo")

    now = timezone.localtime()
    appointment = now.replace(hour=20, minute=0, second=0, microsecond=0)
    for key, name, phone, when in [
        ("D06", "Nhóm Mai (demo)", "0900000001", appointment),
        ("D07", "Nhóm An (demo)", "0900000002", appointment + timedelta(days=1)),
    ]:
        table = Ban.objects.get(pk=key)
        PhieuDat.objects.create(
            ma_phieu=f"PD-DEMO-{key}", ma_ban=table, ten_khach=name, so_dien_thoai=phone,
            ngay_gio_den=when, so_nguoi=4, trang_thai="DA_XAC_NHAN",
            thoi_gian_lap=min(now, when - timedelta(hours=1)), nguoi_lap=users["le_tan"],
            khu_vuc_mong_muon=area.ten_khu_vuc, ghi_chu="Khách giả lập để kiểm tra lịch bàn")
        reconcile(table, now)
