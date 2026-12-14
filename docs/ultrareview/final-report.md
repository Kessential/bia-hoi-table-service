# Ultra Review · Báo cáo tổng kết A–G

Ngày 13/12/2026 · main · `93e7bcfaa1b953b3b3eb1b8cfd6b3703fc1117e9`

**Có thể diễn tập nội bộ theo kịch bản chuẩn. Chưa đề xuất nghiệm thu toàn hệ thống.** Hai phát hiện S1 còn mở. Khi thu ngân đổi vai trò, quản lý có thể không chốt được ca có tiền đã thu. Trước buổi diễn, giữ nguyên vai trò từ lúc mở ca đến khi đối soát xong. Đây chỉ là biện pháp tạm thời cho dữ liệu demo.

**Ưu tiên đầu tiên** là thống nhất cách chốt ca lịch sử và kiểm tra quyền tại thời điểm ghi giao dịch. Xem [kế hoạch sửa và tiêu chí đóng](remediation-plan.md). Vòng G chỉ tổng hợp, đối chiếu mã nguồn, test và hồ sơ A–F. Chưa sửa ứng dụng hay chạy lại hệ thống ở G.

## Những gì đã kiểm chứng

| Phạm vi | Kết quả trên cùng phiên bản | Giới hạn |
|---|---|---|
| [A · Cài mới](00-baseline.md) | 31 migration kể cả Django, smoke đạt, check sạch, không thiếu migration. Năm vai trò vào đúng trang đầu | Môi trường thử riêng |
| [B · Đặc tả](UR01.md), [kiến trúc](UR02.md), [dữ liệu](UR03.md) | Đã lập ma trận FR01–21, 28 UC gồm 01–20 và 22–29 theo nguồn, BR01–14. Đã rà cả 9 app | Mức bao phủ từng nhánh xem [truy vết](../traceability.md) và [khoảng trống test](UR08.md) |
| [C · Nghiệp vụ](UR04.md) | Theo luồng từ đặt bàn đến đối soát. Tái hiện cả ca dữ liệu biên như chia ba phần cho kết quả 1, −1, 1 đồng | C02 ở service, giao diện chuẩn chia hai. Chưa thấy thu sai tổng |
| [D · Tranh chấp](UR05.md) và [quyền](UR06.md) | Hai kết nối PostgreSQL độc lập. 50 lượt GET và 55 kết nối ASGI khớp ma trận vai trò | Chưa thử mọi POST hay mọi thứ tự giao dịch. D01 xảy ra khi hai nghiệp vụ chồng nhau |
| [E · Giao diện](UR07.md), [test](UR08.md), [vận hành](UR09.md) | 16 màn × 5 khổ Chrome, 112/112 test PostgreSQL đạt. Khôi phục logic trên cùng máy khớp số liệu đối chiếu | 32 test D nằm trong 112. Bảng 4.7 có 69 ca nghiệp vụ, 9 NFR, 1 E2E. Số phương thức test không cho biết tỷ lệ bao phủ TC |
| [F · Năm vai trò](UR10.md) | Hai DB mới, lượt hai chạy liền mạch. [HTTP](evidence/F-http.txt) và [đối soát](evidence/F-doi-soat.txt) khớp 20.000 đ tiền mặt + 30.220 đ chuyển khoản, lệch két 0 đ, 8 bàn trống | Giờ web mô phỏng, có một hóa đơn hủy và một bản thay thế còn tạm tính. Chưa đo năm người thao tác trực tiếp trong năm phút |

## 31 mã còn mở sau đối chiếu

Đếm theo mã trong [sổ phát hiện](findings.md). Đây là số mục cần theo dõi, gồm cả câu hỏi đặc tả và đề xuất cải thiện. Mức ở G là đề xuất của người rà soát.

| Mức | Số | Mã |
|---|---:|---|
| S0 | 0 | Chưa ghi nhận trong phạm vi đã thử |
| S1 | 2 | B04, D01 |
| S2 | 17 | B01, B02, B03, B05, B06, B07, C01, C02, C03, C04, C06, D02, D03, D05, D06, E01, E02 |
| S3 | 4 | C05, C07, E03, E04 |
| S4 | 1 | E05 |
| Chờ chốt phạm vi hoặc thiết bị | 7 | B08, B09, B10, C08, C09, C10, D04 |

