from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db.models import Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from apps.accounts.services import require_role
from apps.approvals.models import YeuCauDuyet
from apps.orders.models import ChiTietOrder, Order
from apps.reports.models import BienBanChotCa, HoaDonHuyTrongCa
from apps.reports.services import shift, shift_cashiers
from apps.tables.models import Ban

from . import services as svc
from .forms import Payment, Shift
from .models import ChiTietHoaDon, HoaDon


def reason(data):
    value = data.get("reason", "").strip()
    svc.check(0 < len(value) <= 255, "Nhập lý do từ 1 đến 255 ký tự.")
    return value


def integer(data, field):
    value = data.get(field, "")
    svc.check(
        value.isascii() and value.isdecimal() and len(value) <= 12,
        "Số tiền hoặc số phần không hợp lệ.",
    )
    return int(value)


def feedback(request, exc):
    return render(request, "billing_error.html", {"error": " ".join(exc.messages)}, status=409)


BILLING_REQUESTS = ["GIAM_GIA", "HUY_HOA_DON", "BO_VE", "DONG_KHONG_THU_TIEN"]
BLOCKED_LINES = ("CHO", "DANG_LAM", "XONG")


def queue_orders():
    """Bàn chờ thanh toán cho cột trái: dòng món, tạm tính đang mở, số tiền và lý do đang khóa."""
    from collections import defaultdict

    orders = list(
        Order.objects.filter(trang_thai="DANG_MO", ma_ban__trang_thai="CHO_THANH_TOAN").order_by(
            "ma_ban_id"
        )
    )
    keys = [o.pk for o in orders]
    order_lines = defaultdict(list)
    for row in (
        ChiTietOrder.objects.filter(ma_order_id__in=keys).select_related("ma_mon").order_by("pk")
    ):
        order_lines[row.ma_order_id].append(row)
    drafts = {
        b.ma_order_id: b for b in HoaDon.objects.filter(ma_order_id__in=keys, trang_thai="TAM_TINH")
    }
    waiting = defaultdict(list)
    for req in YeuCauDuyet.objects.filter(
        ma_order_id__in=keys,
        trang_thai="CHO_DUYET",
        loai__in=["GIAM_GIA", "BO_VE", "DONG_KHONG_THU_TIEN", "MIEN_PHI"],
    ).order_by("pk"):
        waiting[req.ma_order_id].append(req)
    for order in orders:
        order.lines = order_lines[order.pk]
        order.blocked = any(r.trang_thai in BLOCKED_LINES for r in order.lines)
        order.unserved = [r for r in order.lines if r.trang_thai in BLOCKED_LINES]
        order.billable = any(r.trang_thai == "DA_PHUC_VU" for r in order.lines)
        order.draft = drafts.get(order.pk)
        order.pending = waiting[order.pk]
        if order.draft:
            order.amount = order.draft.tong_tien
        else:
            try:
                order.amount = svc.estimate_total(r for r in order.lines if r.trang_thai == "DA_PHUC_VU")
            except ValidationError as exc:
                order.price_error = exc.messages[0]
                order.blocked = True
    return orders


