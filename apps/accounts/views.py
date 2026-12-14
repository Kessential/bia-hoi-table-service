from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView, PasswordChangeView
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import HttpResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_POST

from .forms import ChangeForm, LoginForm
from .models import NhanVien
from .services import require_role


HOME = {
    "QUAN_LY": "revenue",
    "LE_TAN": "calendar",
    "PHUC_VU": "floor",
    "BEP": "kitchen",
    "THU_NGAN": "billing",
}


class Login(LoginView):
    template_name = "account.html"
    authentication_form = LoginForm
    redirect_field_name = None

    def get_success_url(self):
        return reverse(HOME[self.request.user.ma_vai_tro_id])


class Change(PasswordChangeView):
    template_name = "account.html"
    form_class = ChangeForm

    def get_success_url(self):
        return reverse(HOME[self.request.user.ma_vai_tro_id]) + "?changed=1"

    @transaction.atomic
    def post(self, request, *args, **kwargs):
        original_hash = request.user.get_session_auth_hash()
        user = NhanVien.objects.select_for_update().get(pk=request.user.pk)
        if not user.is_active or user.get_session_auth_hash() != original_hash:
            raise PermissionDenied("Phiên đã hết hiệu lực")
        request.user = user
        return super().post(request, *args, **kwargs)


@require_POST
@login_required
def activity(request):
    """UC02 1a. Thao tác tại chỗ, không gửi nội dung người dùng nhập."""
    return HttpResponse(status=204)


@never_cache
@login_required
def work(request, role=None):
    actor = require_role(request.user, role or request.user.ma_vai_tro_id)
    return redirect(HOME[actor.ma_vai_tro_id])


# ---------------------------------------------------------------------------
# Màn Nhân viên trong khu Quản trị (UC28).

def _staff_url(**query):
    from urllib.parse import urlencode

    query = {key: value for key, value in query.items() if value not in (None, "")}
    return reverse("admin-staff") + ("?" + urlencode(query) if query else "")


@login_required
def staff(request):
    from django.core.exceptions import ValidationError
    from django.db.models import Q

    from . import services
    from .forms import ResetForm, StaffForm

    actor = require_role(request.user, "QUAN_LY")
    source = request.POST if request.method == "POST" else request.GET
    key = source.get("staff", "")
    picked = NhanVien.objects.select_related("ma_vai_tro").filter(pk=key).first() if len(key) <= 19 and key.isdecimal() else None
    q = request.GET.get("q", "").strip()
    new = request.GET.get("new") == "1"
    form = reset = None
    error, status = "", 200

    if request.method == "POST":
        action = request.POST.get("action", "")
        try:
            if action == "staff-save":
                form = StaffForm(request.POST, instance=picked or NhanVien())
                new = picked is None
                if form.is_valid():
                    saved = services.update_staff(actor, form) if picked else services.create_staff(actor, form)
                    request.session["admin_notice"] = f"Đã lưu tài khoản {saved.ten_dang_nhap}."
                    return redirect(_staff_url(staff=saved.pk))
                status = 400
            elif action in ("staff-lock", "staff-unlock") and picked:
                saved = services.set_locked(actor, picked.pk, action == "staff-lock")
                request.session["admin_notice"] = (f"Đã khóa tài khoản {saved.ten_dang_nhap}. Nhân viên không đăng nhập được nữa."
                                                   if action == "staff-lock" else f"Đã mở khóa tài khoản {saved.ten_dang_nhap}.")
                return redirect(_staff_url(staff=saved.pk))
            elif action == "staff-reset" and picked:
                reset = ResetForm(picked, request.POST)
                if reset.is_valid():
                    services.reset_password(actor, picked.pk, reset.cleaned_data["new_password1"])
                    request.session["admin_notice"] = (f"Đã đặt mật khẩu tạm cho {picked.ten_dang_nhap}. "
                                                       "Nhắc nhân viên đổi lại ở màn Đổi mật khẩu sau khi đăng nhập.")
                    return redirect(_staff_url(staff=picked.pk))
                status = 400
            else:
                error, status = "Thao tác không hợp lệ. Tải lại trang rồi thử lại.", 400
        except ValidationError as exc:
            error, status = " ".join(exc.messages), 409
        if picked:
            picked.refresh_from_db()

    people = NhanVien.objects.select_related("ma_vai_tro").order_by("ho_ten", "pk")
    total, locked = people.count(), people.filter(trang_thai="DA_KHOA").count()
    if q:
        people = people.filter(Q(ho_ten__icontains=q) | Q(ten_dang_nhap__icontains=q))
    if picked:
        picked.history = services.staff_history(picked)
        picked.is_self = picked.pk == actor.pk
        if form is None:
            form = StaffForm(instance=picked)
        if reset is None:
            reset = ResetForm(picked)
    elif form is None and new:
        form = StaffForm(initial={"ma_vai_tro": "PHUC_VU"})
    return render(request, "admin_staff.html", {
        "tab": "staff",
        "notice": request.session.pop("admin_notice", "") if request.method == "GET" else "",
        "error": error, "people": people, "total": total, "locked": locked, "picked": picked,
        "q": q, "new": new and not picked, "form": form, "reset": reset,
        "reset_open": reset is not None and reset.is_bound,
    }, status=status)
