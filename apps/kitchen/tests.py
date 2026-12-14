import json
import struct
from concurrent.futures import ThreadPoolExecutor
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Barrier, Thread
from unittest.mock import patch
from uuid import uuid4

from asgiref.sync import async_to_sync
from channels.testing import WebsocketCommunicator
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connections
from django.test import TestCase, TransactionTestCase
from django.urls import reverse

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.tests import seed
from apps.approvals.models import YeuCauDuyet
from apps.approvals.services import decide
from apps.menu.models import MonAn
from apps.orders.models import ChiTietOrder, LuotGuiBep, TacVuDongMon
from apps.orders.services import open_table, send_items
from config.asgi import application
from .services import operate, stock


class Scenario:
    def setup_order(self):
        seed()
        self.waiter, self.cook, self.manager = [
            NhanVien.objects.get(ma_vai_tro_id=role) for role in ("PHUC_VU", "BEP", "QUAN_LY")]
        self.dish, self.other = list(MonAn.objects.filter(het_mon=False)[:2])
        self.order = open_table(self.waiter, "B05", 2)
        self.batch = str(uuid4())
        self.items = [(self.dish.pk, "Ít cay", 3)]
        self.line = send_items(self.waiter, self.order.pk, self.batch, self.items)["lines"][0]

    def action(self, actor, action, expected, token=None, **kwargs):
        data = dict(action=action, expected=expected, original=3, quantity=3, reason="Khách yêu cầu")
        return operate(actor, self.order.pk, self.line, token or str(uuid4()), data | kwargs)


