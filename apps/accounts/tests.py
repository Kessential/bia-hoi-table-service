import io
import json
import secrets
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from unittest.mock import patch

from asgiref.sync import async_to_sync
from django.contrib.auth import authenticate
from django.contrib.sessions.models import Session
from django.core.exceptions import PermissionDenied
from django.core.management import call_command
from django.db import DatabaseError, IntegrityError, connections, transaction
from django.test import Client, TestCase, TransactionTestCase
from django.utils import timezone

from apps.menu.models import MonAn
from apps.orders.models import LuotGuiBep, Order
from apps.states import MaVaiTro
from apps.tables.models import Ban

from .models import NhanVien, NhatKyKiemToan
from .services import record_event, socket_actor


def seed():
    secret = secrets.token_urlsafe()
    data = {role.lower(): secret for role in MaVaiTro.values}
    with patch("sys.stdin", io.StringIO(json.dumps(data))):
        call_command("seed_demo")
    return secret


class Foundation(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.secret = seed()
        cls.user = NhanVien.objects.get(ten_dang_nhap="phuc_vu")

    def login(self, name="phuc_vu"):
        return self.client.post("/login/", {"username": name, "password": self.secret})

    def test_seed_repeat(self):
        MonAn.objects.update(het_mon=True)
        Ban.objects.filter(pk="B05").update(trang_thai="CO_KHACH")
        seed()
        self.assertEqual(Ban.objects.get(pk="B05").trang_thai, "CO_KHACH")
        self.assertEqual(
            (NhanVien.objects.count(), Ban.objects.count(), MonAn.objects.count()),
            (5, 8, 5),
        )
        self.assertFalse(MonAn.objects.filter(het_mon=False).exists())
        self.assertTrue(
            NhanVien.objects.get(pk=self.user.pk).check_password(self.secret)
        )
        self.assertTrue(self.user.password.startswith("bcrypt_sha256$"))

    def test_tc14_1_roles(self):
        homes = {
            "LE_TAN": "/reservations/", "PHUC_VU": "/tables/", "BEP": "/kitchen/",
            "THU_NGAN": "/billing/", "QUAN_LY": "/billing/revenue/",
        }
        for role, label in MaVaiTro.choices:
            self.assertRedirects(self.login(role.lower()), homes[role])
            page = self.client.get("/work/", follow=True)
            self.assertContains(page, label)
            if role == "BEP":
                self.assertNotContains(page, "Thanh toán")
            self.client.post("/logout/")

    def test_tc14_2_denied(self):
        self.login()
        self.assertEqual(self.client.get("/work/THU_NGAN/").status_code, 403)
        with self.assertRaises(PermissionDenied):
            record_event(self.user, "DUYET", "TEST", 1, "Thử")
        self.assertFalse(NhatKyKiemToan.objects.exists())

    def test_uc01_lock(self):
        for _ in range(5):
            authenticate(username="phuc_vu", password="x")
        self.user.refresh_from_db()
        end = self.user.khoa_den
        self.assertAlmostEqual((end - timezone.now()).total_seconds(), 900, delta=4)
        self.assertEqual(self.login().status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.khoa_den, end)
        with patch("apps.accounts.services.timezone.now", return_value=end):
            self.assertEqual(self.login().status_code, 302)
        self.user.refresh_from_db()
        self.assertEqual(self.user.so_lan_sai, 0)
        self.assertIsNone(self.user.khoa_den)

    def test_disabled(self):
        NhanVien.objects.filter(pk=self.user.pk).update(trang_thai="DA_KHOA")
        self.assertContains(self.login(), "liên hệ quản lý")

    def test_uc02_uc03(self):
        self.login()
        new = secrets.token_urlsafe()
        for value, status in [(self.secret, 200), ("a", 200), (new, 302)]:
            response = self.client.post(
                "/password/",
                dict(
                    old_password=self.secret, new_password1=value, new_password2=value
                ),
            )
            self.assertEqual(response.status_code, status)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password(new))
        self.assertEqual(self.client.get("/logout/").status_code, 405)
        self.client.post("/logout/")
        self.assertIn("/login/", self.client.get("/work/").url)

    def test_csrf(self):
        self.assertEqual(
            Client(enforce_csrf_checks=True).post("/login/").status_code, 403
        )

    def test_br14_audit(self):
        with self.assertRaises(IntegrityError), transaction.atomic():
            record_event(self.user, "HUY", "TEST", 1, " ")
        record_event(self.user, "HUY", "TEST", 1, "Thử")
        with self.assertRaises(DatabaseError), transaction.atomic():
            NhatKyKiemToan.objects.all().delete()
        with self.assertRaises(DatabaseError), transaction.atomic():
            NhatKyKiemToan.objects.update(ly_do="Sửa")
        self.assertEqual(NhatKyKiemToan.objects.get().ly_do, "Thử")

    def test_br01_nfr05(self):
        table = Ban.objects.first()
        fields = dict(
            ma_ban=table,
            nguoi_mo=self.user,
            so_khach=2,
            thoi_gian_mo=timezone.now(),
            trang_thai="DANG_MO",
        )
        order = Order.objects.create(**fields)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Order.objects.create(**fields)
        batch = dict(
            ma_order=order,
            ma_gui=secrets.token_hex(18),
            nguoi_gui=self.user,
            noi_dung_gui="{}",
            ket_qua="{}",
        )
        LuotGuiBep.objects.create(**batch)
        with self.assertRaises(IntegrityError), transaction.atomic():
            LuotGuiBep.objects.create(**batch)
        with self.assertRaises(IntegrityError), transaction.atomic():
            Ban.objects.update(so_cho=0)


