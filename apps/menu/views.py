"""Màn Thực đơn trong khu Quản trị (UC26). Mọi thao tác gửi POST về cùng một URL kèm action."""

from urllib.parse import urlencode

from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db.models import Count, Q
from django.shortcuts import redirect, render
from django.urls import reverse

from apps.accounts.services import require_role
from apps.orders.models import ChiTietOrder
from apps.states import MaVaiTro

from . import services
from .forms import CategoryForm, DishForm
from .models import DanhMuc, MonAn


def _int(value):
    return int(value) if value and len(value) <= 19 and value.isdecimal() else None


def _back(**query):
    query = {key: value for key, value in query.items() if value not in (None, "")}
    return reverse("admin-menu") + ("?" + urlencode(query) if query else "")


@login_required
def catalog(request):
    actor = require_role(request.user, MaVaiTro.QUAN_LY)
    source = request.POST if request.method == "POST" else request.GET
    cat_id, dish_id = _int(source.get("cat")), _int(source.get("dish"))
    q = request.GET.get("q", "").strip()
    edit = request.GET.get("edit", "")
    dish_form = cat_form = None
    error, status = "", 200

    if request.method == "POST":
        action = request.POST.get("action", "")
        dish = MonAn.objects.filter(pk=dish_id).first() if dish_id else None
        category = DanhMuc.objects.filter(pk=cat_id).first() if cat_id else None
        try:
            if action == "dish-save":
                dish_form = DishForm(request.POST, instance=dish or MonAn())
                edit = "dish" if dish else "new"
                if dish_form.is_valid():
                    saved = services.save_dish(actor, dish_form)
                    request.session["admin_notice"] = f"Đã lưu món {saved.ten_mon}."
                    return redirect(_back(cat=saved.ma_danh_muc_id, dish=saved.pk))
                status = 400
            elif action == "dish-toggle" and dish:
                saved = services.toggle_dish(actor, dish.pk)
                request.session["admin_notice"] = (f"Đã mở bán lại {saved.ten_mon}." if saved.dang_ban
                                                   else f"Đã ngừng bán {saved.ten_mon}. Phục vụ không gọi thêm được món này.")
                if saved.dang_ban and not saved.ma_danh_muc.dang_ban:
                    request.session["admin_notice"] += " Danh mục vẫn đang ẩn nên phục vụ chưa gọi được món này."
                return redirect(_back(cat=saved.ma_danh_muc_id, dish=saved.pk))
            elif action == "dish-delete" and dish:
                name = services.delete_dish(actor, dish.pk)
                request.session["admin_notice"] = f"Đã xóa món {name}."
                return redirect(_back(cat=dish.ma_danh_muc_id))
            elif action == "cat-save":
                cat_form = CategoryForm(request.POST, instance=category or DanhMuc())
                edit = "cat" if category else "newcat"
                if cat_form.is_valid():
                    saved = services.save_category(actor, cat_form)
                    request.session["admin_notice"] = f"Đã lưu danh mục {saved.ten_danh_muc}."
                    return redirect(_back(cat=saved.pk))
                status = 400
            elif action in ("cat-hide", "cat-show") and category:
                saved = services.set_category_visible(actor, category.pk, action == "cat-show")
                request.session["admin_notice"] = (
                    f"Đã hiện danh mục {saved.ten_danh_muc}. Món ngừng bán riêng vẫn giữ nguyên."
                    if saved.dang_ban else f"Đã ẩn danh mục {saved.ten_danh_muc}. Món đã gọi vẫn được phục vụ."
                )
                return redirect(_back(cat=saved.pk))
            elif action in ("cat-up", "cat-down") and category:
                services.move_category(actor, category.pk, -1 if action == "cat-up" else 1)
                return redirect(_back(cat=category.pk))
            else:
                error, status = "Thao tác không hợp lệ. Tải lại trang rồi thử lại.", 400
        except ValidationError as exc:
            error, status = " ".join(exc.messages), 409

    categories = list(DanhMuc.objects.order_by("thu_tu_hien_thi", "pk"))
    sizes = dict(MonAn.objects.values_list("ma_danh_muc").annotate(Count("pk")))
    for each in categories:
        each.size = sizes.get(each.pk, 0)
    current = next((each for each in categories if each.pk == cat_id), None)
    dishes = MonAn.objects.select_related("ma_danh_muc").order_by("pk")
    if q:
        code = q.upper().removeprefix("MN")
        match = Q(ten_mon__icontains=q)
        number = _int(code)
        if number is not None:
            match |= Q(pk=number)
        dishes = dishes.filter(match)
    else:
        if current is None and categories:
            selected = MonAn.objects.filter(pk=dish_id).values_list("ma_danh_muc_id", flat=True).first()
            current = next((each for each in categories if each.pk == selected), categories[0])
        dishes = dishes.filter(ma_danh_muc=current) if current else dishes.none()
    dishes = list(dishes)
    usage = ChiTietOrder.objects.filter(ma_mon_id__in=[d.pk for d in dishes])
    totals = dict(usage.values("ma_mon_id").annotate(
        total=Count("ma_order_id", distinct=True)
    ).values_list("ma_mon_id", "total"))
    active = {}
    for dish_id_used, table in usage.filter(ma_order__trang_thai="DANG_MO").values_list(
        "ma_mon_id", "ma_order__ma_ban_id"
    ).distinct():
        active.setdefault(dish_id_used, set()).add(table)
    for each in dishes:
        each.delete_reason = services.deletion_reason(sorted(active.get(each.pk, ())), totals.get(each.pk, 0))
        each.code = services.dish_code(each.pk)
    picked = MonAn.objects.select_related("ma_danh_muc").filter(pk=dish_id).first() if dish_id else None
    if picked:
        picked.code = services.dish_code(picked.pk)
        picked.delete_reason = services.delete_block(picked)
        picked.open_tables = sorted(set(ChiTietOrder.objects.filter(
            ma_mon=picked, ma_order__trang_thai="DANG_MO").values_list("ma_order__ma_ban_id", flat=True)))
    if dish_form is None and edit in ("dish", "new"):
        if edit == "dish" and picked:
            dish_form = DishForm(instance=picked, initial={"don_gia": f"{int(picked.don_gia):,}".replace(",", ".")})
        elif edit == "new":
            dish_form = DishForm(initial={"ma_danh_muc": current.pk if current else None, "don_vi_tinh": "phần"})
    if cat_form is None and edit in ("cat", "newcat"):
        cat_form = CategoryForm(instance=current if edit == "cat" and current else DanhMuc())
    return render(request, "admin_menu.html", {
        "tab": "menu",
        "notice": request.session.pop("admin_notice", "") if request.method == "GET" else "",
        "error": error,
        "categories": categories, "current": current, "dishes": dishes, "picked": picked,
        "q": q, "edit": edit, "dish_form": dish_form, "cat_form": cat_form,
        "first_cat": categories[0].pk if categories else None,
        "last_cat": categories[-1].pk if categories else None,
    }, status=status)