class Rules(Scenario, TestCase):
    def setUp(self):
        self.setup_order()

    def test_incomplete_replacement_cannot_become_an_ordinary_batch(self):
        for operation, source in [(None, self.line), (str(uuid4()), None)]:
            with self.assertRaisesMessage(ValidationError, "cả mã thao tác"):
                send_items(self.waiter, self.order.pk, str(uuid4()), self.items, operation, source)
        self.assertEqual(LuotGuiBep.objects.count(), 1)
        self.assertEqual(ChiTietOrder.objects.count(), 1)

    def test_exchange_partial_retry_print_original(self):
        op = str(uuid4())
        result = self.action(self.waiter, "exchange", "CHO", op, quantity=1, dish=self.other.pk)
        rest = ChiTietOrder.objects.get(pk=result["remaining_line"])
        self.assertEqual((rest.so_luong, rest.trang_thai, rest.ghi_chu), (2, "CHO", "Ít cay"))
        self.assertEqual(ChiTietOrder.objects.get(pk=self.line).so_luong, 1)
        args = self.waiter, self.order.pk
        stock(self.cook, self.other.pk, True, "Hết")
        items = [(self.other.pk, "", 1)]
        self.assertTrue(send_items(*args, str(uuid4()), items, op, self.line)["warnings"])
        stock(self.cook, self.other.pk, False, "")
        sent = send_items(*args, str(uuid4()), items, op, self.line)["lines"][0]
        self.assertEqual(ChiTietOrder.objects.get(pk=sent).ma_chi_tiet_cu_id, self.line)
        self.assertEqual(send_items(*args, str(uuid4()), items, op, self.line)["rows"][0]["existing"], sent)
        self.assertEqual(self.action(self.waiter, "exchange", "CHO", op, quantity=1,
                                     dish=self.other.pk)["replacement"], sent)
        self.client.force_login(self.waiter)
        self.assertContains(self.client.get(f"/orders/{self.order.pk}/slips/{self.batch}/"), "× 3")

    def test_fallback_slip_to_ipp_queue(self):
        packets = []

        class Queue(BaseHTTPRequestHandler):
            def do_POST(self):
                packet = self.rfile.read(int(self.headers["Content-Length"]))
                packets.append(packet)
                self.send_response(200)
                self.send_header("Content-Type", "application/ipp")
                self.end_headers()
                self.wfile.write(struct.pack(">BBH", 1, 1, 0) + packet[4:8])

            def log_message(self, *args):
                pass

        self.client.force_login(self.waiter)
        url = f"/orders/{self.order.pk}/slips/{self.batch}/"
        self.assertEqual(self.client.post(url).status_code, 409)
        with HTTPServer(("127.0.0.1", 0), Queue) as server:
            thread = Thread(target=server.serve_forever)
            thread.start()
            try:
                uri = f"ipp://127.0.0.1:{server.server_port}/printers/bep"
                with self.settings(KITCHEN_PRINTER_URI=uri):
                    self.assertContains(self.client.post(url), "đã nhận phiếu")
            finally:
                server.shutdown()
                thread.join()
        self.assertEqual(len(packets), 1)
        for text in ("B05", self.batch, f"#{self.line}", "× 3", "Ít cay"):
            self.assertIn(text.encode(), packets[0])
        self.assertEqual(ChiTietOrder.objects.count(), 1)

    def test_free_finished_and_delivered(self):
        self.action(self.cook, "start", "CHO")
        token = str(uuid4())
        self.action(self.cook, "finish", "DANG_LAM", token)
        req = self.action(self.waiter, "free", "XONG")["approval"]
        decide(self.manager, req, False, "Kiểm tra khi giao")
        with self.assertRaises(ValidationError):
            self.action(self.waiter, "cancel", "XONG")
        self.action(self.waiter, "serve", "XONG")
        self.assertEqual(self.action(self.cook, "finish", "DANG_LAM", token)["state"], "DA_PHUC_VU")
        with self.assertRaises(ValidationError):
            self.action(self.waiter, "cancel", "DA_PHUC_VU")
        op = str(uuid4())
        req = self.action(self.waiter, "free", "DA_PHUC_VU", op)["approval"]
        decide(self.manager, req, True, "Giao sai món")
        line = ChiTietOrder.objects.get(pk=self.line)
        self.assertEqual((line.trang_thai, line.nguoi_giao_id), ("MIEN_PHI", self.waiter.pk))
        self.assertIsNotNone(line.thoi_gian_giao)
        new = send_items(self.waiter, self.order.pk, str(uuid4()), self.items, op, self.line)
        self.assertEqual(ChiTietOrder.objects.get(pk=new["lines"][0]).ma_chi_tiet_cu_id, line.pk)

    def test_free_before_delivery(self):
        self.action(self.cook, "start", "CHO")
        self.action(self.cook, "finish", "DANG_LAM")
        req = self.action(self.waiter, "free", "XONG")["approval"]
        decide(self.manager, req, True, "Sai món")
        line = ChiTietOrder.objects.get(pk=self.line)
        self.assertEqual((line.trang_thai, line.nguoi_giao_id, line.thoi_gian_giao), ("MIEN_PHI", None, None))

    def test_approval_rollback_split_and_duplicate(self):
        self.action(self.cook, "start", "CHO")
        op = str(uuid4())
        req = self.action(self.waiter, "cancel", "DANG_LAM", op, quantity=2)["approval"]
        duplicate = self.action(self.waiter, "cancel", "DANG_LAM")
        self.assertEqual((duplicate["duplicate"], duplicate["approval"]), (True, req))
        with patch("apps.approvals.services.record_event", side_effect=RuntimeError), self.assertRaises(RuntimeError):
            decide(self.manager, req, True, "Đồng ý")
        self.assertEqual(ChiTietOrder.objects.count(), 1)
        self.assertEqual(YeuCauDuyet.objects.get().trang_thai, "CHO_DUYET")
        decide(self.manager, req, True, "Đồng ý")
        self.assertEqual(decide(self.manager, req, False, "Lặp").trang_thai, "DA_DUYET")
        rest = ChiTietOrder.objects.exclude(pk=self.line).get()
        self.assertEqual((rest.so_luong, rest.trang_thai, rest.nguoi_bat_dau_id), (1, "DANG_LAM", self.cook.pk))
        events = NhatKyKiemToan.objects.filter(ma_yeu_cau_id=req)
        self.assertEqual(list(events.filter(thao_tac="DUYET").values_list("loai_doi_tuong", flat=True)),
                         ["yeu_cau_duyet"])
        self.assertEqual(list(events.filter(thao_tac="HUY").values_list("ly_do", flat=True)), ["Đồng ý"])
        self.assertEqual(self.action(self.waiter, "cancel", "DANG_LAM", op, quantity=2)["remaining_line"], rest.pk)

    def test_stale_and_reject(self):
        self.action(self.cook, "start", "CHO")
        with self.assertRaises(ValidationError):
            self.action(self.waiter, "cancel", "CHO")
        req = self.action(self.waiter, "cancel", "DANG_LAM")["approval"]
        self.action(self.cook, "finish", "DANG_LAM")
        with self.assertRaises(ValidationError):
            decide(self.manager, req, True, "Đồng ý")
        decide(self.manager, req, False, "Đã xong")
        self.assertEqual(ChiTietOrder.objects.get(pk=self.line).trang_thai, "XONG")

    def test_br11_only_waiting_and_new_batches(self):
        self.action(self.cook, "start", "CHO")
        second = send_items(self.waiter, self.order.pk, str(uuid4()), self.items)["lines"][0]
        stock(self.cook, self.dish.pk, True, "Thiếu nguyên liệu")
        self.assertTrue(NhatKyKiemToan.objects.filter(thao_tac="BAO_THIEU", ma_doi_tuong=self.line).exists())
        mixed = send_items(self.waiter, self.order.pk, str(uuid4()), self.items + [(self.other.pk, "", 1)])
        self.assertEqual((len(mixed["warnings"]), len(mixed["lines"])), (1, 1))
        stock(self.cook, self.dish.pk, False, "")
        self.assertEqual(ChiTietOrder.objects.get(pk=second).trang_thai, "HET_MON")
        self.assertEqual(ChiTietOrder.objects.get(pk=self.line).trang_thai, "DANG_LAM")
        self.assertTrue(send_items(self.waiter, self.order.pk, str(uuid4()), self.items)["lines"])

    def test_invalid_inputs_and_duplicate_identity(self):
        op = str(uuid4())
        stock(self.cook, self.other.pk, True, "Hết")
        with self.assertRaises(ValidationError):
            self.action(self.waiter, "exchange", "CHO", dish=self.other.pk)
        with self.assertRaises(ValidationError):
            self.action(self.waiter, "cancel", "CHO", quantity=None)
        self.action(self.cook, "start", "CHO", op)
        with self.assertRaises(ValidationError):
            self.action(self.cook, "finish", "DANG_LAM", op)
        shortage = str(uuid4())
        for _ in range(2):
            self.action(self.cook, "shortage", "DANG_LAM", shortage, reason="Thiếu rau")
        self.assertEqual(NhatKyKiemToan.objects.filter(thao_tac="BAO_THIEU").count(), 1)
        self.assertEqual(ChiTietOrder.objects.get(pk=self.line).trang_thai, "DANG_LAM")

    def test_rollback_does_not_publish_or_keep_operation(self):
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            with patch.object(TacVuDongMon.objects, "create", side_effect=RuntimeError):
                with self.assertRaises(RuntimeError):
                    self.action(self.waiter, "cancel", "CHO", quantity=1)
        self.assertFalse(callbacks)
        self.assertEqual(ChiTietOrder.objects.count(), 1)
        self.assertFalse(NhatKyKiemToan.objects.filter(thao_tac="HUY").exists())
        with self.captureOnCommitCallbacks(execute=False) as callbacks:
            self.action(self.waiter, "cancel", "CHO", quantity=1)
        self.assertEqual(len(callbacks), 1)

    def test_closed_replay_and_role(self):
        self.client.force_login(self.waiter)
        self.assertEqual(self.client.get("/kitchen/").status_code, 403)
        self.assertEqual(self.client.post("/approvals/1/").status_code, 403)
        with self.assertRaises(PermissionDenied):
            self.action(self.waiter, "start", "CHO")
        self.order.trang_thai = "DA_THANH_TOAN"
        self.order.save()
        self.assertEqual(send_items(self.waiter, self.order.pk, self.batch, self.items)["lines"], [self.line])
        with self.assertRaisesMessage(ValidationError, "Xung đột"):
            send_items(self.waiter, self.order.pk, str(uuid4()), self.items)


