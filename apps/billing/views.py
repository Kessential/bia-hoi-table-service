from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ObjectDoesNotExist, ValidationError
from django.db.models import Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from apps.accounts.models import NhanVien
from apps.accounts.services import require_role
from apps.approvals.models import YeuCauDuyet
from apps.orders.models import ChiTietOrder, Order
from apps.reports.models import BienBanChotCa, HoaDonHuyTrongCa
from apps.reports.services import shift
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


@login_required
def desk(request):
    actor = require_role(request.user, "THU_NGAN", "QUAN_LY")
    orders = Order.objects.filter(trang_thai="DANG_MO", ma_ban__trang_thai="CHO_THANH_TOAN")
    history = HoaDon.objects.select_related("ma_order", "thu_ngan").order_by("-pk")
    requests = (
        YeuCauDuyet.objects.filter(
            loai__in=["GIAM_GIA", "HUY_HOA_DON", "BO_VE", "DONG_KHONG_THU_TIEN"]
        )
        .select_related("ma_order", "ma_hoa_don", "nguoi_yeu_cau")
        .order_by("-pk")
    )
    from collections import defaultdict

    lines = defaultdict(list)
    for row in (
        ChiTietOrder.objects.select_related("ma_mon")
        .filter(ma_order_id__in=requests.filter(trang_thai="CHO_DUYET").values("ma_order_id"))
        .order_by("pk")
    ):
        lines[row.ma_order_id].append(row)
    orders = list(orders)
    order_lines = defaultdict(list)
    for row in ChiTietOrder.objects.filter(ma_order_id__in=[o.pk for o in orders]).select_related(
        "ma_mon"
    ):
        order_lines[row.ma_order_id].append(row)
    for order in orders:
        order.lines = order_lines[order.pk]
        order.blocked = any(r.trang_thai in ("CHO", "DANG_LAM", "XONG") for r in order.lines)
        order.billable = any(r.trang_thai == "DA_PHUC_VU" for r in order.lines)
    requests = list(requests)
    for req in requests:
        req.lines = lines[req.ma_order_id]
        if req.loai == "BO_VE" and not req.ma_hoa_don_id and req.trang_thai == "CHO_DUYET":
            estimate = HoaDon(
                tien_mon=sum(
                    r.don_gia * r.so_luong for r in req.lines if r.trang_thai == "DA_PHUC_VU"
                )
            )
            svc.price(estimate, 0)
            req.outstanding = estimate.tong_tien
    revenue = (
        history.filter(trang_thai="DA_THANH_TOAN").aggregate(total=Sum("tong_tien"))["total"] or 0
    )
    return render(
        request,
        "billing_desk.html",
        {
            "actor": actor,
            "orders": orders,
            "requests": requests,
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
            svc.decide(request.user, pk, action == "approve", reason(request.POST))
        else:
            raise Http404
    except ValidationError as exc:
        return feedback(request, exc)
    except ObjectDoesNotExist:
        raise Http404
    return redirect("billing")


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
    pending = YeuCauDuyet.objects.filter(
        ma_order=receipt.ma_order,
        trang_thai="CHO_DUYET",
        loai__in=["GIAM_GIA", "BO_VE", "DONG_KHONG_THU_TIEN"],
    )
    parts, error = [], ""
    payment = Payment(initial={"expected": receipt.tong_tien})
    if request.method == "POST":
        data = request.POST
        action = data.get("action")
        try:
            if action == "pay":
                payment = Payment(data)
                if payment.is_valid():
                    args = payment.cleaned_data.copy()
                    company = {
                        k: args.pop(k)
                        for k in (
                            "ma_so_thue",
                            "ten_doanh_nghiep",
                            "dia_chi_doanh_nghiep",
                            "email_nhan",
                        )
                    }
                    svc.pay(actor, pk, **args, company=company)
                    if receipt.trang_thai == "TAM_TINH":
                        request.session["first_receipt"] = pk
                    return redirect("receipt", pk)
            elif action == "discount":
                svc.discount(
                    actor,
                    pk,
                    integer(data, "amount") if not data.get("code") else 0,
                    data.get("code", "").strip(),
                    data.get("reason", "").strip(),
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
                parts = svc.divide(receipt, integer(data, "count"))
            elif action == "items":
                groups = {}
                for row in rows:
                    value = data.get(f"group_{row.ma_chi_tiet_id}", "").strip()
                    for pair in value.split(","):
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
                parts = svc.divide_items(receipt, [groups[k] for k in sorted(groups)])
                parts = list(zip(sorted(groups), parts))
            else:
                raise Http404
            if action == "equal":
                parts = list(enumerate(parts, 1))
        except ValidationError as exc:
            error = " ".join(exc.messages)
    return render(
        request,
        "bill.html",
        {
            "bill": receipt,
            "rows": rows,
            "payment": payment,
            "parts": parts,
            "blocked": blocked,
            "pending": pending,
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
    rows = ChiTietHoaDon.objects.filter(ma_hoa_don=bill).select_related("ma_chi_tiet__ma_mon")
    return render(
        request,
        "receipt.html",
        {
            "bill": bill,
            "rows": rows,
            "original": original,
            "qr_demo": not (settings.VIETQR_BANK_BIN or settings.VIETQR_ACCOUNT),
            "change": (bill.tien_khach_dua or 0) - (bill.tien_mat or 0)
            if bill.tien_khach_dua is not None
            else None,
        },
    )


@login_required
def shifts(request):
    actor = require_role(request.user, "QUAN_LY", "THU_NGAN")
    records = BienBanChotCa.objects.order_by("-pk")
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
        try:
            report = shift(
                actor, data.pop("cashier"), **data, confirm=request.POST.get("action") == "confirm"
            )
            if report.pk:
                return redirect(f"/billing/shifts/?id={report.pk}")
        except ObjectDoesNotExist:
            form.add_error("cashier", "Mã thu ngân không tồn tại.")
        except ValidationError as exc:
            form.add_error(None, exc)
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
    return render(
        request,
        "shift.html",
        {
            "form": form,
            "actor": actor,
            "records": records,
            "report": report,
            "waiting": Ban.objects.filter(trang_thai="CHO_THANH_TOAN").order_by("pk"),
            "cashiers": NhanVien.objects.filter(ma_vai_tro_id="THU_NGAN"),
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
