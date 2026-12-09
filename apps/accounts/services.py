from datetime import timedelta

from channels.db import database_sync_to_async
from django.contrib.auth.backends import BaseBackend
from django.contrib.auth.hashers import make_password
from django.contrib.sessions.backends.db import SessionStore
from django.core.exceptions import PermissionDenied
from django.db import transaction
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