class ConcurrentLogin(TransactionTestCase):
    def test_uc01_parallel(self):
        seed()

        def fail(_):
            try:
                authenticate(username="bep", password="x")
            finally:
                connections.close_all()

        with ThreadPoolExecutor(5) as pool:
            list(pool.map(fail, range(5)))
        user = NhanVien.objects.get(ten_dang_nhap="bep")
        self.assertEqual(user.so_lan_sai, 5)
        self.assertIsNotNone(user.khoa_den)

    def test_nfr07_socket_idle(self):
        secret = seed()
        self.user = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        self.client.login(username="phuc_vu", password=secret)
        key = self.client.session.session_key
        check = async_to_sync(socket_actor)
        expiry = Session.objects.get(pk=key).expire_date
        self.assertAlmostEqual((expiry - timezone.now()).total_seconds(), 1800, delta=3)
        self.assertEqual(check(key, "PHUC_VU"), self.user.pk)
        with self.assertRaises(PermissionDenied):
            check(key, "BEP")
        self.assertEqual(Session.objects.get(pk=key).expire_date, expiry)
        Session.objects.update(expire_date=timezone.now())
        with self.assertRaises(PermissionDenied):
            check(key, "PHUC_VU")
        self.assertIn("/login/", self.client.get("/work/").url)

    def test_br14_websocket(self):
        from channels.testing import WebsocketCommunicator

        from config.asgi import application

        secret = seed()
        self.client.login(username="bep", password=secret)
        key = self.client.session.session_key

        async def connect(role, origin=b"http://localhost"):
            headers = [(b"origin", origin), (b"cookie", f"sessionid={key}".encode())]
            socket = WebsocketCommunicator(application, f"/ws/work/{role}/", headers)
            connected, _ = await socket.connect()
            if connected:
                await socket.send_json_to({"type": "heartbeat"})
                self.assertEqual(
                    await socket.receive_json_from(), {"type": "heartbeat.ack"}
                )
            await socket.disconnect()
            return connected

        with self.settings(ALLOWED_HOSTS=["localhost"]):
            self.assertFalse(async_to_sync(connect)("BEP", b"https://outside.invalid"))
            self.assertFalse(async_to_sync(connect)("THU_NGAN"))
            self.assertTrue(async_to_sync(connect)("BEP"))
            self.client.logout()
            self.assertFalse(async_to_sync(connect)("BEP"))


