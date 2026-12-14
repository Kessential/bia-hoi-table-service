from datetime import timedelta
from decimal import ROUND_CEILING, Decimal

from django import forms
from django.contrib.auth.decorators import login_required
from django.db.models import CharField, Count, Q, Sum
from django.db.models.functions import Cast, TruncDate
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.models import NhatKyKiemToan
from apps.accounts.services import require_role
from apps.approvals.models import YeuCauDuyet
from apps.billing.models import ChiTietHoaDon, HoaDon
from apps.orders.models import ChiTietOrder, Order
from apps.reservations.models import PhieuDat


class Period(forms.Form):
    start = forms.DateField(label="Từ ngày", widget=forms.DateInput(attrs={"type": "date"}))
    end = forms.DateField(label="Đến ngày", widget=forms.DateInput(attrs={"type": "date"}))

    def clean(self):
        data = super().clean()
        if data.get("start") and data.get("end") and data["start"] > data["end"]:
            raise forms.ValidationError("Ngày kết thúc phải từ ngày bắt đầu.")
        return data


@login_required
def revenue(request):
    require_role(request.user, "QUAN_LY")
    today = timezone.localdate()
    period = Period(request.GET if "start" in request.GET or "end" in request.GET else {"start": today, "end": today})
    ctx = {
        "form": period,
        "week": today - timedelta(days=today.weekday()),
        "month": today.replace(day=1),
        "today": today,
    }
    if period.is_valid():
        dates = (period.cleaned_data["start"], period.cleaned_data["end"])
        bills = HoaDon.objects.filter(trang_thai="DA_THANH_TOAN", thoi_gian_tt__date__range=dates)
        losses = Order.objects.filter(trang_thai="BO_VE", thoi_gian_dong__date__range=dates)
        reservations = PhieuDat.objects.filter(ngay_gio_den__date__range=dates)
        cancel_events = NhatKyKiemToan.objects.filter(
            thao_tac="HUY", loai_doi_tuong="chi_tiet_order", thoi_diem__date__range=dates
        )
        cancelled = (
            ChiTietOrder.objects.filter(trang_thai="DA_HUY")
            .annotate(line_key=Cast("pk", CharField()))
            .filter(line_key__in=cancel_events.values("ma_doi_tuong"))
        )
        # Hủy một phần tách dòng nhưng giữ giờ gọi gốc cho cả hai phần.
        portions = ChiTietOrder.objects.filter(thoi_gian_goi__date__range=dates).aggregate(
            ordered_qty=Sum("so_luong", default=0),
            cancelled_qty=Sum("so_luong", filter=Q(trang_thai="DA_HUY"), default=0),
        )
        ordered = portions["ordered_qty"]
        total = reservations.count()
        absent = reservations.filter(trang_thai="KHONG_DEN").count()
        # FR19: cộng hai khoản trên cùng tập hóa đơn, loại tiền thừa.
        payments = bills.aggregate(
            revenue=Sum("tong_tien", default=0),
            cash=Sum("tien_mat", default=0),
            transfer=Sum("chuyen_khoan", default=0),
        )
        voids = YeuCauDuyet.objects.filter(
            loai="HUY_HOA_DON",
            trang_thai="DA_DUYET",
            thoi_gian_duyet__date__range=dates,
        )
        ctx.update(
            **payments,
            **portions,
            cancel_ratio=(
                round(Decimal(100) * portions["cancelled_qty"] / ordered, 2)
                if ordered else None
            ),
            void_count=voids.aggregate(n=Count("ma_hoa_don", distinct=True))["n"],
            loss=losses.aggregate(v=Sum("tien_that_thu"))["v"] or 0,
            lost_orders=losses,
            daily=bills.annotate(day=TruncDate("thoi_gian_tt"))
            .values("day")
            .annotate(amount=Sum("tong_tien"), count=Count("pk"))
            .order_by("day"),
            dishes=ChiTietHoaDon.objects.filter(ma_hoa_don__in=bills)
            .values("ma_chi_tiet__ma_mon_id", "ma_chi_tiet__ma_mon__ten_mon")
            .annotate(quantity=Sum("so_luong"))
            .order_by("-quantity", "ma_chi_tiet__ma_mon__ten_mon", "ma_chi_tiet__ma_mon_id"),
            reasons=cancelled.values("ly_do_huy")
            .annotate(quantity=Sum("so_luong"))
            .order_by("-quantity"),
            absent=absent,
            total=total,
            ratio=round(Decimal(100) * absent / total, 2) if total else 0,
        )
        ctx["chart"] = chart(ctx["daily"], *dates)
        ctx["preset"] = next((name for name, start in (("today", today), ("week", ctx["week"]),
                                                        ("month", ctx["month"]))
                              if dates == (start, today) and "custom" not in request.GET), "custom")
    else:
        ctx["preset"] = "custom"
    return render(request, "revenue.html", ctx)


STEPS = [Decimal(v) for v in ("0.1", "0.2", "0.25", "0.5", "1", "2", "2.5", "5", "10", "20", "25", "50", "100",
                              "200", "250", "500", "1000")]


def millions(value):
    """Số triệu đồng dạng Việt: 12 → "12", 12,5 → "12,5", 0,85 → "0,85"."""
    text = f"{value:.2f}".rstrip("0").rstrip(".")
    return text.replace(".", ",")


def chart(daily, start, end):
    """Cột doanh thu theo ngày cho biểu đồ HTML/CSS; trục chia theo dữ liệu thật, đơn vị triệu đồng."""
    amounts = {row["day"]: row for row in daily}
    span = (end - start).days + 1
    days = [start + timedelta(days=i) for i in range(span)] if span <= 31 else sorted(amounts)
    if not amounts:
        return None
    peak = max(Decimal(row["amount"]) for row in amounts.values()) / Decimal(1_000_000)
    step = next((s for s in STEPS if peak <= s * 4), STEPS[-1])
    top = step * max(1, (peak / step).to_integral_value(rounding=ROUND_CEILING))
    ticks = []
    value = top
    while value >= 0:
        ticks.append({"label": millions(value), "pos": float((top - value) / top * 100)})
        value -= step
    label_every = 1 if len(days) <= 14 else 2 if len(days) <= 21 else 3
    bars = []
    for i, day in enumerate(days):
        row = amounts.get(day)
        amount = Decimal(row["amount"]) if row else Decimal(0)
        bars.append({
            "day": day, "amount": amount, "count": row["count"] if row else 0,
            "value": millions(amount / Decimal(1_000_000)),
            "height": float(amount / Decimal(1_000_000) / top * 100),
            "show_label": i % label_every == 0,
        })
    return {"ticks": ticks, "bars": bars, "dense": len(bars) > 14,
            "summary": ", ".join(f"{b['day']:%d/%m} {b['value']} triệu đồng" for b in bars if b["amount"])}
