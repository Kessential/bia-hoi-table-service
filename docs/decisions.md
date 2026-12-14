# Quyết định P0 ngày 09/12/2026

Codex đối chiếu hai nguồn ở [PLAN](../PLAN.md). Ngày 09/12/2026, Khánh (TV5) chốt D1 về hai bước, D2 phương án A, D4 về ca điều chỉnh và D5 cho demo. Cùng ngày Khánh chốt thêm ba quy tắc dưới đây cho demo. Chưa ghi nhận nghiệm thu của TV1–TV4. Chưa gửi ra ngoài.

## D1 — Check-in và giữ chỗ

UC17 bước 3–4 và bảng 4.6 bước 2 tách hai quyền. TC02-1 và TC03-1 lại kết thúc bằng order mới ngay khi check-in. Chốt sửa ca thực thi thành hai bước. LT chỉ chuyển phiếu sang Đã check-in, bàn vẫn Đã đặt. PV chạy UC04 mới tạo đúng một order gắn phiếu. Thử bấm lặp ở cả hai bước.

BR03 và UC17 2a/3a cho phép giữ từ 18:30 với hẹn 19:00, đúng 19:15 vẫn hợp lệ, sau đó mới Không đến nếu khách chưa trình diện. Không ghi đè bàn bận. Chốt ghi nhận khách đến đúng hạn và giữ phiếu khi phải chờ bàn qua hạn. Chỉ hoàn tất check-in khi có bàn hợp lệ. Đề xuất dùng nhánh xếp bàn khác khi có chỗ và kiểm tra BR12, không tự thêm trạng thái.

## D2 — Chốt A, một hóa đơn

BR07 trang 28, hình 3.16 và bảng 3.16–17 quy định một hóa đơn hiệu lực, thu một lần. TC07-1 đòi thanh toán từng hóa đơn con. MH31 xuất hiện trong test nhưng thiếu dòng riêng ở bảng 3.28. Split Payment tiền mặt và chuyển khoản trên cùng chứng từ không lưu được lịch sử thu từng nhóm.

Chốt MH31 chỉ chia phần hiển thị, xác nhận một lần trên MH30, giữ chỉ mục duy nhất có điều kiện. Điều chỉnh TC07-1 trong demo để kiểm tổng các phần và một lần thu. Không lưu hóa đơn con. Không gán UC21.

Bảng 4.6 tách trước giảm, TC07-1 dùng tổng đã giảm. Đề xuất phân bổ lại sau mọi thay đổi. TC10-1 cho T = 1.007.000, P = 5% T = 50.350, G = 100.700, VAT = 8% × (T + P − G) = 76.532, tổng 1.033.182 đồng. Đúng 10% áp trực tiếp, vượt thì duyệt. Hai phần 626.886 + 406.296 khớp. TC07-2 chia bốn lấy 258.295 ba lần và 258.297 lần cuối. Chốt làm tròn tiền đến đồng bằng Decimal ROUND_HALF_UP (12,5 → 13). Khi chia đều lấy phần nguyên cho các phần đầu như TC07-2. Phần cuối bằng tổng trừ các phần trước. Đề xuất phân bổ theo tỷ trọng khi chia theo món. Ví dụ gốc không phân biệt cách làm tròn.

## D3 — Đóng nhóm và món, áp dụng theo nguồn

- BR06 trang 27, §2.5 và TC06-4 thống nhất cả nhóm sang Đang dọn, sau UC11 mới Trống. Theo bảng 1.21 R6, order chưa từng có món do PV đề nghị. R5 có dòng nhưng toàn hủy, hết hoặc miễn phí do TN đề nghị, hủy tạm tính nếu có khi duyệt. Cả hai không thu và không thất thu. Từ chối giữ Có khách ở R6, Chờ thanh toán ở R5. Bỏ về UC19 7c là ca khác.
- TV2/TV5 dùng hai bộ dữ liệu riêng cho B07 (MH41 hai chỗ, TC05-1 sáu chỗ). Giữ ca âm TC05-2. Bảng 4.6 bước 5 cần mở B06 và có món trước gộp.
- TV3 đối chiếu bảng 2.34, 3.12 và 3.19. Tách cờ hết khỏi dòng lịch sử. Duyệt miễn phí giữ dấu giao nếu đã giao. Làm lại qua UC05. Mất mạng dùng lại mã và nội dung, kể cả lượt chỉ có cảnh báo. Thử gửi đồng thời, đổi nội dung cùng mã và duyệt sau khi bếp báo Xong.

