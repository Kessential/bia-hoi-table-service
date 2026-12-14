# Ánh xạ dữ liệu P0

Nguồn main-1.pdf §2.5, hình 3.16–18, bảng 3.2–22. Đây là thiết kế trước migration. Xem [ma trận chuyển trạng thái theo tác nhân](traceability.md) và [điểm mở](decisions.md).

| App | Lớp → bảng |
|---|---|
| tables | KhuVuc → khu_vuc, Ban → ban |
| reservations | PhieuDat → phieu_dat |
| menu | DanhMuc → danh_muc, MonAn → mon_an |
| orders | Order → orders, ChiTietOrder → chi_tiet_order. luot_gui_bep và tac_vu_dong_mon lưu kết quả gửi lại |
| accounts | NhanVien → nhan_vien, VaiTro → vai_tro, NhatKyKiemToan → nhat_ky_kiem_toan |
| approvals | YeuCauDuyet → yeu_cau_duyet |
| billing | HoaDon → hoa_don, ChiTietHoaDon → chi_tiet_hoa_don, KhuyenMai → khuyen_mai, Voucher → voucher |
| reports | BienBanChotCa → bien_ban_chot_ca, danh sách hủy → hoa_don_huy_trong_ca |

ManHinhBep và ManHinhGoiMon là template. Các Controller ở bảng 3.2 ánh xạ sang view, form và service theo UC. Dùng db_table và db_column để giữ tên FK. Đề xuất VARCHAR Unicode cho NVARCHAR, timestamptz cho DATETIME (hiển thị giờ Việt Nam), numeric đúng độ chính xác cho Decimal. PK và NN bắt buộc. Cột còn lại cho NULL theo điều kiện mô tả, kể cả khi chỉ ghi FK. Giữ khóa ghép theo nguồn, thử khả năng tham chiếu ORM trước migration. Bảo vệ lịch sử khi đổi danh mục hoặc khóa nhân viên.

## Điều chỉnh cho demo so với từ điển gốc

**Sau Final Verification, 14/12/2026.** Hai migration bổ sung trên bản làm việc.

- `billing.0003_ten_mon_khi_thu` thêm `chi_tiet_hoa_don.ten_mon_khi_thu` VARCHAR(100). Tạm tính dùng tên thực đơn. Khi thu thành công, kể cả chứng từ thay thế, lưu tên trong cùng giao dịch. Gửi lại không ghi đè. Các dòng của hóa đơn có thời gian thu trước nâng cấp lấy tên còn trong thực đơn khi migrate. Không thể suy ra tên cũ đã mất.
- `reports.0003_tong_tien_ca` mở rộng `tien_mat_he_thong`, `tong_chuyen_khoan`, `tong_giam_gia` của `bien_ban_chot_ca` sang NUMERIC(22,0). Mỗi hóa đơn tối đa 12 chữ số, số hóa đơn bị giới hạn bởi AutoField 10 chữ số. Giữ giới hạn quỹ đầu, tiền đếm và chênh lệch theo B06. Các tổng hoàn giữ BIGINT và được kiểm tra trước khi lưu.

- D1 đã chốt hành vi. Đề xuất P2 bổ sung phieu_dat.thoi_diem_den_thuc_te (timestamptz, NULL khi chưa đến) ngoài bảng 3.10. Giữ DA_XAC_NHAN khi chờ bàn. Khóa phiếu và kiểm tra lại dấu thời gian trước khi chuyển KHONG_DEN. Chỉ UC04 tạo order.
- D2 giữ một hóa đơn hiệu lực. MH31 chỉ phân bổ số tiền hiển thị.
- D4 đề xuất tính lượt đã dùng từ hóa đơn đã thanh toán còn hiệu lực. Khóa khuyến mãi khi kiểm tra hạn mức và khi hủy. Loại hóa đơn đã hủy khỏi phép đếm, giữ FK lịch sử và tránh hoàn lần hai. Biên bản đã chốt giữ nguyên.

## Kiểm tra xuyên bảng

- Khóa bàn theo mã, rồi order và dòng liên quan theo thứ tự ổn định. Đọc lại quyền, điều kiện và trạng thái trước ghi. Một phần sai thì hoàn tác toàn bộ và báo đối tượng bị chặn. Chỉ phát sự kiện sau commit.
- Khóa cả bàn cũ và mới khi sửa phiếu, loại chính phiếu khỏi kiểm tra hai giờ. Chỉ giải phóng bàn đang giữ cho phiếu đó. Kiểm tra lại giờ trên server khi mở bàn và check-in.
- Khi gộp, cộng khách và chuyển dòng sang chính. Giữ order phụ Đã gộp trỏ chính, bàn phụ trỏ bàn chính. Khi đóng, xóa liên kết bàn, giữ lịch sử order. Thử gửi lại lượt cũ sau gộp để kiểm tra không nhân đôi món.
- Chụp giá lúc gọi. Khi hủy một phần, bảo toàn lượng và giá. Kiểm tra lại nếu bếp đã đổi trạng thái trong lúc chờ duyệt. Mở bán lại không hồi sinh dòng Hết món. Chỉ tạo một dòng thay thế cho thao tác hợp lệ.
- Yêu cầu Chờ duyệt → Đã duyệt hoặc Từ chối do quản lý, → Đã hủy khi mất căn cứ theo UC tương ứng. Kiểm tra đối tượng và lý do. Từ chối giữ dữ liệu nghiệp vụ theo bảng 1.21. Không ghi nhật ký lần hai.
- Gọi thêm trước thu đưa bàn Chờ thanh toán về Có khách. Xử lý hóa đơn tạm và yêu cầu mất hiệu lực theo UC19. Khi đóng order chính, cả nhóm Đang dọn. UC11 trả từng bàn về Trống.

## Từ điển đối chiếu

Trích theo bố cục §3.4, trang in 130–147. Tên bị xuống dòng nối liền tại dấu gạch dưới. Dùng danh sách đầu để đọc tên đầy đủ. Kiểu dưới đây là kiểu trong báo cáo.

### 3.4.1 Mô hình quan hệ

