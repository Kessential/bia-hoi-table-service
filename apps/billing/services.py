from contextlib import nullcontext
from datetime import time
from decimal import ROUND_HALF_UP, Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Count, OuterRef, Subquery
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.accounts.services import record_event, require_role
from apps.approvals.models import YeuCauDuyet
from apps.orders.events import notify
from apps.orders.models import ChiTietOrder, Order
from apps.tables.models import Ban
from apps.tables.services import closing_group

from .models import ChiTietHoaDon, HoaDon, KhuyenMai, Voucher


def check(condition, message):
    if not condition:
        raise ValidationError(message)


def dong(value):
    return Decimal(value).quantize(Decimal(1), rounding=ROUND_HALF_UP)


def locked(order_id):
    key = Order.objects.values_list("ma_ban_id", flat=True).get(pk=order_id)
    table = Ban.objects.select_for_update().get(pk=key)
    order = Order.objects.select_for_update().get(pk=order_id)
    check(order.ma_ban_id == key, "Order vừa chuyển bàn.")
    return order, table


def items(order):
    rows = list(
        ChiTietOrder.objects.select_for_update(of=("self",))
        .select_related("ma_mon")
        .filter(ma_order=order)
        .order_by("pk")
    )
    blocked = [
        f"{r.ma_mon.ten_mon} (#{r.pk}, {r.get_trang_thai_display()})"
        for r in rows
        if r.trang_thai in ("CHO", "DANG_LAM", "XONG")
    ]
    check(not blocked, "Món chặn thanh toán: " + ", ".join(blocked))
    return rows, [r for r in rows if r.trang_thai == "DA_PHUC_VU"]


@transaction.atomic
def queue(actor, order_id):
    require_role(actor, "PHUC_VU")
    order, table = locked(order_id)
    check(
        order.trang_thai == "DANG_MO" and table.trang_thai in ("CO_KHACH", "CHO_THANH_TOAN"),
        "Bàn không còn phục vụ.",
    )
    rows, served = items(order)
    check(rows, "Order rỗng. Gửi đề nghị đóng không thu.")
    estimate_total(served)
    table.trang_thai = "CHO_THANH_TOAN"
    table.save(update_fields=["trang_thai"])
    notify(order.pk)


def price(bill, reduction):
    check(bill.tien_mon <= 999999999999, "Tiền món vượt giới hạn lưu chứng từ.")
    check(
        0 <= reduction <= bill.tien_mon + dong(bill.tien_mon * Decimal(".05")),
        "Mức giảm không hợp lệ.",
    )
    bill.giam_gia = reduction
    bill.phi_phuc_vu = dong(bill.tien_mon * Decimal(".05"))
    base = bill.tien_mon + bill.phi_phuc_vu - reduction
    bill.vat = dong(base * Decimal(".08"))
    bill.tong_tien = base + bill.vat
    check(bill.tong_tien <= 999999999999, "Tổng tiền vượt giới hạn lưu chứng từ.")


def estimate_total(served):
    estimate = HoaDon(tien_mon=sum(row.don_gia * row.so_luong for row in served))
    price(estimate, 0)
    return estimate.tong_tien


def snapshot(lines):
    return [(r.pk, r.so_luong, r.so_luong * r.don_gia) for r in lines]


def ensure_snapshot(bill, lines):
    saved = ChiTietHoaDon.objects.filter(ma_hoa_don=bill).order_by("ma_chi_tiet_id")
    check(lines, "Không còn món tính tiền. Gửi đề nghị đóng không thu.")
    check(
        snapshot(lines) == list(saved.values_list("ma_chi_tiet_id", "so_luong", "thanh_tien")),
        "Dòng món đã thay đổi. Lập lại tạm tính.",
    )


