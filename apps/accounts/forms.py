from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm, UsernameField


class LoginForm(AuthenticationForm):
    username = UsernameField(
        label="Tên đăng nhập",
        widget=forms.TextInput(attrs={"autofocus": True}),
    )
    error_messages = {
        # Khớp quy tắc khóa trong apps/accounts/services.py: sai 5 lần liên tiếp khóa 15 phút.
        "invalid_login": "Sai tên đăng nhập hoặc mật khẩu. Sai 5 lần liên tiếp, tài khoản tạm khóa 15 phút.",
    }

    def get_invalid_login_error(self):
        return forms.ValidationError(
            getattr(self.request, "lock_notice", self.error_messages["invalid_login"])
        )


class ChangeForm(PasswordChangeForm):
    def clean_new_password1(self):
        value = self.cleaned_data["new_password1"]
        if value == self.cleaned_data.get("old_password"):
            raise forms.ValidationError("Mật khẩu mới phải khác mật khẩu cũ.")
        return value


# ---------------------------------------------------------------------------
# UC28 Quản lý nhân viên (màn Quản trị). Không đổi form đăng nhập ở trên.

import re

from django.contrib.auth import password_validation
from django.contrib.auth.forms import SetPasswordForm

from .models import NhanVien, VaiTro

USERNAME = re.compile(r"^[A-Za-z0-9_.-]{3,50}$")


class RoleChoice(forms.ModelChoiceField):
    def label_from_instance(self, role):
        return role.ten_vai_tro


class StaffForm(forms.ModelForm):
    ma_vai_tro = RoleChoice(label="Vai trò", queryset=VaiTro.objects.all(), empty_label=None)
    password1 = forms.CharField(label="Mật khẩu ban đầu", strip=False, widget=forms.PasswordInput(
        attrs={"autocomplete": "new-password"}))
    password2 = forms.CharField(label="Nhập lại mật khẩu", strip=False, widget=forms.PasswordInput(
        attrs={"autocomplete": "new-password"}))

    class Meta:
        model = NhanVien
        fields = ["ho_ten", "so_dien_thoai", "ten_dang_nhap", "ma_vai_tro"]
        labels = {"ho_ten": "Họ tên", "so_dien_thoai": "Số điện thoại", "ten_dang_nhap": "Tên đăng nhập"}

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        order = {code: i for i, code in enumerate(["LE_TAN", "PHUC_VU", "BEP", "THU_NGAN", "QUAN_LY"])}
        roles = sorted(VaiTro.objects.all(), key=lambda role: order.get(role.pk, 9))
        self.fields["ma_vai_tro"].choices = [(role.pk, role.ten_vai_tro) for role in roles]
        self.fields["ten_dang_nhap"].help_text = "Chữ không dấu, số, dấu gạch dưới hoặc dấu chấm."
        if self.instance.pk:
            del self.fields["password1"], self.fields["password2"]

    def clean_ho_ten(self):
        value = " ".join(self.cleaned_data["ho_ten"].split())
        if not value:
            raise forms.ValidationError("Nhập họ tên.")
        return value

    def clean_so_dien_thoai(self):
        value = re.sub(r"[\s.]", "", self.cleaned_data.get("so_dien_thoai") or "")
        if value and not re.fullmatch(r"\+?[0-9]{9,14}", value):
            raise forms.ValidationError("Số điện thoại gồm 9–14 chữ số.")
        return value or None

    def clean_ten_dang_nhap(self):
        value = self.cleaned_data["ten_dang_nhap"].strip()
        if not USERNAME.fullmatch(value):
            raise forms.ValidationError("Tên đăng nhập dài 3–50 ký tự, chỉ gồm chữ không dấu, số, _ . -")
        if NhanVien.objects.filter(ten_dang_nhap__iexact=value).exclude(pk=self.instance.pk).exists():
            raise forms.ValidationError(f"Tên đăng nhập “{value}” đã thuộc tài khoản khác. Chọn tên khác.")
        return value

    def clean_password2(self):
        first, second = self.cleaned_data.get("password1"), self.cleaned_data.get("password2")
        if first and second and first != second:
            raise forms.ValidationError("Hai lần nhập mật khẩu không khớp.")
        return second

    def _post_clean(self):
        super()._post_clean()
        password = self.cleaned_data.get("password2")
        if password and "password1" in self.fields:
            try:
                password_validation.validate_password(password, self.instance)
            except forms.ValidationError as error:
                self.add_error("password2", error)

    def validate_unique(self):
        # Trùng tên đăng nhập đã báo bằng lời trong clean_ten_dang_nhap.
        pass


class ResetForm(SetPasswordForm):
    """Quản lý đặt mật khẩu tạm; dùng cùng validator với màn Đổi mật khẩu."""

    def __init__(self, user, *args, **kwargs):
        super().__init__(user, *args, **kwargs)
        self.fields["new_password1"].label = "Mật khẩu tạm"
        self.fields["new_password2"].label = "Nhập lại mật khẩu tạm"
        self.fields["new_password1"].help_text = ""