class ChangeDialogQuantity(Scenario, TestCase):
    """UC06 nhánh 2a: hộp thoại MH21 gửi thẳng cho MH11 hủy được một phần số lượng."""

    def setUp(self):
        self.setup_order()
        self.client.force_login(self.waiter)
        self.url = reverse("menu-order", args=[self.order.pk])

    def post(self, quantity, expected="CHO"):
        return self.client.post(self.url, {
            "line": self.line, "token": str(uuid4()), "action": "cancel", "expected": expected,
            "original": 3, "quantity": quantity, "reason": "Khách đổi ý"})

    def test_uc06_2a_partial_cancel_of_waiting_line(self):
        self.assertRedirects(self.post(1), self.url)
        cancelled = ChiTietOrder.objects.get(pk=self.line)
        self.assertEqual((cancelled.so_luong, cancelled.trang_thai), (1, "DA_HUY"))
        rest = ChiTietOrder.objects.exclude(pk=self.line).get()
        self.assertEqual((rest.so_luong, rest.trang_thai, rest.ghi_chu), (2, "CHO", "Ít cay"))

    def test_uc06_2a_partial_cancel_of_cooking_line_waits_for_approval(self):
        self.action(self.cook, "start", "CHO")
        self.assertRedirects(self.post(1, "DANG_LAM"), self.url)
        request = YeuCauDuyet.objects.get()
        self.assertEqual((request.ma_chi_tiet_id, request.trang_thai), (self.line, "CHO_DUYET"))
        data = json.loads(TacVuDongMon.objects.get(ma_yeu_cau=request).noi_dung)
        self.assertEqual((data["quantity"], data["original"]), (1, 3))
        line = ChiTietOrder.objects.get()
        self.assertEqual((line.so_luong, line.trang_thai), (3, "DANG_LAM"))

    def test_uc06_2a_rejects_quantity_outside_line_and_keeps_input(self):
        for quantity in ("4", "0", "", "1.5"):
            with self.subTest(quantity=quantity):
                response = self.post(quantity)
                self.assertContains(response, "Kiểm tra lý do và số lượng.")
                self.assertContains(response, f'value="{quantity}" required')
                line = ChiTietOrder.objects.get()
                self.assertEqual((line.so_luong, line.trang_thai), (3, "CHO"))
                self.assertFalse(TacVuDongMon.objects.exists())
                self.assertFalse(YeuCauDuyet.objects.exists())

    def test_uc06_2a_quantity_field_only_for_lines_above_one(self):
        self.assertContains(self.client.get(self.url, {"line": self.line}), 'id="mh21-qty"')
        single = send_items(self.waiter, self.order.pk, str(uuid4()), [(self.dish.pk, "", 1)])["lines"][0]
        page = self.client.get(self.url, {"line": single})
        self.assertNotContains(page, 'id="mh21-qty"')
        self.assertContains(page, '<input type="hidden" name="quantity" value="1">', html=True)