@transaction.atomic
def draft(actor, order_id):
    require_role(actor, "THU_NGAN")
    order, table = locked(order_id)
    check(
        order.trang_thai == "DANG_MO" and table.trang_thai == "CHO_THANH_TOAN",
        "Bàn chưa chờ thanh toán.",
    )
    _, lines = items(order)
    check(lines, "Không có món tính tiền. Gửi đề nghị đóng không thu.")
    bill = HoaDon.objects.filter(ma_order=order, trang_thai="TAM_TINH").first()
    if bill:
        try:
            ensure_snapshot(bill, lines)
            return bill
        except ValidationError:
            retire(order, actor, "Lập lại tạm tính do dòng món thay đổi.")
    bill = HoaDon(
        ma_order=order, trang_thai="TAM_TINH", tien_mon=sum(r.don_gia * r.so_luong for r in lines)
    )
    price(bill, 0)
    bill.save()
    ChiTietHoaDon.objects.bulk_create(
        [
            ChiTietHoaDon(ma_hoa_don=bill, ma_chi_tiet_id=k, so_luong=q, thanh_tien=v)
            for k, q, v in snapshot(lines)
        ]
    )
    notify(order.pk)
    return bill


def retire(order, actor, reason, closing_request=None):
    HoaDon.objects.filter(ma_order=order, trang_thai="TAM_TINH").update(trang_thai="DA_HUY")
    kinds = ["GIAM_GIA", "BO_VE", "DONG_KHONG_THU_TIEN"]
    if closing_request and closing_request.loai == "BO_VE":
        kinds.append("MIEN_PHI")
    pending = YeuCauDuyet.objects.filter(
        ma_order=order, loai__in=kinds, trang_thai="CHO_DUYET"
    )
    if closing_request:
        pending = pending.exclude(pk=closing_request.pk)
    for req in pending.order_by("pk"):
        req.trang_thai = "DA_HUY"
        req.thoi_gian_duyet = timezone.now()
        req.ly_do_quyet_dinh = reason
        fields = ["trang_thai", "ly_do_quyet_dinh", "thoi_gian_duyet"]
        if req.loai == "MIEN_PHI":
            req.nguoi_duyet = actor
            fields.append("nguoi_duyet")
            req.ly_do_quyet_dinh = f"Đã duyệt Bỏ về #{closing_request.pk}, order đã đóng."
        req.save(update_fields=fields)
        record_event(actor, "HUY", "yeu_cau_duyet", req.pk, req.ly_do_quyet_dinh, req)


@transaction.atomic
def resume(actor, order_id):
    require_role(actor, "THU_NGAN")
    order, table = locked(order_id)
    check(
        order.trang_thai == "DANG_MO" and table.trang_thai == "CHO_THANH_TOAN",
        "Bàn đã đổi trạng thái.",
    )
    retire(order, actor, "Khách quay lại phục vụ.")
    table.trang_thai = "CO_KHACH"
    table.save(update_fields=["trang_thai"])
    notify(order.pk)


def divide(bill, count):
    check(1 <= count <= 1000, "Số phần từ 1 đến 1000.")
    share = int(bill.tong_tien) // count
    return [share] * (count - 1) + [bill.tong_tien - share * (count - 1)]


def allocate(total, weights):
    """Chia total theo tỷ trọng weights: làm tròn ROUND_HALF_UP trên phần cộng dồn,
    nên tổng các phần luôn đúng bằng total và phần cuối nhận phần còn lại."""
    whole = sum(weights)
    parts, previous, running = [], Decimal(0), Decimal(0)
    for weight in weights:
        running += weight
        current = dong(Decimal(total) * running / whole) if whole else Decimal(0)
        parts.append(current - previous)
        previous = current
    return parts


