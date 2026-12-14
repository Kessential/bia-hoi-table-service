from django import forms
from django.utils import timezone

from apps.tables.models import Ban, KhuVuc
from .services import within_opening_hours


class TableChoice(forms.ModelChoiceField):
    def label_from_instance(self, table):
        return f"{table.pk} · {table.ma_khu_vuc.ten_khu_vuc} · {table.so_cho} chỗ"


class Schedule(forms.Form):
    ngay_gio_den = forms.DateTimeField(label="Giờ hẹn", widget=forms.DateTimeInput(
        format="%Y-%m-%dT%H:%M:%S", attrs={"type": "datetime-local", "step": 1}))
    so_nguoi = forms.IntegerField(label="Số người", min_value=1, max_value=2147483647)

    def __init__(self, *args, waiting_at=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.waiting_at = waiting_at

    def clean_ngay_gio_den(self):
        when = self.cleaned_data["ngay_gio_den"]
        if not within_opening_hours(when):
            raise forms.ValidationError("Giờ đến phải trong khoảng 10:00–22:30.")
        if self.waiting_at is not None:
            # MH02 chỉ nhập đến giây. Giữ phần lẻ của phiếu gốc khi đổi bàn.
            if when == self.waiting_at.replace(microsecond=0):
                return self.waiting_at
            if when != self.waiting_at:
                raise forms.ValidationError("Khách đã trình diện. Hãy giữ giờ hẹn khi xếp lại bàn.")
        elif when < timezone.now():
            raise forms.ValidationError("Giờ hẹn đã ở trong quá khứ. Hãy chọn giờ khác.")
        return when


class Availability(Schedule):
    khu_vuc = forms.TypedChoiceField(label="Khu vực", required=False, coerce=int)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["khu_vuc"].choices = [("", "Tất cả")] + list(
            KhuVuc.objects.filter(dang_su_dung=True).order_by("pk").values_list("pk", "ten_khu_vuc"))


class Ticket(Schedule):
    ma_ban = TableChoice(label="Bàn", queryset=Ban.in_service().select_related("ma_khu_vuc").order_by("pk"))
    ten_khach = forms.CharField(label="Họ tên khách", max_length=100)
    so_dien_thoai = forms.RegexField(label="Số điện thoại", regex=r"^\+?[0-9]{9,14}$", max_length=15)
    khu_vuc_mong_muon = forms.CharField(label="Khu vực mong muốn", max_length=100, required=False)
    ghi_chu = forms.CharField(label="Ghi chú", max_length=255, required=False)


class Identity(forms.Form):
    phone = forms.CharField(label="Số điện thoại khách cung cấp", max_length=15)


class Cancellation(forms.Form):
    reason = forms.CharField(label="Lý do hủy", max_length=255)