class StaffAdmin(TestCase):
    """UC28 Quản lý nhân viên (MH05): tên đăng nhập, khóa, đặt lại mật khẩu và nhật ký BR14."""

    URL = "/manage/staff/"

    @classmethod
    def setUpTestData(cls):
        cls.secret = seed()
        cls.manager = NhanVien.objects.get(ten_dang_nhap="quan_ly")
        cls.waiter = NhanVien.objects.get(ten_dang_nhap="phuc_vu")

    def setUp(self):
        self.client.force_login(self.manager)

    def edit(self, user, **changes):
        data = {"action": "staff-save", "staff": user.pk, "ho_ten": user.ho_ten, "so_dien_thoai": "",
                "ten_dang_nhap": user.ten_dang_nhap, "ma_vai_tro": user.ma_vai_tro_id}
        data.update(changes)
        return self.client.post(self.URL, data)

    def test_uc28_br14_wrong_role_denied(self):
        for name in ("phuc_vu", "thu_ngan", "bep", "le_tan"):
            self.client.force_login(NhanVien.objects.get(ten_dang_nhap=name))
            self.assertEqual(self.client.get(self.URL).status_code, 403)
            self.assertEqual(self.client.post(self.URL, {"action": "staff-lock", "staff": self.waiter.pk}).status_code, 403)
        self.assertEqual(NhanVien.objects.get(pk=self.waiter.pk).trang_thai, "HOAT_DONG")

    def test_uc28_2a_duplicate_username_rejected(self):
        response = self.edit(self.waiter, ten_dang_nhap="THU_NGAN")
        self.assertEqual(response.status_code, 400)
        self.assertIn("đã thuộc tài khoản khác", response.context["form"].errors["ten_dang_nhap"][0])
        response = self.client.post(self.URL, {"action": "staff-save", "ho_ten": "Đỗ Mai Chi", "ten_dang_nhap": "bep",
                                               "ma_vai_tro": "LE_TAN", "password1": "matkhau-moi-1",
                                               "password2": "matkhau-moi-1"})
        self.assertEqual(response.status_code, 400)
        self.assertEqual(NhanVien.objects.filter(ho_ten="Đỗ Mai Chi").count(), 0)

    def test_uc28_rename_username_and_change_role_are_logged(self):
        self.assertEqual(self.edit(self.waiter, ten_dang_nhap="nv_minhanh", ma_vai_tro="BEP").status_code, 302)
        user = NhanVien.objects.get(pk=self.waiter.pk)
        self.assertEqual((user.ten_dang_nhap, user.ma_vai_tro_id), ("nv_minhanh", "BEP"))
        logs = dict(NhatKyKiemToan.objects.filter(ma_doi_tuong=str(user.pk)).values_list("thao_tac", "ly_do"))
        self.assertEqual(logs["DOI_TEN_DANG_NHAP"], "phuc_vu → nv_minhanh")
        self.assertEqual(logs["DOI_VAI_TRO"], "PHUC_VU → BEP")
        self.client.logout()
        self.assertEqual(self.client.post("/login/", {"username": "nv_minhanh", "password": self.secret}).status_code, 302)

    def test_uc28_lock_unlock_and_no_self_lock(self):
        response = self.client.post(self.URL, {"action": "staff-lock", "staff": self.manager.pk})
        self.assertContains(response, "Không tự khóa", status_code=409)
        self.assertEqual(self.edit(self.manager, ma_vai_tro="BEP").status_code, 409)
        self.assertEqual(NhanVien.objects.get(pk=self.manager.pk).ma_vai_tro_id, "QUAN_LY")
        waiter = Client()
        waiter.force_login(self.waiter)
        self.client.post(self.URL, {"action": "staff-lock", "staff": self.waiter.pk})
        self.assertEqual(NhanVien.objects.get(pk=self.waiter.pk).trang_thai, "DA_KHOA")
        self.assertNotEqual(waiter.get("/tables/").status_code, 200)
        self.assertIsNone(authenticate(username="phuc_vu", password=self.secret))
        self.client.post(self.URL, {"action": "staff-unlock", "staff": self.waiter.pk})
        self.assertEqual(NhanVien.objects.get(pk=self.waiter.pk).trang_thai, "HOAT_DONG")
        actions = list(NhatKyKiemToan.objects.filter(ma_doi_tuong=str(self.waiter.pk)).values_list("thao_tac", flat=True))
        self.assertEqual(actions, ["KHOA_TAI_KHOAN", "MO_KHOA_TAI_KHOAN"])
        page = self.client.get(self.URL, {"staff": self.waiter.pk})
        self.assertNotContains(page, "Xóa nhân viên")

    def test_uc28_reset_password_with_temporary_password_is_logged(self):
        response = self.client.post(self.URL, {"action": "staff-reset", "staff": self.waiter.pk,
                                               "new_password1": "tam-thoi-123", "new_password2": "khac-nhau-123"})
        self.assertEqual(response.status_code, 400)
        response = self.client.post(self.URL, {"action": "staff-reset", "staff": self.waiter.pk,
                                               "new_password1": "ngan", "new_password2": "ngan"})
        self.assertEqual(response.status_code, 400)
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="DAT_LAI_MAT_KHAU").exists())
        NhanVien.objects.filter(pk=self.waiter.pk).update(so_lan_sai=3)
        response = self.client.post(self.URL, {"action": "staff-reset", "staff": self.waiter.pk,
                                               "new_password1": "tam-thoi-123", "new_password2": "tam-thoi-123"})
        self.assertEqual(response.status_code, 302)
        user = NhanVien.objects.get(pk=self.waiter.pk)
        self.assertTrue(user.check_password("tam-thoi-123"))
        self.assertEqual(user.so_lan_sai, 0)
        log = NhatKyKiemToan.objects.get(thao_tac="DAT_LAI_MAT_KHAU")
        self.assertEqual((log.nguoi_thuc_hien_id, log.ma_doi_tuong), (self.manager.pk, str(user.pk)))

    def test_uc28_create_staff_with_initial_password(self):
        response = self.client.post(self.URL, {"action": "staff-save", "ho_ten": "Đỗ Mai Chi", "so_dien_thoai": "0912 000 123",
                                               "ten_dang_nhap": "lt_maichi", "ma_vai_tro": "LE_TAN",
                                               "password1": "matkhau-moi-1", "password2": "matkhau-moi-1"})
        self.assertEqual(response.status_code, 302)
        user = NhanVien.objects.get(ten_dang_nhap="lt_maichi")
        self.assertEqual((user.so_dien_thoai, user.trang_thai, user.ma_vai_tro_id), ("0912000123", "HOAT_DONG", "LE_TAN"))
        self.assertTrue(user.check_password("matkhau-moi-1"))
        self.assertTrue(NhatKyKiemToan.objects.filter(thao_tac="TAO_NHAN_VIEN", ma_doi_tuong=str(user.pk)).exists())
        page = self.client.get(self.URL, {"q": "mai"})
        self.assertEqual([p.ten_dang_nhap for p in page.context["people"]], ["lt_maichi"])


