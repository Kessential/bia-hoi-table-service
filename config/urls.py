import asyncio
from uuid import uuid4

from asgiref.sync import sync_to_async
from channels.layers import get_channel_layer
from django.db import DatabaseError, connection
from django.shortcuts import render
from django.urls import path
from django.views.decorators.cache import never_cache
from redis.exceptions import RedisError


def database_ready():
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            return cursor.fetchone() == (1,)
    except DatabaseError:
        return False


async def channel_ready():
    layer = get_channel_layer()
    channel = "health." + uuid4().hex
    message = {"type": "health.check"}
    try:
        async with asyncio.timeout(3):
            await layer.send(channel, message)
            return await layer.receive(channel) == message
    except (RedisError, OSError):
        return False


@never_cache
async def health(request):
    db, events = await asyncio.gather(sync_to_async(database_ready)(), channel_ready())
    return render(request, "health.html", {"db": db, "events": events},
                  status=200 if db and events else 503)


urlpatterns = [path("", health)]