~~~text
Mô hình lưu dữ liệu đặt bàn, phục vụ, thanh toán và đối soát ca. Các bảng dùng chung
khóa nhân viên để xác định người thực hiện từng thao tác. Khóa chính được gạch chân,
khóa ngoại được in nghiêng. Tên bảng và tên cột viết thường, không dấu, nối bằng dấu
gạch dưới; bảng order đặt tên orders để tránh trùng từ khóa ORDER của SQL.
  • khu_vuc(ma_khu_vuc, ten_khu_vuc, mo_ta)
  • ban(ma_ban, ma_khu_vuc, so_cho, vi_tri_x, vi_tri_y, trang_thai, ma_ban_
    chinh)
  • phieu_dat(ma_phieu, ma_ban, ten_khach, so_dien_thoai, ngay_gio_den, so_
    nguoi, khu_vuc_mong_muon, ghi_chu, trang_thai, nguoi_lap, thoi_gian_lap)
  • danh_muc(ma_danh_muc, ten_danh_muc, thu_tu_hien_thi, dang_ban)
  • mon_an(ma_mon, ma_danh_muc, ten_mon, don_vi_tinh, don_gia, mo_ta,
    dang_ban, het_mon)
  • vai_tro(ma_vai_tro, ten_vai_tro)
  • nhan_vien(ma_nhan_vien, ma_vai_tro, ho_ten, so_dien_thoai, ten_dang_
    nhap, mat_khau_bam, trang_thai, so_lan_sai, khoa_den)
  • orders(ma_order, ma_ban, so_khach, thoi_gian_mo, thoi_gian_dong, trang_
    thai, nguoi_mo, ma_order_gop, ma_phieu, tien_that_thu)
  • luot_gui_bep(ma_order, ma_gui, nguoi_gui, noi_dung_gui, ket_qua)
  • chi_tiet_order(ma_chi_tiet, ma_order, ma_mon, so_luong, don_gia, ghi_
    chu, trang_thai, nguoi_goi, thoi_gian_goi, nguoi_bat_dau, thoi_gian_bat_dau,
    nguoi_hoan_tat, thoi_gian_hoan_tat, ly_do_huy, nguoi_giao, thoi_gian_giao,
    ma_chi_tiet_cu)
  • khuyen_mai(ma_khuyen_mai, ma_chuong_trinh, ten_khuyen_mai, tu_ngay,
    den_ngay, so_khach_toi_thieu, kieu_giam, gia_tri, don_toi_thieu, gio_ap_
    dung, so_luot_toi_da, dung_mot_lan)
  • voucher(ma_voucher, ma_khuyen_mai)
  • hoa_don(ma_hoa_don, ma_order, ma_khuyen_mai, ma_voucher, ma_hoa_don_
    goc, tien_mon, phi_phuc_vu, giam_gia, vat, tong_tien, hinh_thuc_tt, tien_mat,
    chuyen_khoan, ma_so_thue, ten_doanh_nghiep, dia_chi_doanh_nghiep, email_
    nhan, trang_thai, thu_ngan, thoi_gian_tt)
  • chi_tiet_hoa_don(ma_hoa_don, ma_chi_tiet, so_luong, thanh_tien)
  • yeu_cau_duyet(ma_yeu_cau, loai, ma_order, ma_chi_tiet, ma_hoa_don, ma_
    khuyen_mai, ma_voucher, tien_giam_de_xuat, nguoi_yeu_cau, nguoi_duyet, ly_
    do, ly_do_quyet_dinh, trang_thai, thoi_gian_yeu_cau, thoi_gian_duyet)
  • tac_vu_dong_mon(ma_tac_vu, ma_order, ma_chi_tiet, nguoi_gui, noi_dung,
    ket_qua, ma_yeu_cau, ma_dong_thay_the)
  • bien_ban_chot_ca(ma_bien_ban, bat_dau_ca, ket_thuc_ca, thu_ngan, quan_
    ly, thoi_diem_chot, quy_dau_ca, tien_mat_he_thong, tong_chuyen_khoan,
    tong_giam_gia, so_hoa_don_da_thu, tien_mat_thuc_dem, chenh_lech, ghi_
    chu)
  • hoa_don_huy_trong_ca(ma_bien_ban, ma_hoa_don)
  • nhat_ky_kiem_toan(ma_nhat_ky, nguoi_thuc_hien, thoi_diem, thao_tac, loai_
    doi_tuong, ma_doi_tuong, ma_yeu_cau, ly_do)
   Ràng buộc thể hiện quy tắc nghiệp vụ trong CSDL:
  • BR01: chỉ mục duy nhất có điều kiện trên orders(ma_ban) với trang_thai =
    'DANG_MO' – mỗi bàn tối đa một order đang mở.
  • BR04: dòng món làm lại tham chiếu dòng lỗi qua ma_chi_tiet_cu. Hai cột nguoi_
    giao (khóa ngoại đến nhan_vien) và thoi_gian_giao chỉ được ghi khi phục vụ xác
    nhận đã giao món trong UC09. Bảng kỹ thuật 3.19 gắn thao tác UC06 với dòng cũ,
    yêu cầu duyệt nếu có và dòng thay thế hoặc làm lại khi UC05 đã ghi. Quyết định
    miễn phí được lưu trong yeu_cau_duyet, gắn với dòng lỗi.
  • BR06: ban.ma_ban_chinh chỉ khác rỗng khi ban.trang_thai = 'DA_GOP';
    orders.ma_order_gop chỉ khác rỗng khi orders.trang_thai = 'DA_GOP'.
  • BR07: chỉ mục duy nhất trên hoa_don(ma_order) khi trang_thai thuộc TAM_
    TINH hoặc DA_THANH_TOAN. Hóa đơn đã hủy vẫn được lưu để đối soát. Khi đóng
    không thu tiền, yêu cầu duyệt tham chiếu trực tiếp order qua ma_order. Ở UC10
    (3b), yêu cầu do phục vụ lập cho order chưa từng có chi tiết món. Ở UC19 (3a), thu
    ngân lập yêu cầu khi có ít nhất một dòng món và mọi dòng đều Đã hủy, Hết món
    hoặc Miễn phí. Trong cùng giao tác, hệ thống kiểm tra lại điều kiện tương ứng, lưu
    quyết định và cập nhật trạng thái order cùng các bàn. Order đã đóng theo nhánh
    này không có hóa đơn còn hiệu lực.
  • BR09: hóa đơn DA_THANH_TOAN không được sửa các cột tiền; chỉ đổi sang DA_HUY
    khi có yeu_cau_duyet loại hủy hóa đơn đã duyệt.
  • BR14: yeu_cau_duyet lưu người duyệt và thời điểm duyệt. Với từng dòng món,
    chi_tiet_order lưu nhân viên và thời điểm gọi món (UC05), bắt đầu và hoàn tất
    chế biến (UC13), xác nhận giao món (UC09) theo bảng 3.13.
  • BR08: số tiền đề nghị được lưu trên yêu cầu duyệt. Hóa đơn chỉ ghi mức giảm vượt
    10% tiền món Đã phục vụ sau khi quản lý duyệt. Lượt chương trình và voucher
    được tính từ hóa đơn Đã thanh toán theo mục 3.4.2.
  • FR20: mỗi biên bản tham chiếu hai nhân viên, gồm thu ngân bàn giao và quản lý
    xác nhận. Khóa duy nhất trên bộ ba thời điểm bắt đầu ca, thời điểm kết thúc ca
    và thu ngân ngăn chốt lặp. Bảng 3.21 lưu danh sách hóa đơn hủy kèm biên bản.
  • NFR05: bảng kỹ thuật 3.12 lưu kết quả UC05 theo khóa chính ghép (ma_order,
    ma_gui). Một lượt có thể tạo nhiều dòng món hoặc chỉ có cảnh báo hết món. Bản
    ghi lượt và các dòng món được lưu trong cùng giao tác.
  • NFR07: bảng 3.9 lưu số lần sai mật khẩu liên tiếp và thời điểm hết khóa tạm. Mọi
    thao tác duyệt, từ chối yêu cầu hoặc hủy chứng từ, dòng món hay yêu cầu đều được
    ghi vào bảng 3.22 trong cùng giao tác với thay đổi nghiệp vụ. Thời hạn lưu mỗi bản
    ghi tối thiểu là 12 tháng kể từ thời điểm thao tác. Khi UC08 chuyển hoặc gộp bàn,
    hệ thống cũng ghi mã order, người thực hiện và thời điểm trong cùng giao tác.
3.4.2 Mô tả từng bảng
Đối chiếu trạng thái với CSDL. Mỗi trạng thái trong State diagram (mục 2.5) là một
giá trị của cột trang_thai tương ứng:
~~~

### Bảng 3.3: Giá trị cột trạng thái tương ứng State diagram

~~~text
    Đối tượng         Cột                    Trạng thái → giá trị lưu
    Bàn               ban.                   Trống → TRONG; Đã đặt → DA_DAT;
                      trang_thai             Có khách → CO_KHACH; Chờ thanh
                                             toán → CHO_THANH_TOAN; Đang
                                             dọn → DANG_DON; Đã gộp → DA_
                                             GOP
    Món trong order   chi_tiet_order.        Chờ → CHO; Đang làm → DANG_
                      trang_thai             LAM; Xong → XONG; Đã phục vụ →
                                             DA_PHUC_VU; Đã hủy → DA_HUY;
                                             Hết món → HET_MON; Miễn phí →
                                             MIEN_PHI
    Phiếu đặt bàn     phieu_dat.             Đã xác nhận → DA_XAC_NHAN; Đã
                      trang_thai             check-in → DA_CHECK_IN; Đã hủy →
                                             DA_HUY; Không đến → KHONG_DEN
    Order             orders.                Đang mở → DANG_MO; Đã thanh toán
                      trang_thai             → DA_THANH_TOAN; Đã gộp →
                                             DA_GOP; Bỏ về → BO_VE; Đóng
                                             không thu tiền → DONG_KHONG_
                                             THU_TIEN
    Hóa đơn           hoa_don.               Tạm tính → TAM_TINH; Đã thanh
                      trang_thai             toán → DA_THANH_TOAN; Đã hủy
                                             → DA_HUY
    Yêu cầu duyệt     yeu_cau_duyet.         Chờ duyệt → CHO_DUYET; Đã duyệt
                      trang_thai             → DA_DUYET; Từ chối → TU_CHOI;
                                             Đã hủy → DA_HUY
   Mô tả từng bảng. (PK: khóa chính, FK: khóa ngoại, NN: không rỗng)