class DemoScenarioPages(TestCase):
    """Ca mẫu --scenario: MH11/MH22 của mọi order có lượt gửi bếp phải mở được (không lỗi 500)."""

    @classmethod
    def setUpTestData(cls):
        cls.secret = seed()
        call_command("seed_demo", "--scenario")

    def assert_pages_open(self):
        self.client.post("/login/", {"username": "phuc_vu", "password": self.secret})
        orders = set(LuotGuiBep.objects.values_list("ma_order_id", flat=True))
        open_orders = Order.objects.filter(pk__in=orders, trang_thai="DANG_MO")
        self.assertTrue(open_orders.filter(ma_ban_id="D01").exists())
        self.assertTrue(open_orders.filter(ma_ban_id="D08").exists())
        for order in open_orders:
            for url in (f"/orders/{order.pk}/", f"/orders/{order.pk}/board/"):
                page = self.client.get(url)
                self.assertEqual(page.status_code, 200, url)
                self.assertContains(page, 'id="connection"', count=1)
                if url.endswith("/board/"):
                    self.assertContains(page, 'class="topbar service-heading"')

    def test_scenario_tokens_are_uuid(self):
        from uuid import UUID

        for token in LuotGuiBep.objects.values_list("ma_gui", flat=True):
            self.assertEqual(str(UUID(token)), token)
        self.assert_pages_open()

    def test_scenario_legacy_markers_migrated(self):
        from apps.accounts import demo_scenario

        for new, old in [(demo_scenario.INITIAL_MARKER, "ca-mau-D01-v1"),
                         (demo_scenario.REVIEW_MARKER, "ca-mau-D08-v2")]:
            LuotGuiBep.objects.filter(ma_gui=new).update(ma_gui=old)
        self.assert_pages_open()
        self.assertEqual(self.client.get("/tables/D09/menu/", follow=True).status_code, 200)
        tables = Ban.objects.count()
        call_command("seed_demo", "--scenario")
        self.assertEqual(Ban.objects.count(), tables)
        self.assertFalse(LuotGuiBep.objects.filter(ma_gui__startswith="ca-mau").exists())
        self.assert_pages_open()

    def test_uc08_merged_slip_and_capacity(self):
        self.client.force_login(NhanVien.objects.get(ten_dang_nhap="phuc_vu"))
        batch = LuotGuiBep.objects.get(ma_order__ma_ban_id="D09")
        slip = self.client.get(f"/orders/{batch.ma_order_id}/slips/{batch.ma_gui}/")
        self.assertContains(slip, "Giao tại bàn D08")
        self.assertContains(slip, "Bàn ban đầu D09")
        total = sum(Ban.objects.get(pk=key).so_cho for key in ("D08", "D09"))
        self.assertContains(self.client.get("/tables/"), f"6/{total} khách")

    def test_cashier_pending_amounts_and_loss_link(self):
        from apps.billing.models import HoaDon

        self.client.force_login(NhanVien.objects.get(ten_dang_nhap="thu_ngan"))
        for code, amount in (("D03", "80.000"), ("D13", "20.000")):
            bill = HoaDon.objects.get(ma_order__ma_ban_id=code, trang_thai="TAM_TINH")
            page = self.client.get(f"/billing/bills/{bill.pk}/")
            self.assertContains(page, f"Đề xuất giảm {amount} đ")
            if code == "D03":
                self.assertContains(page, "367.200 đ")
                self.assertContains(page, "453.600 đ")
            self.assertContains(page, 'data-blocked="1"')
            self.assertContains(page, f'data-total="{bill.tong_tien}"')
        bill = HoaDon.objects.get(ma_order__ma_ban_id="D02", trang_thai="TAM_TINH")
        self.assertRedirects(self.client.get("/billing/"), f"/billing/bills/{bill.pk}/")
        page = self.client.get(f"/billing/bills/{bill.pk}/")
        self.assertContains(page, f"/billing/?order={bill.ma_order_id}#other-title")
        self.assertContains(self.client.get("/billing/", {"order": bill.ma_order_id}), "Báo khách bỏ về")

    def test_delivery_wait_vietnamese(self):
        from apps.kitchen.views import delivery_wait

        now = timezone.now()
        for seconds, label in [(0, "Vừa xong"), (59, "Vừa xong"), (360, "Chờ 6 phút"),
                               (3600, "Chờ 1 giờ"), (4500, "Chờ 1 giờ 15 phút")]:
            with self.subTest(seconds=seconds):
                self.assertEqual(delivery_wait(now - timedelta(seconds=seconds), now), label)

    def test_delivery_queue_and_permissions(self):
        self.client.force_login(NhanVien.objects.get(ten_dang_nhap="phuc_vu"))
        page = self.client.get("/delivery/")
        self.assertContains(page, "D08")
        self.assertEqual(page.context["ready_tables"], 3)
        self.assertContains(self.client.get("/delivery/?fragment=1"), 'value="serve"')
        self.client.force_login(NhanVien.objects.get(ten_dang_nhap="le_tan"))
        self.assertEqual(self.client.get("/delivery/").status_code, 403)

    def test_calendar_limits_and_menu_search(self):
        self.client.force_login(NhanVien.objects.get(ten_dang_nhap="le_tan"))
        for day in ("0001-01-01", "9999-12-31"):
            self.assertEqual(self.client.get("/reservations/", {"day": day}).status_code, 200)
        self.client.force_login(NhanVien.objects.get(ten_dang_nhap="quan_ly"))
        self.assertEqual(self.client.get("/manage/menu/", {"q": "²"}).status_code, 200)