def split_items(bill, groups):
    """MH31 theo món (D2): chỉ chia phần hiển thị, không lưu hóa đơn con.

    groups là danh sách các phần, mỗi phần gồm (ma_chi_tiet, số lượng). Tiền món,
    phí phục vụ, giảm giá và VAT của hóa đơn được phân bổ theo tỷ trọng tiền món
    từng phần; cần thu = tiền món + phí − giảm + VAT nên tổng các phần bằng tổng hóa đơn.
    """
    rows = {r.ma_chi_tiet_id: r for r in ChiTietHoaDon.objects.filter(ma_hoa_don=bill)}
    counts = {}
    weights, units = [], []
    for group in groups:
        subtotal = Decimal(0)
        check(group, "Mỗi phần cần ít nhất một món.")
        for key, quantity in group:
            check(key in rows and quantity > 0, "Số lượng phân bổ không hợp lệ.")
            counts[key] = counts.get(key, 0) + quantity
            subtotal += rows[key].thanh_tien * quantity / rows[key].so_luong
        weights.append(subtotal)
        units.append(sum(q for _, q in group))
    left = sum(r.so_luong for r in rows.values()) - sum(counts.values())
    check(
        counts == {k: r.so_luong for k, r in rows.items()},
        f"Còn {left} phần món chưa được phân bổ." if left > 0 else "Phân bổ vượt số lượng món.",
    )
    columns = {
        name: allocate(getattr(bill, name), weights)
        for name in ("tien_mon", "phi_phuc_vu", "giam_gia", "vat")
    }
    # Khi làm tròn riêng khiến mức giảm vượt tiền món cộng phí, chia lại
    # theo số đồng thực có. Mỗi phần giảm tối đa bằng trọng số nguyên của nó.
    gross = [base + fee for base, fee in zip(columns["tien_mon"], columns["phi_phuc_vu"])]
    if any(cut > cap for cut, cap in zip(columns["giam_gia"], gross)):
        columns["giam_gia"] = allocate(bill.giam_gia, gross)
    parts = []
    for i, count in enumerate(units):
        base, fee, cut, vat = (columns[n][i] for n in ("tien_mon", "phi_phuc_vu", "giam_gia", "vat"))
        parts.append(
            {"units": count, "base": base, "fee": fee, "discount": cut, "vat": vat,
             "total": base + fee - cut + vat}
        )
    return parts


def divide_items(bill, groups):
    return [part["total"] for part in split_items(bill, groups)]


def request(actor, order, kind, reason, **fields):
    check(reason.strip() and len(reason) <= 255, "Nhập lý do từ 1 đến 255 ký tự.")
    pending = YeuCauDuyet.objects.filter(ma_order=order, loai=kind, trang_thai="CHO_DUYET").first()
    if pending:
        check(
            pending.nguoi_yeu_cau_id == actor.pk
            and pending.ly_do == reason
            and all(getattr(pending, k) == v for k, v in fields.items()),
            "Đã có yêu cầu đang chờ.",
        )
        return pending
    notify(order.pk)
    return YeuCauDuyet.objects.create(
        ma_order=order,
        loai=kind,
        ly_do=reason,
        nguoi_yeu_cau=actor,
        trang_thai="CHO_DUYET",
        thoi_gian_yeu_cau=timezone.now(),
        **fields,
    )


def check_program(order, bill, promo, now, used_count):
    check(
        promo.tu_ngay <= now.date() and (not promo.den_ngay or now.date() <= promo.den_ngay),
        "Voucher ngoài thời hạn.",
    )
    check(
        order.so_khach >= (promo.so_khach_toi_thieu or 0)
        and bill.tien_mon >= (promo.don_toi_thieu or 0),
        "Chưa đủ số khách hoặc tiền món.",
    )
    if promo.gio_ap_dung:
        try:
            start, end = [
                time.fromisoformat(t.strip())
                for t in promo.gio_ap_dung.replace("–", "-").split("-")
            ]
        except ValueError:
            raise ValidationError("Khung giờ voucher không hợp lệ.")
        check(start <= now.time() <= end, "Ngoài khung giờ voucher.")
    check(
        promo.so_luot_toi_da is None or used_count < promo.so_luot_toi_da,
        "Chương trình đã hết lượt.",
    )