~~~

### Bảng 3.4: Bảng khu_vuc

~~~text
  Cột                  Kiểu               Ràng buộc       Mô tả
  ma_khu_vuc           INT                PK              Mã định danh khu vực
  ten_khu_vuc          NVARCHAR(100) NN                   Tên hiển thị khi chọn khu vực
                                                          trên sơ đồ bàn, ví dụ Khu A
  mo_ta                NVARCHAR(255)                      Mô tả vị trí hoặc đặc điểm
                                                          của khu vực, ví dụ Sảnh chính
                                                          tầng 1
~~~

### Bảng 3.5: Bảng ban

~~~text
  Cột                  Kiểu              Ràng buộc       Mô tả
  ma_ban               VARCHAR(10)       PK              Mã bàn, ví dụ B05
  ma_khu_vuc           INT               FK, NN          Mỗi bàn thuộc một khu vực
                                                         trong bảng 3.4.
  so_cho               INT               NN, > 0         Số chỗ ngồi (kiểm tra BR05)
  vi_tri_x, vi_tri_y   INT                               Vị trí vẽ trên sơ đồ bàn
  trang_thai           VARCHAR(20)       NN              Một trong 6 giá trị ở bảng 3.3
  ma_ban_chinh         VARCHAR(10)       FK → ban        Bàn chính khi bàn này Đã
                                                         gộp (BR06)
~~~

### Bảng 3.6: Bảng danh_muc

~~~text
  Cột                  Kiểu              Ràng buộc       Mô tả
  ma_danh_muc          INT               PK              Mã danh mục. Giá trị 1 hiển
                                                         thị là DM01 trên thực đơn
                                                         mẫu (bảng 1.9).
  ten_danh_muc         NVARCHAR(100) NN                  Tên nhóm món, ví dụ Khai vị
                                                         và salad
  thu_tu_hien_thi      INT               NN, > 0         Vị trí của danh mục trên thực
                                                         đơn, tính từ 1
  dang_ban             BIT               NN              Quản lý cho bán (1) hoặc
                                                         ngừng bán (0) danh mục theo
                                                         UC26.
~~~

### Bảng 3.7: Bảng mon_an

~~~text
  Cột                  Kiểu              Ràng buộc       Mô tả
  ma_mon               INT               PK              Mã món. Giá trị 1 hiển thị là
                                                         MN01 trên thực đơn mẫu.
  ma_danh_muc          INT               FK, NN          Danh mục chứa món
                                                         (bảng 3.6)
  ten_mon              NVARCHAR(100) NN                  Tên món, duy nhất trong
                                                         từng danh mục (UC26)
  don_vi_tinh          NVARCHAR(30)      NN              Đơn vị dùng khi gọi món, ví
                                                         dụ Đĩa đối với MN01
  don_gia              DECIMAL(12,0)     NN, > 0         Giá bán hiện hành tính bằng
                                                         đồng cho một đơn vị. UC05
                                                         lưu giá tại lúc gọi vào dòng
                                                         món.
  Cột                  Kiểu              Ràng buộc       Mô tả
  mo_ta                NVARCHAR(255)                     Mô tả ngắn về món trên thực
                                                         đơn
  dang_ban             BIT               NN              Trạng thái bán do quản lý
                                                         đặt ở UC26 (1 là đang bán, 0
                                                         là ngừng bán)
  het_mon              BIT               NN              Bếp báo hết nguyên liệu thì
                                                         ghi 1, mở lại món thì ghi 0
                                                         (UC14, BR11).
   MH11 cho gọi món khi danh mục và món đều đang bán, đồng thời bếp chưa báo hết.
Ví dụ trên MH03, MN04 đang bán nhưng bếp đã báo hết nên phục vụ chưa thể gọi thêm
món này.
~~~

### Bảng 3.8: Bảng vai_tro

~~~text
  Cột                  Kiểu              Ràng buộc       Mô tả
  ma_vai_tro           VARCHAR(10)       PK              Mã của một trong năm vai
                                                         trò theo BR14
  ten_vai_tro          NVARCHAR(50)      NN              Tên hiển thị khi gán vai trò ở
                                                         UC28, gồm Lễ tân, Phục vụ,
                                                         Bếp, Thu ngân và Quản lý
~~~

### Bảng 3.9: Bảng nhan_vien

~~~text
  Cột                  Kiểu              Ràng buộc       Mô tả
  ma_nhan_vien         INT               PK              Mã nhân viên
  ma_vai_tro           VARCHAR(10)       FK, NN          Vai trò: LE_TAN, PHUC_
                                                         VU, BEP, THU_NGAN,
                                                         QUAN_LY (BR14)
  ho_ten               NVARCHAR(100) NN                  Họ tên
  so_dien_thoai        VARCHAR(15)                       Số điện thoại
  ten_dang_nhap        VARCHAR(50)       NN, duy         Tên đăng nhập (UC01)
                                         nhất
  mat_khau_bam         VARCHAR(255)      NN              Chuỗi bcrypt chứa muối riêng
                                                         và giá trị băm của mật khẩu
                                                         (UC01, UC03, NFR07)
  trang_thai           VARCHAR(20)       NN              Trạng thái do quản lý đặt ở
                                                         UC28 (HOAT_DONG hoặc
                                                         DA_KHOA)
  so_lan_sai           INT               NN, 0–5         Số lần sai mật khẩu liên tiếp
                                                         của tài khoản, ban đầu bằng 0
  Cột                  Kiểu               Ràng buộc     Mô tả
  khoa_den             DATETIME                         Thời điểm kết thúc 15 phút
                                                        khóa tạm sau lần sai thứ
                                                        năm. Để trống khi tài khoản
                                                        mới được tạo.
   UC01 kiểm tra trạng thái do quản lý đặt trước khi xử lý khóa tạm. Với tài khoản hoạt
động, hệ thống xử lý lần đăng nhập trong một giao tác theo từng tài khoản để các yêu
cầu đồng thời được tính đúng. Lần sai thứ năm đặt hạn khóa bằng thời điểm đó cộng 15
phút. Trong thời gian khóa, mọi lần thử đều bị chặn và giữ nguyên hạn khóa. Ở lần thử
đầu tiên từ thời điểm hết hạn, hệ thống xóa hạn khóa, đưa bộ đếm về 0 rồi mới kiểm tra
mật khẩu. Đăng nhập thành công cũng đưa bộ đếm về 0.
~~~

### Bảng 3.10: Bảng phieu_dat

~~~text
  Cột                  Kiểu               Ràng buộc     Mô tả
  ma_phieu             VARCHAR(20)        PK            Mã phiếu cấp khi lưu thành
                                                        công, ví dụ PD-0001
  ma_ban               VARCHAR(10)        FK, NN        Bàn lễ tân gán cho phiếu,
                                                        tham chiếu bảng 3.5
  ten_khach            NVARCHAR(100) NN                 Họ tên người đặt bàn
  so_dien_thoai        VARCHAR(15)        NN            Số điện thoại liên hệ và tra
                                                        cứu phiếu
  ngay_gio_den         DATETIME           NN            Giờ khách hẹn đến, dùng để
                                                        kiểm tra trùng lịch (BR12)
                                                        và giữ bàn (BR03)
  so_nguoi             INT                NN, > 0       Số khách dự kiến để chọn bàn
                                                        đủ chỗ
  khu_vuc_mong_        NVARCHAR(100)                    Vị trí khách yêu cầu, ví dụ
  muon                                                  Tầng 1, gần cửa sổ trên phiếu
                                                        PD-0001
  ghi_chu              NVARCHAR(255)                    Yêu cầu bổ sung của khách,
                                                        ví dụ chuẩn bị bánh sinh nhật
  trang_thai           VARCHAR(20)        NN            Ban đầu là DA_XAC_
                                                        NHAN. Bốn giá trị được liệt
                                                        kê ở bảng 3.3.
  nguoi_lap            INT                FK, NN        Lễ tân đã đăng nhập, tiếp
                                                        nhận yêu cầu và lập phiếu
                                                        (bảng 3.9)
  thoi_gian_lap        DATETIME           NN            Thời điểm hệ thống lưu phiếu
                                                        lần đầu ở UC15
