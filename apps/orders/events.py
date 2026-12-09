from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.db import transaction


def notify(order=None, lines=None):
    event = {"type": "order.items", "order": order}
    if lines is not None:
        event["lines"] = lines
    transaction.on_commit(lambda: async_to_sync(get_channel_layer().group_send)(
        "kitchen", event), robust=True)
