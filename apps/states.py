from django.db.models import TextChoices


class Ban(TextChoices):
    TRONG = "TRONG", "Trống"
    DA_DAT = "DA_DAT", "Đã đặt"
    CO_KHACH = "CO_KHACH", "Có khách"
    CHO_THANH_TOAN = "CHO_THANH_TOAN", "Chờ thanh toán"
    DANG_DON = "DANG_DON", "Đang dọn"
    DA_GOP = "DA_GOP", "Đã gộp"


class Orders(TextChoices):
    DANG_MO = "DANG_MO", "Đang mở"
    DA_THANH_TOAN = "DA_THANH_TOAN", "Đã thanh toán"
    DA_GOP = "DA_GOP", "Đã gộp"
    BO_VE = "BO_VE", "Bỏ về"
    DONG_KHONG_THU_TIEN = "DONG_KHONG_THU_TIEN", "Đóng không thu tiền"


class PhieuDat(TextChoices):
    DA_XAC_NHAN = "DA_XAC_NHAN", "Đã xác nhận"
    DA_CHECK_IN = "DA_CHECK_IN", "Đã check-in"
    DA_HUY = "DA_HUY", "Đã hủy"
    KHONG_DEN = "KHONG_DEN", "Không đến"


class ChiTietOrder(TextChoices):
    CHO = "CHO", "Chờ"
    DANG_LAM = "DANG_LAM", "Đang làm"
    XONG = "XONG", "Xong"
    DA_PHUC_VU = "DA_PHUC_VU", "Đã phục vụ"
    DA_HUY = "DA_HUY", "Đã hủy"
    HET_MON = "HET_MON", "Hết món"
    MIEN_PHI = "MIEN_PHI", "Miễn phí"


class HoaDon(TextChoices):
    TAM_TINH = "TAM_TINH", "Tạm tính"
    DA_THANH_TOAN = "DA_THANH_TOAN", "Đã thanh toán"
    DA_HUY = "DA_HUY", "Đã hủy"


class YeuCauDuyet(TextChoices):
    CHO_DUYET = "CHO_DUYET", "Chờ duyệt"
    DA_DUYET = "DA_DUYET", "Đã duyệt"
    TU_CHOI = "TU_CHOI", "Từ chối"
    DA_HUY = "DA_HUY", "Đã hủy"


class NhanVien(TextChoices):
    HOAT_DONG = "HOAT_DONG", "Hoạt động"
    DA_KHOA = "DA_KHOA", "Đã khóa"


class MaVaiTro(TextChoices):
    LE_TAN = "LE_TAN", "Lễ tân"
    PHUC_VU = "PHUC_VU", "Phục vụ"
    BEP = "BEP", "Bếp"
    THU_NGAN = "THU_NGAN", "Thu ngân"
    QUAN_LY = "QUAN_LY", "Quản lý"


class Loai(TextChoices):
    HUY_MON = "HUY_MON", "Hủy món"
    MIEN_PHI = "MIEN_PHI", "Miễn phí"
    GIAM_GIA = "GIAM_GIA", "Giảm giá"
    HUY_HOA_DON = "HUY_HOA_DON", "Hủy hóa đơn"
    BO_VE = "BO_VE", "Bỏ về"
    DONG_KHONG_THU_TIEN = "DONG_KHONG_THU_TIEN", "Đóng không thu tiền"


class KieuGiam(TextChoices):
    PHAN_TRAM = "PHAN_TRAM", "Phần trăm"
    SO_TIEN = "SO_TIEN", "Số tiền"


class HinhThucTt(TextChoices):
    TIEN_MAT = "TIEN_MAT", "Tiền mặt"
    CHUYEN_KHOAN = "CHUYEN_KHOAN", "Chuyển khoản"
    KET_HOP = "KET_HOP", "Kết hợp"