~~~

### Bảng 3.11: Bảng orders

~~~text
  Cột                  Kiểu             Ràng buộc       Mô tả
  ma_order             INT              PK              Mã order
  ma_ban               VARCHAR(10)      FK, NN          Bàn hiện tại của order (đổi
                                                        khi chuyển bàn)
  so_khach             INT              NN, > 0         Số khách (kiểm tra BR05;
                                                        cộng dồn khi gộp)
  thoi_gian_mo         DATETIME         NN              Thời điểm mở bàn
  thoi_gian_dong       DATETIME                         Thời điểm đóng order khi
                                                        thanh toán, gộp, bỏ về hoặc
                                                        đóng không thu tiền
  trang_thai           VARCHAR(20)      NN              DANG_MO, DA_THANH_
                                                        TOAN, DA_GOP, BO_VE,
                                                        DONG_KHONG_THU_
                                                        TIEN
  nguoi_mo             INT              FK, NN →        Phục vụ mở bàn (BR14)
                                        nhan_vien
  ma_order_gop         INT              FK → orders     Order chính đã nhận món khi
                                                        gộp (BR06)
  ma_phieu             VARCHAR(20)      FK →            Với khách đã check-in ở
                                        phieu_dat       UC17, phục vụ mở order ở
                                                        UC04 và hệ thống liên kết
                                                        order với phiếu đặt. Để trống
                                                        với khách vãng lai.
  tien_that_thu        DECIMAL(12,0)    >0              Khoản phải thu còn lại tại lúc
                                                        quản lý duyệt đóng order Bỏ
                                                        về ở UC19 (7c). Chỉ ghi ở
                                                        nhánh này. UC29 tổng hợp
                                                        thất thu từ các order Bỏ về.
~~~

### Bảng 3.12: Bảng kỹ thuật luot_gui_bep (UC05)

~~~text
  Cột                  Kiểu             Ràng buộc       Mô tả
  ma_order             INT              PK, FK          Order nhận lượt gọi món,
                                                        tham chiếu bảng 3.11.
  ma_gui               CHAR(36)         PK              UUID do MH11 cấp trước lần
                                                        gửi đầu tiên. Cùng mã và
                                                        cùng order xác định một lượt.
   Cột                  Kiểu               Ràng buộc      Mô tả
   nguoi_gui            INT                FK, NN         Nhân viên phục vụ trong
                                                          phiên gửi lượt, tham chiếu
                                                          bảng 3.9.
   noi_dung_gui         NVARCHAR(MAX)NN                   Danh sách đã xác nhận, lưu
                                                          dạng JSON theo thứ tự dòng.
                                                          Mỗi dòng gồm mã món, số
                                                          lượng và ghi chú. Dòng thay
                                                          thế hoặc làm lại mang thêm
                                                          mã thao tác UC06 và mã
                                                          dòng cũ.
   ket_qua              NVARCHAR(MAX)NN                   Kết quả gốc theo thứ tự
                                                          dòng, lưu dạng JSON. Mỗi
                                                          dòng có mã chi tiết đã tạo
                                                          hoặc cảnh báo ghi rõ món bị
                                                          loại và lý do.
    Khi nhận lệnh gửi bếp, máy chủ kiểm tra quyền phục vụ, khóa bản ghi order đến hết
giao tác và tra khóa ghép của lượt. Nếu đã có kết quả, máy chủ đối chiếu người gửi và
nội dung từng dòng rồi trả kết quả đã lưu, kể cả khi order đã đóng hoặc món đã được mở
bán lại. Nếu cùng khóa nhưng khác người hoặc khác nội dung, máy chủ từ chối lệnh và
giữ nguyên lượt đã ghi.
    Với mã mới, máy chủ kiểm tra bàn còn Có khách, order còn mở rồi xét từng món theo
BR11. Máy chủ ghi các dòng hợp lệ vào bảng 3.13 và lưu kết quả của cả lượt trong cùng
giao tác. Nếu tất cả món đều vừa hết, giao tác chỉ lưu lượt với các cảnh báo. Nếu giao tác
gặp lỗi trước khi hoàn tất, cả bản ghi lượt và các dòng mới đều được hoàn tác. Hai yêu
cầu đến đồng thời cho cùng order được xử lý lần lượt dưới cùng khóa. MH20 chỉ nhận
thông báo sau khi giao tác ghi thành công.
~~~

### Bảng 3.13: Bảng chi_tiet_order

~~~text
   Cột                  Kiểu               Ràng buộc      Mô tả
   ma_chi_tiet          INT                PK             Mã dòng món trong order
   ma_order             INT                FK, NN         Order chứa dòng món (bảng
                                                          orders)
   ma_mon               INT                FK, NN         Món được gọi (bảng mon_an)
   so_luong             INT                NN, > 0        Số lượng món trên dòng
   don_gia              DECIMAL(12,0)      NN, ≥ 0        Đơn giá tại thời điểm gọi
                                                          món, tính bằng đồng
   ghi_chu              NVARCHAR(255)                     Yêu cầu riêng của khách khi
                                                          gọi món
  Cột                  Kiểu               Ràng buộc     Mô tả
  trang_thai           VARCHAR(20)        NN            Ban đầu là CHO. Bảy giá trị
                                                        hợp lệ được liệt kê ở bảng 3.3.
  nguoi_goi            INT                FK, NN        Nhân viên phục vụ gửi dòng
                                                        món đến bếp (UC05)
  thoi_gian_goi        DATETIME           NN            Thời điểm gửi dòng món đến
                                                        bếp
  nguoi_bat_dau        INT                FK            Nhân viên bếp xác nhận bắt
                                                        đầu chế biến (UC13)
  thoi_gian_bat_       DATETIME                         Thời điểm chuyển từ Chờ
  dau                                                   sang Đang làm
  nguoi_hoan_tat       INT                FK            Nhân viên bếp xác nhận hoàn
                                                        tất chế biến (UC13)
  thoi_gian_hoan_      DATETIME                         Thời điểm chuyển từ Đang
  tat                                                   làm sang Xong
  ly_do_huy            NVARCHAR(255)                    Lý do hủy dòng món theo
                                                        UC06 hoặc UC07
  nguoi_giao           INT                FK            Nhân viên phục vụ xác nhận
                                                        đã giao món đến bàn (UC09)
  thoi_gian_giao       DATETIME                         Thời điểm chuyển từ Xong
                                                        sang Đã phục vụ
  ma_chi_tiet_cu       INT                FK            Dòng món gốc trong cùng
                                                        bảng khi gọi món thay thế
                                                        hoặc làm lại
    Các cột người gọi, người bắt đầu, người hoàn tất và người giao đều tham chiếu nhan_
vien. Khi tạo dòng Chờ, ba cặp người và thời điểm bắt đầu, hoàn tất, giao món đều để
trống. Mỗi lần xác nhận thành công, hệ thống ghi cả cặp tương ứng trong cùng giao tác
chuyển trạng thái và giữ các mốc đã ghi. Vì vậy, món hủy khi Đang làm vẫn có thông
tin bắt đầu chế biến. Với món được duyệt miễn phí theo UC06 (4b), hai cột giao món để
trống nếu món chưa giao và giữ giá trị đã ghi nếu khách đã nhận món.
~~~

