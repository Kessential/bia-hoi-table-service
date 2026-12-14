# Kiểm tra UI V6 và NFR sau FIX-06

Ngày 14/12/2026, main `3d7dec4ad382fdbf94e0acb1ed0dc15bf40eac95`, stack thử `biafv72`, cổng 18972. Dữ liệu giả, seed cơ bản rồi `seed_demo --scenario`. Đối chiếu bảng 1.25 trang in 36–37 và 4.5 trang 177 của báo cáo, UR07, UR09, PRODUCT.md, FIX-04–06. Số đo kỹ thuật cục bộ, chưa phải xác nhận của Khánh. P95 theo hạng làm tròn lên. Thời gian tính bằng ms nếu không ghi khác.

## NFR01 và NFR05 · MH11 ↔ MH20

Hai phiên Chrome 159.0.8154.58 headless qua Playwright, 1024×768, có cảm ứng giả lập. Phục vụ chọn Đậu chiên trên D01, thêm ghi chú riêng rồi nhấn Gửi bếp. Đo từ trước thao tác nhấn tới khi DOM bếp có ghi chú. Bếp nhấn Bắt đầu làm, đo tới khi đúng mã dòng ở MH11 đổi sang DANG_LAM. Bao gồm chi phí công cụ điều khiển, không đo thời điểm mắt người nhìn thấy. Dòng #32–51, theo thứ tự gửi.

| Chiều | 20 mẫu | Trung vị | P95 | Tối đa |
|---|---|---:|---:|---:|
| Phục vụ → bếp | 137 112 124 132 122 159 106 181 143 112 136 123 195 402 138 106 203 226 124 127 | 134 | 226 | 402 |
| Bếp → phục vụ | 104 93 118 139 107 116 127 121 218 124 120 179 370 133 164 128 223 130 111 127 | 127 | 223 | 370 |

Cả hai chiều 20/20 trong 3 giây, ngưỡng tối thiểu 19/20. Chưa có LAN và tablet vật lý.

Lượt 21 ngắt mạng riêng ngữ cảnh phục vụ trước khi nhấn gửi. Sau 30.067 ms, còn món và ghi chú, báo “Chưa nhận được phản hồi. Đang giữ lượt để gửi lại.” Bếp chưa có ghi chú. Nối lại, không nhấn gửi lần nữa, sau 144 ms bếp nhận #67, trong hạn 5 giây. Chiều ngược lại 159 ms. Truy vấn PostgreSQL theo tiền tố ghi chú thử thấy 21 lượt, 21 dòng, 21 ghi chú khác nhau, tổng 21 phần, đều DANG_LAM. Mở được phiếu bếp dự phòng. Chưa kiểm mất Wi-Fi thật hay in dự phòng qua IPP.

## NFR02 · Tạm tính và chia 15 món

Trên A02, tạo 15 món giả giá 1.000–15.000 đ bước 1.000 đ. Dùng dịch vụ mở bàn 4 khách, gửi món một lượt, bắt đầu, hoàn tất, giao từng dòng rồi yêu cầu thanh toán. Thu ngân trên Chrome 1024×768 mở MH30 của order #14 trong 84 ms. Nhấn Lập tạm tính đến khi có nút Chia đều và thêm hai khung hình mất 222 ms. Có đủ 15 dòng trong hộp chia. Áp dụng chia đều tới khi hiện kết quả và thêm hai khung hình mất 156 ms. Bốn phần 34.020 đ, khớp DB 120.000 + 6.000 phí + 10.080 VAT = 136.080 đ. Một lượt dưới 2 giây. Chưa đo K80 hoàn tất in ≤3 giây.

## NFR03 · Tải sau FIX-06

Hai DB PostgreSQL thử mới `fvc_load`, `fvc_load178` trên stack riêng, mỗi DB có seed cơ bản và 22 bàn bổ sung. Dùng open_table theo sức chứa rồi kiểm đúng 30 order mở và tổng khách. Hai tiến trình Daphne riêng trong web chỉ nghe loopback nội bộ cổng 18332/18333. Cùng Redis của stack thử, không có worker đặt bàn trên DB tải. Dùng 20 session ID khác nhau của cùng một phục vụ qua force_login, bỏ thời gian đăng nhập. Mỗi hàng một đợt làm nóng 20 lượt và năm đợt đo, mỗi đợt có barrier 20 luồng. GET fragment MH10, POST gửi một món mỗi lượt qua HTTP có CSRF, luân phiên giữa các bàn. Kiểm URL, HTTP 200, nội dung fragment hoặc đúng một dòng trong JSON. Timeout 10 giây. CPU là trung bình toàn host qua /proc/stat gồm tác vụ khác. RAM là RSS Daphne cao nhất trong 6 mẫu cuối đợt, chưa phải đỉnh RAM hệ thống.