@login_required
def desk(request):
    actor = require_role(request.user, "THU_NGAN", "QUAN_LY")
    history = HoaDon.objects.select_related("ma_order", "thu_ngan", "ma_khuyen_mai").order_by("-pk")
    requests = (
        YeuCauDuyet.objects.filter(loai__in=BILLING_REQUESTS)
        .select_related("ma_order", "ma_hoa_don", "nguoi_duyet", "nguoi_yeu_cau__ma_vai_tro")
        .order_by("-pk")
    )
    from collections import defaultdict

    lookup = request.resolver_match.url_name != "billing"
    lines = defaultdict(list)
    for row in (
        ChiTietOrder.objects.select_related("ma_mon")
        .filter(ma_order_id__in=(requests if lookup else requests.filter(trang_thai="CHO_DUYET")).values("ma_order_id"))
        .order_by("pk")
    ):
        lines[row.ma_order_id].append(row)
    orders = queue_orders()
    selected = None
    wanted = request.GET.get("order", "")
    if orders:
        selected = next((o for o in orders if str(o.pk) == wanted), orders[0])
    if (
        actor.ma_vai_tro_id == "THU_NGAN"
        and request.resolver_match.url_name == "billing"
        and not wanted  # URL có order giữ thao tác xử lý bàn khi tắt JavaScript.
        and selected and selected.draft
    ):
        return redirect("bill", selected.draft.pk)
    requests = list(requests)
    if lookup:
        items = defaultdict(list)
        decisions = defaultdict(list)
        for item in ChiTietHoaDon.objects.select_related("ma_chi_tiet__ma_mon").order_by("ma_chi_tiet_id"):
            items[item.ma_hoa_don_id].append(item)
        for req in requests:
            decisions[req.ma_hoa_don_id].append(req)
        for bill in history:
            bill.items = items[bill.pk]
            bill.decisions = decisions[bill.pk]
            bill.change = (bill.tien_khach_dua or 0) - (bill.tien_mat or 0)
    for req in requests:
        req.lines = lines[req.ma_order_id]
        req.own_void = svc.is_own_void(actor, req)
        if req.loai == "BO_VE" and not req.ma_hoa_don_id and req.trang_thai == "CHO_DUYET":
            try:
                req.outstanding = svc.estimate_total(r for r in req.lines if r.trang_thai == "DA_PHUC_VU")
            except ValidationError as exc:
                req.price_error = exc.messages[0]
        if req.loai == "GIAM_GIA" and req.ma_hoa_don_id and req.trang_thai == "CHO_DUYET":
            # Lưới số liệu khi duyệt giảm giá: tổng trước giảm và tổng nếu duyệt, tính như services.price.
            before, after = HoaDon(tien_mon=req.ma_hoa_don.tien_mon), HoaDon(
                tien_mon=req.ma_hoa_don.tien_mon
            )
            svc.price(before, 0)
            try:
                svc.price(after, req.tien_giam_de_xuat or 0)
                req.after = after.tong_tien
            except ValidationError:
                req.after = None
            req.before = before.tong_tien
            base = req.ma_hoa_don.tien_mon
            req.rate = (
                svc.dong((req.tien_giam_de_xuat or 0) * 1000 / base) / 10 if base else None
            )
            req.over = bool(base) and (req.tien_giam_de_xuat or 0) * 10 > base
    review = sorted((r for r in requests if r.trang_thai == "CHO_DUYET"), key=lambda r: r.pk)
    revenue = (
        history.filter(trang_thai="DA_THANH_TOAN").aggregate(total=Sum("tong_tien"))["total"] or 0
    )
    return render(
        request,
        "billing_desk.html",
        {
            "actor": actor,
            "orders": orders,
            "selected": selected,
            "requests": requests,
            "open_requests": len(review),
            "review": review,
            "decided": len(requests) - len(review),
            "bills": history,
            "revenue": revenue,
        },
    )


@login_required
@require_POST
def order_action(request, order_id, action):
    actor = request.user
    try:
        if action == "queue":
            svc.queue(actor, order_id)
            return redirect("floor")
        if action == "draft":
            return redirect("bill", svc.draft(actor, order_id).pk)
        if action == "resume":
            svc.resume(actor, order_id)
        elif action in ("close", "loss"):
            svc.request_close(actor, order_id, reason(request.POST), loss=action == "loss")
        else:
            raise Http404
    except ValidationError as exc:
        return feedback(request, exc)
    except ObjectDoesNotExist:
        raise Http404
    return redirect("floor" if actor.ma_vai_tro_id == "PHUC_VU" else "billing")


@login_required
@require_POST
def clean(request, table):
    try:
        svc.clean(request.user, table)
    except ValidationError as exc:
        return feedback(request, exc)
    except ObjectDoesNotExist:
        raise Http404
    return redirect("floor")


