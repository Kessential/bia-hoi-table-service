from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache

from .forms import ChangeForm, LoginForm
from .models import NhanVien
from .services import require_role


class Login(LoginView):
    template_name = "account.html"
    authentication_form = LoginForm
    next_page = "/work/"
    redirect_field_name = None

    def get_success_url(self):
        return self.next_page


class Change(PasswordChangeView):
    template_name = "account.html"
    form_class = ChangeForm

    def get_success_url(self):
        return (
            reverse("role", kwargs={"role": self.request.user.ma_vai_tro_id})
            + "?changed=1"
        )

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        original_hash = request.user.get_session_auth_hash()
        user = NhanVien.objects.select_for_update().get(pk=request.user.pk)
        if not user.is_active or user.get_session_auth_hash() != original_hash:
            raise PermissionDenied("Phiên đã hết hiệu lực")
        request.user = user
        request.session.modified = True
        return super().post(request, *args, **kwargs)

    def get(self, request, *args, **kwargs):
        request.session.modified = True
        return super().get(request, *args, **kwargs)


@never_cache
@login_required
def work(request, role=None):
    if role is None:
        return redirect("role", role=request.user.ma_vai_tro_id)
    actor = require_role(request.user, role)
    request.session.modified = True
    return render(request, "account.html", {"actor": actor})
