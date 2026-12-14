from django import forms

from .models import Ban, KhuVuc

MAX_GRID = 20


class AreaChoice(forms.ModelChoiceField):
    def label_from_instance(self, area):
        return area.ten_khu_vuc


class TableForm(forms.ModelForm):
    """Thêm hoặc sửa bàn. Vị trí theo lưới: vi_tri_y là hàng, vi_tri_x là cột, đánh số từ 1."""

    ma_khu_vuc = AreaChoice(label="Khu vực", queryset=KhuVuc.objects.filter(dang_su_dung=True).order_by("pk"), empty_label=None)
    so_cho = forms.IntegerField(label="Số chỗ", min_value=1, max_value=50)
    vi_tri_y = forms.IntegerField(label="Hàng", min_value=1, max_value=MAX_GRID, required=False)
    vi_tri_x = forms.IntegerField(label="Cột", min_value=1, max_value=MAX_GRID, required=False)

    class Meta:
        model = Ban
        fields = ["ma_ban", "ma_khu_vuc", "so_cho", "vi_tri_y", "vi_tri_x"]
        labels = {"ma_ban": "Mã bàn"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance.pk:
            del self.fields["ma_ban"]
        else:
            self.fields["ma_ban"].help_text = "Chữ in hoa và số, ví dụ B13."

    def clean_ma_ban(self):
        value = self.cleaned_data["ma_ban"].strip().upper()
        if not value.isalnum() or not value.isascii():
            raise forms.ValidationError("Mã bàn chỉ gồm chữ không dấu và số, ví dụ B13.")
        if Ban.objects.filter(pk=value).exists():
            raise forms.ValidationError(f"Mã bàn {value} đã có. Chọn mã khác.")
        return value

    def clean(self):
        data = super().clean()
        if (data.get("vi_tri_x") is None) != (data.get("vi_tri_y") is None):
            raise forms.ValidationError("Nhập cả hàng và cột, hoặc để trống cả hai để hệ thống tự xếp.")
        return data

    def validate_unique(self):
        # Trùng ô kiểm tra trong service khi đã khóa các bàn của khu, báo lỗi bằng lời.
        pass


class MoveForm(forms.Form):
    ma_ban = forms.CharField(max_length=10)
    vi_tri_y = forms.IntegerField(min_value=1, max_value=MAX_GRID)
    vi_tri_x = forms.IntegerField(min_value=1, max_value=MAX_GRID)


class AreaForm(forms.ModelForm):
    class Meta:
        model = KhuVuc
        fields = ["ten_khu_vuc", "mo_ta"]
        labels = {"ten_khu_vuc": "Tên khu vực", "mo_ta": "Mô tả"}

    def clean_ten_khu_vuc(self):
        value = " ".join(self.cleaned_data["ten_khu_vuc"].split())
        same = KhuVuc.objects.filter(ten_khu_vuc__iexact=value).exclude(pk=self.instance.pk)
        if not value:
            raise forms.ValidationError("Nhập tên khu vực.")
        if same.exists():
            raise forms.ValidationError(f"Đã có khu vực “{value}”.")
        return value