@login_required
@require_POST
def decision(request, pk, action):
    try:
        if action == "withdraw":
            svc.withdraw(request.user, pk, reason(request.POST))
        elif action in ("approve", "deny"):
            data = request.POST
            if action == "approve" and data.get("reason_source") == "request":
                # Duyệt giảm giá bằng chính lý do thu ngân đã ghi (MH33); vẫn lưu người duyệt và thời điểm.
                req = YeuCauDuyet.objects.get(pk=pk, loai="GIAM_GIA")
                data = {"reason": req.ly_do}
            svc.decide(request.user, pk, action == "approve", reason(data))
        else:
            raise Http404
    except ValidationError as exc:
        return feedback(request, exc)
    except ObjectDoesNotExist:
        raise Http404
    return redirect("billing")


COMPANY_FIELDS = ("ma_so_thue", "ten_doanh_nghiep", "dia_chi_doanh_nghiep", "email_nhan")


def payment_form(data=None, **kwargs):
    """Phiếu thu. Ô thông tin doanh nghiệp nằm ở cột hóa đơn nên gắn về form #payment."""
    form = Payment(data, **kwargs)
    for name in COMPANY_FIELDS:
        form.fields[name].widget.attrs["form"] = "payment"
    return form


@login_required
@require_http_methods(["GET", "POST"])
def bill(request, pk):
    actor = require_role(request.user, "THU_NGAN")
    receipt = get_object_or_404(HoaDon, pk=pk)
    rows = (
        ChiTietHoaDon.objects.filter(ma_hoa_don=receipt)
        .select_related("ma_chi_tiet__ma_mon")
        .order_by("ma_chi_tiet_id")
    )
    blocked = ChiTietOrder.objects.filter(
        ma_order=receipt.ma_order, trang_thai__in=["CHO", "DANG_LAM", "XONG"]
    ).select_related("ma_mon")
    pending = svc.payment_blockers(receipt.ma_order_id)
    proposed = None
    if receipt.trang_thai == "TAM_TINH":
        for item in pending:
            if item.loai == "GIAM_GIA" and item.ma_hoa_don_id == receipt.pk:
                proposed = item
                preview = HoaDon(tien_mon=receipt.tien_mon)
                try:
                    svc.price(preview, item.tien_giam_de_xuat or 0)
                    proposed.after = preview.tong_tien
                except ValidationError:
                    proposed.after = None
                break
    parts, error, split = [], "", ""
    stale_total = False
    payment = payment_form(initial={"expected": receipt.tong_tien})
    if request.method == "POST":
        data = request.POST
        action = data.get("action")
        try:
            if action == "pay":
                payment = payment_form(data)
                if payment.is_valid():
                    args = payment.cleaned_data.copy()
                    company = {
                        k: args.pop(k)
                        for k in COMPANY_FIELDS
                    }
                    svc.pay(actor, pk, **args, company=company)
                    if receipt.trang_thai == "TAM_TINH":
                        request.session["first_receipt"] = pk
                    return redirect("receipt", pk)
            elif action == "discount":
                program = data.get("program", "").strip()
                code = data.get("code", "").strip()
                svc.discount(
                    actor,
                    pk,
                    integer(data, "amount") if data.get("amount") else 0,
                    code,
                    data.get("reason", "").strip(),
                    program=program,
                )
                return redirect("bill", pk)
            elif action == "remove":
                svc.remove_discount(actor, pk)
                return redirect("bill", pk)
            elif action == "void":
                svc.request_void(actor, pk, reason(data))
                return redirect("billing")
            elif action == "replace":
                return redirect("bill", svc.replace(actor, pk).pk)
            elif action == "equal":
                count = integer(data, "count")
                svc.check(2 <= count <= 10, "Chia đều cho 2 đến 10 người.")
                parts = [{"total": v} for v in svc.divide(receipt, count)]
            elif action == "items":
                groups = {}
                for row in rows:
                    value = data.get(f"group_{row.ma_chi_tiet_id}", "").strip()
                    # Ô rỗng là món chưa phân bổ; split_items báo số phần còn thiếu.
                    for pair in value.split(",") if value else []:
                        fields = pair.strip().split(":")
                        svc.check(
                            len(fields) in (1, 2)
                            and all(f.isascii() and f.isdecimal() and len(f) <= 10 for f in fields),
                            "Dùng nhóm:số lượng, ví dụ 1:2,2:1.",
                        )
                        group = int(fields[0])
                        quantity = int(fields[1]) if len(fields) == 2 else row.so_luong
                        svc.check(group > 0, "Nhập nhóm cho từng món.")
                        groups.setdefault(group, []).append((row.ma_chi_tiet_id, quantity))
                parts = svc.split_items(receipt, [groups[k] for k in sorted(groups)])
            else:
                raise Http404
            for n, part in enumerate(parts, 1):
                part["n"] = n
            split = action
        except ValidationError as exc:
            error = " ".join(exc.messages)
            stale_total = getattr(exc, "code", None) == "stale_total"
            if action in ("equal", "items", "discount", "remove"):
                split = action
    return render(
        request,
        "bill.html",
        {
            "bill": receipt,
            "rows": rows,
            "payment": payment,
            "stale_total": stale_total,
            "parts": parts,
            "split": split,
            "queue": queue_orders(),
            "blocked": blocked,
            "pending": pending,
            "proposed": proposed,
            "programs": svc.available_programs(receipt) if not proposed else [],
            "qr_demo": not (settings.VIETQR_BANK_BIN or settings.VIETQR_ACCOUNT),
            "error": error,
        },
        status=409 if error else 200,
    )


