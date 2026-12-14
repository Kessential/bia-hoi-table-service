# Khánh nghiệm thu trực tiếp · 14/12/2026

**Cập nhật sau 3d7dec4.** Hai S2 mới và nút In phiếu đã qua [kiểm tra sau sửa trên 18975](findings.md#kiem-tra-sau-sua), 198/198 test. Khánh đã duyệt riêng ba ca này. Nội dung dưới đây ghi nhận mốc trước sửa.

**Chờ Khánh xác nhận.** Mở các cửa sổ Google Chrome đã đăng nhập của `biafv74` tại [cổng 18974](http://127.0.0.1:18974/). Trang gốc chỉ kiểm tra kết nối. Dùng đúng cửa sổ theo vai trò, không mở cả năm đường dẫn trong một profile. Năm phiên độc lập, tên vai trò hiện ở thanh trên. Lễ tân và Phục vụ được đưa lên trước. Phiên nhàn 30 phút có thể hết hạn.

| Cửa sổ | Đường dẫn trong profile | Việc cần xem |
|---|---|---|
| Lễ tân | `/reservations/` | Lịch, phiếu mới và check-in |
| Phục vụ | `/tables/` | Mở, gọi, chuyển, gộp, giao và dọn |
| Bếp | `/kitchen/` | Món cần làm, tình trạng bán |
| Thu ngân | `/billing/` | Tạm tính, chia, thu, lịch sử |
| Quản lý | `/approvals/` | Duyệt món, duyệt thanh toán, doanh thu, đối soát |

Khi bàn giao có 8 bàn trống, 0 phiếu, 0 order, chỉ seed cơ bản. Các bước dưới thay đổi DB 18974. Giữ 18971 để đối chứng, tránh dùng 8000 hoặc trộn ca mẫu D01–D22 vào lượt này. Dùng tên khách giả và chuỗi 10 số 0 cho điện thoại thử. Không chuyển tiền thật.

## Bảy bước

- [ ] **Lễ tân** chọn Đặt bàn mới, B05, 4 khách. Chọn hôm nay và hẹn sau hiện tại 5–10 phút trong 10:00–22:30. Ngoài giờ, thực hiện trong giờ mở cửa kế tiếp. Thử đặt lại cùng giờ, B05 không còn khả dụng.
- [ ] **Lễ tân và Phục vụ** kiểm tra sai số điện thoại bị chặn, sau đó check-in đúng. Chờ sơ đồ cập nhật. B05 còn Đã đặt, có nhãn Đã check-in. Phục vụ mở đúng 4 khách, chỉ có một order.
- [ ] **Phục vụ và Bếp** gửi một Đậu chiên, một Gà rang và một Rau xào. Bếp thấy ba dòng. Vào Tình trạng bán và lịch sử, báo hết Rau xào có lý do. Trở về Món cần làm, bắt đầu Gà rang, giữ ở Đang làm.
- [ ] **Phục vụ và Quản lý** chọn Hủy / đổi món ở Gà rang, chọn Khách đổi ý, gửi duyệt. Gà còn Đang làm tới khi quản lý nhập lý do và Duyệt hủy. Còn Đậu chiên 40.000 đ.
- [ ] **Phục vụ** mở A01 cho 2 khách và gửi một Nước suối. Chuyển A01 sang B06, B05 bận không được chọn làm đích. Chọn B05 làm bàn chính, Gộp bàn và chọn B06. Kiểm 6 khách, 4 dòng. Khi còn món Chờ, chưa được thanh toán.
- [ ] **Bếp** bắt đầu và hoàn tất đậu, nước. **Phục vụ** xác nhận giao từng món rồi yêu cầu thanh toán. **Thu ngân** lập tạm tính, Chia đều 2 người được 28.350 đ/người. Mở Khuyến mãi, nhập 6.000 đ có lý do. **Quản lý** vào Duyệt thanh toán, duyệt giảm. Chia lại còn 25.110 đ/người. Chọn Kết hợp, nhập tiền mặt 20.000 đ, kiểm tra phần chuyển khoản demo 30.220 đ rồi thu một lần. Hủy xem trước nếu không có K80. In lại phải có nhãn Bản sao.
- [ ] **Phục vụ** dọn A01, B05, B06 về Trống. **Quản lý** xem Doanh thu 50.220 đ, hủy 1/4 phần. **Thu ngân và Quản lý** vào Đối soát ca. Chọn khoảng bắt đầu trước lúc thu và kết thúc sau lúc thu nhưng không ở tương lai, nên đợi sang phút kế tiếp. Nhập quỹ đầu 2.000.000 đ, thực đếm 2.020.000 đ. Thu ngân tính, quản lý chọn đúng thu ngân, tính và xác nhận. Mở lại một biên bản khóa, lệch 0 đ.

## Các điểm cần xác nhận riêng

- [ ] Khánh ghi giờ, thiết bị, bước đạt hoặc lỗi và mã bàn, hóa đơn tương ứng. Đối chiếu [ảnh MH34](evidence/final/mh34.png). Không ghi thông tin đăng nhập.
- [ ] Chạy lại trên máy trình chiếu, bấm giờ theo mục tiêu khoảng 5 phút. Kiểm tra bố cục V6, cuộn và nút In phiếu ở phiếu bếp dự phòng.
- [ ] Nếu có máy K80, đo từ gửi lệnh tới ra giấy, thử hết giấy và in lại. Phân biệt xem trước với kết quả in thật.
- [ ] Xác nhận cách xử lý hai lỗi [ngoài ma trận](findings.md#final-verification) với TV4. B10 giữ phạm vi XML minh họa đã chốt.
- [ ] Ghi nhận xét và quyết định cuối của Khánh riêng với kết quả tự động. Chưa có xác nhận nghiệm thu tổng thể.