## D4 — Chứng từ và ca

R4, UC25 và TC09-4 cho phép hủy có lý do, loại bản hủy khỏi doanh thu, giữ liên kết bản thay thế và trạng thái order, bàn. Không thu lại chỉ vì in lại. Bảng 3.20–21 lưu biên bản tại lúc chốt. Chốt giữ nguyên biên bản cũ và ghi điều chỉnh đúng một lần ở ca phát sinh hủy. Chốt hoàn đúng một lượt khi hủy thành công hóa đơn đã tiêu lượt. Giữ lịch sử sử dụng trên chứng từ. Từ chối hoặc gửi lại không hoàn thêm. Kiểm tra riêng tiền mặt thực thu sau trả lại, chuyển khoản và hóa đơn thay thế.

## D5 — Nền tảng đã chốt cho demo

Theo PLAN §4, dùng một ứng dụng Django, PostgreSQL làm nguồn dữ liệu, Redis chuyển sự kiện sau commit. Khi nối lại tải trạng thái từ server. Trước migrate đặt AUTH_USER_MODEL theo app accounts.NhanVien, ánh xạ trường password sang mat_khau_bam và dùng hasher bcrypt tương thích Django. Phân quyền theo vai_tro, kiểm tra cả HTTP và WebSocket. Kiểm tra trường Django tự thêm, khóa ghép, vòng FK và chỉ mục BR01/07 trong SQL trước migration đầu. Không chạy migrate mặc định ở P1. Sao lưu đêm đơn lẻ không đạt NFR09, cần kiểm thử phục hồi cùng nhật ký giao dịch theo §3.1.

## D6 — Hiệu chỉnh báo cáo khi có Prism

Dùng [ma trận](traceability.md) thay các ô trống trang 188–189. Ưu tiên bảng 4.2–4.4 và 4.7 thay TC01/02 trống bảng 4.1. BR04 dùng TC-TV3-01…12 thay mã ngắn dễ nhầm thanh toán. BR11 dùng TC11 và TC-TV3-13…16, dành TC12 cho BR12. BR14 kiểm tra thêm quyền ở MH22/33/34. Đối chiếu lại bản nhóm trước khi ghép. Chưa sửa PDF.

## 09/12/2026 — Lựa chọn triển khai P2 của Codex

- Theo UC01 và NFR07, backend khóa hàng nhan_vien trong giao dịch trước khi kiểm tra mật khẩu và bộ đếm. Thời điểm hết khóa được so sánh sau khi lấy khóa hàng. UC03 cũng khóa hàng trước khi đổi mật khẩu. Django lưu phiên phía server và kiểm tra lại hash xác thực.
- Với BR14, guard dùng VaiTro ở server. WebSocket kiểm tra origin, phiên trong PostgreSQL và vai trò khi mở cũng như mỗi lần nhận thông điệp. Heartbeat chỉ trả lời và không gia hạn phiên. Sự kiện duyệt/hủy phải đi qua service nghiệp vụ, ghi cùng giao dịch với thay đổi. Nhật ký được giữ vô thời hạn trong demo, trigger PostgreSQL chặn cập nhật và xóa thông thường. Sao lưu và phục hồi thuộc P7.
- Seed dùng khóa giao dịch PostgreSQL để tuần tự hóa hai lần chạy. Dữ liệu giả ban đầu có bàn B05, B06 và menu cho kịch bản bảng 4.6. Mật khẩu ngẫu nhiên từng vai trò được cấp riêng trên máy.
- Đây là các lựa chọn kỹ thuật trong phạm vi P2. Các quyết định nghiệp vụ D1–D5 tiếp tục theo phần P0.

