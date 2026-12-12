"""Ca phục vụ mẫu dành cho thành viên kiểm tra các màn hình."""
from datetime import timedelta
from uuid import uuid4

from django.core.management.base import CommandError
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.approvals.services import decide as decide_item
from apps.billing import services as billing
from apps.kitchen.services import operate, stock
from apps.menu.models import DanhMuc, MonAn
from apps.orders.models import LuotGuiBep
from apps.orders.services import open_table, send_items
from apps.reports.services import shift
from apps.reservations.models import PhieuDat
from apps.reservations.services import cancel, check_in, reconcile
from apps.tables.models import Ban, KhuVuc
from apps.tables.services import change_tables

# Mã lượt gửi bếp đánh dấu từng phần ca mẫu. Dùng UUID như các lượt thông thường.
# URL phiếu bếp vẫn hỗ trợ mã cũ. Bản trước dùng chuỗi "ca-mau-…", làm MH11/MH22 lỗi 500.
INITIAL_MARKER = "519b91a9-8f80-4c92-8b38-29f9783a5329"
REVIEW_MARKER = "209c506f-b563-41f6-b784-3764c18adde0"
LEGACY_MARKERS = {"ca-mau-D01-v1": INITIAL_MARKER, "ca-mau-D08-v2": REVIEW_MARKER}


def seed_scenario():
    # DB đã nạp bằng bản cũ: đổi mã sang UUID, giữ nguyên tiến độ thao tác.
    for old, new in LEGACY_MARKERS.items():
        LuotGuiBep.objects.filter(ma_gui=old).update(ma_gui=new)
    seed_initial_scenario()
    seed_review_scenario()


def seed_initial_scenario():
    # Lượt gửi bếp được lưu cả sau khi đóng order. Lệnh gọi giữ khóa seed
    # và một giao dịch chung, nên dấu này chỉ xuất hiện khi tạo đủ cả ca.
    marker = INITIAL_MARKER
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


def seed_review_scenario():
    marker = REVIEW_MARKER
    if LuotGuiBep.objects.filter(ma_gui=marker).exists():
        return
    area = KhuVuc.objects.get(ten_khu_vuc="Khu demo")
    keys = [f"D{i:02}" for i in range(8, 23)]
    if Ban.objects.filter(pk__in=keys).exists():
        raise CommandError("Mã bàn D08–D22 đã được sử dụng.")
    for key in keys:
        Ban.objects.create(pk=key, ma_khu_vuc=area, so_cho=8, trang_thai="TRONG")
    users = NhanVien.objects.in_bulk(field_name="ten_dang_nhap")
    waiter, cook = users["phuc_vu"], users["bep"]
    manager, cashier = users["quan_ly"], users["thu_ngan"]
    category = DanhMuc.objects.get(ten_danh_muc="Món ăn")
    dishes = []
    for name, price in [("Nem cua demo", 65000), ("Ngô chiên demo", 45000),
                        ("Sườn nướng demo", 95000), ("Nấm xào demo", 55000)]:
        if MonAn.objects.filter(ten_mon=name).exists():
            raise CommandError(f"Món mẫu đã tồn tại: {name}")
        dishes.append(MonAn.objects.create(ma_danh_muc=category, ten_mon=name, don_vi_tinh="phần",
                                           don_gia=price, dang_ban=True, het_mon=False))

    def prepare(key, stages):
        order = open_table(waiter, key, 3)
        items = [(dishes[i].pk, "", 1) for i in range(len(stages))]
        lines = send_items(waiter, order.pk, marker if key == "D08" else str(uuid4()), items)["lines"]
        steps = [(cook, "start", "CHO"), (cook, "finish", "DANG_LAM"), (waiter, "serve", "XONG")]
        for line, stage in zip(lines, stages, strict=True):
            for actor, action, expected in steps[:stage]:
                operate(actor, order.pk, line, str(uuid4()),
                        {"action": action, "expected": expected, "original": 1})
        return order, lines

    def review_item(order, line, action, expected, reason, decision=None):
        result = operate(waiter, order.pk, line, str(uuid4()), {
            "action": action, "expected": expected, "original": 1, "quantity": 1, "reason": reason})
        if decision is not None:
            decide_item(manager, result["approval"], decision,
                        "Đã đối chiếu với bếp" if decision else "Khách xác nhận vẫn dùng món")

    main, lines = prepare("D08", [1, 2, 3, 0])
    review_item(main, lines[0], "cancel", "DANG_LAM", "Khách gọi nhầm món")
    review_item(main, lines[1], "free", "XONG", "Món giao chậm")
    other, more = prepare("D09", [1, 2, 0])
    review_item(other, more[0], "cancel", "DANG_LAM", "Khách đổi món", True)
    review_item(other, more[1], "free", "XONG", "Khách đề nghị miễn phí", False)
    change_tables(waiter, "merge", "D08", main.pk, [("D09", other.pk)])
    stock(cook, dishes[3].pk, True, "Hết nấm cho ca hôm nay")
    prepare("D10", [0, 1, 2])
    for key, decision in [("D11", True), ("D12", False), ("D13", None),
                          ("D14", None), ("D15", None)]:
        order, _ = prepare(key, [3, 3])
        billing.queue(waiter, order.pk)
        bill = billing.draft(cashier, order.pk)
        if key in ("D11", "D12", "D13"):
            req = billing.discount(cashier, bill.pk, amount=20000, reason="Ưu đãi đoàn khách demo")
            if decision is not None:
                billing.decide(manager, req.pk, decision,
                               "Đã xác minh ưu đãi" if decision else "Chưa đủ điều kiện ưu đãi")
        elif key == "D14":
            billing.pay(cashier, bill.pk, "TIEN_MAT", bill.tong_tien, 0)
        else:
            billing.pay(cashier, bill.pk, "CHUYEN_KHOAN", 0, bill.tong_tien)

    now = timezone.localtime()
    # Phiếu trong ngày dùng mốc tương đối để kiểm tra cả ngoài giờ phục vụ.
    for key, minutes, status, name in [
        ("D16", 10, "upcoming", "Nhóm Linh"), ("D17", 25, "upcoming", "Nhóm Quân"),
        ("D18", 0, "arrived", "Nhóm Vân"), ("D19", 45, "cancelled", "Nhóm Bình"),
        ("D20", -60, "absent", "Nhóm Hoa"), ("D21", 90, "upcoming", "Nhóm Đức"),
    ]:
        table = Ban.objects.get(pk=key)
        when = now + timedelta(minutes=minutes)
        ticket = PhieuDat.objects.create(
            ma_phieu=f"PD-DEMO-{key}", ma_ban=table, ten_khach=f"{name} (demo)",
            so_dien_thoai=f"09000000{key[1:]}", ngay_gio_den=when, so_nguoi=4,
            trang_thai="DA_XAC_NHAN", thoi_gian_lap=now - timedelta(hours=2),
            nguoi_lap=users["le_tan"], khu_vuc_mong_muon=area.ten_khu_vuc)
        reconcile(table, now)
        if status == "arrived":
            check_in(users["le_tan"], ticket.pk, ticket.so_dien_thoai)
        elif status == "cancelled":
            cancel(users["le_tan"], ticket.pk, "Khách demo đổi lịch")