def available_programs(bill):
    """Gợi ý cho MH30. Khi áp dụng, duyệt và thu đều kiểm lại sau khóa."""
    if bill.trang_thai != "TAM_TINH" or bill.giam_gia:
        return []
    now = timezone.localtime()
    programs = KhuyenMai.objects.filter(dung_mot_lan=False).order_by("ma_chuong_trinh")
    usage = dict(
        HoaDon.objects.filter(trang_thai="DA_THANH_TOAN", ma_khuyen_mai__so_luot_toi_da__isnull=False)
        .values("ma_khuyen_mai_id")
        .annotate(total=Count("pk"))
        .values_list("ma_khuyen_mai_id", "total")
    )
    available = []
    for promo in programs:
        try:
            check_program(bill.ma_order, bill, promo, now, usage.get(promo.pk, 0))
        except ValidationError:
            continue
        available.append(promo)
    return available


def promotion_value(order, bill, promo_id, voucher):
    promo = KhuyenMai.objects.select_for_update().get(pk=promo_id)
    used = HoaDon.objects.filter(ma_khuyen_mai=promo, trang_thai="DA_THANH_TOAN")
    check_program(order, bill, promo, timezone.localtime(), used.count() if promo.so_luot_toi_da else 0)
    check(not promo.dung_mot_lan or voucher, "Chương trình yêu cầu mã voucher.")
    check(
        not promo.dung_mot_lan or not used.filter(ma_voucher=voucher).exists(),
        "Voucher đã dùng.",
    )
    return min(
        bill.tien_mon + bill.phi_phuc_vu,
        dong(
            bill.tien_mon * promo.gia_tri / 100 if promo.kieu_giam == "PHAN_TRAM" else promo.gia_tri
        ),
    )


def bill_context(bill_id):
    order_id = HoaDon.objects.values_list("ma_order_id", flat=True).get(pk=bill_id)
    order, table = locked(order_id)
    return order, table, HoaDon.objects.select_for_update().get(pk=bill_id)


@transaction.atomic
def discount(actor, bill_id, amount=0, code="", reason="Đề nghị giảm giá", *, program=""):
    actor = require_role(actor, "THU_NGAN")
    order, _, bill = bill_context(bill_id)
    check(bill.trang_thai == "TAM_TINH", "Hóa đơn đã khóa.")
    ensure_snapshot(bill, items(order)[1])
    check(sum(map(bool, (program, code, amount))) == 1, "Chỉ chọn một cách giảm giá.")
    voucher = Voucher.objects.filter(pk=code).first() if code else None
    promo = (
        voucher.ma_khuyen_mai if voucher
        else KhuyenMai.objects.filter(ma_chuong_trinh=program or code).first()
    )
    check(not (program or code) or promo, "Không tìm thấy chương trình hoặc voucher.")
    check(not bill.giam_gia and not bill.ma_voucher_id, "Không cộng dồn giảm giá.")
    if promo:
        amount = promotion_value(order, bill, promo.pk, voucher)
    check(0 < amount <= bill.tien_mon + bill.phi_phuc_vu, "Mức giảm không hợp lệ.")
    if amount * 10 > bill.tien_mon:
        return request(
            actor,
            order,
            "GIAM_GIA",
            reason,
            ma_hoa_don=bill,
            tien_giam_de_xuat=amount,
            ma_voucher=voucher,
            ma_khuyen_mai=promo,
        )
    check(
        not YeuCauDuyet.objects.filter(ma_hoa_don=bill, trang_thai="CHO_DUYET").exists(),
        "Đang chờ duyệt.",
    )
    price(bill, amount)
    bill.ma_voucher = voucher
    bill.ma_khuyen_mai = promo
    bill.save()
    notify(order.pk)


def payment_blockers(order_id):
    return YeuCauDuyet.objects.filter(
        ma_order_id=order_id,
        trang_thai="CHO_DUYET",
        loai__in=["GIAM_GIA", "BO_VE", "DONG_KHONG_THU_TIEN", "MIEN_PHI"],
    )