@login_required
def receipt(request, pk):
    require_role(request.user, "THU_NGAN")
    bill = get_object_or_404(HoaDon, pk=pk)
    original = request.session.get("first_receipt") == pk
    if original:
        del request.session["first_receipt"]
    rows = (
        ChiTietHoaDon.objects.filter(ma_hoa_don=bill)
        .select_related("ma_chi_tiet__ma_mon")
        .order_by("ma_chi_tiet_id")
    )
    return render(
        request,
        "receipt.html",
        {
            "bill": bill,
            "rows": rows,
            "original": original,
            # In lại bản sao: trang tự mở hộp thoại in; bản gốc chỉ in một lần khi vừa thu.
            "autoprint": original or request.GET.get("print") == "1",
            "qr_demo": not (settings.VIETQR_BANK_BIN or settings.VIETQR_ACCOUNT),
            "change": (bill.tien_khach_dua or 0) - (bill.tien_mat or 0)
            if bill.tien_khach_dua is not None
            else None,
        },
    )


@login_required
def shifts(request):
    actor = require_role(request.user, "QUAN_LY", "THU_NGAN")
    records = BienBanChotCa.objects.select_related("thu_ngan").order_by("-pk")
    if actor.ma_vai_tro_id == "THU_NGAN":
        records = records.filter(thu_ngan=actor)
    form = Shift(request.POST or None, initial={"cashier": actor.pk})
    report = None
    if request.GET.get("id"):
        try:
            key = integer(request.GET, "id")
        except ValidationError:
            raise Http404
        report = get_object_or_404(records, pk=key)
    if request.method == "POST" and form.is_valid():
        data = form.cleaned_data.copy()
        cashier = data.pop("cashier")
        try:
            report = shift(actor, cashier, **data, confirm=request.POST.get("action") == "confirm")
            if report.pk:
                return redirect(f"/billing/shifts/?id={report.pk}")
        except ObjectDoesNotExist:
            form.add_error("cashier", "Mã thu ngân không tồn tại.")
        except ValidationError as exc:
            form.add_error(None, exc)
            # Chốt ca bị từ chối vẫn hiện số liệu tạm để thu ngân và quản lý đối chiếu.
            try:
                report = shift(actor, cashier, **data)
            except (ValidationError, ObjectDoesNotExist):
                report = None
    if report and report.pk:
        report.void_ids = list(
            HoaDonHuyTrongCa.objects.filter(ma_bien_ban=report).values_list(
                "ma_hoa_don_id", flat=True
            )
        )
    if report:
        report.void_total = (
            HoaDon.objects.filter(pk__in=report.void_ids).aggregate(total=Sum("tong_tien"))["total"]
            or 0
        )
        report.expected_cash = report.quy_dau_ca + report.tien_mat_he_thong - report.hoan_tien_mat
        report.discounted = (
            HoaDon.objects.filter(
                thu_ngan=report.thu_ngan,
                thoi_gian_tt__gte=report.bat_dau_ca,
                thoi_gian_tt__lt=report.ket_thuc_ca,
                giam_gia__gt=0,
            )
            .exclude(pk__in=report.void_ids)
            .count()
        )
    return render(
        request,
        "shift.html",
        {
            "form": form,
            "actor": actor,
            "records": records,
            "report": report,
            "waiting": Ban.objects.filter(trang_thai="CHO_THANH_TOAN").order_by("pk"),
            "cashiers": (
                shift_cashiers().order_by("ho_ten", "pk")
                if actor.ma_vai_tro_id == "QUAN_LY"
                else [actor]
            ),
            "pending": YeuCauDuyet.objects.filter(
                trang_thai="CHO_DUYET", loai__in=BILLING_REQUESTS + ["MIEN_PHI"]
            ).count(),
        },
    )


