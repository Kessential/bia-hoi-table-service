import os

from channels.routing import ProtocolTypeRouter, URLRouter
from channels.security.websocket import AllowedHostsOriginValidator
from channels.sessions import SessionMiddlewareStack
from django.core.asgi import get_asgi_application
from django.urls import path, re_path

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
http = get_asgi_application()

from apps.accounts.consumers import RoleSession  # noqa: E402
from apps.kitchen.consumers import BoardSession  # noqa: E402

application = ProtocolTypeRouter({
    "http": http,
    "websocket": AllowedHostsOriginValidator(SessionMiddlewareStack(URLRouter([
        re_path(r"^ws/board/(?P<role>BEP|QUAN_LY|PHUC_VU)/$", BoardSession.as_asgi()),
        re_path(r"^ws/billing/(?P<role>THU_NGAN|QUAN_LY)/$", BoardSession.as_asgi()),
        path("ws/service/<int:order_id>/", BoardSession.as_asgi(), {"role": "PHUC_VU"}),
        path("ws/work/<str:role>/", RoleSession.as_asgi()),
    ]))),
})
