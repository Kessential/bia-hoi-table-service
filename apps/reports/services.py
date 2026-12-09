from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.accounts.models import NhanVien
from apps.accounts.services import record_event, require_role
from apps.approvals.models import YeuCauDuyet
from apps.billing.models import HoaDon
from apps.billing.services import check

from .models import BienBanChotCa, HoaDonHuyTrongCa


def shift(actor, cashier_id, start, end, opening, counted, *, confirm=False, note=""):
    with transaction.atomic():
        actor = (
            require_role(actor, "QUAN_LY")
            if confirm
            else require_role(actor, "QUAN_LY", "THU_NGAN")
        )
        if actor.ma_vai_tro_id == "THU_NGAN":
            cashier_id = actor.pk
        cashier = NhanVien.objects.select_for_update().get(pk=cashier_id, ma_vai_tro_id="THU_NGAN")
        check(start < end and min(opening, counted) >= 0, "Kiểm tra giờ ca và số tiền.")
        records = BienBanChotCa.objects.filter(thu_ngan=cashier)
        saved = records.filter(bat_dau_ca=start, ket_thuc_ca=end).first()
        if saved:
            return saved
        if confirm:
            check(end <= timezone.now(), "Ca chưa kết thúc.")
            check(
                not records.filter(bat_dau_ca__lt=end, ket_thuc_ca__gt=start).exists(),
                "Khoảng thời gian đã có biên bản.",
            )
        # Khoảng nửa mở cho phép hai ca liền kề có cùng mốc giao ca.
        receipts = HoaDon.objects.filter(
            thu_ngan=cashier, thoi_gian_tt__gte=start, thoi_gian_tt__lt=end
        )
        voids = YeuCauDuyet.objects.filter(
            loai="HUY_HOA_DON",
            trang_thai="DA_DUYET",
            ma_hoa_don__thu_ngan=cashier,
            thoi_gian_duyet__gte=start,
            thoi_gian_duyet__lt=end,
        )
        ids = list(voids.values_list("ma_hoa_don_id", flat=True))
        receipts = receipts.exclude(pk__in=ids)
        refunds = HoaDon.objects.filter(pk__in=ids, thoi_gian_tt__lt=start)

        def amounts(rows):
            data = rows.aggregate(
                cash=Sum("tien_mat"), transfer=Sum("chuyen_khoan"), discount=Sum("giam_gia")
            )
            return [data[k] or 0 for k in ("cash", "transfer", "discount")]

        cash, transfer, discount = amounts(receipts)
        refund_cash, refund_transfer, refund_discount = amounts(refunds)
        report = BienBanChotCa(
            thu_ngan=cashier,
            bat_dau_ca=start,
            ket_thuc_ca=end,
            quy_dau_ca=opening,
            tien_mat_thuc_dem=counted,
            tien_mat_he_thong=cash,
            tong_chuyen_khoan=transfer,
            tong_giam_gia=discount,
            hoan_tien_mat=refund_cash,
            hoan_chuyen_khoan=refund_transfer,
            hoan_giam_gia=refund_discount,
            so_hoa_don_da_thu=receipts.count(),
            chenh_lech=counted - opening - cash + refund_cash,
            ghi_chu=note,
        )
        report.void_ids = ids
        if confirm:
            check(
                report.chenh_lech == 0 or note.strip(),
                "Cần ghi chú giải thích chênh lệch két trước khi chốt ca.",
            )
            report.quan_ly = actor
            report.thoi_diem_chot = timezone.now()
            report.save()
            HoaDonHuyTrongCa.objects.bulk_create(
                [HoaDonHuyTrongCa(ma_bien_ban=report, ma_hoa_don_id=k) for k in ids]
            )
            record_event(actor, "CHOT_CA", "bien_ban_chot_ca", report.pk, note)
        return report
