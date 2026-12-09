import signal
from threading import Event

from django.core.management.base import BaseCommand

from apps.reservations.services import sweep


class Command(BaseCommand):
    help = "Đối chiếu phiếu và trạng thái giữ bàn theo BR03."

    def handle(self, *args, **options):
        if not options["watch"]:
            sweep()
            return
        stopped = Event()
        previous = signal.signal(signal.SIGTERM, lambda *_: stopped.set())
        try:
            while not stopped.is_set():
                sweep()
                stopped.wait(5)
        finally:
            signal.signal(signal.SIGTERM, previous)

    def add_arguments(self, parser):
        parser.add_argument("--watch", action="store_true")