@transaction.atomic
def pay(actor, bill_id, method, cash, transfer, expected=None, company=None):
    actor = require_role(actor, "THU_NGAN")
    # Khóa các bàn trong closing_group trước khóa order để tương thích với P5.
    bill = HoaDon.objects.get(pk=bill_id)

    def replay(receipt):
        check(
            receipt.thu_ngan_id == actor.pk
            and receipt.hinh_thuc_tt == method
            and receipt.chuyen_khoan == transfer
            and cash == receipt.tien_khach_dua
            and (expected is None or expected == receipt.tong_tien)
            and all((getattr(receipt, k) or "") == (v or "") for k, v in (company or {}).items()),
            "Hóa đơn đã được thu.",
        )
        return receipt

    if bill.trang_thai == "DA_THANH_TOAN":
        return replay(bill)
    try:
        replacement = bool(bill.ma_hoa_don_goc_id)
        group = (
            nullcontext(locked(bill.ma_order_id)[0])
            if replacement
            else closing_group(bill.ma_order_id)
        )
        with group as order:
            bill.refresh_from_db()
            check(
                bill.trang_thai == "TAM_TINH"
                and (
                    order.trang_thai == "DA_THANH_TOAN"
                    if replacement
                    else order.ma_ban.trang_thai == "CHO_THANH_TOAN"
                ),
                "Hóa đơn đã khóa.",
            )
            ensure_snapshot(bill, items(order)[1])
            if expected is not None and expected != bill.tong_tien:
                raise ValidationError(
                    "Tổng vừa thay đổi. Mở lại hóa đơn để đối chiếu trước khi thu.",
                    code="stale_total",
                )
            check(not payment_blockers(order.pk).exists(), "Đang chờ duyệt.")
            if bill.ma_khuyen_mai_id:
                check(
                    promotion_value(order, bill, bill.ma_khuyen_mai_id, bill.ma_voucher)
                    == bill.giam_gia,
                    "Voucher đã thay đổi.",
                )
            total = bill.tong_tien
            check(
                cash >= 0
                and transfer >= 0
                and (
                    (method == "TIEN_MAT" and transfer == 0 and cash >= total)
                    or (method == "CHUYEN_KHOAN" and cash == 0 and transfer == total)
                    or (method == "KET_HOP" and 0 < transfer < total and cash + transfer == total)
                ),
                "Kiểm tra phương thức và số tiền nhận.",
            )
            # UC28 có thể đã đổi quyền trong lúc chờ khóa bàn hoặc nhân viên.
            actor = NhanVien.objects.select_for_update().get(pk=actor.pk)
            if not actor.is_active or actor.ma_vai_tro_id != "THU_NGAN":
                raise PermissionDenied("Không có quyền")
            for field in ("ma_so_thue", "ten_doanh_nghiep", "dia_chi_doanh_nghiep", "email_nhan"):
                value = (company or {}).get(field)
                setattr(bill, field, value)
            bill.tien_khach_dua = cash
            bill.hinh_thuc_tt, bill.tien_mat, bill.chuyen_khoan = method, total - transfer, transfer
            bill.trang_thai, bill.thu_ngan, bill.thoi_gian_tt = (
                "DA_THANH_TOAN",
                actor,
                timezone.now(),
            )
            bill.save()
            # Chốt tên trong cùng giao dịch thu, kể cả chứng từ thay thế.
            names = ChiTietOrder.objects.filter(pk=OuterRef("ma_chi_tiet_id"))
            ChiTietHoaDon.objects.filter(ma_hoa_don=bill).update(
                ten_mon_khi_thu=Subquery(names.values("ma_mon__ten_mon"))
            )
            if not replacement:
                order.thoi_gian_dong, order.trang_thai = bill.thoi_gian_tt, "DA_THANH_TOAN"
                order.save(update_fields=["thoi_gian_dong", "trang_thai"])
            record_event(actor, "THU_TIEN", "hoa_don", bill.pk)
    except ValidationError:
        bill.refresh_from_db()
        if bill.trang_thai == "DA_THANH_TOAN":
            return replay(bill)
        raise
    return bill


