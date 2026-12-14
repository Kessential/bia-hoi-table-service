"""FIX-05 D04 · UC01/02/28, BR14, TC-NFR07 và phiên sau FIX-04."""

from datetime import timedelta
from unittest.mock import patch

from asgiref.sync import async_to_sync, sync_to_async
from channels.testing import WebsocketCommunicator
from django.contrib.auth import authenticate
from django.contrib.sessions.models import Session
from django.test import Client, TransactionTestCase, override_settings

from config.asgi import application

from .models import NhanVien, NhatKyKiemToan
from .services import set_locked
from .tests import seed


@override_settings(ALLOWED_HOSTS=["localhost", "testserver"])
class AccountSessions(TransactionTestCase):
    def setUp(self):
        self.secret = seed()
        self.cook = NhanVien.objects.get(ma_vai_tro_id="BEP")
        self.manager = NhanVien.objects.get(ma_vai_tro_id="QUAN_LY")
        self.second = Client()
        for browser in (self.client, self.second):
            browser.force_login(self.cook)
            self.assertEqual(browser.get("/kitchen/").status_code, 200)
        self.key = self.second.session.session_key
        self.assertNotEqual(self.client.session.session_key, self.key)

    def socket(self):
        headers = [
            (b"origin", b"http://localhost"),
            (b"cookie", f"sessionid={self.key}".encode()),
        ]
        return WebsocketCommunicator(application, "/ws/work/BEP/", headers)

    def lock(self):
        set_locked(self.manager, self.cook.pk, True)

    def test_uc28_denies_http_heartbeat_and_reconnect_while_locked(self):
        async def watch():
            live = self.socket()
            self.assertTrue((await live.connect())[0])
            try:
                await sync_to_async(self.lock)()
                await live.send_json_to({"type": "heartbeat"})
                self.assertEqual((await live.receive_output())["code"], 4403)
                retry = self.socket()
                try:
                    self.assertEqual(await retry.connect(), (False, 4403))
                finally:
                    await retry.disconnect()
            finally:
                await live.disconnect()

        async_to_sync(watch)()
        self.lock()
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="KHOA_TAI_KHOAN").count(), 1)
        for browser in (self.client, self.second):
            self.assertEqual(browser.get("/kitchen/").status_code, 302)
            self.assertEqual(browser.post("/activity/").status_code, 302)
        self.assertIsNone(authenticate(username="bep", password=self.secret))

    def test_uc28_unlock_preserves_live_sessions_until_original_expiry(self):
        expiry = Session.objects.get(pk=self.key).expire_date

        async def watch():
            live = self.socket()
            self.assertTrue((await live.connect())[0])
            try:
                await sync_to_async(self.lock)()
                # Một trình duyệt bị từ chối, socket còn lại im lặng suốt lúc khóa.
                denied = await sync_to_async(self.client.post)("/activity/")
                self.assertEqual(denied.status_code, 302)
                await sync_to_async(set_locked)(self.manager, self.cook.pk, False)
                await live.send_json_to({"type": "heartbeat"})
                self.assertEqual(await live.receive_json_from(), {"type": "heartbeat.ack"})
            finally:
                await live.disconnect()

        with patch("django.utils.timezone.now", return_value=expiry - timedelta(seconds=10)):
            async_to_sync(watch)()
            for browser in (self.client, self.second):
                self.assertEqual(browser.get("/kitchen/?fragment=1").status_code, 200)
        self.assertEqual(Session.objects.get(pk=self.key).expire_date, expiry)
        with patch("django.utils.timezone.now", return_value=expiry):
            self.assertEqual(self.second.post("/activity/").status_code, 302)

    def test_uc28_unlock_cannot_revive_session_expired_during_lock(self):
        expiry = Session.objects.get(pk=self.key).expire_date

        async def watch():
            live = self.socket()
            self.assertTrue((await live.connect())[0])
            try:
                await sync_to_async(self.lock)()
                with patch("django.utils.timezone.now", return_value=expiry):
                    await sync_to_async(set_locked)(self.manager, self.cook.pk, False)
                    await live.send_json_to({"type": "heartbeat"})
                    self.assertEqual((await live.receive_output())["code"], 4403)
            finally:
                await live.disconnect()

        async_to_sync(watch)()
        with patch("django.utils.timezone.now", return_value=expiry):
            self.assertEqual(self.second.get("/kitchen/").status_code, 302)
            self.assertTrue(self.second.login(username="bep", password=self.secret))
            self.assertEqual(self.second.get("/kitchen/").status_code, 200)

    def test_uc01_temporary_lock_only_blocks_new_logins(self):
        expiry = Session.objects.get(pk=self.key).expire_date
        for _ in range(5):
            self.assertIsNone(authenticate(username="bep", password=self.secret + "x"))
        self.cook.refresh_from_db()
        self.assertTrue(self.cook.is_active)
        self.assertIsNotNone(self.cook.khoa_den)
        self.assertIsNone(authenticate(username="bep", password=self.secret))
        self.assertEqual(self.client.post("/activity/").status_code, 204)

        async def heartbeat():
            live = self.socket()
            self.assertTrue((await live.connect())[0])
            try:
                await live.send_json_to({"type": "heartbeat"})
                self.assertEqual(await live.receive_json_from(), {"type": "heartbeat.ack"})
            finally:
                await live.disconnect()

        async_to_sync(heartbeat)()
        self.assertEqual(Session.objects.get(pk=self.key).expire_date, expiry)

    def test_uc28_rollback_keeps_both_sessions(self):
        with patch("apps.accounts.services.record_event", side_effect=RuntimeError):
            with self.assertRaises(RuntimeError):
                self.lock()
        self.cook.refresh_from_db()
        self.assertTrue(self.cook.is_active)
        for browser in (self.client, self.second):
            self.assertEqual(browser.get("/kitchen/").status_code, 200)