### Bảng 3.14: Bảng khuyen_mai

~~~text
  Cột                  Kiểu               Ràng buộc     Mô tả
  ma_khuyen_mai        INT                PK            Khóa định danh chương trình
                                                        khuyến mãi
  ma_chuong_trinh      VARCHAR(30)        NN, duy       Mã thu ngân chọn trên
                                          nhất          MH30, ví dụ KM10
  ten_khuyen_mai       NVARCHAR(100) NN                 Tên hiển thị của chương
                                                        trình, ví dụ Happy Hour
  Cột                  Kiểu              Ràng buộc       Mô tả
  tu_ngay              DATE              NN              Ngày đầu tiên chương trình
                                                         có hiệu lực
  den_ngay             DATE                              Ngày cuối còn hiệu lực, bằng
                                                         hoặc sau ngày bắt đầu. Để
                                                         trống nếu chưa ấn định.
  so_khach_toi_        INT               >0              Số khách tối thiểu nếu chương
  thieu                                                  trình có điều kiện về nhóm
                                                         khách. KM10 yêu cầu ít nhất
                                                         4 khách.
  kieu_giam            VARCHAR(20)       NN              PHAN_TRAM hoặc SO_
                                                         TIEN
  gia_tri              DECIMAL(12,2)     NN, > 0         Giá trị theo kiểu giảm. Số
                                                         tiền giảm vượt 10% tiền món
                                                         Đã phục vụ cần Quản lý
                                                         duyệt (BR08).
  don_toi_thieu        DECIMAL(12,0)     ≥0              Giá trị hóa đơn tối thiểu để
                                                         áp dụng
  gio_ap_dung          VARCHAR(30)                       Khung giờ áp dụng (ví dụ
                                                         14:00–17:00)
  so_luot_toi_da       INT                               Giới hạn tổng lượt dùng (rỗng
                                                         nếu không giới hạn)
  dung_mot_lan         BIT               NN              Giá trị 1 giới hạn mỗi mã
                                                         voucher của chương trình ở
                                                         một lượt sử dụng.
~~~

### Bảng 3.15: Bảng voucher

~~~text
  Cột                  Kiểu              Ràng buộc       Mô tả
  ma_voucher           VARCHAR(50)       PK              Mã thu ngân nhập tại UC22
  ma_khuyen_mai        INT               FK, NN          Chương trình quy định mức
                                                         giảm và điều kiện sử dụng
                                                         (bảng 3.14).
~~~

### Bảng 3.16: Bảng hoa_don

~~~text
  Cột                  Kiểu              Ràng buộc       Mô tả
  ma_hoa_don           INT               PK              Mã hóa đơn duy nhất
  Cột                  Kiểu            Ràng buộc    Mô tả
  ma_order             INT             FK →         Mỗi order có tối đa một hóa
                                       orders, NN   đơn còn hiệu lực (BR07).
                                                    Hóa đơn Đã hủy được lưu
                                                    trong lịch sử.
  ma_khuyen_mai        INT             FK →         Mã khuyến mãi áp dụng (nếu
                                       khuyen_mai   có – BR08)
  ma_voucher           VARCHAR(50)     FK           Mã đã áp dụng nếu dùng
                                                    voucher. Mã này tham chiếu
                                                    bảng 3.15 và phải thuộc
                                                    chương trình trên cùng hóa
                                                    đơn.
  ma_hoa_don_goc       INT             FK           Hóa đơn đã bị quản lý hủy ở
                                                    UC25 mà hóa đơn này thay
                                                    thế, thuộc cùng order. Hóa
                                                    đơn đầu tiên để trống.
  tien_mon             DECIMAL(12,0)   NN, ≥ 0      Tổng tiền các món Đã phục
                                                    vụ (BR10)
  phi_phuc_vu          DECIMAL(12,0)   NN, ≥ 0      Phí phục vụ 5% trên tiền món
                                                    (BR10)
  giam_gia             DECIMAL(12,0)   NN, ≥ 0      Số tiền giảm giá (BR08,
                                                    BR10)
  vat                  DECIMAL(12,0)   NN, ≥ 0      Thuế GTGT (8% sau phí và
                                                    giảm giá – BR10)
  tong_tien            DECIMAL(12,0)   NN, ≥ 0      Tổng tiền phải thu (BR10)
  hinh_thuc_tt         VARCHAR(20)                  Để trống khi chưa chọn cách
                                                    trả. Khi thu tiền, ghi TIEN_
                                                    MAT, CHUYEN_KHOAN
                                                    hoặc KET_HOP.
  tien_mat             DECIMAL(12,0)   ≥0           Tiền mặt thực thu sau khi trả
                                                    lại tiền thừa
  chuyen_khoan         DECIMAL(12,0)   ≥0           Khoản chuyển khoản VietQR
                                                    động
  ma_so_thue           VARCHAR(30)                  Mã số thuế khách cung cấp
                                                    tại UC19 (5c)
  ten_doanh_nghiep     NVARCHAR(255)                Tên doanh nghiệp nhận hóa
                                                    đơn
  dia_chi_doanh_       NVARCHAR(255)                Địa chỉ doanh nghiệp trên
  nghiep                                            hóa đơn
  email_nhan           VARCHAR(254)                 Địa chỉ email nhận hóa đơn
                                                    điện tử
  Cột                  Kiểu               Ràng buộc     Mô tả
  trang_thai           VARCHAR(20)        NN            TAM_TINH, DA_THANH_
                                                        TOAN, DA_HUY (BR09)
  thu_ngan             INT                FK →          Thu ngân xác nhận thu tiền
                                          nhan_vien     (BR14)
  thoi_gian_tt         DATETIME                         Thời điểm xác nhận thanh
                                                        toán (BR14)
    Khi xác nhận thanh toán ở UC19, hệ thống ghi thu ngân, thời điểm, hình thức và hai
khoản thực thu. Khoản của phương thức không dùng bằng 0. Tổng tiền mặt và chuyển
khoản phải bằng tổng hóa đơn. Bốn trường thông tin doanh nghiệp được điền khi khách
yêu cầu xuất hóa đơn theo nhánh 5c.
    Số lượt đã dùng của một chương trình là số hóa đơn Đã thanh toán có mã chương
trình đó. Số lượt của từng voucher được tính tương tự theo mã voucher. Hóa đơn Tạm
tính chưa tiêu hao lượt. Khi xác nhận thu tiền, hệ thống kiểm tra lại điều kiện và lượt
còn lại trong cùng giao tác, tuần tự hóa các lần xác nhận của cùng chương trình để hai
thu ngân không dùng lượt cuối hai lần. Khi UC25 hủy hóa đơn đã thu, hóa đơn rời tập
Đã thanh toán, nên lượt chương trình và lượt voucher được hoàn đúng một lần. Hóa đơn
thay thế phải qua bước kiểm tra của UC22.
~~~

### Bảng 3.17: Bảng chi_tiet_hoa_don

~~~text
  Cột                  Kiểu               Ràng buộc     Mô tả
  ma_hoa_don           INT                PK, FK →      Hóa đơn chứa dòng chi tiết
                                          hoa_don       (BR07)
  ma_chi_tiet          INT                PK, FK        Dòng chi_tiet_order tại
                                                        thời điểm lập hóa đơn có
                                                        trạng thái Đã phục vụ
  so_luong             INT                NN, > 0       Số lượng đã phục vụ của dòng
                                                        món trong order
  thanh_tien           DECIMAL(12,0)      NN, ≥ 0       Thành tiền của dòng món
                                                        (BR10)
~~~

### Bảng 3.18: Bảng yeu_cau_duyet