@transaction.atomic
def request_close(actor, order_id, reason, loss=False):
    actor = require_role(actor, "PHUC_VU", "THU_NGAN")
    order, table = locked(order_id)
    rows, served = items(order)
    if not loss:
        require_role(actor, "THU_NGAN" if rows else "PHUC_VU")
    check(
        order.trang_thai == "DANG_MO"
        and table.trang_thai == ("CHO_THANH_TOAN" if rows else "CO_KHACH"),
        "Sai trạng thái bàn.",
    )
    check(bool(served) == loss, "Kiểm tra lại các món tính tiền.")
    bill = HoaDon.objects.filter(ma_order=order, trang_thai="TAM_TINH").first() if loss else None
    return request(
        actor, order, "BO_VE" if loss else "DONG_KHONG_THU_TIEN", reason, ma_hoa_don=bill
    )


@transaction.atomic
def request_void(actor, bill_id, reason):
    actor = require_role(actor, "THU_NGAN")
    order, _, bill = bill_context(bill_id)
    check(bill.trang_thai == "DA_THANH_TOAN", "Chỉ hủy được hóa đơn đã thu.")
    return request(actor, order, "HUY_HOA_DON", reason, ma_hoa_don=bill)


def is_own_void(actor, req):
    """UC25 tách người lập và người quyết định, kể cả sau khi đổi vai trò."""
    return req.loai == "HUY_HOA_DON" and req.nguoi_yeu_cau_id == actor.pk


@transaction.atomic
def decide(actor, request_id, approve, reason):
    actor = require_role(actor, "QUAN_LY")
    req = YeuCauDuyet.objects.get(pk=request_id)
    check(
        req.loai in ("BO_VE", "DONG_KHONG_THU_TIEN", "GIAM_GIA", "HUY_HOA_DON"), "Sai loại yêu cầu."
    )
    check(reason.strip() and len(reason) <= 255, "Cần lý do quyết định.")
    # Khóa cùng thứ tự với thu tiền, kể cả bàn phụ của nhóm.
    source = Order.objects.values_list("ma_ban_id", flat=True).get(pk=req.ma_order_id)
    from django.db.models import Q

    list(
        Ban.objects.select_for_update()
        .filter(Q(pk=source) | Q(ma_ban_chinh_id=source))
        .order_by("pk")
    )
    order, table = locked(req.ma_order_id)
    req.refresh_from_db()
    if is_own_void(actor, req):
        raise PermissionDenied("Cần quản lý khác xử lý đề nghị này.")
    if req.trang_thai != "CHO_DUYET":
        return req
    bill = req.ma_hoa_don
    if approve and req.loai in ("BO_VE", "DONG_KHONG_THU_TIEN"):
        with closing_group(order.pk) as order:
            rows, served = items(order)
            loss = req.loai == "BO_VE"
            check(
                bool(served) == loss
                and (loss or bool(rows) == (req.nguoi_yeu_cau.ma_vai_tro_id == "THU_NGAN"))
                and table.trang_thai == ("CHO_THANH_TOAN" if rows else "CO_KHACH"),
                "Điều kiện đóng đã đổi.",
            )
            if loss:
                current = HoaDon.objects.filter(ma_order=order, trang_thai="TAM_TINH").first()
                if current:
                    ensure_snapshot(current, served)
                    bill = current
                else:
                    bill = HoaDon(tien_mon=sum(r.don_gia * r.so_luong for r in served))
                    price(bill, 0)
                check(bill.tong_tien > 0, "Order không còn khoản phải thu.")
                order.tien_that_thu = bill.tong_tien
            retire(order, actor, reason, closing_request=req)
            order.thoi_gian_dong = timezone.now()
            order.trang_thai = "BO_VE" if loss else "DONG_KHONG_THU_TIEN"
            order.save()
    elif approve and req.loai == "GIAM_GIA":
        check(bill.trang_thai == "TAM_TINH", "Hóa đơn đã khóa.")
        ensure_snapshot(bill, items(order)[1])
        if req.ma_khuyen_mai_id:
            check(
                promotion_value(order, bill, req.ma_khuyen_mai_id, req.ma_voucher)
                == req.tien_giam_de_xuat,
                "Voucher đã thay đổi.",
            )
        price(bill, req.tien_giam_de_xuat)
        bill.ma_voucher, bill.ma_khuyen_mai = req.ma_voucher, req.ma_khuyen_mai
        bill.save()
    elif approve and req.loai == "HUY_HOA_DON":
        check(bill.trang_thai == "DA_THANH_TOAN", "Hóa đơn không còn hiệu lực.")
        NhanVien.objects.select_for_update().get(pk=bill.thu_ngan_id)
        bill.trang_thai = "DA_HUY"
        bill.save(update_fields=["trang_thai"])
    req.trang_thai = "DA_DUYET" if approve else "TU_CHOI"
    req.nguoi_duyet, req.thoi_gian_duyet, req.ly_do_quyet_dinh = actor, timezone.now(), reason
    req.save()
    record_event(actor, "DUYET" if approve else "TU_CHOI", "yeu_cau_duyet", req.pk, reason, req)
    notify(order.pk)
    return req


