# Kế hoạch triển khai hệ thống quản lý phục vụ bàn

**Bản 1 · 08/12/2026 · Người triển khai là Khánh (TV5)**

**Trạng thái hiện tại:** P0 hoàn thành ngày 09/12/2026. Đã lập [ma trận](docs/traceability.md), [ánh xạ dữ liệu](docs/data-model.md) và [quyết định](docs/decisions.md). Khánh đã chốt các điểm nghiệp vụ cho demo. Có thể bắt đầu P1. Chưa có ứng dụng hay test.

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

### 4.2 Kiểm tra máy Fedora

Chạy trong terminal người dùng thường tại gốc repo. Lúc lập kế hoạch, sandbox chặn ghi thư mục runtime Podman, chưa xác nhận engine chạy được. Không thấy podman-compose trong PATH.

```bash
git status --short
python3 --version
podman info
podman compose version
# Chỉ khi thiếu Compose provider trên Fedora
sudo dnf install podman-compose
podman compose version
```

Nếu Podman báo lỗi thư mục runtime, thử trong phiên terminal đăng nhập bình thường và kiểm tra quyền của XDG_RUNTIME_DIR. Tránh trộn container chạy bằng sudo với container rootless.

### 4.3 Các file cần tạo theo thứ tự

1. `.gitignore`, `.env.example`, `README.md`. Bỏ qua .env, cache, dữ liệu và bản sao lưu. Mẫu env gồm SECRET_KEY, DEBUG, ALLOWED_HOSTS, POSTGRES_DB, POSTGRES_USER, POSTGRES_PASSWORD, DB_HOST=db, DB_PORT=5432, REDIS_URL=redis://redis:6379/0. Dùng giá trị giả.
2. `requirements.in` khai báo Django>=5.2,<5.3, psycopg[binary], channels[daphne], channels-redis, bcrypt. Giải phụ thuộc trong Python 3.13 và lưu bản khóa vào requirements.txt.
3. `Dockerfile` dùng python:3.13-slim, WORKDIR /app, cài requirements.txt, sao chép source, chạy bằng người dùng thường. Thêm .dockerignore để loại .env, .git, PDF và backup khỏi image.
4. `compose.yaml` khai báo web, db, redis. Mount source vào /app cho dev, xử lý nhãn SELinux nếu cần trên Fedora. Dùng volume riêng cho PostgreSQL tại /var/lib/postgresql/data. Thêm healthcheck pg_isready, redis-cli ping và cơ chế thử lại khi DB chưa sẵn sàng. Chỉ mở web tại 127.0.0.1:8000 khi phát triển.
5. Tạo project config trong thư mục gốc bằng lệnh bên dưới. Thiết lập settings đọc env, TIME_ZONE Asia/Ho_Chi_Minh, USE_TZ, static, templates, ASGI và channel layer. Tạo trang kiểm tra kết nối. Dùng runserver với Daphne trong dev hoặc cấu hình phục vụ static riêng nếu chạy Daphne trực tiếp.

```bash
# Sau khi tạo các file cấu hình, chỉ tạo .env nếu chưa có
test -f .env || cp .env.example .env
# Điền bí mật cục bộ trước khi chạy tiếp
podman compose build web
podman compose up -d db redis
# Chỉ chạy một lần khi chưa có manage.py, với source mount ghi được
podman compose run --rm web django-admin startproject config .
# Sau khi cấu hình Django
podman compose run --rm web python manage.py check
podman compose up -d web
podman compose ps
podman compose logs --tail=60 web
```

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

- [ ] Khai báo NhanVien trong migration đầu của accounts. Ánh xạ trường password của Django sang mat_khau_bam, dùng set_password. Đặt BCryptSHA256PasswordHasher ưu tiên. VaiTro là nguồn quyền nghiệp vụ duy nhất. Ghi riêng các bảng kỹ thuật Django.
- [ ] Giữ tên bảng qua db_table và tên cột qua db_column khi cần. Đối chiếu khóa ghép, khóa tự tham chiếu, lịch sử và chính sách xóa. Tách migration nếu có phụ thuộc vòng.
- [ ] Dùng Decimal hoặc số nguyên VND theo thiết kế. Lưu đơn giá tại thời điểm gọi. Khai báo trạng thái tập trung, giữ nhãn tiếng Việt của báo cáo.
- [ ] Xây MH40, đăng xuất, đổi mật khẩu và điều hướng. Kiểm tra quyền tại HTTP, service và WebSocket. Chống CSRF. Khóa 15 phút sau 5 lần sai, hết phiên sau 30 phút không thao tác. Không tính heartbeat là hoạt động người dùng. Lưu nhật ký duyệt/hủy tối thiểu 12 tháng.
- [ ] Viết seed_demo chạy lại không nhân bản dữ liệu hoặc ghi đè nghiệp vụ. Tạo tài khoản giả từng vai trò, khu vực, bàn, menu và dữ liệu kiểm thử riêng theo tình huống. Không đưa mật khẩu thật lên Git.