~~~text
  Cột                  Kiểu               Ràng buộc     Mô tả
  ma_yeu_cau           INT                PK            Mã yêu cầu
  loai                 VARCHAR(20)        NN            HUY_MON, MIEN_PHI,
                                                        GIAM_GIA, HUY_HOA_
                                                        DON, BO_VE, DONG_
                                                        KHONG_THU_TIEN
  Cột                  Kiểu              Ràng buộc     Mô tả
  ma_order             INT               FK → orders   Order cần duyệt đóng ở UC10
                                                       (3b) hoặc UC19 (3a, 7c). Bắt
                                                       buộc đối với hai loại yêu cầu
                                                       này.
  ma_chi_tiet          INT               FK            Món liên quan (hủy món,
                                                       miễn phí – BR04)
  ma_hoa_don           INT               FK            Hóa đơn liên quan (giảm giá,
                                                       hủy – BR08, BR09)
  ma_khuyen_mai        INT               FK            Chương trình được đề nghị
                                                       nếu yêu cầu giảm giá dùng
                                                       khuyến mãi
  ma_voucher           VARCHAR(50)       FK            Voucher được đề nghị nếu có,
                                                       thuộc chương trình trên yêu
                                                       cầu
  tien_giam_de_        DECIMAL(12,0)     >0            Số tiền đề nghị, bắt buộc với
  xuat                                                 yêu cầu giảm giá. Ví dụ B12
                                                       đề nghị 123.000 đồng trên
                                                       820.000 đồng tiền món. MH33
                                                       hiển thị giá trị này trước khi
                                                       quản lý quyết định.
  nguoi_yeu_cau        INT               FK, NN        Nhân viên gửi yêu cầu
  nguoi_duyet          INT               FK            Quản lý duyệt hoặc từ chối
                                                       (BR14)
  ly_do                NVARCHAR(255) NN                Lý do do người gửi đề nghị
                                                       ghi nhận
  ly_do_quyet_dinh     NVARCHAR(255)                   Lý do của quản lý khi duyệt
                                                       hoặc từ chối yêu cầu. Để
                                                       trống khi đang chờ duyệt.
  trang_thai           VARCHAR(20)       NN            CHO_DUYET, DA_
                                                       DUYET, TU_CHOI, DA_
                                                       HUY
  thoi_gian_yeu_       DATETIME          NN            Thời điểm gửi
  cau
  thoi_gian_duyet      DATETIME                        Thời điểm quản lý duyệt hoặc
                                                       từ chối. Để trống khi chưa có
                                                       quyết định.
    Yêu cầu Chờ duyệt chưa có người duyệt, thời điểm duyệt hoặc lý do quyết định. Khi
quản lý duyệt hoặc từ chối, hệ thống ghi cả ba giá trị. Nếu thu ngân rút yêu cầu giảm
giá trước khi có quyết định (UC24), yêu cầu chuyển Đã hủy. Người rút, thời điểm và lý
do hủy nằm trong nhật ký kiểm toán.
~~~

### Bảng 3.19: Bảng kỹ thuật tac_vu_dong_mon (UC06, UC13)

~~~text
   Cột                  Kiểu              Ràng buộc     Mô tả
   ma_tac_vu            CHAR(36)          PK            UUID do MH21 hoặc MH20
                                                        cấp trước lần gửi đầu tiên,
                                                        dùng lại khi chờ phản hồi cho
                                                        cùng thao tác.
   ma_order             INT               FK, NN        Order tại lúc gửi, tham chiếu
                                                        bảng 3.11.
   ma_chi_tiet          INT               FK, NN        Dòng mà nhân viên chọn
                                                        trong order, tham chiếu
                                                        bảng 3.13.
   nguoi_gui            INT               FK, NN        Nhân viên thực hiện từ phiên
                                                        đăng nhập, tham chiếu
                                                        bảng 3.9.
   noi_dung             NVARCHAR(MAX)NN                 Nội dung đã xác nhận
                                                        (JSON). UC06 ghi thao tác,
                                                        trạng thái và số lượng ban
                                                        đầu, số lượng cần xử lý, lý do
                                                        và món dự kiến thay thế nếu
                                                        có. UC13 ghi thao tác bắt đầu
                                                        hoặc hoàn tất.
   ket_qua              NVARCHAR(MAX)NN                 Kết quả xử lý lệnh, lưu dạng
                                                        JSON. Khi hủy một phần, lưu
                                                        số lượng và mã dòng đã hủy,
                                                        mã dòng tiếp tục phục vụ tại
                                                        lúc tách. UC13 ghi trạng thái
                                                        đã xác nhận và thời điểm.
   ma_yeu_cau           INT               FK            Yêu cầu hủy hoặc miễn phí ở
                                                        bảng 3.18. MH21 tra quyết
                                                        định hiện tại bằng mã này.
   ma_dong_thay_        INT               FK            Dòng mới do UC05 tạo để
   the                                                  thay thế hoặc làm lại, tham
                                                        chiếu bảng 3.13. Để trống đến
                                                        khi gửi món mới thành công.
    Máy chủ kiểm tra quyền, khóa order rồi tra mã thao tác trước khi xét trạng thái hiện
tại của dòng. Nếu mã đã có, máy chủ đối chiếu order, dòng, người gửi và nội dung. Khi
khớp, máy chủ trả kết quả đã ghi cùng các liên kết hiện có. Nếu khác, máy chủ báo mã
đã dùng và từ chối lệnh. Với mã mới, máy chủ khóa dòng, kiểm tra dòng còn thuộc order
đang mở và còn đủ điều kiện của thao tác rồi ghi thao tác cùng thay đổi nghiệp vụ trong
một giao tác. Lỗi khi ghi sẽ hoàn tác cả hai. Hai lệnh cùng mã đến đồng thời chỉ có một
giao tác ghi kết quả. Nếu một thao tác mới đề nghị cùng loại trên dòng đang chờ duyệt,
máy chủ lưu kết quả từ chối tạo trùng kèm mã yêu cầu hiện có để phục vụ theo dõi. Chỉ
thao tác đã hủy món hoặc đã lập đề nghị được duyệt mới được dùng để gửi món thay thế
hoặc làm lại.
    Khi quản lý xử lý đề nghị, hệ thống kiểm tra và ghi quyết định trên đúng yêu cầu.
Nếu duyệt hủy một phần, hệ thống ghi thêm kết quả tách dòng vào thao tác UC06 trong
cùng giao tác với quyết định và nhật ký. Nếu yêu cầu đã có quyết định, MH22 hiển thị
quyết định đã lưu. Gửi lại thao tác UC13 chỉ đọc kết quả và trạng thái hiện tại, kể cả khi
món đã được giao sau đó.
    Với lượt UC05 có dòng thay thế, máy chủ đối chiếu mã thao tác UC06, dòng cũ và
order. Dòng cũ phải đã hủy hợp lệ để đổi món hoặc đã được duyệt miễn phí để làm lại.
Trong cùng giao tác với lượt gửi bếp, máy chủ kiểm tra liên kết dưới khóa order. Nếu đã
có dòng thay thế, máy chủ trả mã dòng đó. Nếu chưa có và món mới còn bán, máy chủ
tạo dòng Chờ, ghi ma_chi_tiet_cu ở dòng mới và ma_dong_thay_the ở thao tác UC06.
Nếu món mới vừa hết, máy chủ ghi cảnh báo vào lượt UC05 và để trống liên kết đến dòng
thay thế. Phục vụ có thể xác nhận lựa chọn khác trong lượt gửi mới.
~~~

### Bảng 3.20: Bảng bien_ban_chot_ca