class Contention(Scenario, TransactionTestCase):
    def setUp(self):
        self.setup_order()

    def race(self, fn):
        barrier = Barrier(2)

        def run(i):
            try:
                barrier.wait(timeout=5)
                return fn(i)
            finally:
                connections.close_all()
        with ThreadPoolExecutor(2) as pool:
            return list(pool.map(run, range(2)))

    def test_duplicate_commands_and_competing_decisions(self):
        token = str(uuid4())
        self.race(lambda _: self.action(self.cook, "start", "CHO", token))
        reqs = self.race(lambda _: self.action(self.waiter, "cancel", "DANG_LAM", self.batch))
        self.assertEqual(TacVuDongMon.objects.count(), 2)
        req = reqs[0]["approval"]
        states = self.race(lambda i: decide(self.manager, req, bool(i), "Kiểm thử").trang_thai)
        self.assertEqual(states[0], states[1])
        self.assertEqual(NhatKyKiemToan.objects.filter(ma_yeu_cau_id=req, thao_tac__in=["DUYET", "TU_CHOI"]).count(), 1)
        token = str(uuid4())
        results = self.race(lambda _: send_items(self.waiter, self.order.pk, token, self.items))
        self.assertEqual(results[0], results[1])
        self.assertEqual(LuotGuiBep.objects.count(), 2)

    def test_kitchen_finish_races_approval(self):
        self.action(self.cook, "start", "CHO")
        req = self.action(self.waiter, "cancel", "DANG_LAM")["approval"]

        def compete(manager):
            try:
                if manager:
                    decide(self.manager, req, True, "Đồng ý")
                else:
                    self.action(self.cook, "finish", "DANG_LAM")
            except ValidationError:
                return False
            return True
        self.assertEqual(sorted(self.race(compete)), [False, True])
        line = ChiTietOrder.objects.get(pk=self.line)
        approval = YeuCauDuyet.objects.get(pk=req)
        self.assertIn((line.trang_thai, approval.trang_thai),
                      [("DA_HUY", "DA_DUYET"), ("XONG", "CHO_DUYET")])

    def test_stock_races_partial_cancellation(self):
        def compete(kitchen):
            if kitchen:
                stock(self.cook, self.dish.pk, True, "Hết")
            else:
                try:
                    self.action(self.waiter, "cancel", "CHO", quantity=1)
                except ValidationError:
                    pass  # Báo hết đã thắng khóa món.
        self.race(compete)
        self.assertFalse(ChiTietOrder.objects.filter(trang_thai="CHO").exists())
        self.assertEqual(sum(ChiTietOrder.objects.values_list("so_luong", flat=True)), 3)

    def test_board_socket_role_and_read_only(self):
        self.client.force_login(self.waiter)
        headers = [(b"origin", b"http://localhost"),
                   (b"cookie", f"sessionid={self.client.session.session_key}".encode())]

        async def check():
            unauthorized = WebsocketCommunicator(application, "/ws/board/BEP/", headers)
            self.assertEqual(await unauthorized.connect(), (False, 4403))
            await unauthorized.disconnect()
            socket = WebsocketCommunicator(application, f"/ws/service/{self.order.pk}/", headers)
            self.assertTrue((await socket.connect())[0])
            await socket.send_json_to({"type": "start"})
            self.assertEqual((await socket.receive_output())["code"], 4400)
            await socket.disconnect()

        with self.settings(ALLOWED_HOSTS=["localhost"]):
            async_to_sync(check)()