### Áp dụng D3 tại P5

Mục E của kế hoạch nhóm mô tả bàn phụ về Trống sau thanh toán. Theo D3 đã chốt, P5 chuyển đồng thời bàn chính và các bàn phụ sang Đang dọn. UC11 trả từng bàn về Trống sau khi dọn. P6 cần gọi `closing_group` trong luồng đóng order và chạy lại TC06-4.

### 09/12/2026 · Khánh (TV5) chốt thêm ba quy tắc demo tại P7

- BR06/14, UC08 và UC10 nhánh 3b, bảng 1.21 R6, D3. Nếu bàn chính hoặc bất kỳ bàn phụ được chọn có order đang chờ duyệt đóng, từ chối toàn bộ lượt gộp. Sau quyết định, kiểm lại điều kiện gộp thông thường.
- BR04/13, UC06 nhánh 4b và UC19. Cho lập tạm tính nhưng chặn thu khi còn yêu cầu miễn phí chờ duyệt. Nếu duyệt, đối chiếu lại món tính tiền trước khi thu hoặc đi theo nhánh đóng không thu nếu hết món phải trả.
- BR09/14, FR20 bước 3 trang 76, bảng 3.20 và D4. Khi xác nhận chốt ca, nếu két thừa hoặc thiếu sau tính hoàn tiền thì bắt buộc có ghi chú giải thích. Vẫn được xem trước khi chưa ghi chú.

## 11/12/2026 · Khánh (TV5) chốt phạm vi màn Quản trị (UC26–UC28)

Căn cứ: UC26–UC29 trang 79–81, Hình 3.21–3.24 trang 149–151 của báo cáo và canvas MH03–MH06 đã duyệt. Claude Code triển khai theo các lựa chọn Khánh chốt; chưa ghi nhận nghiệm thu của TV1–TV4.

- **Đổi tên đăng nhập sau khi tạo (UC28):** được phép. Tên mới không trùng tài khoản khác, so sánh không phân biệt hoa thường; ghi `DOI_TEN_DANG_NHAP` vào nhật ký.
- **Đặt lại mật khẩu (UC28):** quản lý nhập mật khẩu tạm hai lần, kiểm tra bằng validator hiện có như màn Đổi mật khẩu. Nhân viên tự đổi lại sau khi đăng nhập. Ghi `DAT_LAI_MAT_KHAU`, đưa bộ đếm sai về 0.
- **Khóa tài khoản (UC28 2b):** không có thao tác xóa nhân viên; quản lý không tự khóa và không tự đổi vai trò của mình. Khóa, mở khóa, đổi vai trò đều ghi nhật ký (BR14).
- **Danh mục có thứ tự hiển thị (UC26):** dùng `danh_muc.thu_tu_hien_thi`, quản lý đổi bằng nút lên/xuống.
- **Sửa giá khi món đang trong order mở (UC26):** được phép; giá mới chỉ áp cho lượt gọi sau vì `chi_tiet_order.don_gia` lưu giá lúc gọi. Màn MH03 ghi rõ điều này. Xóa món chỉ khi món chưa từng có trong order nào (mở rộng UC26 2a để giữ chứng từ của order đã đóng).
- **Vị trí bàn theo lưới hàng/cột (UC27):** `vi_tri_x` là cột, `vi_tri_y` là hàng; hai bàn không trùng ô trong cùng khu. Đổi chỗ bằng kéo thả, có ô Hàng/Cột khi không có JS.
- **Ngừng sử dụng bàn (UC27 2a):** cột `ban.dang_su_dung`. Khóa khi bàn có khách (Có khách, Chờ thanh toán), có phiếu Đã xác nhận/Đã check-in hẹn từ hiện tại trở đi, hoặc thuộc nhóm gộp. Khóa cả khi bàn đang Đã đặt vì UC27 2a liệt kê trạng thái này (Khánh xác nhận ngày 11/12/2026).

