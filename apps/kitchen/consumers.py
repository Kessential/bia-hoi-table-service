from apps.accounts.consumers import RoleSession


class BoardSession(RoleSession):
    async def connect(self):
        route = self.scope["url_route"]["kwargs"]
        self.order_id = route.get("order_id")
        if not await self.authorized():
            return
        await self.channel_layer.group_add("kitchen", self.channel_name)
        await self.accept()

    async def disconnect(self, code):
        await self.channel_layer.group_discard("kitchen", self.channel_name)

    async def order_items(self, event):
        if self.order_id is None or event.get("order") in (None, self.order_id):
            if await self.authorized():
                await self.send_json({"type": "refresh"})