G giữ mức đã ghi trong sổ và bổ sung bốn mức theo [kiểm chứng Chrome](UR07.md). C06 hiển thị lệch 10.000 đ giữa hai phiên, D05 dừng cập nhật sơ đồ khi ẩn form đã sửa, D06 thiếu bước xác nhận đăng xuất khi còn nháp. Ba trường hợp này ảnh hưởng thao tác nên đề xuất S2. C07 thiếu mã dòng và giờ gửi ở cột Xong, đề xuất S3 theo [UR04-2](UR04-2.md). Chưa có bằng chứng C06 làm sai số thu hay D06 làm mất nháp. B07 có mức S2 do thiếu thao tác theo FR18, vẫn cần TV1 xác nhận phạm vi demo.

### Những trường hợp dễ đếm trùng

- **B04** xảy ra sau khi thu xong. [Đổi vai trò](../../apps/accounts/services.py#L116) xong thì [MH34](../../apps/billing/views.py#L426) và [shift](../../apps/reports/services.py#L23) chỉ tìm thu ngân hiện tại. Chứng từ còn nguyên nhưng không chốt được theo người đã thu.
- **D01** xảy ra trong lúc thu. [pay](../../apps/billing/services.py#L336) kiểm quyền trước, đến [lúc khóa nhân viên](../../apps/billing/services.py#L394) chưa kiểm lại bản ghi vừa khóa. Đã quan sát giao dịch hoàn tất sau khi đổi vai trò. Chưa có bằng chứng người đã đổi vai trò có thể bắt đầu lượt thu mới. Hai ca cần hai phép thử riêng.
- **B03, B05 và C06** cùng liên quan tên món. B03 là trùng trong một danh mục. Hai mã cùng tên khác danh mục vẫn hợp lệ và còn ảnh hưởng xếp hạng MH06 cùng giá hiển thị MH11.
- Các lần tái hiện ở D và E bổ sung bằng chứng cho mã cũ. F kiểm tổng cũ sau duyệt giảm và thu thiếu 1 đ đều bị chặn. Đưa phục hồi form vào hồi quy D02, giữ riêng nguyên nhân bỏ giảm không phát thông báo. Không cộng mã F mới.

## Phần còn thiếu để nghiệm thu

| NFR | Bằng chứng và việc còn lại |
|---|---|
| 01 | 20/20 lượt MH11 → DOM MH20 dưới 3 giây, trung vị 116 ms cùng máy. Đo hai chiều trên LAN và kiểm món thực sự nhìn thấy |
| 02 | Đo hóa đơn 15 món trên thiết bị, màn hình ≤2 giây, in K80 ≤3 giây. Thử mất kết nối và hết giấy |
| 03 | 60/60 GET với 20 phiên, P95 401 ms cục bộ. Thử tải đọc và ghi 30 bàn trên 20 thiết bị, tách 160 và 178 khách theo hai bảng nguồn, đo CPU máy chủ dưới 70% và timeout |
| 04 | Cần kỳ theo dõi đủ tuần cho mức ≥99,5% giờ mở cửa và kiểm gián đoạn dưới 2 giờ/tháng |
| 05 | Đã thử nối lại ASGI và gửi lặp. Cần ngắt mạng thật 30 giây, giữ nháp, đồng bộ trong 5 giây, không sinh dòng trùng |
| 06 | Đã có thử rollback và gửi lại. Cần thử ngắt DB, mất phản hồi sau commit trên bản sửa và đối soát sai số 0 đ |
| 07 | D03 cho thấy phiên hết hạn dù có thao tác. Kiểm lại mốc nhàn 30 phút, chính sách phiên D04 và bằng chứng lưu nhật ký 12 tháng |
| 08 | Chưa đạt vùng chạm 44×44 px ở mẫu 1024×768. Đo lại trên tablet 8–11 inch và kiểm người mới thao tác thành thạo trong 30 phút |
| 09 | Cần phục hồi bản sao và WAL trên thiết bị độc lập, đo RTO ≤30 phút và RPO ≤15 phút |

Ngưỡng đối chiếu theo [UR01](UR01.md) và [UR09](UR09.md). [Biên bản P7](../p7/nghiem-thu.md) thuộc lần kiểm trước. Cần nghiệm thu lại trên SHA sửa, ghi rõ các tiêu chí còn thiếu trước khi kết luận.
