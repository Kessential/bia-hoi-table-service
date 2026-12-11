"""UC26 Quản lý thực đơn (MH03): quyền, khóa xóa, đổi giá và thứ tự danh mục. BR11, BR14."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

from django.test import TestCase

from apps.accounts.models import NhanVien, NhatKyKiemToan
from apps.accounts.tests import seed
from apps.orders.models import ChiTietOrder
from apps.orders.services import open_table, send_items
from apps.reports.views import chart

from .models import DanhMuc, MonAn

URL = "/manage/menu/"


class MenuAdmin(TestCase):
    @classmethod
    def setUpTestData(cls):
        seed()
        cls.manager = NhanVien.objects.get(ten_dang_nhap="quan_ly")
        cls.waiter = NhanVien.objects.get(ten_dang_nhap="phuc_vu")
        cls.dish = MonAn.objects.get(ten_mon="Gà rang")

    def setUp(self):
        self.client.force_login(self.manager)

    def order_dish(self, table="B05"):
        order = open_table(self.waiter, table, 2)
        send_items(self.waiter, order.pk, str(uuid4()), [(self.dish.pk, "", 1)])
        return order

    def test_uc26_br14_wrong_role_denied(self):
        for name in ("phuc_vu", "thu_ngan", "bep", "le_tan"):
            self.client.force_login(NhanVien.objects.get(ten_dang_nhap=name))
            self.assertEqual(self.client.get(URL).status_code, 403)
            response = self.client.post(URL, {"action": "dish-delete", "dish": self.dish.pk})
            self.assertEqual(response.status_code, 403)
        self.assertTrue(MonAn.objects.filter(pk=self.dish.pk).exists())

    def test_uc26_page_lists_categories_in_display_order(self):
        DanhMuc.objects.filter(ten_danh_muc="Nước uống").update(thu_tu_hien_thi=1)
        DanhMuc.objects.filter(ten_danh_muc="Món ăn").update(thu_tu_hien_thi=2)
        page = self.client.get(URL)
        self.assertEqual([c.ten_danh_muc for c in page.context["categories"]], ["Nước uống", "Món ăn"])
        self.assertContains(page, "Thêm món")
        self.assertNotContains(page, "UC26")

    def test_uc26_2a_cannot_delete_dish_already_ordered(self):
        order = self.order_dish()
        page = self.client.get(URL, {"dish": self.dish.pk})
        self.assertIn("order mở của B05", page.context["picked"].delete_reason)
        self.assertContains(page, 'aria-disabled="true"')
        response = self.client.post(URL, {"action": "dish-delete", "dish": self.dish.pk})
        self.assertContains(response, "order mở của B05", status_code=409)
        # Order đã đóng vẫn giữ món cho hóa đơn: vẫn khóa xóa.
        type(order).objects.filter(pk=order.pk).update(trang_thai="BO_VE", tien_that_thu=1)
        response = self.client.post(URL, {"action": "dish-delete", "dish": self.dish.pk})
        self.assertContains(response, "order trước đây", status_code=409)
        self.assertTrue(MonAn.objects.filter(pk=self.dish.pk).exists())

    def test_uc26_delete_dish_never_ordered(self):
        spare = MonAn.objects.get(ten_mon="Rau xào")
        response = self.client.post(URL, {"action": "dish-delete", "dish": spare.pk})
        self.assertEqual(response.status_code, 302)
        self.assertFalse(MonAn.objects.filter(pk=spare.pk).exists())
        self.assertTrue(NhatKyKiemToan.objects.filter(thao_tac="XOA_MON", ma_doi_tuong=str(spare.pk)).exists())

    def test_uc26_price_change_keeps_don_gia_of_existing_lines(self):
        order = self.order_dish()
        line = ChiTietOrder.objects.get(ma_order=order)
        self.assertEqual(line.don_gia, Decimal(160000))
        response = self.client.post(URL, {
            "action": "dish-save", "dish": self.dish.pk, "ten_mon": "Gà rang", "ma_danh_muc": self.dish.ma_danh_muc_id,
            "don_vi_tinh": "phần", "don_gia": "175.000", "mo_ta": "",
        })
        self.assertEqual(response.status_code, 302)
        self.dish.refresh_from_db()
        self.assertEqual(self.dish.don_gia, Decimal(175000))
        line.refresh_from_db()
        self.assertEqual(line.don_gia, Decimal(160000))
        send_items(self.waiter, order.pk, str(uuid4()), [(self.dish.pk, "", 1)])
        self.assertEqual(ChiTietOrder.objects.filter(ma_order=order).order_by("-pk").first().don_gia, Decimal(175000))
        log = NhatKyKiemToan.objects.get(thao_tac="DOI_GIA")
        self.assertEqual((log.nguoi_thuc_hien_id, log.ly_do), (self.manager.pk, "160.000 → 175.000 đ"))

    def test_uc26_3a_duplicate_name_and_invalid_price(self):
        response = self.client.post(URL, {
            "action": "dish-save", "ten_mon": "gà rang", "ma_danh_muc": self.dish.ma_danh_muc_id,
            "don_vi_tinh": "phần", "don_gia": "0",
        })
        self.assertEqual(response.status_code, 400)
        form = response.context["dish_form"]
        self.assertIn("ten_mon", form.errors)
        self.assertIn("don_gia", form.errors)
        self.assertEqual(MonAn.objects.filter(ten_mon__iexact="gà rang").count(), 1)

    def test_uc26_add_dish_stop_and_resume_selling(self):
        response = self.client.post(URL, {
            "action": "dish-save", "ten_mon": "Lẩu cá", "ma_danh_muc": self.dish.ma_danh_muc_id,
            "don_vi_tinh": "nồi", "don_gia": "250000",
        })
        dish = MonAn.objects.get(ten_mon="Lẩu cá")
        self.assertRedirects(response, f"{URL}?cat={dish.ma_danh_muc_id}&dish={dish.pk}", fetch_redirect_response=False)
        self.assertEqual((dish.dang_ban, dish.het_mon), (True, False))
        self.client.post(URL, {"action": "dish-toggle", "dish": dish.pk})
        dish.refresh_from_db()
        self.assertFalse(dish.dang_ban)
        self.client.post(URL, {"action": "dish-toggle", "dish": dish.pk})
        dish.refresh_from_db()
        self.assertTrue(dish.dang_ban)
        self.assertEqual(NhatKyKiemToan.objects.filter(ma_doi_tuong=str(dish.pk), loai_doi_tuong="mon_an")
                         .count(), 3)

    def test_uc26_category_add_and_reorder(self):
        self.client.post(URL, {"action": "cat-save", "ten_danh_muc": "Tráng miệng"})
        dessert = DanhMuc.objects.get(ten_danh_muc="Tráng miệng")
        self.assertEqual(dessert.thu_tu_hien_thi, 3)
        self.client.post(URL, {"action": "cat-up", "cat": dessert.pk})
        names = list(DanhMuc.objects.order_by("thu_tu_hien_thi").values_list("ten_danh_muc", flat=True))
        self.assertEqual(names, ["Món ăn", "Tráng miệng", "Nước uống"])
        response = self.client.post(URL, {"action": "cat-up", "cat": DanhMuc.objects.get(ten_danh_muc="Món ăn").pk})
        self.assertEqual(response.status_code, 409)
        response = self.client.post(URL, {"action": "cat-save", "cat": dessert.pk, "ten_danh_muc": "món ăn"})
        self.assertEqual(response.status_code, 400)


class RevenueChart(TestCase):
    def test_uc29_axis_follows_data_in_millions(self):
        rows = [{"day": date(2026, 11, 14), "amount": Decimal(10_000_000), "count": 3},
                {"day": date(2026, 11, 15), "amount": Decimal(14_000_000), "count": 4},
                {"day": date(2026, 11, 16), "amount": Decimal(12_000_000), "count": 4}]
        data = chart(rows, date(2026, 11, 14), date(2026, 11, 16))
        self.assertEqual([t["label"] for t in data["ticks"]], ["15", "10", "5", "0"])
        self.assertEqual([b["value"] for b in data["bars"]], ["10", "14", "12"])
        self.assertAlmostEqual(data["bars"][1]["height"], 93.333, places=2)
        small = chart([{"day": date(2026, 11, 14), "amount": Decimal(1_033_182), "count": 1}],
                      date(2026, 11, 14), date(2026, 11, 15))
        self.assertEqual(small["ticks"][0]["label"], "1,5")
        self.assertEqual(len(small["bars"]), 2)
        self.assertIsNone(chart([], date(2026, 11, 14), date(2026, 11, 16)))
