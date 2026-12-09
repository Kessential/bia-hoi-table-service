# Kế hoạch triển khai hệ thống quản lý phục vụ bàn

**Bản 1 · 08/12/2026 · Người triển khai là Khánh (TV5)**

**Trạng thái hiện tại:** P0 hoàn thành ngày 09/12/2026. Đã lập [ma trận](docs/traceability.md), [ánh xạ dữ liệu](docs/data-model.md) và [quyết định](docs/decisions.md). Khánh đã chốt các điểm nghiệp vụ cho demo. P1 hoàn thành ngày 09/12/2026. P2 đạt tiêu chí kỹ thuật ngày 09/12/2026. P3 đạt tiêu chí kỹ thuật ngày 09/12/2026, chờ TV1/TV2 nghiệm thu. P4 đạt tiêu chí kỹ thuật ngày 09/12/2026, chờ TV3 nghiệm thu. P5 đạt tiêu chí kỹ thuật trong phạm vi UC08 ngày 09/12/2026, chờ Khánh nghiệm thu. P6 đã triển khai luồng demo và chạy lại TC06-4, chờ TV4 xác nhận. Xem mục 10, 12 và [kết quả P6](docs/traceability.md#kiem-thu-p6).

**P7 ngày 09/12/2026.** Đã sửa ba lỗi ưu tiên P1 sau review, hồi quy PostgreSQL đạt 71/71. Đã chạy nghiệm thu kỹ thuật trên stack riêng, sửa lỗi nút và hoàn tất hồi quy. Đã xác minh phục hồi từ bản sao theo lịch 23:00. Chờ thiết bị, kỳ quan sát, source tương ứng PDF 08/12 và TV1–TV4. [Biên bản kỹ thuật](docs/p7/nghiem-thu.md).

## 1. Cách dùng với Claude Code hoặc Codex

Quy tắc làm việc chung nằm trong [AGENTS.md](AGENTS.md). Claude Code nạp file này qua [CLAUDE.md](CLAUDE.md). Mở terminal tại gốc repository. Khi muốn bắt đầu, gửi cho trợ lý đoạn sau.

> Đọc PLAN.md và kiểm tra git status trước khi sửa. Đối chiếu tài liệu gốc ở các mục liên quan. Thực hiện mốc chưa xong đầu tiên, chạy kiểm tra của mốc đó và cập nhật nhật ký cuối PLAN.md. Nếu thiếu thông tin nghiệp vụ, ghi rõ nguồn mâu thuẫn và tiếp tục phần độc lập. Giữ nguyên thay đổi của người khác. Báo file đã sửa, lệnh đã chạy, kết quả và việc tiếp theo. Không tự push hay ghi đè báo cáo chung.

File này đọc được trực tiếp dưới dạng Markdown UTF-8. Nhắc tên PLAN.md khi mở phiên mới. Không cần lịch sử Claude cũ để tiếp tục. Nếu chỉ muốn review, yêu cầu đọc và nhận xét, chưa sửa code.

### Mục tiêu bàn giao

Từ bản checkout sạch, người khác làm theo README để chạy ứng dụng, nạp dữ liệu giả, đăng nhập theo vai trò và diễn lại kịch bản mục 9 của kế hoạch nhóm. Mỗi quy tắc có kiểm tra phía máy chủ, ca kiểm thử và bằng chứng. TV5 viết toàn bộ demo. TV1–TV4 xác nhận nghiệp vụ và nghiệm thu phần tương ứng.

### Nguồn và thứ tự đối chiếu

| Nguồn | Dùng khi nào |
|---|---|
| [Báo cáo nhóm](main-1.pdf), 201 trang PDF | Chương 1 cho BR, phân quyền, bảng quyết định 1.21 và NFR bảng 1.25. Chương 2 cho UC, ngoại lệ và trạng thái. Chương 3 cho sơ đồ, dữ liệu, mockup. Chương 4 và phụ lục A cho test |
| [Kế hoạch phân công](Kế-hoạch-bài-tập-lớn-Hệ-thống-quản-lý-phục-vụ-bàn.pdf) | Vai trò, thời hạn, phạm vi và kịch bản demo |
| Bản Prism chung được nhóm xác nhận sau này | So sánh thay đổi trước khi thay thế căn cứ hiện tại. Ghi ngày và quyết định vào nhật ký |

Số trang dưới đây theo số in trong báo cáo. SHA-256 của main-1.pdf khi lập kế hoạch là `a52e4a94d02742a91c195a6dd6eed910bff0433376ef86c982b97ba0d1f64d15`. Bản PDF 68 trang cũ của Claude thiếu nhiều phần. Hai PDF hiện là file cục bộ chưa được Git theo dõi. Nếu chuyển máy, mang theo bản được phép chia sẻ. Chưa có source LaTeX trong checkout này.

## 2. Lộ trình và phụ thuộc

Ước lượng cho một người, tính theo ngày làm việc tập trung. Điều chỉnh sau khi chạy được luồng đầu tiên. Mỗi mốc gồm cả test, giao diện và cập nhật hướng dẫn liên quan.

| Mốc | Ngày dự kiến | Điều kiện bắt đầu | Kết quả có thể trình diễn |
|---|---|---|---|
| P0 | 1 | Hai PDF | Ma trận yêu cầu và danh sách quyết định |
| P1 | 2 | Có thể làm song song P0 | Máy chạy được web, PostgreSQL và Redis |
| P2 | 3–4 | P1, chốt mô hình tài khoản | Migration, dữ liệu mẫu, đăng nhập đúng quyền |
| P3 | 5–6 | P2 | Đặt bàn, check-in, mở bàn và gọi món |
| P4 | 7–8 | P3 | Bếp nhận món, duyệt hủy, phục hồi kết nối |
| P5 | 9 | P3, có thể làm trước phần đồng bộ của P4 | Chuyển và gộp bàn an toàn |
| P6 | 10–12 | P3–P5 | Thanh toán, đóng order, chốt ca |
| P7 | 13–15 | Chạy xuyên suốt | Nghiệm thu, sửa lỗi, ảnh và báo cáo |

Dành thêm 2–3 ngày dự phòng cho lỗi tích hợp, máy in và kiểm thử tải. Bắt đầu thu số liệu độ sẵn sàng ngay khi có môi trường ổn định. Nếu chỉ còn một tuần, ưu tiên chạy xuyên suốt một ca phục vụ trước, báo nhóm những tiêu chí chưa đo hoặc chưa hoàn thành.

## 3. P0 — Khóa phạm vi trước khi viết migration

- [x] Tạo `docs/traceability.md`. Mỗi dòng gồm BR/NFR, UC và nhánh, vai trò, MH, phương thức xử lý, bảng bị ghi, test, người xác nhận, kết quả. Lập đủ danh sách UC từ báo cáo, kể cả UC ngắn.
- [x] Tạo `docs/data-model.md` theo mục 3.3–3.4 (mô hình quan hệ từ trang 130). Ghi khóa, kiểu, quan hệ, cột nullable, ràng buộc và cách ánh xạ từng lớp. Đối chiếu từng chuyển trạng thái với tác nhân, điều kiện, dữ liệu đổi và lỗi.
- [x] Ghi quyết định và soạn câu hỏi trong `docs/decisions.md`.
- [x] Khánh chốt hướng triển khai D1, D2 A, D4 và D5.
- [x] Chốt giữ phiếu khách đã đến, làm tròn VND, phân bổ dư và hoàn lượt khi hủy (D1, D2, D4).

Khi chỉnh báo cáo ở P7, lấy source Prism mới nhất khi cần sửa báo cáo. Chỉ ghép phần thay đổi của mình sau khi xem diff.

**Đạt khi** mọi BR có người phụ trách và ít nhất một ca dự kiến. Các quyết định ảnh hưởng schema đã rõ trước P2.

## 4. P1 — Cài môi trường và tạo ứng dụng

### 4.1 Lựa chọn kỹ thuật cho demo

Giữ kiến trúc ba lớp mục 3.1. Một ứng dụng Django phục vụ giao diện HTML và xử lý nghiệp vụ. PostgreSQL giữ dữ liệu chính. Redis chuyển thông báo giữa các kết nối. Màn hình luôn có thể tải lại dữ liệu đã ghi từ server.

| Thành phần | Chọn | Lý do |
|---|---|---|
| Runtime | Python 3.13 trong container, Django 5.2 LTS | Tách khỏi Python 3.15 của máy, có ORM, phiên, migration và test |
| UI | Django Templates, Bootstrap 5 lưu cục bộ, JavaScript | Chạy được trong LAN khi không có Internet |
| CSDL | PostgreSQL 17, psycopg 3 | Giao dịch, ràng buộc và khóa hàng |
| Thời gian thực | Daphne ASGI, Channels, channels-redis, Redis | Bếp và phục vụ nhận thay đổi sau khi ghi thành công |
| Tài khoản | Django Session, mô hình NhanVien, bcrypt | Khớp BR14 và NFR07 |
| Đóng gói | Podman rootless và Compose | Máy Fedora đã có executable Podman |

Kiểm tra phiên bản bản vá tương thích lúc triển khai, khóa phụ thuộc đã test. Tham khảo [Django](https://docs.djangoproject.com/en/5.2/), [custom user](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/), [Channels](https://channels.readthedocs.io/en/stable/topics/channel_layers.html) và [Podman Compose](https://docs.podman.io/en/latest/markdown/podman-compose.1.html).

### 4.2 Checklist triển khai

Lệnh cài đặt, chạy và xử lý lỗi ở [README](README.md).

- [x] Kiểm tra Fedora, Podman rootless và Compose provider.
- [x] Tạo mẫu env, sinh bí mật riêng, loại dữ liệu cục bộ khỏi Git và image.
- [x] Khóa phụ thuộc Python 3.13, cấu hình Django ASGI, Templates và Bootstrap cục bộ.
- [x] Khai báo mạng mặc định Compose, volume PostgreSQL, healthcheck thử lại và cổng web loopback.
- [x] Kiểm tra truy vấn DB, gửi nhận Channels qua Redis và HTTP 503 khi mất từng dịch vụ trên môi trường tạm.
- [x] Build và kiểm tra cả ba container, HTTP, static và dữ liệu sau khi dừng rồi chạy lại.

**Chưa chạy migrate** cho đến khi cấu hình AUTH_USER_MODEL ở P2. Khi chia sẻ demo qua LAN, giới hạn mạng, cấu hình host/origin cụ thể, tắt DEBUG, bảo vệ phiên và chỉ cho thiết bị cần thiết truy cập. Không công khai cổng DB hoặc Redis.

**Đạt khi** trang kiểm tra mở được tại localhost:8000, web kết nối đúng PostgreSQL và Redis, khởi động lại vẫn giữ dữ liệu. Ghi lệnh thực tế vào README.

## 5. P2 — Dữ liệu, tài khoản và nền tảng kiểm thử

### Phân module dự kiến

| Thư mục dưới apps/ | Bảng theo mục 3.4 |
|---|---|
| accounts | vai_tro, nhan_vien, nhat_ky_kiem_toan |
| tables | khu_vuc, ban |
| reservations | phieu_dat |
| menu | danh_muc, mon_an |
| orders | orders, chi_tiet_order, luot_gui_bep, tac_vu_dong_mon |
| kitchen | Màn hình và thao tác bếp dùng dữ liệu orders |
| approvals | yeu_cau_duyet |
| billing | khuyen_mai, voucher, hoa_don, chi_tiet_hoa_don |
| reports | bien_ban_chot_ca, hoa_don_huy_trong_ca |

Trong mỗi app, models định nghĩa lưu trữ, services xử lý nghiệp vụ, views kiểm tra yêu cầu và trả kết quả, forms kiểm tra đầu vào, tests chứa ca theo mã báo cáo. Giao diện dùng templates/ và static/ dùng chung. Chỉ tạo phần cần thiết cho từng mốc.

- [x] Khai báo NhanVien trong migration đầu của accounts. Ánh xạ trường password của Django sang mat_khau_bam, dùng set_password. Đặt BCryptSHA256PasswordHasher ưu tiên. VaiTro là nguồn quyền nghiệp vụ duy nhất. Ghi riêng các bảng kỹ thuật Django.
- [x] Giữ tên bảng qua db_table và tên cột qua db_column khi cần. Đối chiếu khóa ghép, khóa tự tham chiếu, lịch sử và chính sách xóa. Tách migration nếu có phụ thuộc vòng.
- [x] Dùng Decimal hoặc số nguyên VND theo thiết kế. Lưu đơn giá tại thời điểm gọi. Khai báo trạng thái tập trung, giữ nhãn tiếng Việt của báo cáo.
- [x] Xây MH40, đăng xuất, đổi mật khẩu và điều hướng. Kiểm tra quyền tại HTTP, service và WebSocket. Chống CSRF. Khóa 15 phút sau 5 lần sai, hết phiên sau 30 phút không thao tác. Không tính heartbeat là hoạt động người dùng. Lưu nhật ký duyệt/hủy tối thiểu 12 tháng.
- [x] Viết seed_demo chạy lại không nhân bản dữ liệu hoặc ghi đè nghiệp vụ. Tạo tài khoản giả từng vai trò, khu vực, bàn, menu và dữ liệu kiểm thử riêng theo tình huống. Không đưa mật khẩu thật lên Git.

```bash
# Sau khi đã tạo app, model và lệnh seed_demo
podman compose exec web python manage.py makemigrations
podman compose exec web python manage.py migrate --plan
podman compose exec web python manage.py migrate
podman compose exec -T web python manage.py seed_demo < .env.demo
podman compose exec web python manage.py check
podman compose exec web python manage.py test
```

**Đạt khi** tạo được DB mới từ migration, chạy seed hai lần không trùng, đăng nhập từng vai trò, gọi trực tiếp URL trái quyền bị chặn và không đổi dữ liệu. Chạy TC14-1…4 khi đủ các màn hình liên quan.

## 6. Quy tắc chung khi code P3–P6

1. Với thao tác thay đổi nhiều bản ghi, dùng transaction.atomic, khóa bản ghi liên quan bằng select_for_update theo thứ tự ổn định, đọc lại trạng thái và kiểm tra quyền trước khi ghi. Dùng ràng buộc DB cho các bất biến có thể biểu diễn được.
2. Với yêu cầu gửi lại, giữ mã thao tác và kết quả theo thiết kế. Nếu cần thêm trường hay bảng, ghi đề xuất trước. Không tính tiền hoặc thêm món lần hai khi client mất phản hồi.
3. Phát sự kiện qua transaction.on_commit. Khi kết nối lại, tải trạng thái hiện hành. Không coi thông báo Redis là bằng chứng giao dịch thành công.
4. Với mỗi nhánh lỗi, hiển thị lý do và cách tiếp tục. Test xác nhận dữ liệu nghiệp vụ không bị đổi một phần. Dùng PostgreSQL và TransactionTestCase với kết nối độc lập cho tranh chấp.
5. Mỗi mốc cập nhật migration, test, dữ liệu mẫu và ma trận truy vết. Kiểm tra giao diện trên kích thước thiết bị của vai trò tương ứng.

## 7. P3 — Đặt bàn, mở bàn và gọi món

- [x] MH01–02 đã triển khai tạo, sửa, hủy phiếu, check-in đúng khách. BR12 chặn hai phiếu cùng bàn cách dưới 2 giờ. Test 119 và 120 phút, kể cả khi sửa phiếu.
- [x] BR03 giữ bàn trống từ 30 phút trước hẹn, xử lý ngay phiếu lập trong khoảng giữ. Giữ phiếu khách đã trình diện đúng hạn dù bàn còn bận. Quá 15 phút chưa đến thì đánh dấu Không đến và giải phóng đúng bàn. Viết lệnh định kỳ chạy lặp an toàn, cấu hình lịch chạy và kiểm tra sau khi khởi động lại.
- [x] MH10 hiển thị trạng thái bằng chữ và màu, xử lý mở bàn theo BR02. BR01 bảo đảm tối đa một order mở trên mỗi bàn. Test hai nhân viên cùng mở.
- [x] Gọi nhiều lượt vào cùng order, lưu số lượng, ghi chú, đơn giá, người và thời gian. Chặn món hết ở server dù màn hình cũ vẫn cho chọn.

- [ ] TV1 nghiệm thu MH01–02 và D1. TV2 nghiệm thu MH10–11.

**Đạt khi** đi được cả luồng khách đặt và khách đến trực tiếp đến lúc có dòng món Chờ. Test biên giờ hẹn bằng đồng hồ giả lập.

## 8. P4 — Bếp, phục vụ và phê duyệt

- [x] Đã kiểm thử luồng Chờ → Đang làm → Xong → Đã phục vụ. Kiểm tra đúng người được chuyển từng bước. Cập nhật màn hình bếp và phục vụ theo thời gian thực.
- [x] BR11 xử lý báo hết và mở bán lại. Phân biệt trạng thái Hết món trên dòng cũ với khả năng gọi món mới.
- [x] BR04 cho hủy món Chờ theo quyền. Món Đang làm giữ nguyên khi chờ duyệt. Chặn hủy thông thường khi Xong hoặc Đã phục vụ. Xử lý miễn phí, đổi và làm lại theo UC. Giữ liên kết dòng cũ.
- [x] Tạo cơ chế phê duyệt dùng chung, chống duyệt hai lần, lưu người yêu cầu, người duyệt, thời điểm, lý do và kết quả.
- [x] NFR05 lưu bản nháp và lượt xác nhận bằng localStorage trên thiết bị. Giữ cùng mã gửi khi thử lại, tách theo nhân viên và order. Xóa bản chờ khi server xác nhận. Nếu order đã đóng, hiển thị xung đột. Chuẩn bị in phiếu bếp dự phòng.

- [ ] TV3 nghiệm thu MH20–22 và đối chiếu với phục vụ trên MH11.

**Đạt khi** hai trình duyệt thấy cùng trạng thái, từ chối duyệt giữ đúng món, ngắt mạng sau khi server đã ghi rồi kết nối lại vẫn chỉ có một lượt gọi.

## 9. P5 — UC08 chuyển và gộp bàn của TV5

| Tác vụ | Kiểm tra trước khi ghi | Kết quả |
|---|---|---|
| MH41, BR05 | Nguồn có khách, order mở, đủ điều kiện UC08. Đích khác nguồn, Trống, đủ chỗ | Order chuyển sang đích, giữ món và số khách. Nguồn Đang dọn |
| MH42, BR06 | Bàn chính và mọi bàn phụ còn hợp lệ, không lặp, không gộp vòng. Kiểm tra lại toàn bộ danh sách | Gộp dòng món và khách theo UC08, lưu liên kết order, bàn phụ Đã gộp và trỏ bàn chính |
| Đóng nhóm bàn | Order chính đóng theo UC10 hoặc UC19 | Cả nhóm Đang dọn. Hoàn tất dọn mới trả Trống |

- [x] Khóa cả nguồn và đích trước khi xác nhận. Nếu một bàn vừa đổi trạng thái, hủy toàn bộ thao tác và tải lại lựa chọn.
- [x] Chặn gọi riêng trên bàn phụ, chỉ dẫn tới bàn chính. Đối chiếu điều kiện cấm chuyển bàn đang thuộc nhóm.
- [x] Chạy TC05-1…5 và TC06-1…5. Bổ sung hai nhân viên tranh cùng đích, một bàn phụ không hợp lệ trong nhóm và thử lại sau khi mất phản hồi.

**Đạt khi** không mất hoặc nhân đôi món, không còn hai order mở cùng bàn, truy được nguồn và giải phóng đúng nhóm. Kiểm tra lại ca đóng bàn sau P6.

## 10. P6 — Thanh toán, đóng order và đối soát

- [ ] TV4 xác nhận MH30–34, bảng 1.21 và ví dụ tính tiền. Xem [câu hỏi đã soạn](docs/traceability.md#kiem-thu-p6).
- [x] Viết sáu ca R1–R6 trước service.
- [x] BR13 chặn cả yêu cầu, lập và xác nhận thanh toán khi còn Chờ, Đang làm hoặc Xong. Liệt kê món chặn.
- [x] BR07 chỉ có một hóa đơn hiệu lực mỗi order. Tách theo món hoặc chia đều phải bảo toàn tổng và xử lý phần dư. Không tạo nhiều hóa đơn hiệu lực trái BR07.
- [x] Phân biệt order chưa từng có món (UC10 nhánh 3b) với order chỉ có món đã hủy, hết hoặc miễn phí (UC19 nhánh 3a). Đóng có duyệt, không lập hóa đơn, không ghi doanh thu hay thất thu cho hai nhánh này.
- [x] BR08 kiểm tra điều kiện, hạn và lượt voucher. Test đúng 10% và vượt 10% tiền món. Vượt ngưỡng cần quản lý duyệt.
- [x] BR10 dùng công thức demo trong báo cáo. T là tiền món Đã phục vụ, P là phí 5% theo đặc tả, G là giảm giá. VAT mẫu bằng 8% × (T + P − G). Tổng bằng T + P − G + VAT. Đối chiếu cơ sở tính phí và quy tắc làm tròn với ví dụ gốc. Đây là tham số bài tập.
- [x] UC19 xác nhận thu, kiểm tra phương thức, tiền thừa và dữ liệu hóa đơn. Xử lý in K80 và in lại không thu lần hai. BR09 khóa hóa đơn đã thu, hủy có duyệt và lý do, bảo toàn lịch sử.
- [x] Đóng nhóm bàn theo BR06. Làm thống kê và biên bản chốt ca, đối chiếu tiền mặt, chuyển khoản, giảm giá, hủy và chênh lệch.
- [ ] Xác nhận phạm vi TC10-2…3 với TV4. Đã thử QR, XML và bản in trong demo. Chưa thử máy in vật lý, giao dịch ngân hàng hoặc phát hành và gửi e-Invoice.

**Đạt khi** số liệu khớp ví dụ tính tay, bấm thanh toán hai lần chỉ thu một lần, lỗi giữa giao dịch không tạo hóa đơn dở dang. Chạy cả ca không thu tiền và ca hủy có duyệt.

## 11. P7 — Nghiệm thu và báo cáo

Đã chạy luồng năm vai trò, đóng/thu trên các order độc lập và đo TC-NFR01…09 theo phạm vi ghi trong [biên bản](docs/p7/nghiem-thu.md). [Mã ca và đối soát](docs/traceability.md#kiem-thu-p7) · [ảnh và nội dung ghép báo cáo](docs/p7/bao-cao.md).

### Kiểm thử phi chức năng

Đọc nguyên văn bảng 1.25 và TC-NFR01…09 khi đo. Ghi môi trường, cỡ mẫu, thời gian, số đo và bằng chứng. Phân biệt mô phỏng với kiểm thử trên thiết bị thật.

| Mã | Cách kiểm tra |
|---|---|
| NFR01 | Gửi 20 lượt order, đo từ tablet đến bếp. Ít nhất 95% trong 3 giây |
| NFR02 | Hóa đơn 15 món, đo riêng tải, tính, tách và in K80 theo ngưỡng báo cáo |
| NFR03 | Dữ liệu 30 bàn, 178 khách, 20 thiết bị đồng thời. Theo dõi timeout, CPU mục tiêu dưới 70% |
| NFR04 | Ghi thời gian hoạt động và gián đoạn theo kỳ đo. Chưa đủ kỳ thì để chưa xác minh mục tiêu 99,5% |
| NFR05 | Ngắt Wi-Fi rồi nối lại, không mất hoặc trùng món, đồng bộ lại trong 5 giây. Thử in dự phòng |
| NFR06 | Gây lỗi có kiểm soát giữa giao dịch trên DB test, kiểm tra rollback và thử lại |
| NFR07 | Kiểm tra bcrypt, khóa, hết phiên, quyền, nội dung và thời hạn lưu nhật ký |
| NFR08 | Thử trên tablet 8–11 inch, nút tối thiểu 44 × 44 px, kiểm tra các tiêu chí còn lại của bảng |
| NFR09 | Lượt 23:00 ngày 09/12 đã sao lưu và phục hồi vào DB riêng. Hóa đơn, chi tiết và biên bản khớp từng dòng trong 1,054 giây kể cả đối chiếu. Chờ xác minh lịch hằng ngày và RPO trên thiết bị độc lập. [Bằng chứng](docs/p7/bang-chung/sao-luu-2300.txt) |

### Buổi chạy thử

1. Nạp bộ dữ liệu demo riêng. Mở các hồ sơ trình duyệt tách phiên cho lễ tân, phục vụ, bếp, quản lý và thu ngân.
2. Đặt bàn, check-in, mở order, gọi nhiều món. Bếp báo hết một món, bắt đầu món khác. Thử hủy có duyệt. Giữ ít nhất một món Đã phục vụ để thanh toán.
3. Chuẩn bị thêm một bàn có order và một bàn trống đủ chỗ. Thử chuyển sai, chuyển đúng rồi gộp. Xác minh món và bàn phụ.
4. Thử yêu cầu thanh toán sớm để thấy BR13. Hoàn tất món, tách tiền, thử giảm vượt ngưỡng, duyệt, thu, in và dọn bàn. Đối chiếu thống kê và chốt ca.
5. Dùng bộ dữ liệu độc lập cho nhánh từ chối, hủy hóa đơn và đóng không thu. So khớp thêm từng bước với kịch bản mục 9.

### Điều kiện bàn giao

- [x] Chạy từ DB sạch trong môi trường test riêng. Không xóa volume đang dùng. Kiểm tra migration và bộ test.
- [x] Các ca thực thi P7 ghi mã gốc, dữ liệu đầu vào, mong đợi, thực tế, trạng thái, người chạy và bằng chứng. Phân biệt Chưa chạy, Bị chặn, Đạt, Không đạt. Không tự điền Đạt.
- [x] Kiểm lại ba quy tắc Khánh chốt sau review trên MH42, MH30 và MH34. Hồi quy đạt 71/71.
- [ ] TV1–TV4 nghiệm thu từng phần. TV5 rà chéo phần TV1 theo phân công. Sửa và chạy lại lỗi cùng các luồng liên quan.
- [ ] Mục 4.1 ghi công nghệ, phiên bản thực tế, lý do, công cụ AI đã dùng và liên hệ mục 3.1. Mục 4.2 đặt ảnh thật trong Khanh/hinh/ của source Prism, chú thích MH và UC. Mục 4.3 cập nhật kết quả.
- [ ] Hoàn thiện phụ lục A và bỏ TODO đã xử lý. Nhờ TV1 rà kết luận, tài liệu tham khảo. Build lại PDF, kiểm tra hình, số bảng và tham chiếu.
- [x] README có cách cài mới, chạy, dừng, nạp demo, khôi phục và xử lý lỗi. Thử theo README từ checkout riêng. Ghi rõ thiếu thiết bị hoặc phép đo nếu có.

### Lệnh kiểm tra định kỳ sau P2

```bash
podman compose exec web python manage.py check
podman compose exec web python manage.py makemigrations --check --dry-run
podman compose exec web python manage.py showmigrations
podman compose exec web python manage.py test
git diff --check
git status --short
podman compose stop
# Khởi động lại khi cần
podman compose up -d
```

Dùng cấu hình test tạo DB riêng và tài khoản đủ quyền tạo DB test. Nếu có lỗi, lưu tên test và thông báo đã ẩn bí mật. Không xóa dữ liệu để làm test qua.

## 12. Nhật ký bàn giao giữa các phiên

Chỉ đánh dấu hoàn thành sau khi có bằng chứng. Cập nhật ngay phần này khi dừng giữa mốc. Giữ lịch sử quyết định để người sau biết vì sao thiết kế thay đổi.

| Mốc | Trạng thái | Bằng chứng hoặc việc kế tiếp |
|---|---|---|
| P0 | Hoàn thành | Khánh chốt phạm vi demo. Xem mục 3 và D1–D6 |
| P1 | Hoàn thành | Xem nhật ký cuối mục 12 |
| P2 | Đạt tiêu chí kỹ thuật | Xem kết quả PostgreSQL và bàn giao bên dưới |
| P3 | Đạt tiêu chí kỹ thuật, chờ nghiệm thu | Xem kiểm thử P3 cuối mục 12 |
| P4 | Đạt tiêu chí kỹ thuật, chờ TV3 nghiệm thu | [Kiểm thử P4](docs/traceability.md#kiem-thu-p4) |
| P5 | Đạt tiêu chí kỹ thuật trong phạm vi UC08, chờ TV5 nghiệm thu | [Kiểm thử P5](docs/traceability.md#kiem-thu-p5), TC06-4 đã tích hợp tại P6 |
| P6 | Đã triển khai demo, chờ TV4 xác nhận | [Kiểm thử P6](docs/traceability.md#kiem-thu-p6) |
| P7 | Đã chạy kỹ thuật, chờ nghiệm thu nhóm | [Kết quả và phần bị chặn](docs/p7/nghiem-thu.md), [gói ghép Prism](docs/p7/bao-cao.md) |

Mẫu ghi cho mỗi phiên tiếp theo:

```text
Ngày / người thực hiện / nhánh / commit nếu có
Mốc và việc đã xong
File đã thay đổi
Lệnh kiểm tra và kết quả thực tế
Quyết định mới và căn cứ
Việc bị chặn / người cần xác nhận
Bước tiếp theo cụ thể
```

### 09/12/2026 — Codex · main · Thiết lập quy tắc cộng tác

Thêm AGENTS.md và CLAUDE.md, liên kết từ kế hoạch. Kiểm tra đường dẫn import, liên kết Markdown và khoảng trắng. Chưa thử nạp trong phiên Claude Code mới. Chưa thay đổi ứng dụng hoặc tiến độ P0–P7. Khi bắt đầu P0, lập docs/traceability.md từ báo cáo.

### 09/12/2026 — Codex · main · P0

- Đầu phiên Git chỉ theo dõi README.md. Hướng dẫn, PLAN và hai PDF có sẵn ngoài Git. Không có code, migration hay test. Không commit.
- Trích văn bản toàn bộ hai PDF bằng pdftotext -layout, xem chọn lọc hình 3.16–17 bằng pdftoppm. SHA-256 báo cáo khớp mục 1. Chưa rà trực quan từng trang.
- Cập nhật PLAN và tạo docs/traceability.md, docs/data-model.md, docs/decisions.md. Kiểm tra Python về mã UC/BR/NFR, bảng 3.4–22, đường dẫn và khoảng trắng đạt. git diff --check chỉ xét file Git theo dõi. Không chạy Django vì chỉ sửa tài liệu.
- Chưa liên hệ nhóm hoặc sửa Prism. Khánh lấy ý kiến D1, D2, D4 và xác nhận D5. Phiên sau bắt đầu kiểm tra máy theo §4.2 khi được giao P1. Trước migration kiểm tra user, khóa ghép và quyết định còn mở.

### 09/12/2026 — Codex · main · Khánh xác nhận hướng demo

Cập nhật PLAN.md và docs/decisions.md theo phản hồi TV5 về D1, D2 A, D4 và D5. Kiểm tra đường dẫn nội bộ và khoảng trắng bằng Python, git diff --check đạt. Chỉ sửa tài liệu, chưa chạy ứng dụng hay commit. P1 có thể bắt đầu ở §4.2 khi được giao. Các nhánh còn mở ở mục 3 không cản P1.

### 09/12/2026 — Codex · main · Hoàn thành P0

Khánh xác nhận ba điểm còn lại ở D1, D2, D4. Cập nhật PLAN.md và docs/{decisions,data-model,traceability}.md. Bổ sung ca dự kiến và đề xuất trường thời điểm đến cho P2. Kiểm tra liên kết, khoảng trắng bằng Python, git diff --check và git status --short. Không lỗi tài liệu. Chưa chạy test ứng dụng, chưa commit. Không còn quyết định chặn P1. Khi được giao P1, bắt đầu từ §4.2 và hoãn migrate đến P2. Việc đồng bộ Prism và nghiệm thu nhóm vẫn ở P7.

### 09/12/2026 — Codex, main, chưa commit

P1 đạt tiêu chí §4. Tạo Dockerfile, compose.yaml, requirements.in và requirements.txt, .gitignore, .dockerignore, .env.example, init_env.py, manage.py, config/, templates/, static/ và smoke.py. Cập nhật README và PLAN. Dùng WhiteNoise để Daphne phục vụ Bootstrap khi tắt DEBUG. Đây là lựa chọn triển khai của Codex. .env chỉ có trên máy.

Fedora 45, Podman rootless 6.2.1, podman-compose 1.6.0 cài qua uv. Phiên trực tiếp bị chặn newuidmap. Chạy qua systemd người dùng, giữ unit khi khởi động theo README vì dịch vụ từng nhận SIGTERM khi phiên ngắn kết thúc.

podman compose build web và up -d đạt. Web chạy uid 1000. pip check và python manage.py check đạt. DB và Redis healthy. curl localhost:8000 và python3 smoke.py đạt trước hoặc sau khi khởi động lại, riêng smoke.py đạt cả hai lần. Sau compose stop và up -d, TABLE p1_probe vẫn trả 42. Đây là bảng thử duy nhất trong public, giữ lại để đối chiếu. Không tạo migration hay migrate. Trên môi trường tạm riêng với PostgreSQL 17.6 và Redis 7.4.2, khi dừng từng dịch vụ trang trả 503. Đã dừng môi trường tạm. Phiên bản container ở README.

git diff --check đạt, đã xem git status và file mới, .env được bỏ qua. Chưa nghiệm thu nhóm. Khi được giao P2, bắt đầu §5 với accounts.NhanVien và AUTH_USER_MODEL trước migration đầu. Chưa có WebSocket nghiệp vụ.

### 09/12/2026 — Codex · main · P2 đạt tiêu chí kỹ thuật

Đã đối chiếu main-1.pdf §3.4, MH40 hình 3.33, TC14 và kịch bản bảng 4.6 với tài liệu P0. Thêm apps/, migration, init_demo.py, templates/account.html và templates/403.html. Cập nhật config/, Compose, Dockerfile, .dockerignore, README và ba tài liệu trong docs/. Source và migration nằm trên host. Hai PDF vẫn là file cục bộ. Chưa commit hoặc nghiệm thu nhóm.

Trước migrate, DB chỉ có p1_probe = 42. Đã xem migrate --plan và sqlmigrate cho các app dự án. Django test dựng schema mới trên PostgreSQL riêng. DB demo đã migrate và showmigrations đánh dấu toàn bộ đã áp dụng. Seed chạy hai lần, có 5 nhân viên, 8 bàn, 5 món, p1_probe vẫn là 42. File .env.demo quyền 0600 được Git bỏ qua.

Compose build web đạt. Kiểm tra trực tiếp image có migration và template. Django check đạt, makemigrations --check --dry-run báo No changes detected. Bộ test cuối chạy 12/12 đạt trong 10,369 giây, gồm tranh chấp bằng kết nối riêng và ASGI WebSocket. smoke.py đạt sau khi tạo lại riêng container web, DB và Redis healthy. Đăng nhập HTTP thực bằng vai trò Bếp đạt. Đã xem bản kết xuất Firefox của MH40 và điều hướng Bếp ở 390×844 và 1280×800. git diff --check đạt.

Bước tiếp theo khi Khánh giao P3 là §7, bắt đầu với phiếu đặt, kiểm tra trùng dưới hai giờ, check-in và quy tắc giữ bàn theo D1. TC14-2 cần chạy lại ở endpoint thu tiền thật. TC14-3 và TC14-4 chờ P4/P6.

### 09/12/2026 — Codex · main tại 41a3ab3 · P3 đạt tiêu chí kỹ thuật

- Đối chiếu báo cáo §2.3 (UC04/05/15–18), §3.4, hình 3.19–20, 3.25–26, bảng 3.24/3.26, 4.1–2/4.6 và kịch bản mục 9 kế hoạch nhóm. Áp dụng D1 của Khánh cho kết quả TC02-1/TC03-1. Chưa liên hệ TV1/TV2.
- Thêm forms, views, services ở apps/reservations và apps/orders, lệnh sync_reservations, bộ test P3, template MH01/02/10/11, static/availability.js và static/menu.js. Cập nhật điều hướng tài khoản, config/urls.py, compose.yaml, README và bảng truy vết. P3 dùng schema P2. Worker riêng quét lại ngay lúc khởi động và chờ 5 giây sau mỗi lượt. Đây là lựa chọn triển khai của Codex.
- showmigrations đã đánh dấu toàn bộ migration P2. Django check đạt, makemigrations --check --dry-run báo No changes detected. Bộ test cuối trên PostgreSQL chạy 26/26 đạt trong 17,421 giây (14 P3, 12 P2). Hai PID backend PostgreSQL độc lập, hai nhân viên và cùng B05 cho đúng một order mở. Ca lỗi giữa giao dịch hủy phiếu và gửi món xác nhận rollback. Chi tiết theo [ma trận P3](docs/traceability.md#kiem-thu-p3).
- BR03 đã kiểm tra bằng đồng hồ giả lập tại −31, −30, +14, +15 phút và ngay sau hạn. Khách đã trình diện khi bàn bận giữ nguyên thời điểm đến dù qua hạn. Đã thử chờ bàn cũ và đổi sang bàn trống. Trên DB test, dừng tiến trình worker, cho phiếu quá hạn rồi khởi động tiến trình mới đã trả đúng bàn Trống. Trên Compose, restart riêng reservations-clock và gọi sync_reservations thành công.
- Firefox headless trên web và DB test riêng đã chạy hai luồng từ đăng nhập qua MH11 đến dòng Chờ. Lượt ở B05 giả lập mất phản hồi sau commit, hai POST cách nhau khoảng 4 giây trả cùng kết quả, chỉ một dòng số lượng 2. Lượt khách vãng lai ở A01 cũng có đúng một dòng. Đã xem bản kết xuất MH01 (1280×800), MH02 (768×1024), MH10 theo vai trò (820×1180 và 390×844), MH11 (1024×768). Chưa thử tablet vật lý.
- Một lượt test trung gian bị ngắt khi restart web. Đã xác nhận DB test đó có 0 kết nối, chạy lại thành công và Django thu hồi DB test. Container thử trình duyệt dùng bind mount riêng nhãn SELinux `:Z` khiến web demo mất quyền đọc source. Đã tạo lại riêng web bằng `podman compose up -d --no-deps --force-recreate web`. Django check và smoke.py sau phục hồi đều đạt, gồm CSS, JS, PostgreSQL và Channels qua Redis. Worker dùng source trong image.
- Trước và sau phiên trên DB demo đều có p1_probe = 42, 5 nhân viên, 8 bàn, 5 món, 0 phiếu và 0 order. Không seed lại demo. Chưa stage, commit hay push. Hai PDF vẫn cục bộ, .env và .env.demo được Git bỏ qua.
- Bước tiếp theo của Khánh là nghiệm thu hai luồng theo README cùng TV1 (MH01–02 và trình diện khi bàn bận) và TV2 (MH10–11, mở đúng phiếu và gửi lại lượt). Chưa có kết quả nghiệm thu nhóm.

### 09/12/2026 — Codex · main · Rà soát cuối P3

Sửa MH02 ở apps/reservations/views.py và static/availability.js để bàn vừa đủ điều kiện xuất hiện lại sau khi đổi giờ trên form đã lọc. Bổ sung kiểm tra trong apps/reservations/tests.py cho mốc 120 phút. Kiểm tra JavaScript bằng Node xác nhận thêm lại bàn và khóa lựa chọn đã hết hiệu lực. Django check đạt, makemigrations --check --dry-run báo No changes detected, bộ test PostgreSQL P3/P2 đạt 26/26 trong 16,751 giây, smoke.py đạt. Khánh cho phép commit và push P3 lên main. TV1/TV2 còn nghiệm thu theo mục 7.

### 09/12/2026 — Codex · main tại 0c322da · P4 đạt tiêu chí kỹ thuật

- Đối chiếu báo cáo UC05/06/07/09/12/13/14, bảng 3.12–13, 3.18–19, nhật ký trang 147, hình 3.27–29, TC14-3, TC-TV3-01…16 và TC-NFR05. Kế hoạch nhóm mục 7, 9 và phân công TV3 mô tả luồng demo. Kế hoạch liệt kê miễn phí sau giao, báo cáo UC06 (4b) còn cho miễn phí khi Xong trước giao. Đã áp dụng D3 hiện có cho cả hai trường hợp và giữ dấu giao tương ứng.
- Thêm dịch vụ, forms, HTTP, WebSocket và test trong apps/kitchen, dịch vụ quyết định trong apps/approvals. Mở rộng UC05 trong apps/orders, config, static và templates cho MH10/11/20–22. Giao tác duyệt hủy ghi DUYET trên yêu cầu và HUY trên dòng theo trang 147. Dùng lại schema P2 và hàng đợi theo nhân viên/order bằng localStorage của P3. Hướng dẫn chạy và cấu hình in ở [README](README.md#chạy-demo-p4), dữ liệu JSON tại [ánh xạ](docs/data-model.md), ca kiểm tra tại [ma trận P4](docs/traceability.md#kiem-thu-p4).
- `podman compose exec -T web python manage.py check` đạt. `showmigrations` cho thấy các migration hiện có đã áp dụng. `makemigrations --check --dry-run` báo No changes detected. Lệnh `podman compose exec -T web python manage.py test` đạt 40/40 trong 35,612 giây trên PostgreSQL (14 P4, 14 P3, 12 P2). Đã kiểm tra hai kết nối tranh cùng mã, quản lý quyết định đồng thời, hoàn tất tranh với duyệt hủy, báo hết tranh với tách dòng. Gây lỗi khi lưu thao tác và khi ghi nhật ký để kiểm tra rollback.
- Firefox headless, ba hồ sơ riêng với Daphne, PostgreSQL và Redis. Giả lập mất phản hồi sau commit, chuyển riêng Firefox phục vụ sang ngoại tuyến 30 giây. Sau khi bật mạng, nhận kết quả bằng mã gửi cũ trong 32 ms ở lần đo này. DB thử có đúng 1 lượt. Quản lý từ chối lần đầu, duyệt hủy 1/3 ở yêu cầu sau. Bếp và phục vụ cùng hiển thị hai mã dòng với 1 phần Đã hủy và 2 phần Đã phục vụ. Phiếu dự phòng vẫn in nội dung ban đầu 3 phần. Có 2 yêu cầu và 2 quyết định.
- Kịch bản Firefox độc lập thứ hai đi qua báo hết, mở lại, đổi món Chờ, duyệt miễn phí trước giao và gửi làm lại. DB thử cuối có 4 lượt, bốn dòng lần lượt Hết món, Đã hủy, Miễn phí và Chờ. Đã xem kết xuất MH11/20/22 và kiểm tra chiều rộng giao diện tablet. Lỗi URL nút thao tác trên MH20 phát hiện ở lượt thử đầu đã được sửa và kiểm tra lại. Test phiếu dự phòng nhận được nội dung UTF-8 bằng hàng đợi IPP mô phỏng. Chưa thử máy in hoặc tablet vật lý.
- Đã restart riêng web để nạp bản P4. `python3 smoke.py` đạt với Bootstrap, PostgreSQL và Redis. DB demo trước/sau đều có p1_probe = 42, 5 nhân viên, 8 bàn, 5 món, 0 order, 0 phiếu đặt. DB kiểm thử được runner thu hồi. Không seed lại demo. Hai PDF ngoài Git, .env và .env.demo được bỏ qua. Chưa stage, commit hay push.
- Bước tiếp theo của Khánh là cùng TV3 nghiệm thu mảng bếp và duyệt theo README, đối chiếu kết quả với TC-TV3 và thử máy in bếp thực tế nếu có. TV1/TV2 còn nghiệm thu P3. Chưa liên hệ thành viên nhóm.

### 09/12/2026 — Codex · rà soát P4 trước khi đưa lên main

- Sửa UC05 ở apps/orders/services.py để từ chối lượt thay thế thiếu một trong hai mã thao tác và dòng gốc. Test hồi quy xác nhận không phát sinh lượt hoặc dòng món. Sửa static/board.js để khi mất phản hồi UC14, bếp đọc lại trạng thái bán, tránh gửi lại lệnh cũ sau khi đồng nghiệp vừa mở bán lại. Kiểm tra JavaScript bằng Node cho cả báo hết, mở lại và gửi lại UC13.
- Django check đạt, makemigrations --check --dry-run báo No changes detected. Bộ test PostgreSQL đạt 41/41 trong 178,844 giây, gồm 15 P4 và 26 hồi quy P2/P3. Smoke P1 đạt trước và sau bộ test. Các container đang dừng lúc bắt đầu đã được khởi động qua systemd người dùng để kiểm tra rồi dừng lại, giữ volume.
- Khánh cho phép commit và push riêng P4. P4 chờ TV3 nghiệm thu, P3 chờ TV1/TV2. P5 có thể bắt đầu theo phụ thuộc mục 2 và phạm vi mục 9.

### 09/12/2026 · Codex · P5 UC08

- Xuất phát từ main tại b6ca3e8. Đối chiếu UC08 trang 62–64, hình 3.13–14, 3.34–35, bảng 4.3 và mục E của kế hoạch nhóm. Áp dụng D3 cho trạng thái sau khi đóng nhóm và dùng hai fixture sức chứa riêng cho B07.
- Triển khai MH41/MH42 từ MH10. `apps/tables/` khóa các bàn rồi khóa các order theo PK, kiểm lại mã order đã chọn, ghi trạng thái, BR14 và lượt xác nhận trong cùng giao dịch. Dòng món giữ PK và lưu order nguồn khi gộp. Các yêu cầu duyệt và thao tác đổi/làm lại đi theo order chính. Phiếu bếp cũ giữ khóa gốc. Cập nhật views, routes, templates, [ánh xạ dữ liệu](docs/data-model.md), [truy vết](docs/traceability.md#kiem-thu-p5) và README.
- Đã áp dụng orders.0002 và tables.0002 vào volume hiện có. Django check đạt, makemigrations --check --dry-run báo No changes detected. Smoke P1 đạt trang sức khỏe, PostgreSQL, Channels qua Redis và hai file Bootstrap. Trước/sau có 5 nhân viên, 8 bàn, 0 order và p1_probe = 42. Không seed DB demo.
- Hai phiên Chrome độc lập trên DB PostgreSQL tạm, cùng vai trò phục vụ, kiểm tra chuyển/tranh đích, gửi lại nguyên POST, gộp và liên kết từ bàn phụ. Kiểm tra HTTP bằng web WSGI thử riêng, WebSocket nằm trong bộ hồi quy ASGI. Lần đầu chạy hồi quy song song với web tạm bị lỗi đọc source/static do mount SELinux :Z. Đã thu hồi DB thử trình duyệt, tạo lại riêng container web rồi chạy lại. Lần cuối `podman compose exec -T web python manage.py test` đạt 51/51 trong 197,197 giây (41 ca hồi quy và 10 ca P5). Ca tranh chấp PostgreSQL dùng hai nhân viên và hai kết nối thực. Đã dừng các container về trạng thái ban đầu, giữ volume. Kiểm tra diff và liên kết tài liệu đạt.
- P5 chờ Khánh nghiệm thu từ sơ đồ bàn. Sau P6, bao giao dịch thu/đóng của UC10/UC19 trong `closing_group`, chạy lại TC06-4 cả nhánh từ chối, gửi lại và UC11. P3 tiếp tục chờ TV1/TV2, P4 chờ TV3. Khánh đã cho phép commit và push riêng P5 lên main.

### 09/12/2026 · Codex · main tại 46a8e77 · P6, chưa commit

- Đọc hai PDF, đối chiếu bảng 1.21, ví dụ trang 22–23, MH30–34, bảng 4.4, quy trình E và kịch bản nhóm với D2–D4. Viết sáu test quyết định trước service. Triển khai trong apps/billing, apps/reports, MH10, seed_demo, config, templates và static. Cập nhật README, ánh xạ, ma trận và quy tắc bỏ qua nguồn cục bộ.
- UC10/19 dùng `closing_group` của P5 trong giao dịch đóng. TC06-4 bao gồm thu, từ chối và duyệt đóng R5/R6, gửi lại, dọn từng bàn qua UC11. Thử hai thu ngân tranh cùng order, rollback khi ghi nhật ký lỗi, hoàn lượt và thay hóa đơn sau khi mở lượt bàn mới. Đối chiếu ví dụ tính tay và ca MH34 trong [bảng truy vết](docs/traceability.md#kiem-thu-p6).
- Đã kiểm tra `migrate --plan`, áp dụng billing.0002 và reports.0002 trên volume hiện có. `showmigrations` xác nhận cả hai cùng orders.0002 và tables.0002. `check` đạt, `makemigrations --check --dry-run` báo No changes detected. Seed bổ sung KM10. Trước và sau đều có 5 tài khoản, 8 bàn, 5 món, 0 phiếu, 0 order và p1_probe = 42. Web đã nạp P6, smoke P1 đạt. Giữ các dịch vụ đang chạy như đầu phiên.
- Hai phiên Chrome trên ASGI và DB tạm kiểm tra cập nhật qua WebSocket, từ chối giảm, áp KM10, chia bốn, thu và trả thừa 66.818 đồng, in lại, duyệt hủy và chốt ca lệch 0. Lượt đầu tải lại thủ công trùng cập nhật tự động. Lượt cuối chờ thông tin mới trên màn hình và đọc lại biên bản khóa thành công. Đã xem PDF bản sao rộng khoảng 80 mm. DB thử trình duyệt của lượt cuối đã được thu hồi.
- Lượt hồi quy đầu bị ngắt khi restart web. Lượt đầy đủ dùng Django `python manage.py test` trong web đạt 67/67 trong 212,719 giây, gồm 51 ca P2–P5 và 16 ca P6. Sau bổ sung tổng hủy trên MH34, chạy riêng lại 16/16 ca P6 đạt trong 14,485 giây. Đã restart riêng web và chạy lại `python3 smoke.py` đạt. PostgreSQL đã thu hồi các DB test. `git diff --check`, kiểm tra liên kết tương đối, cú pháp hai file JS và Ruff trên module nghiệp vụ P6 đều đạt.
- Khánh chuyển [ba câu hỏi cho TV4](docs/traceability.md#kiem-thu-p6) khi phù hợp. Chờ xác nhận cách phân bổ lẻ, két ghi hoàn khác ca và phạm vi tích hợp TC10-2…3. Chưa liên hệ nhóm, stage, commit hoặc push. Chưa bắt đầu P7.

### 09/12/2026 · Codex · rà lại P6 trước khi đưa lên main

Khánh cho phép commit và push P6. Đã khởi động lại Compose để kiểm tra bản cuối sau thay đổi MH34. `podman compose exec -T web python manage.py test` đạt 67/67 trong 42,443 giây trên PostgreSQL, DB test được thu hồi. `makemigrations --check --dry-run`, smoke P1 và kiểm tra diff đã stage đều đạt. Hai PDF, môi trường riêng và công cụ cục bộ nằm ngoài commit. Bằng chứng Chrome và K80 dùng lượt đã ghi ở trên.

Có thể bắt đầu phần kỹ thuật P7 theo mục 11 từ checkout riêng. Ưu tiên chạy xuyên suốt năm vai trò, lập bảng kết quả thực tế và đo NFR trong môi trường cô lập. Cần source Prism mới nhất cho báo cáo, thiết bị và kỳ đo cho các chỉ tiêu tương ứng, cùng xác nhận của nhóm trước khi kết luận nghiệm thu.

### 09/12/2026 · Codex · P7 trên main tại dc98fba

- Git sạch khi bắt đầu. Kiểm kê Podman, migration demo và mốc p1_probe. Clone riêng tên project biap7zt, bind loopback 18770, tạo bí mật riêng, migrate, seed, chạy worker, check, makemigrations và test PostgreSQL. Smoke P1 đạt. Hồi quy 67/67 trong 45,994 giây, sau sửa cuối 67/67 trong 47,483 giây.
- Năm phiên Chrome chạy bảng 4.6 và mục 9. Chốt đúng 50.220 đồng, chênh lệch 0. Có bộ riêng cho từ chối, hủy và đóng không thu. Lưu [bằng chứng theo ca](docs/traceability.md#kiem-thu-p7), kết quả TC-NFR01…09, phục hồi logic và phục hồi bằng WAL. Sửa chiều cao nút ở templates/account.html, templates/billing_base.html và templates/receipt.html, đo lại trên Chrome. README, compose.yaml và smoke.py hỗ trợ cổng riêng. Không thay schema.
- Khánh xác nhận PDF 08/12 là bản mới nhất. ZIP 03/12 cũ hơn nội dung PDF, chưa có source khớp. Đã chuẩn bị ảnh và chú thích thật, nội dung 4.1–4.3, ma trận phụ lục A và câu hỏi cho nhóm trong docs/p7. PDF báo cáo chính thức chưa build. Không liên hệ thành viên.
- Bàn giao: giữ DB P7 để timer thử một lần chạy lúc 23:00 giờ Việt Nam ngày 09/12. Đối chiếu journal sau mốc này. Kiểm đủ kỳ uptime và lưu nhật ký, chạy lại trên LAN/tablet/K80, thử người mới và thiết bị lưu độc lập. Khi có source tương ứng, ghép và build theo gói báo cáo, gửi Khánh rà soát trước khi nhóm xác nhận. TV1–TV4 chưa nghiệm thu.


### 09/12/2026 · Codex · TC-NFR09, xác minh lượt 23:00

- Đọc `journalctl --user -u biap7zt-night.service` và đối chiếu thời điểm tạo file với TOC `pg_restore -l`. Timer chạy đúng 23:00. Service xác minh nền dừng vì mất trường thời điểm thực thi sau khi unit sao lưu kết thúc. Dùng mốc journal và đúng file lượt 23:00 để chạy lại.
- Tạo `p7_night_restore_230348` trong PostgreSQL P7. `pg_restore --single-transaction --exit-on-error` đạt. So từng dòng COPY ở bốn bảng, 3 hóa đơn, 18 chi tiết, 1 biên bản và 1 liên kết hủy đều khớp. Chênh lệch ca 0 đồng. Tạo DB, phục hồi và đối chiếu mất 1,054 giây. Truy vấn kiểm tra demo trả `p1_probe = 42`.
- Cập nhật [TC-NFR09](docs/p7/nghiem-thu.md) và [bằng chứng sao lưu](docs/p7/bang-chung/sao-luu-2300.txt). Kiểm tra tài liệu bằng `git diff --check`. Mốc một lần đã xác minh. Còn lịch hằng ngày và RPO trên thiết bị độc lập.

### 09/12/2026 · Codex · Sửa ba lỗi ưu tiên P1 sau review P7

- Theo [quyết định của Khánh](docs/decisions.md), sửa services của tables, billing và reports, cùng forms và views của billing. Thêm bốn ca vào tests của tables và billing. Xem [truy vết](docs/traceability.md#kiem-thu-p7).
- Dựng riêng project biafixiy6, cổng 18972, từ snapshot workspace gồm P7. Trước sửa, bốn ca mới đều tái hiện lỗi. Sau sửa, build lại web và worker, migrate DB sạch, seed giả. Trong web, lệnh python manage.py test apps.tables apps.billing đạt 30/30 trong 7,398 giây. Lệnh python manage.py test -v 2 đạt 71/71 trong 45,836 giây. Mốc 67/67 thuộc lượt trước.
- check, migrate --check, makemigrations --check --dry-run, smoke.py và git diff --check đạt. Chrome xác minh MH42, MH30 và MH34. Mã ứng dụng trong snapshot khớp workspace. Đã dừng riêng stack kiểm thử.
- Tiếp theo rà các lỗi P2 còn lại, ưu tiên giỏ bị khóa khi quay lại phục vụ và hạn phiên thu ngân. Nạp bản mới vào môi trường diễn tập trước khi nhóm chạy lại năm vai trò. Chờ nghiệm thu nhóm và các điều kiện thực địa ở mục 11.