## 13/12/2026 · Khánh (TV5) chốt bổ sung D4 cho FIX-01

Theo BR09/14, UC19/25/28 và FR20, quyền thu phụ thuộc tài khoản đang hoạt động và vai trò khi giữ khóa nhân viên. Đổi vai trò hoặc khóa tài khoản không làm mất người thu lịch sử.

- Quản lý đối soát theo người thu gốc. Thu ngân chỉ xem ca mình. Nếu người thu đã lên quản lý, cần quản lý khác xác nhận ca đó.
- Với người đã đổi vai trò, chỉ tạo biên bản cho kỳ có thu hoặc hoàn. Biên bản cũ vẫn xem được và giữ nguyên.
- Khoảng ca là [đầu ca, cuối ca). Đúng mốc giao ca tính vào ca sau. Hoàn khác ca ghi một lần theo người thu gốc ở ca duyệt hủy.

## 13/12/2026 · Khánh (TV5) chốt C01 cho FIX-02

Theo UC06 4b (trang 56), UC19 7c (trang 69), FR17 và BR14, chỉ duyệt miễn phí trên order còn mở. Khi quản lý duyệt Bỏ về, tự khép các yêu cầu miễn phí đang chờ của order, ghi lý do và nhật ký BR14 trong cùng giao dịch. Khoản miễn chưa duyệt không trừ vào thất thu. Nếu miễn phí đã được duyệt trước, phải kiểm lại món và khoản còn phải thu. Giữ nguyên D1–D6.

## 14/12/2026 · Khánh (TV5) chốt phạm vi FIX-05

- **B08 · UC27 tr.80, BR01/02/05/14.** Lưu cờ khu độc lập với cờ từng bàn. Từ chối ngừng cả khu nếu có bàn bận, đang dọn, thuộc nhóm gộp, đã đặt hoặc có phiếu còn chờ, hẹn tương lai. Mở khu giữ nguyên các bàn đã ngừng riêng. Quy tắc ngừng riêng một bàn ngày 11/12 vẫn áp dụng.
- **B09 · FR19 tr.35, UC29 tr.81.** Lấy số phần đã hủy chia cho tổng số phần gọi trong kỳ, cả hai cùng lọc theo giờ gọi. Hủy muộn làm thay đổi tỷ lệ của kỳ gọi. Lý do hủy vẫn theo ngày ghi nhận hủy. Tách thanh toán kết hợp theo tiền mặt thực thu và chuyển khoản. Đếm hóa đơn hủy theo ngày duyệt. Giữ D4.
- **B10 · FR21 tr.36, UC19 5c, TC10-3.** Chấp nhận XML minh họa cho demo sau khi đối chiếu dữ liệu hóa đơn đã thu. Không phát hành hay gửi email thật.
- **C09 · UC25 tr.74–75, BR09/14.** Giữ thu ngân lập đề nghị, quản lý quyết định theo MH30/MH33. Không mở chức năng lập cho quản lý dù bước 1 UC25 có nêu. Để duy trì phân vai sau đổi chức vụ, bản triển khai so mã nhân viên và chặn người lập tự duyệt hoặc tự từ chối.
- **D04 · UC01, UC28, TC-NFR07.** Khi quản lý mở khóa, phiên cũ chưa hết hạn tiếp tục dùng được. Không gia hạn vì mở khóa, không khôi phục phiên đã hết hạn. Khóa tạm do đăng nhập sai chỉ chặn đăng nhập mới. Giữ mốc nhàn 30 phút và cách kiểm hoạt động của FIX-04.

Đây là lựa chọn cho demo. [Kết quả kiểm tra kỹ thuật](ultrareview/fixes/FIX-05.md) không thay cho nghiệm thu thiết bị hoặc xác nhận của TV1–TV4.