class KitchenTableFilter(TestCase):
    """Bộ lọc bàn ở màn bếp bỏ bàn ngừng sử dụng (UC27) nhưng không giấu món đang dở."""

    @classmethod
    def setUpTestData(cls):
        from apps.accounts.tests import seed

        seed()
        cls.waiter = NhanVien.objects.get(ma_vai_tro_id="PHUC_VU")
        cls.cook = NhanVien.objects.get(ma_vai_tro_id="BEP")

    def tables(self):
        self.client.force_login(self.cook)
        return [t.pk for t in self.client.get("/kitchen/").context["tables"]]

    def test_uc27_inactive_table_hidden_unless_dishes_pending(self):
        from uuid import uuid4

        from apps.menu.models import MonAn
        from apps.orders.models import ChiTietOrder
        from apps.orders.services import open_table, send_items
        from apps.tables.models import Ban

        order = open_table(self.waiter, "B05", 2)
        send_items(self.waiter, order.pk, str(uuid4()), [(MonAn.objects.first().pk, "", 1)])
        # Mô phỏng bàn bị ngừng dùng trong khi bếp còn món (service chặn, nhưng bộ lọc không được giấu món).
        Ban.objects.filter(pk__in=["B02", "B05"]).update(dang_su_dung=False)
        listed = self.tables()
        self.assertNotIn("B02", listed)
        self.assertIn("B05", listed)
        ChiTietOrder.objects.filter(ma_order=order).update(trang_thai="DANG_LAM")
        self.assertIn("B05", self.tables())
        ChiTietOrder.objects.filter(ma_order=order).update(trang_thai="XONG")
        self.assertNotIn("B05", self.tables())
