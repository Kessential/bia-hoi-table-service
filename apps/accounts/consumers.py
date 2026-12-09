from channels.generic.websocket import AsyncJsonWebsocketConsumer
from django.core.exceptions import PermissionDenied

from .services import socket_actor


class RoleSession(AsyncJsonWebsocketConsumer):
    """Kiểm tra phiên và vai trò cho kết nối của màn hình làm việc."""

    async def authorized(self):
        try:
            await socket_actor(
                self.scope["session"].session_key,
                self.scope["url_route"]["kwargs"]["role"],
            )
        except PermissionDenied:
            await self.close(code=4403)
            return False
        return True

    async def connect(self):
        if await self.authorized():
            await self.accept()

    async def receive_json(self, content, **kwargs):
        if await self.authorized():
            if content == {"type": "heartbeat"}:
                await self.send_json({"type": "heartbeat.ack"})
            else:
                await self.close(code=4400)
