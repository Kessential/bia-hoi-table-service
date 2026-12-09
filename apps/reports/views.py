from datetime import timedelta
from decimal import Decimal

from django import forms
from django.contrib.auth.decorators import login_required
from django.db.models import CharField, Count, Sum
from django.db.models.functions import Cast, TruncDate
from django.shortcuts import render
from django.utils import timezone

from apps.accounts.models import NhatKyKiemToan
from apps.accounts.services import require_role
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
    period = Period(request.GET or {"start": today, "end": today})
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
        total = reservations.count()
        absent = reservations.filter(trang_thai="KHONG_DEN").count()
        ctx.update(
            revenue=bills.aggregate(v=Sum("tong_tien"))["v"] or 0,
            loss=losses.aggregate(v=Sum("tien_that_thu"))["v"] or 0,
            lost_orders=losses,
            daily=bills.annotate(day=TruncDate("thoi_gian_tt"))
            .values("day")
            .annotate(amount=Sum("tong_tien"), count=Count("pk"))
            .order_by("day"),
            dishes=ChiTietHoaDon.objects.filter(ma_hoa_don__in=bills)
            .values("ma_chi_tiet__ma_mon__ten_mon")
            .annotate(quantity=Sum("so_luong"))
            .order_by("-quantity", "ma_chi_tiet__ma_mon__ten_mon"),
            reasons=cancelled.values("ly_do_huy")
            .annotate(quantity=Sum("so_luong"))
            .order_by("-quantity"),
            absent=absent,
            total=total,
            ratio=round(Decimal(100) * absent / total, 2) if total else 0,
        )
    return render(request, "revenue.html", ctx)
