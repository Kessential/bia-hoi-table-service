# Phát hiện giai đoạn B–F · 12–13/12/2026

Xem [trạng thái mới nhất](#final-verification) và [ma trận 31 mã](verification-matrix.md) trên 3d7dec4. Phần lịch sử dưới đây dùng phiên bản ghi tại từng mục.

Mốc `93e7bcfaa1b953b3b3eb1b8cfd6b3703fc1117e9`. Mức độ đề xuất theo [kế hoạch](README.md). Tại mốc trước sửa, tất cả còn mở. Đường dẫn tính từ gốc repo. B01–B06 đã tái hiện ở tầng form, service hoặc truy vấn trên PostgreSQL riêng, có rollback. Chưa tái hiện qua trình duyệt. Không có bản sửa trong vòng này.

**Tổng hợp ngày 13/12/2026.** Xem [phân loại sau kiểm chứng G](final-report.md) và [tiêu chí đóng từng mã](remediation-plan.md). Các mục bên dưới giữ mức và trạng thái tại thời điểm ghi nhận.

## B04 · S1 · Đổi vai trò làm mất khả năng chốt ca cũ

**13/12/2026 · Đã sửa và kiểm chứng trên PostgreSQL.** [FIX-01](fixes/FIX-01.md) đạt 8/8 test mục tiêu và 120/120 toàn bộ suite. Dưới đây là bằng chứng trước sửa.

- FR20, UC28, MH05/34, TC09-5. apps/accounts/services.py:116–134 cho đổi vai trò. apps/billing/views.py:426 chỉ liệt kê thu ngân hiện tại. apps/reports/services.py:23 cũng lọc theo vai trò hiện tại.
- Dùng người thu D14. Tính từ thời điểm thu D14 đến lúc thử, shift trả tiền mặt 124.740 đ. Quản lý đổi người này sang BEP bằng StaffForm và update_staff. Gọi shift với cùng mã, confirm=True và có ghi chú nhận NhanVien.DoesNotExist. View xử lý thành lỗi không tìm thấy thu ngân. Sau hoàn tác người này là THU_NGAN.
- Chứng từ còn nguyên nhưng quản lý không thể chốt ca cũ theo vai trò mới. Đề xuất TV4 và TV5 chọn chặn đổi khi còn giao dịch chưa chốt hoặc cho quản lý chốt theo người thu lịch sử. Test cả quyền người vừa đổi, ca đã chốt và giao dịch hoàn.

## B01 · S2 · Giảm sức chứa dưới số khách đã check-in

**13/12/2026 · [FIX-03](fixes/FIX-03.md) đã sửa và kiểm chứng trên PostgreSQL.** Dưới đây là bằng chứng trước sửa.

UC27 → UC17/04, BR02, MH04/10. apps/tables/services.py:205–211 chỉ xét giờ hẹn từ hiện tại. apps/reservations/services.py:39–48 vẫn giữ phiếu chưa mở order. Theo [ca D18](UR03.md), quản lý giảm bàn xuống 2 chỗ sau giờ hẹn, phục vụ không thể mở đúng 4 khách. Cần tăng lại sức chứa trước khi tiếp tục. Đề xuất kiểm tra phiếu còn giữ bàn kể cả đã qua giờ, loại phiếu đã dùng. Thử trước, đúng, sau giờ hẹn, phiếu đến muộn, đã dùng và đã hủy.

## B02 · S2 · Hai tên đăng nhập chỉ khác hoa thường cùng được lưu

**13/12/2026 · [FIX-03](fixes/FIX-03.md) đã sửa và kiểm chứng trên PostgreSQL.** Dưới đây là bằng chứng trước sửa.

UC28 2a, MH05, quyết định 11/12. apps/accounts/forms.py:80–86 dùng iexact, apps/accounts/services.py:101–112 ghi sau đó, apps/accounts/models.py:31 chỉ unique trên chuỗi gốc. [Ca hai form](UR03.md) lưu được 2 tên thay vì 1. docs/data-model.md:779 mô tả bảo vệ cuối chưa đầy đủ. Không có bằng chứng đăng nhập nhầm. Đề xuất rà dữ liệu trùng trước migration, ràng buộc theo cùng phép chuẩn hóa với form, báo lỗi khi tranh chấp. Thử tạo và đổi tên trên hai kết nối.

## B03 · S2 · Trùng tên món trong cùng danh mục

**13/12/2026 · [FIX-03](fixes/FIX-03.md) đã sửa và kiểm chứng trên PostgreSQL.** Dưới đây là bằng chứng trước sửa.

UC26 3a trang 79, bảng 3.7, MH03. apps/menu/forms.py:38–47 kiểm tra trước ghi, apps/menu/services.py:38–53 và apps/menu/models.py:20–36 thiếu bảo đảm duy nhất theo danh mục. Hai DishForm tên UrThu và urthu cùng danh mục, giá 10.000 đ đều hợp lệ trước khi ghi. Gọi save_dish lần lượt, iexact đếm 2 thay vì 1, sau rollback còn 0. Tương tự B02, đây là thứ tự xen kẽ mô phỏng. Rà trùng rồi thêm unique theo danh mục và tên chuẩn hóa. Test thêm, đổi tên, đổi danh mục và hai danh mục khác nhau.

## B05 · S2 · MH06 cộng chung hai mã món khác danh mục

**13/12/2026 · [FIX-03](fixes/FIX-03.md) đã sửa và kiểm chứng trên PostgreSQL.** Dưới đây là bằng chứng trước sửa.

UC26 3a và UC29 trang 79, 81. apps/reports/views.py:63–66 nhóm theo tên, templates/revenue.html:68–72 lấy 10 dòng đầu. Trong giao dịch thử, gán hai mã đã bán 2 và 7 vào hai danh mục 1 và 2 với cùng tên UrTest. Gọi revenue bằng RequestFactory, đọc context trước render. Chỉ còn một dòng số lượng 4, sau rollback không còn tên thử. Tên giống nhau ở hai danh mục là hợp lệ ngay cả khi đã sửa B03. Có thể sai thứ hạng theo mã, tổng tiền tính riêng. Đề xuất nhóm theo mã, hiển thị thêm danh mục và test hai mã trùng tên trong top 10.

## B06 · S2 · Giá trị chênh lệch vượt miền lưu trữ

**13/12/2026 · [FIX-02](fixes/FIX-02.md) đã sửa và kiểm chứng trên PostgreSQL.** Chặn xác nhận vượt miền cả hai chiều trước ghi biên bản. Dưới đây là bằng chứng trước sửa.

FR20, TC09-5, MH34. apps/billing/forms.py:41–42 nhận quỹ đầu 999.999.999.999 đ và thực đếm 0 đ. Ca D14 có 124.740 đ tiền mặt. Gọi shift với confirm=True và ghi chú, chênh lệch −1.000.000.124.739 đ vượt Decimal(12,0) tại apps/reports/models.py:25. apps/reports/services.py:71–82 phát sinh DataError numeric field overflow khi lưu. apps/billing/views.py:382–394 không bắt lỗi này. Chưa đo HTTP. Nên kiểm tra miền kết quả trước lưu, báo lỗi form và thử sát ngưỡng hai phía, xác minh không tạo biên bản dở dang.

## Điểm lệch đặc tả cần chốt

| Mã | Trạng thái và căn cứ | Tác động, đề xuất và ca kiểm tra |
|---|---|---|
| B07 | **[FIX-05](fixes/FIX-05.md) · FIXED AND VERIFIED**. Ghi nhận ban đầu — S2, thiếu thao tác FR18 trang 35, UC26 trang 79. apps/menu/views.py:44–71, forms.py:50–53 chỉ sửa tên, xếp danh mục và bật/tắt từng món | MH03 chưa bật/tắt danh mục dù orders/views.py:180 và services.py:96 sử dụng cờ. TV1 xác nhận phạm vi. Thử ẩn, gọi món từ trang cũ, hiện lại và bảo toàn món ngừng bán riêng. |
| B08 | **[FIX-05](fixes/FIX-05.md) · FIXED AND VERIFIED**. Ghi nhận ban đầu — UC27 trang 80 mô tả ngừng khu vực nhưng luồng chính chỉ thêm/sửa. apps/tables/models.py:7–14 và views.py:144–149 chỉ ngừng từng bàn | TV1 chốt thao tác cấp khu, xử lý bàn bận và phiếu tương lai trước khi đổi schema. |
| B09 | **[FIX-05](fixes/FIX-05.md) · FIXED AND VERIFIED**. Ghi nhận ban đầu — FR19 trang 35 yêu cầu cơ cấu thanh toán, tỷ lệ hủy món và hóa đơn hủy. UC29 trang 81, apps/reports/views.py:42–76 và templates/revenue.html theo dõi thất thu, lý do hủy, tỷ lệ không đến | MH06 chưa đủ chỉ số FR19. TV1/TV4 chốt mẫu số, kỳ hủy và việc có tính màn khác hay không. Thử kỳ trống, hóa đơn kết hợp, hủy khác ca. |
| B10 | **[FIX-05](fixes/FIX-05.md) · ACCEPTED DEMO LIMITATION**. Ghi nhận ban đầu — FR21 trang 36, UC19 5c trang 68, TC10-3 trang 175. apps/billing/services.py:395–405 lưu thông tin, views.py:457–466 xuất HoaDonDemo | Chỉ có bằng chứng XML demo, chưa phát hành hoặc gửi email thật. TV4 chốt tiêu chí mô phỏng, đối chiếu XML với hóa đơn đã thu bằng dữ liệu giả. |

## Giai đoạn C · UR04 tại 93e7bcf

[Điều kiện chạy](UR04.md). C01–C05 là các tình huống đã tái hiện. Mức độ và hướng xử lý dưới đây là đề xuất. B01 và B04 vẫn tái hiện, không tính lại.

### C01 · S2 · Đề nghị miễn phí còn chờ sau khi đóng Bỏ về

**13/12/2026 · [FIX-02](fixes/FIX-02.md) đã sửa và kiểm chứng trên PostgreSQL.** Duyệt Bỏ về tự khép miễn phí chờ và ghi BR14. Đã thử hai thứ tự tranh khóa và rollback. Dưới đây là bằng chứng trước sửa.

UC06 4b, UC19 7c, FR17. D02, phục vụ đề nghị miễn phí một dòng đã giao, thu ngân đề nghị Bỏ về, quản lý duyệt Bỏ về trước. Order BO_VE ghi thất thu 453.600 đ. MIEN_PHI vẫn CHO_DUYET, duyệt sau đó bị chặn vì order đã đóng, vẫn có thể từ chối. apps/billing/services.py:134–144,467–490 chưa xử lý yêu cầu này như pay, apps/approvals/services.py:47–49 yêu cầu order mở. Chưa kết luận số tiền sai. TV3/TV4 cần chốt giải quyết miễn phí trước hay khép yêu cầu kèm nhật ký. Thử cả hai thứ tự, kiểm thất thu và yêu cầu tồn.

### C02 · S2 · Một phần chia theo món âm 1 đồng

**13/12/2026 · [FIX-02](fixes/FIX-02.md) đã sửa và kiểm chứng trên PostgreSQL.** Ca ba phần còn 0, 0, 1 đ. Kiểm 48 tổ hợp, tổng từng cột khớp. Dưới đây là bằng chứng trước sửa.

BR07/10, UC19/20, MH31. Qua service trên PostgreSQL, gọi và giao ba món giá 5.011, 1.001, 93.990 đ. Quản lý duyệt giảm 105.001 đ. Tổng còn 1 đ. Chia ba nhóm theo thứ tự đó cho 1, −1, 1 đ. apps/billing/services.py:167–215 làm tròn riêng từng cột. views.py:290–306 chấp nhận nhiều nhóm, JS chuẩn dùng hai phần. Chưa tái hiện qua UI, không thay đổi thu chung. Cần giữ tổng và chặn phần âm, thử từ hai phần trở lên, giảm sát tổng.

### C03 · S2 · Gửi lại lệnh bếp đã thành công qua bàn phụ báo xung đột

**13/12/2026 · [FIX-03](fixes/FIX-03.md) đã sửa và kiểm chứng trên PostgreSQL.** Dưới đây là bằng chứng trước sửa.

UC13 trang 61, UC08 3a4. Django Client POST Bắt đầu làm trên D19 trả 200. Gộp vào D22 rồi gửi lại cùng người, URL, mã và nội dung trả 409 “Mã thao tác đã dùng cho nội dung khác.” Mã mới trả 409 “Order đã đóng.” như kỳ vọng. Không mất món. [Phân tích](UR04-2.md) chỉ ra khóa đối chiếu đổi theo order. Giữ định danh gốc cho lệnh cũ và thử lại với người gửi khác, payload đổi và sau reconnect. Chưa mô phỏng mất mạng thật.

### C04 · S2 · Xếp lại bàn làm mất giây của giờ hẹn

**13/12/2026 · [FIX-03](fixes/FIX-03.md) đã sửa và kiểm chứng trên PostgreSQL.** Dưới đây là bằng chứng trước sửa.

UC17 3a, D1. Dùng phiếu thử D21 gán D01 đang bận, hẹn 19:00:20, giờ giả lập 19:01. check_in ghi nhận đã đến, when_parts trả 19:00. Khi save_ticket với giờ này và D22 trống, bị yêu cầu giữ nguyên giờ. apps/reservations/views.py:126–134 làm mất giây, services.py:88 so thời điểm tuyệt đối. Đề xuất giữ giờ gốc khi chỉ xếp lại bàn, thử mốc có giây và đổi giờ thật. Đã thử hàm tách giờ và service, chưa thao tác trên trình duyệt.

### C05 · S3 · Gợi ý bàn cho giờ quá khứ

**13/12/2026 · [FIX-03](fixes/FIX-03.md) đã sửa và kiểm chứng trên PostgreSQL.** Dưới đây là bằng chứng trước sửa.

UC15 4b trang 46. Django Client với vai trò lễ tân tìm 2 người lúc 19:00 ngày 01/01/2020. GET /reservations/new/ trả 200 có D22, thêm choices=1 trả 200 và 30 bàn. [Căn cứ](UR04-1.md). Khi lưu vẫn có chặn. Cần báo lỗi sớm cho phiếu mới và bảo toàn ngoại lệ khách đã đến.

### Các điểm rà tĩnh, chưa xác nhận qua thiết bị

| Mã | Căn cứ và việc tiếp theo |
|---|---|
| C06 | **[FIX-03](fixes/FIX-03.md) đã sửa và thử hai phiên Chrome ngày 13/12/2026.** Trước sửa, [MH11](UR04-1.md) lấy giá dòng mới theo tên. E thử hai phiên với hai món trùng tên khác giá và đối chiếu sau tải lại. Chưa thấy sai tiền hóa đơn. |
| C07 | **[FIX-04](fixes/FIX-04.md) đã sửa, đã kiểm Chrome.** Trước sửa, [UC12](UR04-2.md) MH20 thiếu mã dòng hiển thị và giờ gửi ở cột Xong. E kiểm tra trực quan hai lượt cùng món. |
| C08 | **[FIX-05](fixes/FIX-05.md) · FIXED AND VERIFIED**. Ghi nhận ban đầu — [UC22](UR04-3.md) MH30 có ô nhập mã nhưng thiếu chọn từ danh sách chương trình hiệu lực. TV4 chốt phạm vi. |
| C09 | **[FIX-05](fixes/FIX-05.md) · FIXED AND VERIFIED**. Ghi nhận ban đầu — [UC25](UR04-3.md) mô tả quản lý có thể lập đề nghị hủy, service chỉ nhận thu ngân. TV4 chốt người lập và người duyệt trước khi đổi quyền. |
| C10 | **[FIX-05](fixes/FIX-05.md) · BLOCKED BY HARDWARE**. Ghi nhận ban đầu — [UC23](UR04-3.md) chưa có bằng chứng MH32 phát hiện hết giấy hoặc mất kết nối. E thử máy in thật. |

## Giai đoạn D · UR05 và UR06 tại 93e7bcf

Ngày 13/12/2026. [Bằng chứng chạy](UR05.md) bổ sung cho B02, B03, B04, C01 và C03. Mã D trong mục này chỉ phát hiện review. Mã bàn được ghi rõ bằng chữ “bàn”.

### D01 · S1 đề xuất · Quyền thu tiền thay đổi trong lúc xử lý

**13/12/2026 · Đã sửa và kiểm chứng trên PostgreSQL.** [FIX-01](fixes/FIX-01.md) đạt 8/8 test mục tiêu và 120/120 toàn bộ suite. Dưới đây là bằng chứng trước sửa.

BR14, UC19/28, FR20. Khác B04 vốn đổi vai trò sau khi thu xong, lần này hai giao dịch chồng nhau. Trong DB thử, yêu cầu thu tiền bàn D11 bắt đầu khi thu ngân vẫn hợp lệ. Quản lý đổi vai trò trong giao dịch đồng thời. Khi ghi hóa đơn, vai trò đã là BEP. Kết quả DA_THANH_TOAN nhưng shift không tìm được thu ngân. Không có căn cứ nói người đã đổi vai trò có thể khởi tạo lượt thu mới.

apps/billing/services.py:336,394 kiểm quyền trước khi khóa nhân viên, sau đó không đối chiếu lại vai trò trên bản ghi vừa khóa. apps/accounts/services.py:71–78 kiểm vai trò hoạt động cho THU_TIEN. apps/reports/services.py:23 chỉ nhận THU_NGAN. Đề xuất kiểm quyền khi đã giữ khóa, thống nhất với cách xử lý lịch sử B04. Hồi quy cả hai thứ tự, kiểm hóa đơn, order, bàn, nhật ký và khả năng chốt ca.

### D02 · S2 · Bỏ giảm giá không phát thông báo cho MH30

**13/12/2026 · [FIX-02](fixes/FIX-02.md) đã sửa và kiểm chứng trên PostgreSQL.** Bỏ giảm phát refresh sau commit. Đã thử hai phiên, HTTP 409 và mở lại MH30. Dưới đây là bằng chứng trước sửa.

UC19/22/24. Bàn D11, kết nối kênh thu ngân, gọi remove_discount rồi đọc lại DB. Tổng tăng từ 103.140 lên 124.740 đ. Không có thông điệp trong 1 giây, gọi notify đối chứng nhận refresh ngay. apps/billing/services.py:565–575 lưu nhưng không đăng ký notify. static/billing-live.js:24–35 không thăm dò định kỳ. Chưa thấy thu sai tiền. Nên phát sau commit và kiểm tra hai tab ở E, cả tab đang sửa. Rà tương tự lập và thu chứng từ thay thế theo [UR05-2](UR05-2.md).

### D03 · S2 · Hết phiên khi vừa thao tác trên MH06 hoặc lịch sử thanh toán

**13/12/2026 · [FIX-04](fixes/FIX-04.md) đã sửa.** PostgreSQL kiểm mốc phút 25/31 và heartbeat đến giây 1800. Chrome kiểm lọc MH06 và bàn phím ở lịch sử thu. Dưới đây là bằng chứng trước sửa.

UC02 1a, NFR07 yêu cầu 30 phút không thao tác. Dùng đồng hồ giả và Django Client. Phút 25 quản lý lọc báo cáo hoặc thu ngân mở lịch sử đều nhận 200. Phút 31 cả hai nhận 302 về đăng nhập, trong khi lễ tân tìm lịch cùng mốc vẫn nhận 200. apps/reports/views.py:30–80, apps/billing/views.py:89–155 và apps/reservations/views.py:78 xử lý hoạt động không đồng nhất. Đề xuất phân biệt thao tác thật với tải nền, thử lại khi chỉ có heartbeat, khi nhàn đủ 30 phút và khi vừa nhập liệu.

### Điểm cần xác nhận và kết quả kiểm tra giao diện

| Mã | Bằng chứng và bước tiếp |
|---|---|
| D04 | **[FIX-05](fixes/FIX-05.md) · FIXED AND VERIFIED**. Ghi nhận ban đầu — UC28. Django Client dùng cùng phiên vào bếp nhận 302 khi tài khoản bị khóa, 200 sau mở khóa. Chưa có quyết định bắt đăng nhập lại sau mở khóa. TV5 chốt chính sách trước khi sửa. |
| D05 | **[FIX-04](fixes/FIX-04.md) đã sửa, đã kiểm Chrome.** Trước sửa trên MH10, [thử JS với DOM giả](UR05-2.md) cho thấy form đã nhập bị ẩn có thể chặn tải lại cả sơ đồ. E thử hai phiên và reconnect, xác minh không mất nháp. |
| D06 | **[FIX-04](fixes/FIX-04.md) đã sửa, đã kiểm Chrome.** Trước sửa theo UC02 1b, [rà tĩnh MH11](UR06.md) chưa thấy hỏi xác nhận đăng xuất khi còn nháp. E thử hủy và đồng ý đăng xuất trên trình duyệt. |

## Giai đoạn E · UR07–09 tại 93e7bcf

Ngày 13/12/2026. Xem [Chrome](UR07.md), [khoảng trống kiểm thử](UR08.md) và [đo hiệu năng](UR09.md). Tái hiện C06, C07, D02, D03, D05 và D06 trên Chrome, không tạo mã mới cho cùng phát hiện. C08 xác nhận giao diện chỉ nhập mã, chờ TV4 chốt cùng C09. C10 chưa thử máy in.

| Mã | Mức đề xuất | Bằng chứng và kiểm tra sau sửa |
|---|---|---|
| E01 | S2 | **[FIX-04](fixes/FIX-04.md) đã sửa, chờ thử tablet.** Trước sửa theo NFR08 trên MH10/11, ở 1024×768, Mở bàn cao 36 px, Gửi bếp cao 40 px, chỉnh số lượng 36×36. PRODUCT.md chọn 36/40, báo cáo yêu cầu 44×44. TV5 chốt điều chỉnh vùng bấm hay cập nhật phạm vi. Đo lại toàn bộ nút chính trên tablet. |
| E02 | S2 | **[FIX-04](fixes/FIX-04.md) đã sửa, đã kiểm Chrome.** Trước sửa trên MH10 (static/service.css:76,642–681), nhãn 13 px trắng trên #CC5F27 đạt 4,012:1. Đề xuất nâng tới ít nhất 4,5:1, kiểm hover và trạng thái có món chờ giao. |
| E03 | S3 | **[FIX-06](fixes/FIX-06.md) · FIXED AND VERIFIED**. MH34 giữ 9 SQL cho quản lý, 8 cho thu ngân từ 1 đến 100 biên bản. Ghi nhận ban đầu — FR20, apps/billing/views.py:368 và templates/shift.html:128–129. Thêm 10 biên bản cùng thu ngân làm truy vấn tăng 9 → 19. Thử nạp sẵn thu_ngan và bổ sung assertNumQueries ở hai quy mô, giữ giới hạn quyền. |
| E04 | S3 | **[FIX-04](fixes/FIX-04.md) đã sửa, đã kiểm Chrome.** Trước sửa, MH03/05 trên Chrome 375 px, bảng rộng 810/600 px trong vùng 326 px. Có thanh cuộn nhưng thiếu hướng dẫn tìm cột thao tác khi thanh bị ẩn. Xác minh bằng vuốt và bàn phím sau khi bổ sung dấu hiệu cuộn. |
| E05 | S4 | **[FIX-06](fixes/FIX-06.md) · FIXED AND VERIFIED**. 30 bàn demo ổn định giảm từ 180 xuống 18 lệnh, giữ khóa ở 3 bàn cần đối chiếu. Ghi nhận ban đầu — BR03, apps/reservations/services.py:32–59. Một vòng sweep 30 bàn ghi 180 lệnh gồm giao dịch, 145,2 ms. Chưa có bằng chứng nghẽn. Đo theo quy mô và thử giải phóng phiếu hết hạn trước khi thu hẹp tập bàn. |

Viền nhập liệu và lịch sử tải toàn bộ là điểm cần khảo sát trong UR07/UR09. Không ghi lỗi chồng mốc MH01 vì chưa tái hiện trên SHA này.

## Giai đoạn F · Kiểm chứng bổ sung tại MH30

Ngày 13/12/2026, UC22/24. [Lượt hai](UR10.md) thử chủ động gửi tổng cũ sau duyệt giảm. Server chặn đúng cả hai lần. apps/billing/views.py:252–266,310–333 trả lại form đã gắn dữ liệu POST, bill.html:147 giữ expected cũ. Màn hình có nút Lập lại tạm tính. Đề xuất kiểm tra hướng dẫn phục hồi cùng hồi quy D02, gồm mở mới, xác nhận lại tổng và thử thiếu 1 đ. Đây là tình huống sau duyệt giảm, khác với mất thông báo khi bỏ giảm ở D02. Chưa ghi thêm lỗi thu tiền.

## Final Verification

Ngày 14/12/2026 tại `3d7dec4`. [Ma trận](verification-matrix.md) thay cho trạng thái lịch sử của 31 mã gốc. B04, D01 đạt khi chạy lại. B07.2 thuộc B07. Hai mã PARTIAL là E01 và C10. B10 giữ XML minh họa, D04 đúng chính sách hiện hành. Không ghi nhận hồi quy mới có căn cứ từ FIX-01–06.

| Phát hiện còn xử lý | Phạm vi và bằng chứng | Hướng xử lý đề xuất |
|---|---|---|
| OPEN · S2 đề xuất · Tên món trên chứng từ cũ | FR16/21, UC23. Sau đổi tên món đã bán, bản sao và XML đổi tên dù tiền vẫn 56.700 đ. [Tái hiện và vị trí code](evidence/final/business.md) | Xác nhận với TV4 cách lưu tên lúc thu, kiểm bản sao và XML sau sửa danh mục |
| OPEN · S2 đề xuất · Tổng chuyển khoản vượt miền | FR20. MH34 HTTP 500 khi tổng 1.134.000.000.000 đ, lệch 0. Không ghi biên bản. [Log](evidence/final/probe.txt). Khác B06 kiểm miền chênh lệch | Rà từng tổng trước lưu, thống nhất miền tiền và kiểm biên khi có hoàn |
| PARTIAL · E01 · S2 gốc | MH10/11 đã đạt ở nút gốc. Nút In phiếu tại templates/slip.html còn 63×21 px ở cả năm cỡ. [Đo Chrome](evidence/final/ui-performance.md) | Kiểm viewport và vùng chạm 44×44 trên tablet |
| PARTIAL · C10 · Chưa phân mức | Chrome mở xem trước, bản sao đúng nhãn, [một khoản thu](evidence/final/ur10.txt). Chưa kiểm thiết bị | Thử K80, hết giấy, mất kết nối và in lại |

Hai S2 mới nằm ngoài danh sách 31. Các đoạn liên quan đã tồn tại ở mốc trước sửa. Chưa có xác nhận mức độ của nhóm.

<a id="kiem-tra-sau-sua"></a>

## Kiểm tra sau sửa · 14/12/2026

Bản làm việc trên 3d7dec4, stack biafv75 cổng 18975. Hai S2 ngoài 31 mã và phần nút In phiếu của E01 đã xác minh sửa về kỹ thuật. Khánh xác nhận ba ca dưới đây ngày 14/12/2026. Giữ nguyên bảng lịch sử bên trên. Xác nhận không bao gồm máy in hay tablet vật lý.

| Cửa sổ Chrome | Kiểm tra và kết quả |
|---|---|
| Thu ngân · MH32 | HĐ #10 tại B03 bán “Món cũ” giá 50.000 đ, sau thu đổi thành “Món mới” giá 60.000 đ. Bản sao vẫn hiển thị “Món cũ”, tổng 56.700 đ. Tải XML trả 200, có tên cũ, không có tên mới. Test gửi lại chỉ ghi một THU_TIEN |
| Quản lý · MH34 | Biên bản #2 có hai giao dịch chuyển khoản 567.000.000.000 đ mỗi giao dịch. Đã lưu, đọc lại 1.134.000.000.000 đ, lệch 0 đ, một CHOT_CA. Test xác nhận hai lần đều trả 302 và chỉ một biên bản |
| Bếp · Phiếu bếp dự phòng | D01, nút In phiếu 63×44 CSS px trên Chrome giả lập 375×844, 390×844, 768×900, 1024×768, 1440×900. Chiều rộng tài liệu bằng viewport cả năm lần. Chưa thử tablet hoặc máy in thật |

Trước nâng cấp đã seed scenario ở bản cũ. Sau migrate, 6/6 dòng đã thu có tên, 10 dòng tạm tính vẫn chưa chốt tên. Sau ca trên có 9/9 dòng đã thu có tên. [Phạm vi dữ liệu lịch sử](../data-model.md). Không thể tái tạo tên đã thay đổi trước khi nâng cấp nếu chưa có bản lưu. Dữ liệu thử giá lớn chỉ dùng ở 18975.
