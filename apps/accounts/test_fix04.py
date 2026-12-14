"""FIX-04 · D03, D06 · UC02, NFR07. Thời gian giả, hai phiên riêng."""

from datetime import timedelta
from unittest.mock import patch

from asgiref.sync import async_to_sync
from channels.testing import WebsocketCommunicator
from django.contrib.sessions.models import Session
from django.test import Client, TestCase, TransactionTestCase
from django.utils import timezone

from .models import NhanVien
from .tests import seed


class SessionActivity(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.people = {person.ma_vai_tro_id: person for person in NhanVien.objects.all()}

    def start(self, role, client=None):
        client = client or self.client
        client.force_login(self.people[role])
        return Session.objects.get(pk=client.session.session_key)

    def test_navigation_at_minute_25(self):
        for role, url in (
            ("LE_TAN", "/reservations/?q=demo"),
            ("QUAN_LY", "/billing/revenue/?start=2026-12-01&end=2026-12-13"),
            ("THU_NGAN", "/billing/history/"),
        ):
            with self.subTest(role=role):
                session = self.start(role)
                now = session.expire_date - timedelta(minutes=5)
                with patch("django.utils.timezone.now", return_value=now):
                    response = self.client.get(url)
                    self.assertEqual(response.status_code, 200)
                    self.assertEqual(response.cookies["sessionid"]["max-age"], 1800)
                with patch("django.utils.timezone.now", return_value=now + timedelta(minutes=6)):
                    self.assertEqual(self.client.get(url).status_code, 200)

    def test_chrome_navigation_and_wrong_role(self):
        session = self.start("LE_TAN")
        headers = {"Sec-Fetch-Mode": "navigate", "Sec-Fetch-User": "?1"}
        now = session.expire_date - timedelta(minutes=5)
        with patch("django.utils.timezone.now", return_value=now):
            self.assertEqual(self.client.get("/billing/", headers=headers).status_code, 403)
            self.assertEqual(Session.objects.get(pk=session.pk).expire_date, session.expire_date)
            self.assertEqual(self.client.get("/tables/", headers=headers).status_code, 200)
            self.assertEqual(Session.objects.get(pk=session.pk).expire_date, now + timedelta(minutes=30))

    def test_background_does_not_extend_expiry(self):
        for role, url, headers in (
            ("BEP", "/kitchen/?fragment=1", {}),
            ("PHUC_VU", "/tables/?fragment=1", {}),
            ("THU_NGAN", "/billing/history/", {"Sec-Fetch-Mode": "cors"}),
            ("THU_NGAN", "/billing/", {"Sec-Fetch-Mode": "navigate"}),
            ("LE_TAN", "/reservations/", {"Sec-Purpose": "prefetch"}),
        ):
            with self.subTest(url=url):
                session = self.start(role)
                with patch("django.utils.timezone.now", return_value=session.expire_date - timedelta(seconds=1)):
                    response = self.client.get(url, headers=headers)
                    self.assertEqual(response.status_code, 200)
                    self.assertFalse("sessionid" in response.cookies)
                with patch("django.utils.timezone.now", return_value=session.expire_date):
                    self.assertEqual(self.client.get(url).status_code, 302)

    def test_input_is_scoped_to_one_live_session(self):
        second = Client()
        active = self.start("PHUC_VU")
        idle = self.start("PHUC_VU", second)
        now = active.expire_date - timedelta(minutes=5)
        with patch("django.utils.timezone.now", return_value=now):
            response = self.client.post("/activity/")
            self.assertEqual(response.status_code, 204)
            self.assertEqual(response.cookies["sessionid"]["max-age"], 1800)
        with patch("django.utils.timezone.now", return_value=idle.expire_date):
            self.assertEqual(second.post("/activity/").status_code, 302)
            self.assertEqual(self.client.get("/tables/?fragment=1").status_code, 200)
        with patch("django.utils.timezone.now", return_value=now + timedelta(minutes=30)):
            self.assertEqual(self.client.post("/activity/").status_code, 302)

    def test_activity_requires_csrf_and_post(self):
        browser = Client(enforce_csrf_checks=True)
        session = self.start("BEP", browser)
        self.assertEqual(browser.get("/activity/").status_code, 405)
        self.assertEqual(browser.post("/activity/").status_code, 403)
        self.assertEqual(Session.objects.get(pk=session.pk).expire_date, session.expire_date)

    def test_logout_checks_only_current_waiter_drafts(self):
        self.start("PHUC_VU")
        prefix = f'p3.{self.people["PHUC_VU"].pk}.'
        self.assertTrue(f'data-draft-prefix="{prefix}"'.encode() in self.client.get("/tables/").content)
        self.start("LE_TAN")
        self.assertFalse(b"data-draft-prefix" in self.client.get("/tables/").content)


class SocketActivity(TransactionTestCase):
    def test_heartbeat_does_not_keep_idle_socket_alive(self):
        from config.asgi import application

        seed()
        self.client.force_login(NhanVien.objects.get(ma_vai_tro_id="BEP"))
        session = Session.objects.get(pk=self.client.session.session_key)

        async def heartbeat():
            headers = [
                (b"origin", b"http://localhost"),
                (b"cookie", f"sessionid={session.pk}".encode()),
            ]
            socket = WebsocketCommunicator(application, "/ws/work/BEP/", headers)
            connected, _ = await socket.connect()
            self.assertTrue(connected)
            try:
                for seconds in (300, 1):
                    now = session.expire_date - timedelta(seconds=seconds)
                    with patch("django.utils.timezone.now", return_value=now):
                        await socket.send_json_to({"type": "heartbeat"})
                        self.assertEqual(await socket.receive_json_from(), {"type": "heartbeat.ack"})
                with patch("django.utils.timezone.now", return_value=session.expire_date):
                    await socket.send_json_to({"type": "heartbeat"})
                    self.assertEqual((await socket.receive_output())["code"], 4403)
            finally:
                await socket.disconnect()

        with self.settings(ALLOWED_HOSTS=["localhost"]):
            async_to_sync(heartbeat)()
