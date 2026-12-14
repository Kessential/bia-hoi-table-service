from datetime import timedelta

from channels.db import database_sync_to_async
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.hashers import make_password
from django.contrib.sessions.backends.db import SessionStore
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.states import MaVaiTro

from .models import NhanVien, NhatKyKiemToan


class Backend(BaseBackend):
    @transaction.atomic
    def authenticate(self, request, username=None, password=None):
        if not username or not password:
            return None
        user = (
            NhanVien.objects.select_for_update().filter(ten_dang_nhap=username).first()
        )
        if user is None:
            make_password(password)
            return None
        now = timezone.now()
        if not user.is_active or (user.khoa_den and user.khoa_den > now):
            if request is not None:
                request.lock_notice = (
                    "Tài khoản bị khóa. Hãy liên hệ quản lý."
                    if not user.is_active
                    else "Tài khoản tạm khóa. Vui lòng thử lại sau."
                )
            return None
        if user.khoa_den:
            user.so_lan_sai = 0
            user.khoa_den = None
        valid = user.check_password(password)
        user.so_lan_sai = 0 if valid else user.so_lan_sai + 1
        if user.so_lan_sai == 5:
            user.khoa_den = now + timedelta(minutes=15)
            if request is not None:
                request.lock_notice = "Tài khoản tạm khóa trong 15 phút."
        user.save(update_fields=["so_lan_sai", "khoa_den"])
        return user if valid else None

    def get_user(self, user_id):
        return NhanVien.objects.filter(pk=user_id, trang_thai="HOAT_DONG").first()


def require_role(user, *roles):
    if user.is_authenticated:
        current = Backend().get_user(user.pk)
        if current and current.ma_vai_tro_id in roles:
            return current
    raise PermissionDenied("Không có quyền")


@database_sync_to_async
def socket_actor(session_key, *roles):
    # Đọc lại phiên cho từng thông điệp, không gia hạn khi nhận heartbeat.
    from types import SimpleNamespace

    from django.contrib.auth import get_user

    request = SimpleNamespace(session=SessionStore(session_key))
    return require_role(get_user(request), *roles).pk


def record_event(actor, action, kind, key, reason=None, approval=None):
    """Gọi trong giao dịch nghiệp vụ sau khi kiểm tra quyền và chống gửi lặp."""
    if not transaction.get_connection().in_atomic_block:
        raise RuntimeError("Cần giao dịch nghiệp vụ")
    if action in ("DUYET", "TU_CHOI"):
        actor = require_role(actor, MaVaiTro.QUAN_LY)
    else:
        actor = require_role(actor, *MaVaiTro.values)
    return NhatKyKiemToan.objects.create(
        nguoi_thuc_hien=actor,
        thao_tac=action,
        loai_doi_tuong=kind,
        ma_doi_tuong=str(key),
        ly_do=reason,
        ma_yeu_cau=approval,
    )


# ---------------------------------------------------------------------------
# UC28 Quản lý nhân viên. Mọi thay đổi quyền truy cập ghi NhatKyKiemToan (BR14).

def staff_history(user):
    """Nhân viên đã lập order hoặc hóa đơn: chỉ khóa, không xóa (UC28 2b)."""
    from apps.billing.models import HoaDon
    from apps.orders.models import Order

    return Order.objects.filter(nguoi_mo=user).exists() or HoaDon.objects.filter(thu_ngan=user).exists()


@transaction.atomic
def create_staff(actor, form):
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    user = form.instance
    user.trang_thai = "HOAT_DONG"
    user.set_password(form.cleaned_data["password2"])
    try:
        with transaction.atomic():
            user.save()
    except IntegrityError:
        raise ValidationError(f"Tên đăng nhập “{user.ten_dang_nhap}” vừa được dùng cho tài khoản khác.") from None
    record_event(actor, "TAO_NHAN_VIEN", "nhan_vien", user.pk, f"{user.ten_dang_nhap} · {user.ma_vai_tro_id}")
    return user


@transaction.atomic
def update_staff(actor, form):
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    user = form.instance
    old = NhanVien.objects.select_for_update().get(pk=user.pk)
    if user.pk == actor.pk and user.ma_vai_tro_id != old.ma_vai_tro_id:
        raise ValidationError("Không tự đổi vai trò của chính mình. Nhờ quản lý khác thực hiện.")
    if NhanVien.objects.filter(ten_dang_nhap__iexact=user.ten_dang_nhap).exclude(pk=user.pk).exists():
        raise ValidationError(f"Tên đăng nhập “{user.ten_dang_nhap}” đã thuộc tài khoản khác. Chọn tên khác.")
    # Chỉ ghi các trường của form; trạng thái khóa, bộ đếm sai và mật khẩu giữ nguyên.
    try:
        with transaction.atomic():
            NhanVien.objects.filter(pk=user.pk).update(
                ho_ten=user.ho_ten, so_dien_thoai=user.so_dien_thoai,
                ten_dang_nhap=user.ten_dang_nhap, ma_vai_tro=user.ma_vai_tro_id)
    except IntegrityError:
        raise ValidationError(f"Tên đăng nhập “{user.ten_dang_nhap}” vừa được dùng cho tài khoản khác.") from None
    record_event(actor, "SUA_NHAN_VIEN", "nhan_vien", user.pk)
    if old.ma_vai_tro_id != user.ma_vai_tro_id:
        record_event(actor, "DOI_VAI_TRO", "nhan_vien", user.pk, f"{old.ma_vai_tro_id} → {user.ma_vai_tro_id}")
    if old.ten_dang_nhap != user.ten_dang_nhap:
        record_event(actor, "DOI_TEN_DANG_NHAP", "nhan_vien", user.pk, f"{old.ten_dang_nhap} → {user.ten_dang_nhap}")
    return NhanVien.objects.get(pk=user.pk)


@transaction.atomic
def set_locked(actor, key, locked):
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    if locked and key == actor.pk:
        raise ValidationError("Không tự khóa tài khoản của chính mình.")
    user = NhanVien.objects.select_for_update().get(pk=key)
    state = "DA_KHOA" if locked else "HOAT_DONG"
    if user.trang_thai != state:
        user.trang_thai = state
        fields = ["trang_thai"]
        if not locked:
            user.so_lan_sai, user.khoa_den = 0, None
            fields += ["so_lan_sai", "khoa_den"]
        user.save(update_fields=fields)
        # UC28: get_user từ chối trong lúc khóa. Mở lại giữ nguyên hạn của từng phiên.
        record_event(actor, "KHOA_TAI_KHOAN" if locked else "MO_KHOA_TAI_KHOAN", "nhan_vien", key)
    return user


@transaction.atomic
def reset_password(actor, key, password):
    """Mật khẩu tạm do quản lý đặt; nhân viên tự đổi lại ở màn Đổi mật khẩu. Phiên cũ của nhân viên hết hiệu lực."""
    actor = require_role(actor, MaVaiTro.QUAN_LY)
    user = NhanVien.objects.select_for_update().get(pk=key)
    user.set_password(password)
    user.so_lan_sai, user.khoa_den = 0, None
    user.save(update_fields=["password", "so_lan_sai", "khoa_den"])
    record_event(actor, "DAT_LAI_MAT_KHAU", "nhan_vien", key)
    return user
