# bia-hoi-table-service

## Chạy demo trên Fedora

Dùng terminal của người dùng thường tại gốc repo. Cần Internet lần đầu để tải image và gói Python. Bootstrap được phục vụ cục bộ bằng WhiteNoise kể cả khi DEBUG=False.

Máy kiểm tra dùng Fedora 45, Podman 6.2.1 và podman-compose 1.6.0 (cài bằng uv). Nếu thiếu Podman hoặc Python trên Fedora, cài bằng `sudo dnf install podman python3`. Nếu thiếu provider, dùng `uv tool install podman-compose==1.6.0` hoặc gói Fedora `podman-compose`.

Nếu phiên công cụ bị chặn ở newuidmap, có thể chạy lệnh qua phiên systemd người dùng. Ví dụ đã kiểm tra trên Fedora 45

```bash
systemd-run --user --wait --pipe --collect --working-directory="$PWD" --setenv=PATH="$PATH" podman compose version
```

```bash
podman info --format '{{.Host.Security.Rootless}}'  # cần true
podman compose version
test -f .env || python3 init_env.py
podman compose build web
podman compose up -d
podman compose ps
podman compose exec web python manage.py check
python3 smoke.py
```

Mở [trang kiểm tra](http://localhost:8000/). Chỉ web mở cổng loopback. DB và Redis dùng DNS nội bộ Compose. Trang trả 200 khi SELECT 1 và gửi nhận Channels qua Redis đều đạt, 503 nếu có lỗi kết nối. smoke.py so sánh cả CSS và JS qua HTTP với file trong static/.

Nếu chạy qua systemd và container dừng khi lệnh kết thúc, dùng cách sau đã thử thành công. Đợi vài giây rồi kiểm tra lại bằng smoke.py.

```bash
systemd-run --user --remain-after-exit --working-directory="$PWD" --setenv=PATH="$PATH" bash -ec 'podman compose stop && podman compose up -d'
```

## Dừng và kiểm tra dữ liệu

Trên DB demo mới, tạo dấu thử một lần. Nếu bảng đã tồn tại, dùng lại và đối chiếu giá trị trước và sau. Không dùng down -v.

```bash
podman compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "CREATE TABLE p1_probe AS SELECT 42 AS value"'
podman compose stop
podman compose up -d
podman compose exec db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "TABLE p1_probe"'
python3 smoke.py
```

Dừng bằng `podman compose stop`. Giữ nguyên tên dự án Compose để dùng lại volume pgdata.

## Xử lý lỗi

- Nếu newuidmap báo Operation not permitted, kiểm tra `grep NoNewPrivs /proc/self/status`. Dùng terminal đăng nhập Fedora thông thường rồi thử lại podman info. Nếu vẫn lỗi, kiểm tra ánh xạ trong /etc/subuid và /etc/subgid với quản trị viên.
- Nếu HTTP 503 hoặc chưa mở được trang, xem `podman compose ps` và `podman compose logs --tail=60 web db redis`. Đợi healthcheck rồi tải lại. Thay .env không đổi mật khẩu DB đã khởi tạo. Giữ bí mật cũ và không xóa volume.
- Sau khi sửa source mount, khởi động lại web. Khi đổi phụ thuộc hoặc manage.py, build lại image. Không chia sẻ .env hoặc đầu ra compose config.

## Phiên bản

Đã chạy trong container với Python 3.13.18, Django 5.2.20, PostgreSQL 17.12, Redis 7.4.12, psycopg 3.3.10, Channels 4.3.2, channels-redis 4.3.0, Daphne 4.2.3, bcrypt 5.1.0 và WhiteNoise 6.12.0.

Image mục tiêu python:3.13-slim, postgres:17 và redis:7.4 dùng tag có thể cập nhật bản vá. Xem requirements.txt để biết toàn bộ phiên bản Python đã khóa từ requirements.in. Bootstrap 5.3.8 kèm giấy phép trong static/. Xem [nhật ký P1](PLAN.md) để phân biệt kết quả chạy trực tiếp với kiểm tra container.

## Dữ liệu và đăng nhập demo P2

Sau khi Compose báo web đang chạy, dùng migration trong source. Trên máy đã có P1, giữ nguyên tên dự án, volume và file .env. Kiểm tra kế hoạch trước khi áp dụng.

```bash
podman compose exec web python manage.py migrate --plan
podman compose exec web python manage.py migrate
test -f .env.demo || python3 init_demo.py
podman compose exec -T web python manage.py seed_demo < .env.demo
podman compose exec web python manage.py showmigrations
podman compose exec web python manage.py check
podman compose exec web python manage.py makemigrations --check --dry-run
podman compose exec web python manage.py test
python3 smoke.py
```

Mở [MH40](http://localhost:8000/login/). Tên đăng nhập là `le_tan`, `phuc_vu`, `bep`, `thu_ngan`, `quan_ly`. Mở riêng file .env.demo trên máy để lấy mật khẩu tương ứng. File được tạo với quyền 0600, dùng cho lần cấp ban đầu và được Git bỏ qua. Sau khi nhân viên đổi mật khẩu, dùng mật khẩu mới. Seed giữ nguyên tài khoản đã có. Với lỗi stdin, dùng đúng tùy chọn -T và chuyển file như lệnh trên.

Thử lần lượt từng tài khoản trong phiên riêng hoặc bấm Đăng xuất giữa hai lượt. Với tài khoản phục vụ, mở /work/THU_NGAN/ sẽ nhận HTTP 403. Trang / vẫn kiểm tra dịch vụ. Màn hình làm việc hiển thị vai trò và điều hướng tới các chức năng được cấp.

Django test tạo DB PostgreSQL riêng rồi thu hồi sau khi chạy. Nếu test yêu cầu xử lý DB test đã tồn tại, kiểm tra có phiên test khác đang dùng trước khi thao tác. Khi thay đổi Python hoặc ASGI trong thư mục mount, khởi động lại web để Daphne nạp code.

## Chạy demo P3

P3 dùng schema P2. Trên máy đã bàn giao P2, giữ volume, cấu hình và tài khoản hiện có. Web đọc source được mount, còn worker BR03 lấy source từ image. Sau khi cập nhật code, chạy từ gốc repo:

```bash
podman compose build reservations-clock
podman compose up -d --no-deps reservations-clock
podman compose restart web
podman compose ps
podman compose exec -T web python manage.py check
podman compose exec -T web python manage.py makemigrations --check --dry-run
```

Trên DB mới, thực hiện migration và seed theo phần P2 trước khi sử dụng. Worker chạy một lượt ngay khi khởi động, sau đó chờ 5 giây giữa hai lượt. BR03 so sánh giờ hiện tại với giờ hẹn đã lưu, kể cả sau khi worker ngừng một thời gian. Để đối chiếu ngay và kiểm tra khởi động lại:

```bash
podman compose exec -T web python manage.py sync_reservations
podman compose restart reservations-clock
podman compose ps
```

- **Khách đặt trước.** Lễ tân mở [lịch đặt bàn](http://localhost:8000/reservations/), chọn *Đặt bàn mới*, nhập giờ hẹn sắp tới trong giờ mở cửa 10:00–22:30 và chọn bàn đủ chỗ. Để diễn ngay, chọn giờ hẹn cách hiện tại dưới 30 phút. Tìm phiếu theo mã, tên hoặc điện thoại. Có thể sửa hoặc hủy có lý do khi phiếu còn Đã xác nhận. Khi khách tới, chọn *Check-in* và đối chiếu số điện thoại khách cung cấp. Nếu bàn còn bận, phiếu ghi thời điểm trình diện. Khi bàn sẵn sàng, lễ tân check-in lại hoặc sửa phiếu để xếp bàn trống đủ chỗ.
- **Mở bàn.** Phục vụ mở [sơ đồ bàn](http://localhost:8000/tables/), đối chiếu đúng khách đã check-in trên thẻ bàn Đã đặt, nhập số khách thực tế rồi chọn *Mở bàn*. Với khách vãng lai, chọn bàn Trống và mở trực tiếp. Lễ tân có quyền xem sơ đồ.
- **Gọi món.** Trên MH11, chọn món, số lượng, ghi chú, kiểm tra lượt đang gọi rồi xác nhận gửi bếp. Lượt tiếp theo dùng cùng order. Nếu mất phản hồi, MH11 giữ mã và nội dung lượt trên trình duyệt để gửi lại. Lượt có món vừa hết trả cảnh báo từng món và ghi các dòng còn bán ở trạng thái Chờ.

Kiểm tra tự động cả hai luồng bằng DB test PostgreSQL riêng:

```bash
podman compose exec -T web python manage.py test apps.reservations apps.accounts
python3 smoke.py
```

## Chạy demo P4

P4 dùng lại migration và bảng của P2. Trên môi trường P3 đang chạy, nạp code Python mới bằng `podman compose restart web`. Mở ba hồ sơ trình duyệt độc lập để đăng nhập phục vụ, bếp và quản lý.

1. Phục vụ mở bàn từ MH10, thêm 3 phần cùng món và gửi bếp trên MH11. Bếp mở [Danh sách bếp](http://localhost:8000/kitchen/), có thể lọc theo bàn hoặc khu vực. Chọn **Bắt đầu làm** trên dòng Chờ.
2. Phục vụ chọn số lượng hủy và nhập lý do ngay dưới dòng Đang làm. Quản lý vào [Duyệt yêu cầu về món](http://localhost:8000/approvals/), đối chiếu bàn, số lượng, lý do rồi duyệt hoặc từ chối. Khi duyệt hủy 1/3, bếp thấy dòng gốc Đã hủy 1 phần và dòng Đang làm 2 phần. Khi từ chối, phục vụ thấy lý do và số lượng đang làm vẫn giữ nguyên.
3. Bếp chọn **Hoàn tất**. Phục vụ đối chiếu món và bàn rồi **Xác nhận đã giao**. Với món lỗi đang Xong hoặc Đã phục vụ, nhập lỗi và đề nghị miễn phí. Sau khi duyệt miễn phí, hoặc sau khi hủy hợp lệ để đổi món, phục vụ chọn món và xác nhận lượt gửi thay thế riêng. Hai dòng hiển thị mã liên kết.
4. Bếp nhập lý do và **Báo hết**. Kiểm tra MH11 khóa món và gợi ý món cùng danh mục. Dòng Chờ chuyển Hết món, dòng Đang làm giữ nguyên. **Mở bán lại** rồi gọi lượt mới để đối chiếu với dòng Hết món cũ.
5. Trên MH11, lượt đã xác nhận nằm trong bộ nhớ trình duyệt theo nhân viên và order. Sau khi nối mạng, giữ nguyên hồ sơ trình duyệt và tài khoản để tự tra lại lượt. Với order đã đóng, mở lại đường dẫn order để xem kết quả đã ghi hoặc thông báo xung đột.
6. Trong **Phiếu bếp dự phòng**, mở đúng mã lượt. Trước khi làm, bếp đối chiếu bàn, mã gửi, mã dòng, số lượng và ghi chú. Khi MH20 kết nối lại, đối chiếu phần đã chế biến trên phiếu với trạng thái hiện hành.

Phiếu có thể in bằng trình duyệt. Để phục vụ gửi phiếu trực tiếp từ server khi MH20 mất kết nối, cấu hình `KITCHEN_PRINTER_URI` trong môi trường web trỏ tới hàng đợi IPP hoặc IPPS nhận `text/plain` UTF-8 (ví dụ `ipp://may-in-bep:631/printers/bep`). Khi thay đổi `.env`, tạo lại riêng web bằng `podman compose up -d --no-deps --force-recreate web`. Sau khi bấm **Gửi tới máy in bếp**, nếu mất phản hồi, kiểm tra hàng đợi và mã lượt trước khi in lại.

Chạy kiểm tra trên DB test PostgreSQL từ gốc repository.

```bash
podman compose exec -T web python manage.py test apps.kitchen
podman compose exec -T web python manage.py test
python3 smoke.py
```

## Chuyển và gộp bàn (P5)

Trên volume P4, kiểm tra kế hoạch rồi áp dụng hai migration bổ sung. Giữ nguyên dữ liệu seed. Từ thư mục gốc chạy:

```bash
podman compose exec web python manage.py migrate --plan
podman compose exec web python manage.py migrate
podman compose restart web
podman compose exec web python manage.py test apps.tables
podman compose exec web python manage.py test
python3 smoke.py
```

Đăng nhập vai trò Phục vụ, vào [sơ đồ bàn](http://localhost:8000/tables/). Tại bàn Có khách, chọn **Chuyển bàn** rồi chọn một bàn Trống đủ chỗ. Với **Gộp bàn**, mở order cho từng bàn phụ trước, chọn các bàn rồi đối chiếu tổng khách và số dòng món trước khi xác nhận. Sau gộp, thẻ bàn phụ dẫn tới bàn chính. Nếu mất phản hồi, mở lại sơ đồ và đối chiếu mã order. Gửi lại cùng lượt xác nhận không ghi thêm nhật ký hoặc cộng lại số khách.

TC06-4 đã được chạy lại qua UC10/UC19 và UC11 ở P6.

Ngày 09/12/2026 đã chạy 51/51 test PostgreSQL, smoke P1 và hai phiên Chrome. Xem [ca kiểm và kết quả P5](docs/traceability.md#kiem-thu-p5).

## Thanh toán và chốt ca (P6)

Trên volume P5 đã có tài khoản, chạy từ gốc repo. Hai migration chỉ thêm cột. Lệnh seed dùng lại tài khoản hiện có và bổ sung KM10. Với DB mới, làm bước cấp tài khoản P2 trước.

```bash
podman compose exec -T web python manage.py migrate --plan
podman compose exec -T web python manage.py migrate
podman compose exec -T web python manage.py seed_demo
podman compose restart web
podman compose exec -T web python manage.py check
podman compose exec -T web python manage.py makemigrations --check --dry-run
podman compose exec -T web python manage.py test apps.billing
podman compose exec -T web python manage.py test
python3 smoke.py
```

1. Phục vụ mở [MH10](http://localhost:8000/tables/), chọn **Yêu cầu thanh toán**. Xử lý các món Chờ, Đang làm hoặc Xong trước. Với order chưa từng có dòng, nhập lý do và đề nghị đóng ngay tại bàn.
2. Thu ngân mở [MH30](http://localhost:8000/billing/). Nếu mọi dòng đã hủy, hết hoặc miễn phí, đề nghị đóng không thu tại đây. Nếu có món Đã phục vụ, lập tạm tính. Khi khách gọi thêm, chọn **Quay lại phục vụ**.
3. Nhập KM10 cho nhóm từ 4 khách hoặc nhập mức giảm bằng đồng. Vượt 10% tiền món cần lý do và quản lý duyệt trên MH33 ở phiên đăng nhập riêng. Thu ngân có thể rút yêu cầu đang chờ. Sau khi thay đổi mức giảm, chia lại theo tổng mới. MH31 nhận số nhóm cho cả dòng hoặc `1:2,2:1` để giao hai phần cho nhóm 1 và một phần cho nhóm 2.
4. Thu một lần trên hóa đơn chung. Với tiền mặt, nhập số khách đưa. Với chuyển khoản, đối chiếu số thực nhận trước khi xác nhận. Khi kết hợp, tổng hai khoản phải khớp. Nếu mất phản hồi, xem lịch sử theo mã hóa đơn. Sau khi đóng, phục vụ báo đã dọn từng bàn để trả về Trống.
5. Mở bản in K80 từ hóa đơn để in tạm hoặc in lại. Trình duyệt mở hộp in sau khi thu. Chọn giấy 80 mm, tắt đầu và chân trang trình duyệt. Nếu máy in lỗi, mở lại bản sao trong lịch sử. Khi sai chứng từ, gửi lý do hủy, chờ quản lý quyết định rồi mở chứng từ thay thế từ bản đã hủy nếu cần.
6. Quản lý xem [thống kê theo kỳ](http://localhost:8000/billing/revenue/). Ở [MH34](http://localhost:8000/billing/shifts/), đối chiếu theo thu ngân, giờ bắt đầu tính vào ca và giờ kết thúc thuộc ca kế tiếp. Nhập quỹ đầu, tiền đếm và ghi chú bàn giao. Quản lý xác nhận và in lại biên bản đã khóa.

**Phạm vi demo.** VietQR được tạo cục bộ, mặc định dùng BIN giả. Hai biến tùy chọn trong `.env.example` cấu hình thông tin nhận. Khi đổi môi trường, tạo lại riêng web bằng `podman compose up -d --no-deps --force-recreate web`. Thu ngân xác nhận thủ công. Thông tin doanh nghiệp phục vụ XML demo và bản PDF qua hộp in. Phát hành hóa đơn điện tử và gửi email thật chưa tích hợp. Bộ mã hóa QR lấy từ ReportLab, có [giấy phép](apps/billing/vendor/LICENSE) và thông tin tác giả trong mã nguồn.

Ngày 09/12/2026, bộ hồi quy PostgreSQL đạt 67/67, hai phiên Chrome và smoke P1 đạt. Sau khi bổ sung tổng hủy trên MH34, chạy lại riêng P6 đạt 16/16. Xem [kết quả P6 và câu hỏi TV4](docs/traceability.md#kiem-thu-p6).

## Dựng và phục hồi môi trường nghiệm thu P7

Dùng một clone riêng và tên project Compose mới. Mỗi project có mạng, PostgreSQL và Redis riêng. Lệnh dưới đây dùng Bash, chạy từ gốc repo có bản P7. Cổng 18770 phải còn trống. Máy đã chạy lượt P7 ngày 09/12 đang dùng cổng này, chọn cổng trống khác cho lượt mới.

```bash
p7_clone=$(mktemp -d)
git clone --local --no-hardlinks . "$p7_clone/src"
cd "$p7_clone/src"
export COMPOSE_PROJECT_NAME="biap7$(date +%s)"
export WEB_PORT=18770
python3 init_env.py
python3 init_demo.py
podman compose build web reservations-clock
podman compose up -d db redis web
podman compose exec -T web python manage.py migrate --plan
podman compose exec -T web python manage.py migrate
podman compose exec -T web python manage.py seed_demo < .env.demo
podman compose up -d --no-deps reservations-clock
podman compose ps
podman compose exec -T web python manage.py migrate --check
podman compose exec -T web python manage.py makemigrations --check --dry-run
podman compose exec -T web python manage.py check
podman compose exec -T web python manage.py test
python3 smoke.py
```

Nếu clone đúng commit P6 `dc98fba`, phiên bản đó cố định cổng 8000. Trong **clone tạm**, trước khi chạy Compose, dùng `sed -i "s/127.0.0.1:8000:8000/127.0.0.1:${WEB_PORT}:8000/" compose.yaml` và `sed -i "s/127.0.0.1:8000/127.0.0.1:${WEB_PORT}/" smoke.py`. Đây là cách đã dùng cho lần dựng sạch. Với file Compose và smoke của P7, đặt cùng biến `WEB_PORT` cho cả hai lệnh.

Đăng nhập năm hồ sơ riêng tại `/login/` trên cổng vừa chọn. Làm theo [bảng ca và số tiền đối chứng](docs/traceability.md#kiem-thu-p7). Ghi mã order và hóa đơn của lượt mới. Chạy các nhánh hủy trên order riêng. Nạp bộ đo tải sau khi đã chốt và sao lưu kết quả ca.

### Thử khôi phục logic trên chính project P7

Từ thư mục clone, giữ nguyên `COMPOSE_PROJECT_NAME`. Tạo DB đích mới. Cả hai công cụ sao lưu và phục hồi đều chạy trong image PostgreSQL của project. Pipeline dưới đây dùng tư cách DB mặc định của `.env.example`, truyền bản sao trực tiếp và dừng khi có lỗi.

```bash
set -eo pipefail
p7_restore="p7_restore_$(date +%s)"
podman compose exec -T db createdb -U bia "$p7_restore"
podman compose exec -T db pg_dump -U bia -Fc bia |
  podman compose exec -T db pg_restore -U bia -d "$p7_restore" --exit-on-error --single-transaction
for p7_db in bia "$p7_restore"; do
  podman compose exec -T db psql -X -v ON_ERROR_STOP=1 -U bia -d "$p7_db" \
    -c 'SELECT trang_thai, count(*), sum(tong_tien) FROM hoa_don GROUP BY 1 ORDER BY 1' \
    -c 'SELECT so_hoa_don_da_thu, tien_mat_he_thong, tong_chuyen_khoan, chenh_lech FROM bien_ban_chot_ca ORDER BY ma_bien_ban'
done
```

Nếu `createdb` báo trùng tên, chọn tên mới và chạy lại. Khi dừng buổi thử, chạy `podman compose stop` **từ clone với đúng tên project** sau khi các phép đo và tác vụ sao lưu đã kết thúc. Giữ clone cùng file môi trường để mở lại bằng `podman compose up -d`. Xem [phép thử WAL, lịch 23:00 và giới hạn thiết bị](docs/p7/nghiem-thu.md).
