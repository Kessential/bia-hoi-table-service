"""UC02 1a, NFR07 · Gia hạn phiên khi người dùng thao tác."""

from django.conf import settings
from django.contrib.sessions.models import Session
from django.utils import timezone


def is_interaction(request):
    match = request.resolver_match
    if not match or not match.url_name or match.url_name in {"login", "logout"}:
        return False
    if match.url_name == "activity":
        return request.method == "POST"
    if request.method not in {"GET", "POST"} or request.GET.get("fragment") or request.GET.get("choices"):
        return False
    headers = request.headers
    if "Sec-Purpose" in headers or "Purpose" in headers or headers.get("Sec-Fetch-Site") == "cross-site":
        return False
    # fetch, tự tải lại khi nối mạng và gửi lại lượt cũ không có kích hoạt người dùng.
    if "Sec-Fetch-Mode" in headers:
        return headers.get("Sec-Fetch-Mode") == "navigate" and headers.get("Sec-Fetch-User") == "?1"
    # Trình khách không có Fetch Metadata: chỉ nhận lượt mở trực tiếp.
    return not any(name in headers for name in ("Referer", "Origin", "X-Requested-With"))


def user_activity(get_response):
    def middleware(request):
        response = get_response(request)
        if (200 <= response.status_code < 400 and is_interaction(request)
                and not request.session.modified and request.user.is_authenticated):
            # Chỉ đổi hạn để không ghi đè thông báo hoặc dữ liệu phiên vừa lưu ở tab khác.
            # SessionMiddleware đã xử lý trường hợp chính view sửa dữ liệu phiên.
            session = request.session
            now = timezone.now()
            updated = Session.objects.filter(
                pk=session.session_key, expire_date__gt=now,
            ).update(expire_date=session.get_expiry_date(modification=now))
            if updated:
                response.set_cookie(
                    settings.SESSION_COOKIE_NAME, session.session_key,
                    max_age=session.get_expiry_age(), path=settings.SESSION_COOKIE_PATH,
                    domain=settings.SESSION_COOKIE_DOMAIN, secure=settings.SESSION_COOKIE_SECURE,
                    httponly=settings.SESSION_COOKIE_HTTPONLY, samesite=settings.SESSION_COOKIE_SAMESITE,
                )
        return response

    return middleware
