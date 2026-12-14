from django import forms

from .models import DanhMuc, MonAn


class MoneyField(forms.IntegerField):
    """Ô tiền VND nhận cả 85.000 lẫn 85000; lưu số nguyên, không dùng float."""

    def to_python(self, value):
        if isinstance(value, str):
            value = value.replace(".", "").replace(" ", "").replace("đ", "")
        return super().to_python(value)


class CategoryChoice(forms.ModelChoiceField):
    def label_from_instance(self, category):
        return category.ten_danh_muc if category.dang_ban else f"{category.ten_danh_muc} (đã ẩn)"


class DishForm(forms.ModelForm):
    ma_danh_muc = CategoryChoice(label="Danh mục", queryset=DanhMuc.objects.order_by("thu_tu_hien_thi", "pk"),
                                 empty_label=None)
    don_gia = MoneyField(label="Giá", min_value=1, max_value=999_999_999_999,
                         widget=forms.TextInput(attrs={"inputmode": "numeric", "autocomplete": "off"}))

    class Meta:
        model = MonAn
        fields = ["ten_mon", "ma_danh_muc", "don_vi_tinh", "don_gia", "mo_ta"]
        labels = {"ten_mon": "Tên món", "don_vi_tinh": "Đơn vị tính", "mo_ta": "Mô tả"}
        widgets = {"mo_ta": forms.Textarea(attrs={"rows": 2})}

    def clean_ten_mon(self):
        value = " ".join(self.cleaned_data["ten_mon"].split())
        if not value:
            raise forms.ValidationError("Nhập tên món.")
        return value

    def clean(self):
        data = super().clean()
        name, category = data.get("ten_mon"), data.get("ma_danh_muc")
        if name and category:
            same = MonAn.objects.filter(ma_danh_muc=category, ten_mon__iexact=name)
            if self.instance.pk:
                same = same.exclude(pk=self.instance.pk)
            if same.exists():
                self.add_error("ten_mon", f"Danh mục {category.ten_danh_muc} đã có món “{name}”.")
        return data


class CategoryForm(forms.ModelForm):
    class Meta:
        model = DanhMuc
        fields = ["ten_danh_muc"]
        labels = {"ten_danh_muc": "Tên danh mục"}

    def clean_ten_danh_muc(self):
        value = " ".join(self.cleaned_data["ten_danh_muc"].split())
        same = DanhMuc.objects.filter(ten_danh_muc__iexact=value)
        if self.instance.pk:
            same = same.exclude(pk=self.instance.pk)
        if not value:
            raise forms.ValidationError("Nhập tên danh mục.")
        if same.exists():
            raise forms.ValidationError(f"Đã có danh mục “{value}”.")
        return value
