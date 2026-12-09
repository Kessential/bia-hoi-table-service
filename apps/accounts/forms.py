from django import forms
from django.contrib.auth.forms import AuthenticationForm, PasswordChangeForm


class LoginForm(AuthenticationForm):
    error_messages = {"invalid_login": "Tên đăng nhập hoặc mật khẩu không đúng."}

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
