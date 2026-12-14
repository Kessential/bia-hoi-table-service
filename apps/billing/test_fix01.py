"""FIX-01 · UC19/25/28, FR20, BR09/14, mở rộng TC09-4 và TC09-5 trên PostgreSQL."""

from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from queue import Queue
from time import monotonic, sleep
from uuid import uuid4

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, connections, transaction
from django.test import Client, TransactionTestCase
from django.utils import timezone

from apps.accounts.forms import StaffForm
from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.services import set_locked, update_staff
from apps.accounts.tests import seed
from apps.billing import services as svc
from apps.billing.models import HoaDon
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder
from apps.orders.services import open_table, send_items
from apps.reports.models import BienBanChotCa, HoaDonHuyTrongCa
from apps.reports.services import shift


class PaymentRights(TransactionTestCase):
    def setUp(self):
        seed()
        waiter, self.cashier, self.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role)
            for role in ("PHUC_VU", "THU_NGAN", "QUAN_LY")
        ]
        self.order = open_table(waiter, "B03", 2)
        (line,) = send_items(
            waiter, self.order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)]
        )["lines"]
        ChiTietOrder.objects.filter(pk=line).update(trang_thai="DA_PHUC_VU", don_gia=110000)
        svc.queue(waiter, self.order.pk)
        self.bill = svc.draft(self.cashier, self.order.pk)
        self.assertEqual(self.bill.tong_tien, 124740)
        self.receipts = NhatKyKiemToan.objects.filter(thao_tac="THU_TIEN")

    def pay(self):
        return svc.pay(self.cashier, self.bill.pk, "TIEN_MAT", 150000, 0)

    def role_data(self, role):
        return {
            "ho_ten": self.cashier.ho_ten,
            "ten_dang_nhap": self.cashier.ten_dang_nhap,
            "so_dien_thoai": self.cashier.so_dien_thoai or "",
            "ma_vai_tro": role,
        }

    def change_role(self, role="BEP"):
        user = NhanVien.objects.get(pk=self.cashier.pk)
        form = StaffForm(self.role_data(role), instance=user)
        self.assertTrue(form.is_valid(), form.errors)
        return update_staff(self.manager, form)

    def lock(self):
        return set_locked(self.manager, self.cashier.pk, True)

    def contend(self, first, second):
        """Chỉ commit giao dịch đầu khi PostgreSQL xác nhận giao dịch sau bị chặn."""
        pids = Queue()

        def worker():
            try:
                with connection.cursor() as cur:
                    cur.execute("SELECT pg_backend_pid()")
                    pids.put(cur.fetchone()[0])
                return second()
            finally:
                connections.close_all()

        with ThreadPoolExecutor(1) as pool:
            with transaction.atomic(), connection.cursor() as cur:
                first()
                future = pool.submit(worker)
                other = pids.get(timeout=10)
                cur.execute("SELECT pg_backend_pid()")
                self.assertNotEqual(other, cur.fetchone()[0])
                deadline = monotonic() + 10
                while True:
                    cur.execute("SELECT pg_backend_pid() = ANY(pg_blocking_pids(%s))", [other])
                    if cur.fetchone()[0]:
                        break
                    if future.done():
                        future.result()
                        self.fail("Giao dịch sau đã hoàn tất trước khi nhả khóa")
                    self.assertLess(monotonic(), deadline, "Không thấy tranh chấp khóa")
                    sleep(0.01)
            return future

    def assert_revoked_first(self, revoke, action):
        def snapshot():
            return [
                type(obj).objects.values().get(pk=obj.pk)
                for obj in (self.bill, self.order, self.order.ma_ban)
            ]

        before = snapshot()
        pending = self.contend(revoke, self.pay)
        with self.assertRaises(PermissionDenied):
            pending.result()
        with self.assertRaises(PermissionDenied):
            self.pay()
        self.assertEqual(snapshot(), before)
        self.assertFalse(self.receipts.exists())
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac=action).count(), 1)

    def test_d01_role_first(self):
        self.assert_revoked_first(self.change_role, "DOI_VAI_TRO")

    def test_d01_lock_first(self):
        self.assert_revoked_first(self.lock, "KHOA_TAI_KHOAN")

    def assert_payment_first(self, revoke, action):
        self.contend(self.pay, revoke).result()
        with self.assertRaises(PermissionDenied):
            self.pay()
        receipt = HoaDon.objects.get()
        self.order.refresh_from_db()
        self.assertEqual(receipt.trang_thai, "DA_THANH_TOAN")
        self.assertEqual(receipt.thu_ngan_id, self.cashier.pk)
        self.assertEqual(receipt.tien_mat, 124740)
        self.assertEqual(self.order.trang_thai, "DA_THANH_TOAN")
        self.assertEqual(self.order.ma_ban.trang_thai, "DANG_DON")
        log = self.receipts.get()
        self.assertEqual(log.nguoi_thuc_hien_id, self.cashier.pk)
        self.assertEqual(log.ma_doi_tuong, str(receipt.pk))
        self.assertLess(log.pk, NhatKyKiemToan.objects.get(thao_tac=action).pk)
        report = shift(
            self.manager, self.cashier.pk, receipt.thoi_gian_tt, timezone.now(), 0, 124740,
            confirm=True,
        )
        self.assertEqual(report.tien_mat_he_thong, 124740)
        self.assertEqual(report.so_hoa_don_da_thu, 1)

    def test_d01_payment_before_role(self):
        self.assert_payment_first(self.change_role, "DOI_VAI_TRO")

    def test_d01_payment_before_lock(self):
        self.assert_payment_first(self.lock, "KHOA_TAI_KHOAN")

    def test_b04_historical_cashier(self):
        """MH30 → MH05 → MH34, hai phiên HTTP độc lập."""
        till = Client()
        till.force_login(self.cashier)
        bill_url = f"/billing/bills/{self.bill.pk}/"
        payment = dict(action="pay", method="TIEN_MAT", cash=150000, transfer=0, expected=124740)
        for _ in range(2):
            self.assertRedirects(till.post(bill_url, payment), bill_url + "print/")
        receipt = HoaDon.objects.get()
        self.assertEqual(receipt.trang_thai, "DA_THANH_TOAN")
        self.assertEqual(receipt.thu_ngan_id, self.cashier.pk)
        before = HoaDon.objects.values().get()
        self.client.force_login(self.manager)
        edit = dict(self.role_data("BEP"), action="staff-save", staff=self.cashier.pk)
        self.assertEqual(self.client.post("/manage/staff/", edit).status_code, 302)
        self.cashier.refresh_from_db()
        self.assertEqual(self.cashier.ma_vai_tro_id, "BEP")
        event = NhatKyKiemToan.objects.get(thao_tac="DOI_VAI_TRO")
        self.assertEqual(event.nguoi_thuc_hien_id, self.manager.pk)
        self.assertEqual(event.ma_doi_tuong, str(self.cashier.pk))
        self.assertEqual(till.post(bill_url, payment).status_code, 403)
        url = "/billing/shifts/"
        self.assertIn(self.cashier, self.client.get(url).context["cashiers"])
        data = dict(
            cashier=self.cashier.pk,
            start=receipt.thoi_gian_tt.isoformat(),
            end=timezone.now().isoformat(),
            opening=0,
            counted=124740,
        )
        preview = self.client.post(url, data).context["report"]
        self.assertEqual(preview.tien_mat_he_thong, 124740)
        self.assertFalse(BienBanChotCa.objects.exists())
        for _ in range(2):
            response = self.client.post(url, dict(data, action="confirm"))
            report = BienBanChotCa.objects.get()
            self.assertRedirects(response, f"{url}?id={report.pk}")
        self.assertEqual(report.thu_ngan_id, self.cashier.pk)
        self.assertEqual(report.chenh_lech, 0)
        self.assertEqual(HoaDon.objects.values().get(), before)
        self.assertEqual(self.receipts.count(), 1)
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").count(), 1)
        self.assertEqual(till.get(url, {"id": report.pk}).status_code, 403)

    def test_b04_no_empty_historical_shift_at_handover(self):
        boundary = self.pay().thoi_gian_tt
        self.change_role()
        with self.assertRaises(ValidationError):
            shift(
                self.manager, self.cashier.pk, boundary - timedelta(hours=1), boundary,
                0, 0, confirm=True,
            )
        self.assertFalse(BienBanChotCa.objects.exists())
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").exists())
        report = shift(
            self.manager, self.cashier.pk, boundary, timezone.now(), 0, 124740, confirm=True
        )
        self.assertEqual(report.so_hoa_don_da_thu, 1)
        self.assertEqual(report.tien_mat_he_thong, 124740)

    def test_b04_promoted_cashier_cannot_confirm_own_shift(self):
        start = self.pay().thoi_gian_tt
        promoted = self.change_role("QUAN_LY")
        args = (promoted.pk, start, timezone.now(), 0, 124740)
        self.assertEqual(shift(promoted, *args).tien_mat_he_thong, 124740)
        with self.assertRaises(ValidationError):
            shift(promoted, *args, confirm=True)
        self.assertFalse(BienBanChotCa.objects.exists())
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").exists())
        self.assertEqual(shift(self.manager, *args, confirm=True).quan_ly_id, self.manager.pk)

    def test_b04_refund_after_role_change(self):
        paid = svc.pay(self.cashier, self.bill.pk, "KET_HOP", 50000, 74740)
        first_args = (self.manager, self.cashier.pk, paid.thoi_gian_tt, timezone.now(), 0, 50000)
        first = shift(*first_args, confirm=True)
        before = BienBanChotCa.objects.values().get()
        self.change_role()
        other = NhanVien.objects.create(
            ma_vai_tro_id="THU_NGAN", ten_dang_nhap="tn2", ho_ten="TN hai", trang_thai="HOAT_DONG"
        )
        req = svc.request_void(other, paid.pk, "Sai phương thức")
        for _ in range(2):
            svc.decide(self.manager, req.pk, True, "Đã đối chiếu")
        end = timezone.now()
        args = (self.manager, self.cashier.pk, first.ket_thuc_ca, end, 50000, 0)
        for _ in range(2):
            refund = shift(*args, confirm=True)
            self.assertEqual(refund.thu_ngan_id, self.cashier.pk)
            self.assertEqual((refund.hoan_tien_mat, refund.hoan_chuyen_khoan), (50000, 74740))
            self.assertEqual((refund.so_hoa_don_da_thu, refund.chenh_lech), (0, 0))
        self.assertEqual(shift(*first_args, confirm=True).pk, first.pk)
        self.assertEqual(BienBanChotCa.objects.values().get(pk=first.pk), before)
        with self.assertRaises(ValidationError):
            shift(self.manager, self.cashier.pk, paid.thoi_gian_tt, end, 0, 0, confirm=True)
        self.assertEqual(BienBanChotCa.objects.count(), 2)
        self.assertEqual(HoaDonHuyTrongCa.objects.get().pk, (refund.pk, paid.pk))
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="CHOT_CA").count(), 2)
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="DUYET", ma_yeu_cau=req).count(), 1)
        self.client.force_login(other)
        url = "/billing/shifts/"
        self.assertEqual(self.client.get(url, {"id": first.pk}).status_code, 404)
        response = self.client.post(
            url,
            dict(
                cashier=self.cashier.pk,
                start=first.bat_dau_ca.isoformat(),
                end=end.isoformat(),
                opening=0,
                counted=0,
            ),
        )
        own = response.context["report"]
        self.assertEqual(own.thu_ngan_id, other.pk)
        self.assertEqual((own.so_hoa_don_da_thu, own.hoan_tien_mat), (0, 0))