~~~text
   Cột                  Kiểu               Ràng buộc      Mô tả
   ma_bien_ban          INT                PK             Mã biên bản bàn giao ca
   bat_dau_ca           DATETIME           NN             Thời điểm bắt đầu ca làm việc
   ket_thuc_ca          DATETIME           NN             Thời điểm kết thúc ca làm
                                                          việc
   thu_ngan             INT                FK, NN         Thu ngân bàn giao két, tham
                                                          chiếu bảng 3.9
   quan_ly              INT                FK, NN         Quản lý xác nhận, tham chiếu
                                                          bảng 3.9
   thoi_diem_chot       DATETIME           NN             Thời điểm quản lý xác nhận
                                                          trên MH34
   quy_dau_ca           DECIMAL(12,0)      NN, ≥ 0        Tiền mặt có sẵn đầu ca
   tien_mat_he_         DECIMAL(12,0)      NN, ≥ 0        Tổng phần tiền mặt thực thu
   thong                                                  trên hóa đơn hợp lệ
   tong_chuyen_         DECIMAL(12,0)      NN, ≥ 0        Tổng phần chuyển khoản thực
   khoan                                                  thu
   tong_giam_gia        DECIMAL(12,0)      NN, ≥ 0        Tổng giảm giá trên hóa đơn
                                                          đã thu còn hiệu lực khi chốt
   Cột                 Kiểu               Ràng buộc     Mô tả
   so_hoa_don_da_      INT                NN, ≥ 0       Số hóa đơn đã thu còn hiệu
   thu                                                  lực. Hóa đơn trả kết hợp tính
                                                        một lần.
   tien_mat_thuc_      DECIMAL(12,0)      NN, ≥ 0       Tiền thực đếm trong két khi
   dem                                                  bàn giao
   chenh_lech          DECIMAL(12,0)      NN            Tiền thực đếm trừ quỹ đầu ca
                                                        và trừ tiền mặt hệ thống. Giá
                                                        trị âm biểu thị thiếu tiền.
   ghi_chu             NVARCHAR(255)                    Ghi chú chênh lệch hoặc bàn
                                                        còn chờ thanh toán được bàn
                                                        giao
~~~

### Bảng 3.21: Bảng hoa_don_huy_trong_ca

~~~text
   Cột                 Kiểu               Ràng buộc     Mô tả
   ma_bien_ban         INT                PK, FK        Biên bản ở bảng 3.20 tại thời
                                                        điểm bàn giao
   ma_hoa_don          INT                PK, FK        Hóa đơn ở bảng 3.16 đã thu
                                                        và bị quản lý hủy theo UC25
                                                        trong ca đối soát
    Khi quản lý xác nhận trên MH34, hệ thống lưu các tổng tại thời điểm chốt, danh sách
hóa đơn đã thu bị hủy trong ca và nhật ký xác nhận trong cùng giao tác. Mỗi lần bàn
giao của cùng ca và thu ngân có một biên bản đã khóa. In lại sử dụng số liệu đã lưu. Hóa
đơn tạm hủy trước khi thu tiền không thuộc danh sách hủy theo BR09. Trên MH34, quỹ
đầu ca 2.000.000 đồng cộng 14.650.000 đồng thực thu bằng 16.650.000 đồng thực đếm,
nên chênh lệch bằng 0.
~~~

### Bảng 3.22: Bảng nhat_ky_kiem_toan

~~~text
   Cột                 Kiểu               Ràng buộc     Mô tả
   ma_nhat_ky          BIGINT             PK            Mã bản ghi sự kiện
   nguoi_thuc_hien     INT                FK, NN        Nhân viên thực hiện, lấy từ
                                                        phiên đăng nhập (bảng 3.9)
   thoi_diem           DATETIME           NN            Ngày giờ hệ thống ghi nhận
                                                        thao tác
   thao_tac            VARCHAR(40)        NN            Thao tác đã thực hiện, ví dụ
                                                        DUYET, TU_CHOI hoặc
                                                        HUY
  Cột                  Kiểu              Ràng buộc      Mô tả
  loai_doi_tuong       VARCHAR(30)       NN             Loại đối tượng chịu tác động,
                                                        ví dụ PHIEU_DAT, CHI_
                                                        TIET_ORDER hoặc HOA_
                                                        DON
  ma_doi_tuong         VARCHAR(50)       NN             Khóa của đối tượng tại lúc
                                                        ghi, lưu dưới dạng chuỗi để
                                                        tra cứu cùng loại đối tượng
  ma_yeu_cau           INT               FK             Yêu cầu liên quan ở
                                                        bảng 3.18, nếu thao tác đi
                                                        qua luồng duyệt
  ly_do                NVARCHAR(255)                    Bắt buộc có nội dung khi
                                                        duyệt, từ chối hoặc hủy
                                                        (NFR07)
    Khi lễ tân hủy phiếu đặt ở UC16, hệ thống ghi thao tác HUY trên phiếu, kèm lý do
và mã lễ tân. Khi quản lý duyệt hủy món ở UC07, hệ thống ghi quyết định DUYET trên
yêu cầu và thao tác HUY trên dòng món. Hai bản ghi dùng chung mã yêu cầu và lý do
quyết định. Nếu quản lý từ chối, hệ thống chỉ ghi quyết định TU_CHOI. Mỗi sự kiện
được thêm một lần khi giao tác thành công. Khi nhận lại thao tác đã xử lý, hệ thống trả
kết quả cũ. Các chức năng nghiệp vụ chỉ được thêm bản ghi nhật ký.
~~~

## Triển khai PostgreSQL ở P2

Đã ánh xạ bảng 3.4–3.22 vào các model trong `apps/<app>/models.py` theo bảng đầu tài liệu. Ba model phụ trợ còn lại là LuotGuiBep, TacVuDongMon và HoaDonHuyTrongCa. App kitchen dùng dữ liệu orders. Có 17 bảng nghiệp vụ và hai bảng kỹ thuật của thiết kế là luot_gui_bep, tac_vu_dong_mon.

- Tên field FK giữ theo từ điển, chẳng hạn ma_ban. ORM dùng ma_ban_id khi lấy giá trị khóa, còn cột PostgreSQL vẫn là ma_ban. Tất cả FK dùng PROTECT khi xóa qua ORM. PostgreSQL kiểm tra toàn vẹn tham chiếu kể cả khi ghi ngoài ORM.
- Ba khóa ghép dùng CompositePrimaryKey ở luot_gui_bep, chi_tiet_hoa_don và hoa_don_huy_trong_ca. Bàn và order gộp có FK tự tham chiếu, cấm tự trỏ và ràng buộc theo DA_GOP. Dòng làm lại và hóa đơn tách có FK đến bản ghi gốc.
- PostgreSQL lưu chuỗi bằng varchar/text, BIT bằng boolean, thời điểm bằng timestamptz. Hai mã gửi 36 ký tự dùng varchar(36). Các khoản VND dùng numeric(12,0), giá trị chương trình dùng numeric(12,2). ChiTietOrder lưu đơn giá riêng để service UC05 chụp khi gọi món. PhieuDat bổ sung thoi_diem_den_thuc_te theo D1.
- BR01, BR07 có unique index có điều kiện. FR20 có khóa duy nhất theo thu ngân và khoảng ca. Có index cho FK, thời gian/đối tượng nhật ký và cặp bàn, giờ đến trên phiếu. Trạng thái và nhãn nằm ở apps/states.py. Quy tắc chuyển giữa hai trạng thái thuộc service của UC tương ứng.
- Migration 0001 của accounts tạo NhanVien. accounts.0002 và approvals.0002 hoàn thiện các FK phụ thuộc vòng. accounts.0003 thêm trigger chặn UPDATE/DELETE nhật ký. Mỗi app dữ liệu còn lại có một migration 0001.
- Django tạo django_migrations, django_content_type, django_session, auth_permission, auth_group và auth_group_permissions. VaiTro quyết định quyền nghiệp vụ. Không cài admin hoặc PermissionsMixin. DB bàn giao còn có p1_probe của P1.

### Dữ liệu P4 trong schema P2

- `tac_vu_dong_mon` lưu nội dung đã xác nhận, trạng thái và số lượng ban đầu. Với UC13, kết quả lưu trạng thái và thời điểm đã ghi. Khi hủy một phần, kết quả có mã dòng gốc, số lượng ban đầu, số lượng hủy và mã dòng còn làm. Gửi lại trả thêm trạng thái hiện tại, quyết định và mã dòng thay thế nếu có.
- UC05 vẫn đọc nội dung lượt P3 dạng danh sách. Lượt thay thế mang thêm mã thao tác và mã dòng gốc. Lượt P4 lưu số bàn và từng dòng đã nhận với tên món, số lượng, ghi chú tại lúc gửi để in lại sau khi tách. Với lượt P3, phiếu dựng số lượng và ghi chú từ nội dung gửi ban đầu.
- Khi UC07 duyệt hủy, `nhat_ky_kiem_toan` có DUYET trên yêu cầu và HUY trên dòng món, cùng mã yêu cầu và lý do quyết định. Khi từ chối chỉ có TU_CHOI trên yêu cầu. Trạng thái MIEN_PHI loại dòng khỏi tiền món và giữ đơn giá lúc gọi cùng dấu giao nếu đã giao.