```bash
# Sau khi đã tạo app, model và lệnh seed_demo
podman compose exec web python manage.py makemigrations
podman compose exec web python manage.py migrate --plan
podman compose exec web python manage.py migrate
podman compose exec web python manage.py seed_demo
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

- [ ] TV1 xác nhận MH01–02. Làm tạo, sửa, hủy phiếu, check-in đúng khách. BR12 chặn hai phiếu cùng bàn cách dưới 2 giờ. Test 119 và 120 phút, kể cả khi sửa phiếu.
- [ ] BR03 giữ bàn trống từ 30 phút trước hẹn, xử lý ngay phiếu lập trong khoảng giữ. Giữ phiếu khách đã trình diện đúng hạn dù bàn còn bận. Quá 15 phút chưa đến thì đánh dấu Không đến và giải phóng đúng bàn. Viết lệnh định kỳ chạy lặp an toàn, cấu hình lịch chạy và kiểm tra sau khi khởi động lại.
- [ ] TV2 xác nhận MH10. Hiển thị trạng thái bằng chữ và màu, xử lý mở bàn theo BR02. BR01 bảo đảm tối đa một order mở trên mỗi bàn. Test hai nhân viên cùng mở.
- [ ] Gọi nhiều lượt vào cùng order, lưu số lượng, ghi chú, đơn giá, người và thời gian. Chặn món hết ở server dù màn hình cũ vẫn cho chọn.

**Đạt khi** đi được cả luồng khách đặt và khách đến trực tiếp đến lúc có dòng món Chờ. Test biên giờ hẹn bằng đồng hồ giả lập.

## 8. P4 — Bếp, phục vụ và phê duyệt

- [ ] TV3 xác nhận luồng Chờ → Đang làm → Xong → Đã phục vụ. Kiểm tra đúng người được chuyển từng bước. Cập nhật màn hình bếp và phục vụ theo thời gian thực.
- [ ] BR11 xử lý báo hết và mở bán lại. Phân biệt trạng thái Hết món trên dòng cũ với khả năng gọi món mới.
- [ ] BR04 cho hủy món Chờ theo quyền. Món Đang làm giữ nguyên khi chờ duyệt. Chặn hủy thông thường khi Xong hoặc Đã phục vụ. Xử lý miễn phí, đổi và làm lại theo UC. Giữ liên kết dòng cũ.
- [ ] Tạo cơ chế phê duyệt dùng chung, chống duyệt hai lần, lưu người yêu cầu, người duyệt, thời điểm, lý do và kết quả.
- [ ] NFR05 lưu tạm lượt gọi ở thiết bị, đề xuất IndexedDB. Giữ cùng mã gửi khi thử lại, tách theo nhân viên và order. Xóa bản chờ khi server xác nhận. Nếu order đã đóng, hiển thị xung đột. Chuẩn bị in phiếu bếp dự phòng.

**Đạt khi** hai trình duyệt thấy cùng trạng thái, từ chối duyệt giữ đúng món, ngắt mạng sau khi server đã ghi rồi kết nối lại vẫn chỉ có một lượt gọi.

## 9. P5 — UC08 chuyển và gộp bàn của TV5

| Tác vụ | Kiểm tra trước khi ghi | Kết quả |
|---|---|---|
| MH41, BR05 | Nguồn có khách, order mở, đủ điều kiện UC08. Đích khác nguồn, Trống, đủ chỗ | Order chuyển sang đích, giữ món và số khách. Nguồn Đang dọn |
| MH42, BR06 | Bàn chính và mọi bàn phụ còn hợp lệ, không lặp, không gộp vòng. Kiểm tra lại toàn bộ danh sách | Gộp dòng món và khách theo UC08, lưu liên kết order, bàn phụ Đã gộp và trỏ bàn chính |
| Đóng nhóm bàn | Order chính đóng theo UC10 hoặc UC19 | Cả nhóm Đang dọn. Hoàn tất dọn mới trả Trống |

- [ ] Khóa cả nguồn và đích trước khi xác nhận. Nếu một bàn vừa đổi trạng thái, hủy toàn bộ thao tác và tải lại lựa chọn.
- [ ] Chặn gọi riêng trên bàn phụ, chỉ dẫn tới bàn chính. Đối chiếu điều kiện cấm chuyển bàn đang thuộc nhóm.
- [ ] Chạy TC05-1…5 và TC06-1…5. Bổ sung hai nhân viên tranh cùng đích, một bàn phụ không hợp lệ trong nhóm và thử lại sau khi mất phản hồi.

**Đạt khi** không mất hoặc nhân đôi món, không còn hai order mở cùng bàn, truy được nguồn và giải phóng đúng nhóm. Kiểm tra lại ca đóng bàn sau P6.

## 10. P6 — Thanh toán, đóng order và đối soát

- [ ] TV4 xác nhận MH30–34, bảng 1.21 và ví dụ tính tiền. Chuyển từng dòng quyết định thành test trước khi viết service.
- [ ] BR13 chặn cả yêu cầu, lập và xác nhận thanh toán khi còn Chờ, Đang làm hoặc Xong. Liệt kê món chặn.
- [ ] BR07 chỉ có một hóa đơn hiệu lực mỗi order. Tách theo món hoặc chia đều phải bảo toàn tổng và xử lý phần dư. Không tạo nhiều hóa đơn hiệu lực trái BR07.
- [ ] Phân biệt order chưa từng có món (UC10 nhánh 3b) với order chỉ có món đã hủy, hết hoặc miễn phí (UC19 nhánh 3a). Đóng có duyệt, không lập hóa đơn, không ghi doanh thu hay thất thu cho hai nhánh này.
- [ ] BR08 kiểm tra điều kiện, hạn và lượt voucher. Test đúng 10% và vượt 10% tiền món. Vượt ngưỡng cần quản lý duyệt.
- [ ] BR10 dùng công thức demo trong báo cáo. T là tiền món Đã phục vụ, P là phí 5% theo đặc tả, G là giảm giá. VAT mẫu bằng 8% × (T + P − G). Tổng bằng T + P − G + VAT. Đối chiếu cơ sở tính phí và quy tắc làm tròn với ví dụ gốc. Đây là tham số bài tập.
- [ ] UC19 xác nhận thu, kiểm tra phương thức, tiền thừa và dữ liệu hóa đơn. Xử lý in K80 và in lại không thu lần hai. BR09 khóa hóa đơn đã thu, hủy có duyệt và lý do, bảo toàn lịch sử.
- [ ] Đóng nhóm bàn theo BR06. Làm thống kê và biên bản chốt ca, đối chiếu tiền mặt, chuyển khoản, giảm giá, hủy và chênh lệch.

**Đạt khi** số liệu khớp ví dụ tính tay, bấm thanh toán hai lần chỉ thu một lần, lỗi giữa giao dịch không tạo hóa đơn dở dang. Chạy cả ca không thu tiền và ca hủy có duyệt.

## 11. P7 — Nghiệm thu và báo cáo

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
| NFR09 | Lên lịch sao lưu 23 giờ, phục hồi vào DB riêng, đối chiếu số liệu và đo RTO tối đa 30 phút |

### Buổi chạy thử

1. Nạp bộ dữ liệu demo riêng. Mở các hồ sơ trình duyệt tách phiên cho lễ tân, phục vụ, bếp, quản lý và thu ngân.
2. Đặt bàn, check-in, mở order, gọi nhiều món. Bếp báo hết một món, bắt đầu món khác. Thử hủy có duyệt. Giữ ít nhất một món Đã phục vụ để thanh toán.
3. Chuẩn bị thêm một bàn có order và một bàn trống đủ chỗ. Thử chuyển sai, chuyển đúng rồi gộp. Xác minh món và bàn phụ.
4. Thử yêu cầu thanh toán sớm để thấy BR13. Hoàn tất món, tách tiền, thử giảm vượt ngưỡng, duyệt, thu, in và dọn bàn. Đối chiếu thống kê và chốt ca.
5. Dùng bộ dữ liệu độc lập cho nhánh từ chối, hủy hóa đơn và đóng không thu. So khớp thêm từng bước với kịch bản mục 9.

### Điều kiện bàn giao

- [ ] Chạy từ DB sạch trong môi trường test riêng. Không xóa volume đang dùng. Kiểm tra migration và bộ test.
- [ ] Mỗi dòng test ghi mã gốc, dữ liệu đầu vào, mong đợi, thực tế, trạng thái, người chạy và bằng chứng. Phân biệt Chưa chạy, Bị chặn, Đạt, Không đạt. Không tự điền Đạt.
- [ ] TV1–TV4 nghiệm thu từng phần. TV5 rà chéo phần TV1 theo phân công. Sửa và chạy lại lỗi cùng các luồng liên quan.
- [ ] Mục 4.1 ghi công nghệ, phiên bản thực tế, lý do, công cụ AI đã dùng và liên hệ mục 3.1. Mục 4.2 đặt ảnh thật trong Khanh/hinh/ của source Prism, chú thích MH và UC. Mục 4.3 cập nhật kết quả.
- [ ] Hoàn thiện phụ lục A và bỏ TODO đã xử lý. Nhờ TV1 rà kết luận, tài liệu tham khảo. Build lại PDF, kiểm tra hình, số bảng và tham chiếu.
- [ ] README có cách cài mới, chạy, dừng, nạp demo, khôi phục và xử lý lỗi. Thử theo README từ checkout riêng. Ghi rõ thiếu thiết bị hoặc phép đo nếu có.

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
| P1 | Chưa triển khai | Kiểm tra Podman trong terminal Fedora |
| P2–P7 | Chưa triển khai | Theo phụ thuộc mục 2 |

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
