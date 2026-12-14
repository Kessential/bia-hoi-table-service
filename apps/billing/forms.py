from django import forms

from apps.states import HinhThucTt


class Payment(forms.Form):
    method = forms.ChoiceField(label="Phương thức", choices=HinhThucTt.choices)
    cash = forms.IntegerField(
        label="Tiền khách đưa", min_value=0, max_value=999999999999, initial=0
    )
    transfer = forms.IntegerField(
        label="Chuyển khoản đã nhận", min_value=0, max_value=999999999999, initial=0
    )
    expected = forms.IntegerField(widget=forms.HiddenInput)
    ma_so_thue = forms.CharField(label="Mã số thuế", max_length=30, required=False)
    ten_doanh_nghiep = forms.CharField(label="Tên doanh nghiệp", max_length=255, required=False)
    dia_chi_doanh_nghiep = forms.CharField(
        label="Địa chỉ doanh nghiệp", max_length=255, required=False
    )
    email_nhan = forms.EmailField(label="Email nhận hóa đơn", required=False)

    def clean(self):
        data = super().clean()
        fields = ("ma_so_thue", "ten_doanh_nghiep", "dia_chi_doanh_nghiep", "email_nhan")
        values = [data.get(k) for k in fields]
        if any(values) and not all(values):
            raise forms.ValidationError(
                "Cần đủ mã số thuế, tên, địa chỉ và email của doanh nghiệp."
            )
        return data


class Shift(forms.Form):
    cashier = forms.IntegerField(label="Mã thu ngân", min_value=1)
    start = forms.DateTimeField(
        label="Bắt đầu ca", widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local", "step": 60}
        )
    )
    end = forms.DateTimeField(
        label="Kết thúc ca", widget=forms.DateTimeInput(
            format="%Y-%m-%dT%H:%M", attrs={"type": "datetime-local", "step": 60}
        )
    )
    opening = forms.IntegerField(label="Quỹ đầu ca", min_value=0, max_value=999999999999)
    counted = forms.IntegerField(label="Tiền mặt thực đếm", min_value=0, max_value=999999999999)
    note = forms.CharField(
        label="Ghi chú (bắt buộc khi chốt ca có chênh lệch két)", max_length=255, required=False
    )