| Khách theo căn cứ | Thao tác | Thành công | Timeout | Trung vị | P95 | Max | CPU % | RAM MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 160 · bảng 4.5 | GET | 100/100 | 0 | 524,35 | 662,2 | 670,5 | 20,18 | 139,41 |
| 160 | POST | 100/100 | 0 | 187,45 | 229,0 | 239,2 | 23,83 | 140,32 |
| 178 · bảng 1.25 | GET | 100/100 | 0 | 561,15 | 689,7 | 702,2 | 18,02 | 135,69 |
| 178 | POST | 100/100 | 0 | 177,50 | 222,7 | 250,4 | 22,46 | 137,19 |

Mỗi DB có 120 lượt và 120 dòng mới trên 30 order, kể cả khởi động. CPU trung bình dưới 70% ở từng hàng. Không khẳng định tải duy trì cả khung 18:30–21:00 hay 20 thiết bị thật. Bài tải không trực tiếp gọi MH34 hay sweep.

## E03 và E05 · Đo trực tiếp sau FIX-06

Django Client, CaptureQueriesContext, một lượt khởi động rồi 10 lượt đo mỗi ô. Tạo thêm biên bản bằng shift trong giao dịch thử, tăng số bàn bằng bàn trống. Sau rollback còn 30 bàn và 1 biên bản như trước. Không sửa dữ liệu UR10. Mỗi GET MH34 trả 200 và đủ liên kết, mỗi mức 1/11/100 bản luôn dùng 9 SQL cho quản lý và 8 SQL cho thu ngân. Trung vị lần lượt 8,90/9,48/29,09 và 7,10/8,23/26,97 ms. Phần dựng lịch sử vẫn tốn thêm thời gian theo số bản. Hai test ShiftHistoryTests đạt, có kiểm quyền sau đổi vai trò.

Vòng sweep thật đầu tiên trên 30 bàn dùng 18 SQL, trong đó có 3 SELECT FOR UPDATE, 22,4 ms. Trong giao dịch đo lặp trên 30/120 bàn, cả hai mức vẫn 18 SQL, 3 câu khóa mỗi vòng, trung vị 14,80/14,64 ms. Bảy test SweepTests và SweepRaceTests đạt, gồm hết hạn sau gián đoạn, rollback, khôi phục giữ chỗ và tranh chấp với đặt, mở, chuyển, gộp. Chưa đo 120 bàn cùng đến hạn.

## UI V6 · Audit impeccable theo brief Operate

Dùng PRODUCT.md và brief có sẵn cho tác vụ con kiểm tra, không phỏng vấn lại. Chạy context và detect trên static và templates, đối chiếu DOM, CSS, thao tác và ảnh mẫu. Cấu trúc POS nhất quán trên các trang chính. Có một ngoại lệ về vùng chạm ở trang in dự phòng.

| Vai trò | Màn kiểm | 375×844 | 390×844 | 768×900 | 1024×768 | 1440×900 |
|---|---|---:|---:|---:|---:|---:|
| Quản lý | MH22, MH03–06, MH33 | 6 | 6 | 6 | 6 | 6 |
| Lễ tân | MH01 | 1 | 1 | 1 | 1 | 1 |
| Phục vụ | MH10, MH11 | 2 | 2 | 2 | 2 | 2 |
| Bếp | MH20 | 1 | 1 | 1 | 1 | 1 |
| Thu ngân | MH30, MH34 | 2 | 2 | 2 | 2 | 2 |

Số trong bảng là số màn đã resize, quét DOM và chụp tại từng khổ. Không tràn ngang toàn trang ở 60/60 tổ hợp, không ghi nhận ngoại lệ JS trong lượt quét. Có bảng, lịch và cột cuộn riêng. Kiểm theo mẫu, chưa rà từng trạng thái ở mọi kích thước. Các màn FIX-05 gồm ẩn danh mục, ngừng khu, tài khoản, chỉ số doanh thu, giảm giá và duyệt tài chính.