### UC08 (P5)

`luot_doi_ban` lưu mã xác nhận UUID, nhân viên và lựa chọn bàn/order cùng giao dịch BR14. Gửi lại đúng mã và nội dung trả về kết quả thành công ban đầu. `chi_tiet_order.ma_order_nguon` là FK nullable tới order ban đầu khi chuyển dòng do gộp. Dòng chưa qua gộp dùng `ma_order` làm nguồn. Hai migration bổ sung cột và bảng, giữ nguyên dòng cũ. Phiếu gửi bếp tiếp tục dùng khóa order và mã gửi ban đầu.

### P6 — tiền khách đưa và hoàn tiền khác ca

Migration `billing.0002_tien_khach_dua` thêm `hoa_don.tien_khach_dua` để in tiền thừa và đối chiếu POST gửi lại. Bản ghi cũ giữ NULL. `tien_mat` là tiền mặt thực thu sau trả thừa. Lượt dùng tính từ hóa đơn Đã thanh toán dưới khóa chương trình. Hủy được duyệt giải phóng lượt và giữ mã trên bản cũ.

Migration `reports.0002_hoan_khac_ca` thêm `hoan_tien_mat`, `hoan_chuyen_khoan`, `hoan_giam_gia` mặc định 0. Giữ các ràng buộc số thu không âm. D4 ghi điều chỉnh theo thời điểm duyệt hủy, quy về thu ngân trên hóa đơn. Chênh lệch bằng thực đếm trừ quỹ đầu, trừ tiền mặt thu trong ca còn hiệu lực tại cuối ca, cộng tiền hoàn khác ca. Biên bản cũ giữ nguyên khi hủy muộn.

### Quản trị UC26–UC28 (11/12/2026)

Migration `tables.0003_ban_dang_su_dung` thêm `ban.dang_su_dung` (boolean, mặc định TRUE, bàn hiện có nhận TRUE) và ràng buộc duy nhất `ban_unique_o` trên (`ma_khu_vuc`, `vi_tri_x`, `vi_tri_y`). Hai cột vị trí giữ kiểu INT nullable của bảng 3.5 nhưng đổi nghĩa thành ô lưới: `vi_tri_x` là cột, `vi_tri_y` là hàng, đánh số từ 1. Ô có giá trị NULL không vướng ràng buộc; màn MH04 xếp tạm bàn chưa có vị trí vào ô trống đầu tiên theo hàng và ghi vị trí đó khi quản lý đổi chỗ hoặc thêm bàn trong khu.

- `dang_su_dung = FALSE` chỉ ẩn bàn khỏi sơ đồ phục vụ (MH10), danh sách chọn bàn khi đặt, chuyển, gộp và mở bàn. `trang_thai` giữ nguyên. Service khóa dòng `ban` rồi từ chối khi bàn Có khách, Chờ thanh toán, Đã đặt, Đã gộp, là bàn chính của nhóm gộp, hoặc có phiếu Đã xác nhận/Đã check-in với `ngay_gio_den` từ hiện tại trở đi. `save_ticket` và `change_tables` kiểm tra lại cờ sau khi khóa bàn.
- `mon_an` không đổi schema. Xóa món chỉ khi không có `chi_tiet_order` nào trỏ tới (khóa FOR UPDATE xung đột với FOR NO KEY UPDATE của gửi món). Đổi giá không chạm `chi_tiet_order.don_gia`.
- `danh_muc.thu_tu_hien_thi` đánh số lại 1..n khi đổi thứ tự, dưới khóa toàn bộ danh mục.
- `nhan_vien` không đổi schema. Đổi `ten_dang_nhap` kiểm tra trùng không phân biệt hoa thường, ràng buộc UNIQUE sẵn có chặn lần cuối. Đặt lại mật khẩu ghi `mat_khau_bam` mới và đưa `so_lan_sai`, `khoa_den` về 0/NULL.
- `nhat_ky_kiem_toan.thao_tac` mới: `TAO_NHAN_VIEN`, `SUA_NHAN_VIEN`, `DOI_VAI_TRO`, `DOI_TEN_DANG_NHAP`, `KHOA_TAI_KHOAN`, `MO_KHOA_TAI_KHOAN`, `DAT_LAI_MAT_KHAU` (đối tượng `nhan_vien`); `THEM_MON`, `SUA_MON`, `DOI_GIA`, `NGUNG_BAN`, `BAN_LAI`, `XOA_MON` (`mon_an`); `THEM_DANH_MUC`, `SUA_DANH_MUC`, `DOI_THU_TU` (`danh_muc`); `THEM_BAN`, `SUA_BAN`, `DOI_VI_TRI_BAN`, `NGUNG_SU_DUNG_BAN`, `DUNG_LAI_BAN` (`ban`); `SUA_KHU_VUC` (`khu_vuc`).

## FIX-03 · 13/12/2026

- UC28 2a bổ sung unique index `nhan_vien_ten_ci_uniq` trên `UPPER(TRIM(ten_dang_nhap))`. Giữ unique cũ, cách viết đã lưu và cách xác thực UC01.
- UC26 3a bổ sung `mon_an_danh_muc_ten_ci_uniq` trên cặp `ma_danh_muc` và `UPPER(TRIM(REGEXP_REPLACE(ten_mon, '[[:space:]]+', ' ', 'g')))`. Hai mã khác danh mục được cùng tên. Cả hai chỉ mục bao gồm bản ghi ngừng sử dụng. [Hướng nâng cấp](ultrareview/fixes/FIX-03.md).
- Bảng 3.19 giữ `tac_vu_dong_mon.ma_order` tại lúc gửi. Sau UC08, `ma_chi_tiet` dẫn đến `chi_tiet_order.ma_order` hiện tại để hiển thị bàn và xử lý thay thế. Không suy ngược order lúc gửi từ `ma_order_nguon` vì cùng dòng có thể nhận thao tác mới sau gộp.
- UC29 xếp hạng theo `ma_mon`. MH11 nhận diện từng dòng theo `ma_chi_tiet` và dùng `chi_tiet_order.don_gia`. Không đổi FK, dòng lịch sử, chứng từ hay giá đã ghi.

## FIX-05 · 14/12/2026

- Bổ sung cho bảng 3.4 theo [quyết định UC27](decisions.md). [tables.0004_khuvuc_dang_su_dung](../apps/tables/migrations/0004_khuvuc_dang_su_dung.py) thêm `KhuVuc.dang_su_dung` → `khu_vuc.dang_su_dung`, boolean NOT NULL. ORM mặc định TRUE, khi nâng cấp mọi khu cũ nhận TRUE. Không sửa `ban.dang_su_dung`, trạng thái phục vụ, vị trí, phiếu hay order.
- `Ban.in_service()` yêu cầu cả hai cờ bật. MH04 vẫn đọc đủ khu để quản lý dùng lại. Giao dịch đổi cờ khóa khu và các bàn theo thứ tự mã. Những luồng mở bàn, chuyển, gộp và đặt chỗ kiểm lại khả năng sử dụng sau khi khóa bàn.
- BR14 ghi `NGUNG_SU_DUNG_KHU` hoặc `DUNG_LAI_KHU` cho `khu_vuc`, `AN_DANH_MUC` hoặc `HIEN_DANH_MUC` cho `danh_muc`. Các cờ của món, chứng từ, phiên và yêu cầu duyệt không cần thêm cột. MH06 tổng hợp `chi_tiet_order.so_luong` theo `thoi_gian_goi`, tử số lọc `DA_HUY`.