@login_required
def qr(request, pk):
    from django.http import HttpResponse

    from .vietqr import payload, svg

    require_role(request.user, "THU_NGAN")
    bill = get_object_or_404(HoaDon, pk=pk, trang_thai__in=["TAM_TINH", "DA_THANH_TOAN"])
    try:
        amount = integer(request.GET, "amount")
        limit = bill.chuyen_khoan if bill.trang_thai == "DA_THANH_TOAN" else bill.tong_tien
        svc.check(0 < amount <= limit, "Số tiền QR vượt khoản chuyển.")
        reference = f"SENVIET HD{pk:04d} {bill.ma_order.ma_ban_id}"
        bank, account = settings.VIETQR_BANK_BIN, settings.VIETQR_ACCOUNT
        if not bank and not account:
            bank, account = "000000", "0000000000"
        data = payload(bank, account, amount, reference)
    except ValidationError as exc:
        return feedback(request, exc)
    return HttpResponse(svg(data), content_type="image/svg+xml")


@login_required
def invoice_xml(request, pk):
    from xml.etree import ElementTree as ET

    from django.http import HttpResponse

    require_role(request.user, "THU_NGAN")
    bill = get_object_or_404(HoaDon, pk=pk, trang_thai="DA_THANH_TOAN", ma_so_thue__isnull=False)
    if not bill.ma_so_thue:
        raise Http404
    root = ET.Element("HoaDonDemo", ma=str(pk))
    for field in (
        "ma_order_id",
        "ma_so_thue",
        "ten_doanh_nghiep",
        "dia_chi_doanh_nghiep",
        "email_nhan",
        "tien_mon",
        "phi_phuc_vu",
        "giam_gia",
        "vat",
        "tong_tien",
        "hinh_thuc_tt",
        "tien_mat",
        "chuyen_khoan",
    ):
        ET.SubElement(root, field).text = str(getattr(bill, field))
    for row in ChiTietHoaDon.objects.filter(ma_hoa_don=bill).select_related("ma_chi_tiet__ma_mon"):
        ET.SubElement(
            root, "DongMon", soLuong=str(row.so_luong), thanhTien=str(row.thanh_tien)
        ).text = row.ma_chi_tiet.ma_mon.ten_mon
    response = HttpResponse(
        ET.tostring(root, encoding="utf-8", xml_declaration=True), content_type="application/xml"
    )
    response["Content-Disposition"] = f'attachment; filename="HD{pk:04d}-demo.xml"'
    return response