- **E01 / NFR08.** Giả lập hasTouch 1024×768, MH10 Mở bàn 194×44, MH11 Gửi bếp 290×44, các điều khiển dòng nháp 44×44. Trên năm khổ, liên kết thẻ MH01 có ::after phủ ít nhất 341×70, checkbox và radio MH30 có label tối thiểu lần lượt 313×52 và 102×44. Không coi kích thước riêng input là vùng chạm. PRODUCT.md ghi 36/40 px, CSS dùng cỡ nhỏ khi có chuột chính xác và không có cảm ứng.
- **P2 · Ngoại lệ chưa khắc phục.** MH11 → Phiếu bếp → mở một lượt → In phiếu. Liên kết ở MH11 cao 44 px nhưng nút trên trang mới chỉ 63×21 px tại cả năm khổ. Trang thiếu meta viewport, nút khó chạm và thấp hơn NFR08. Xem templates/slip.html dòng 1–6, không đổi từ 93e7bcf. Đây là phạm vi bổ sung của E01, chưa có căn cứ gọi là hồi quy. Cần kiểm tablet 8–11 inch, máy in bếp và người mới sau tối đa 30 phút hướng dẫn.
- **E02.** Đọc màu thực trên MH10 và tính theo độ chói tương đối sRGB. Nhãn 13 px trắng trên #C2541A đạt 4,588:1, trên #3F6BDB khi chờ giao đạt 4,842:1. Sau brightness(0.97) áp cả chữ và nền, làm tròn kênh màu, còn 4,528 và 4,747. Chưa kết luận toàn bộ WCAG AA.
- **E04.** MH03/05 ở 375 px có gợi ý cuộn. Bảng rộng 810/600 px, khung 341 px. Focus vùng cuộn rồi ArrowRight tới 40 px, vuốt trái giả lập bằng sự kiện chạm Chrome tới 360/259 px.
- Nhấn Tab thấy liên kết bỏ qua điều hướng. MH10 Enter sang Trang 2 giữ focus trang 2 và chọn D05. MH31 Enter mở chia đều, Escape đóng và trả focus về nút mở. MH11 tìm tên không có thì hiện trạng thái rỗng, tải lại giữ nháp 1 phần. Trì hoãn request 700 ms thấy “Đang gửi…” và nút vô hiệu, sau đó báo gửi thành công 1 dòng. Khi mất kết nối có thông báo giữ lượt. Nhãn tiếng Việt có dấu.
- Detector không phân giải được các liên kết Django static. Cảnh báo flat-type-hierarchy ở slip.html là dương tính giả, Chrome đo h1/h2/body tương ứng 32/24/16 px. CSS có biến màu và hỗ trợ giảm chuyển động ở một số thành phần. Không có yêu cầu dark mode trong brief.

| Thang kỹ thuật impeccable | Điểm /4 | Căn cứ |
|---|---:|---|
| Tiếp cận | 3 | Đã thử phím, nhãn, tương phản theo mẫu. Chưa thử trình đọc màn hình. |
| Hiệu năng | 3 | Đủ nhanh trong mẫu, lịch sử tăng thời gian dựng. |
| Chủ đề | 3 | Màu dùng chung, còn giá trị ghi trực tiếp trong mh30.css. |
| Thích ứng | 3 | Không tràn toàn trang, còn nút in dự phòng nhỏ. |
| Nhất quán triển khai | 3 | Điều hướng và trạng thái dùng chung, phiếu dự phòng dùng trang độc lập. |

Tổng 15/20 theo thang audit, mức tốt trong mẫu. P0/P1/P2/P3 của audit lần lượt 0/0/1/0, tách với thang nghiệp vụ S0–S4. Không đổi UI đã duyệt.

## Vận hành và phạm vi quan sát

README khớp cấu hình web mount source, worker dùng image nên cần build lại khi cập nhật. Health chỉ kiểm PostgreSQL và Channels, không chứng minh worker còn chạy. Compose không tự khai báo lịch sao lưu hay kho WAL độc lập. Cài mới, restart và khôi phục do điều phối viên đo riêng. Dữ liệu D01 đã có nhiều lượt NFR và A02 có tạm tính, không dùng bộ này diễn UR10.

NFR04 ghi nhận 13/13 HTTP 200 tại / của stack thử, lấy mẫu cách 5 giây từ 21:48:27 đến 21:49:27 giờ Việt Nam ngày 14/12/2026. Chỉ quan sát một phút. Không suy ra khả dụng ≥99,5% trong tuần 10:00–22:30 hay gián đoạn dưới hai giờ/tháng.
