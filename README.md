# bia-hoi-table-service

## Chạy P1 trên Fedora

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

Dừng bằng `podman compose stop`. Giữ nguyên tên dự án Compose để dùng lại volume pgdata. Chưa chạy migrate cho đến khi P2 cấu hình AUTH_USER_MODEL.

## Xử lý lỗi

- Nếu newuidmap báo Operation not permitted, kiểm tra `grep NoNewPrivs /proc/self/status`. Dùng terminal đăng nhập Fedora thông thường rồi thử lại podman info. Nếu vẫn lỗi, kiểm tra ánh xạ trong /etc/subuid và /etc/subgid với quản trị viên.
- Nếu HTTP 503 hoặc chưa mở được trang, xem `podman compose ps` và `podman compose logs --tail=60 web db redis`. Đợi healthcheck rồi tải lại. Thay .env không đổi mật khẩu DB đã khởi tạo. Giữ bí mật cũ và không xóa volume.
- Sau khi sửa source mount, khởi động lại web. Khi đổi phụ thuộc hoặc manage.py, build lại image. Không chia sẻ .env hoặc đầu ra compose config.

## Phiên bản

Đã chạy trong container với Python 3.13.18, Django 5.2.20, PostgreSQL 17.12, Redis 7.4.12, psycopg 3.3.10, Channels 4.3.2, channels-redis 4.3.0, Daphne 4.2.3, bcrypt 5.1.0 và WhiteNoise 6.12.0.

Image mục tiêu python:3.13-slim, postgres:17 và redis:7.4 dùng tag có thể cập nhật bản vá. Xem requirements.txt để biết toàn bộ phiên bản Python đã khóa từ requirements.in. Bootstrap 5.3.8 kèm giấy phép trong static/. Xem [nhật ký P1](PLAN.md) để phân biệt kết quả chạy trực tiếp với kiểm tra container.
