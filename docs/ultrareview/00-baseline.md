# Giai đoạn A · 12/12/2026

**Đạt tiêu chí A.** Bản cài mới chạy được, 112/112 test đạt và năm vai trò vào đúng màn hình đầu. Chưa phát hiện lỗi ứng dụng trong phạm vi này.

## Phiên bản và phạm vi

`git rev-parse HEAD` tại main và clone cùng trả về `93e7bcfaa1b953b3b3eb1b8cfd6b3703fc1117e9`. Trước khi chạy, `git status --short --branch -uall` và hai lệnh `git diff --stat`, `git diff --cached --stat` cho thấy PLAN.md có thêm 53 dòng chưa stage, docs/ultrareview/README.md chưa theo dõi, không có thay đổi đã stage. Clone chỉ chứa bản commit.

- `git ls-files` có 238 tệp. Trong 93 tệp dưới apps có 16 migration đánh số và 7 tệp tests.py. Chín app gồm accounts, approvals, billing, kitchen, menu, orders, reports, reservations, tables. approvals và reports không có tests.py riêng, cần đối chiếu kiểm thử liên module ở UR08.
- 5 tệp config, 43 khai báo path trong config/urls.py, 4 mẫu WebSocket trong config/asgi.py, 37 template, 54 tệp static. Không tính bản đề xuất canvas.
- Dockerfile, compose.yaml, requirements.in và requirements.txt, init_env.py, init_demo.py, manage.py, smoke.py. Có README, PRODUCT, PLAN và 33 tệp dưới docs gồm quyết định, mô hình dữ liệu, truy vết và P7.
- [Báo cáo](../../main-1.pdf) và [kế hoạch nhóm](../../Kế-hoạch-bài-tập-lớn-Hệ-thống-quản-lý-phục-vụ-bàn.pdf) có tại checkout gốc nhưng bị Git bỏ qua. Khi làm B, đọc hai bản này tại gốc.

## Cài mới và kiểm tra

Theo [README](../../README.md), dùng clone cục bộ không hardlink, thư mục tạm `biaurkuSzQR/src`, project `biaurkuszqr`, cổng loopback 18791, volume `biaurkuszqr_pgdata`. Podman 6.2.1, podman-compose 1.6.0, PostgreSQL 17, Redis 7.4. Podman cần chạy ngoài sandbox vì thư mục runtime chỉ đọc.

| Bước | Kết quả |
|---|---|
| init_env.py, init_demo.py, build web reservations-clock | Thành công, dùng cấu hình mới |
| up -d db redis web, migrate | 31 migration OK kể cả Django |
| seed_demo --scenario, up -d reservations-clock, podman compose ps | 4 dịch vụ chạy, db và redis healthy |
| python3 smoke.py | Trang kiểm tra, PostgreSQL, Channels qua Redis và hai tệp Bootstrap đạt |
| manage.py check | 0 vấn đề |
| manage.py makemigrations --check --dry-run | No changes detected |
| manage.py test | 112 test trong 55,283 giây, 0 lỗi, 0 thất bại, 0 bỏ qua. DB test đã được Django dọn |
| podman compose stop | Dừng cả 4 dịch vụ thử, giữ volume |

Các lệnh manage.py dùng tiền tố `podman compose exec -T web python`. Xem [lệnh kiểm tra](README.md). Thư mục tạm có thể bị hệ điều hành dọn.

## Năm phiên HTTP độc lập

Mỗi phiên dùng cookie riêng, GET /login/, POST có CSRF, theo chuyển hướng và kiểm tra tiêu đề cùng liên kết đăng xuất.

| Vai trò | Màn hình | URL cuối | HTTP |
|---|---|---|---|
| Lễ tân | MH01 Lịch đặt bàn | /reservations/ | 200 |
| Phục vụ | MH10 Sơ đồ bàn | /tables/ | 200 |
| Bếp | MH20 Món cần làm | /kitchen/ | 200 |
| Thu ngân | MH30 Thanh toán | /billing/ | 200 |
| Quản lý | MH06 Thống kê doanh thu | /billing/revenue/ | 200 |

## Dữ liệu mẫu

Đọc qua Django shell trên PostgreSQL sau seed. Đủ D01–D22, 8 PhieuDat, 13 Order, 9 HoaDon và 9 YeuCauDuyet. Trạng thái bàn tại thời điểm đọc có thể đổi theo đồng hồ đặt bàn.

| Trạng thái | Bàn |
|---|---|
| CO_KHACH | D01, D08, D10 |
| CHO_THANH_TOAN | D02, D03, D11, D12, D13 |
| DANG_DON | D04, D05, D14, D15 |
| DA_GOP | D09 vào D08 |
| DA_DAT | D16, D17, D18 |
| TRONG | D06, D07, D19, D20, D21, D22 |

D18 đã check-in, D19 đã hủy, D20 không đến. D11–D13 lần lượt đã duyệt, từ chối, chờ duyệt. D14 và D15 đã thanh toán 124.740 đ mỗi hóa đơn. Truy vấn kiểm kê đầu tiên dùng startswith trên ForeignKey bị FieldError. Đã đọc lại bằng values_list không dùng bộ lọc đó.

Chưa kiểm tra hiển thị bằng trình duyệt, thao tác đồng thời hay tính đúng của từng quy tắc. Tiếp theo là B, đối chiếu UR01–03 trên cùng SHA.