@transaction.atomic
def clean(actor, key):
    require_role(actor, "PHUC_VU")
    table = Ban.objects.select_for_update().get(pk=key)
    check(table.trang_thai == "DANG_DON", "Bàn chưa ở trạng thái Đang dọn.")
    record_event(actor, "DON_BAN", "ban", table.pk)
    table.trang_thai = "TRONG"
    table.save(update_fields=["trang_thai"])
    notify()


@transaction.atomic
def replace(actor, bill_id):
    require_role(actor, "THU_NGAN")
    order, _, original = bill_context(bill_id)
    check(
        order.trang_thai == "DA_THANH_TOAN"
        and original.trang_thai == "DA_HUY"
        and original.thoi_gian_tt,
        "Chỉ lập thay từ hóa đơn đã thu bị hủy.",
    )
    existing = HoaDon.objects.filter(ma_hoa_don_goc=original).first()
    if existing:
        return existing
    check(
        not HoaDon.objects.filter(ma_order=order).exclude(trang_thai="DA_HUY").exists(),
        "Order đang có hóa đơn hiệu lực.",
    )
    bill = HoaDon(
        ma_order=order, ma_hoa_don_goc=original, tien_mon=original.tien_mon, trang_thai="TAM_TINH"
    )
    price(bill, 0)
    bill.save()
    rows = ChiTietHoaDon.objects.filter(ma_hoa_don=original)
    ChiTietHoaDon.objects.bulk_create(
        [
            ChiTietHoaDon(
                ma_hoa_don=bill,
                ma_chi_tiet_id=r.ma_chi_tiet_id,
                so_luong=r.so_luong,
                thanh_tien=r.thanh_tien,
            )
            for r in rows
        ]
    )
    return bill


@transaction.atomic
def remove_discount(actor, bill_id):
    require_role(actor, "THU_NGAN")
    _, _, bill = bill_context(bill_id)
    check(bill.trang_thai == "TAM_TINH", "Hóa đơn đã khóa.")
    check(
        not YeuCauDuyet.objects.filter(ma_hoa_don=bill, trang_thai="CHO_DUYET").exists(),
        "Rút yêu cầu đang chờ trước.",
    )
    price(bill, 0)
    bill.ma_voucher = bill.ma_khuyen_mai = None
    bill.save()
    notify(bill.ma_order_id)


@transaction.atomic
def withdraw(actor, request_id, reason):
    actor = require_role(actor, "THU_NGAN")
    req = YeuCauDuyet.objects.get(pk=request_id, loai="GIAM_GIA", nguoi_yeu_cau=actor)
    locked(req.ma_order_id)
    req.refresh_from_db()
    check(
        req.trang_thai == "CHO_DUYET" and reason.strip(),
        "Chỉ rút yêu cầu đang chờ và phải nhập lý do.",
    )
    req.trang_thai, req.ly_do_quyet_dinh = "DA_HUY", reason
    req.thoi_gian_duyet = timezone.now()
    req.save()
    record_event(actor, "HUY", "yeu_cau_duyet", req.pk, reason, req)
    notify(req.ma_order_id)
