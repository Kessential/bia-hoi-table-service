# Hệ thống quản lý phục vụ bàn

Ứng dụng mô phỏng một ca phục vụ tại nhà hàng, từ đặt bàn, gọi món và xử lý tại bếp đến thanh toán, dọn bàn và chốt ca. Django phục vụ giao diện web, PostgreSQL lưu dữ liệu và Django Channels dùng Redis để cập nhật trạng thái giữa các vai trò.

## Chạy lần đầu

Chuẩn bị Git, Python 3, Podman và một Compose provider hỗ trợ lệnh `podman compose`. Các lệnh dưới đây dùng Bash trên Linux, chạy bằng tài khoản người dùng thường từ thư mục chứa [compose.yaml](compose.yaml). Lần dựng đầu cần Internet để tải image và các gói Python. Môi trường đã kiểm tra là Fedora 45 với Podman 6.2.1 và podman-compose 1.6.0. Trên Fedora có thể cài công cụ bằng `sudo dnf install git python3 podman podman-compose`.

Sau khi clone repository, mở terminal ở thư mục dự án. Web dùng cổng 8000 trên máy chạy Podman. Nếu cổng này đang bận, chạy `export WEB_PORT=18770` (thay 18770 bằng một cổng trống) trong terminal đó trước khi chạy các lệnh dưới đây. Giữ cùng giá trị khi chạy Compose và `smoke.py`.

Chạy lần lượt các lệnh sau.

```bash
podman compose version
test -f .env || python3 init_env.py
test -f .env.demo || python3 init_demo.py
podman compose build web reservations-clock
podman compose up -d db redis web
podman compose exec -T web python manage.py migrate
podman compose exec -T web python manage.py seed_demo --scenario < .env.demo
podman compose up -d reservations-clock
podman compose ps
python3 smoke.py
```

Với cổng mặc định, mở [trang đăng nhập](http://localhost:8000/login/). [Trang kiểm tra dịch vụ](http://localhost:8000/) trả HTTP 200 khi web kết nối được cả PostgreSQL và Redis. Nếu đã đặt `WEB_PORT`, thay 8000 trong hai địa chỉ bằng cổng đã chọn.

`.env` chứa cấu hình và bí mật riêng của môi trường. `.env.demo` chứa mật khẩu ban đầu của năm tài khoản giả. Hai file được tạo trên từng máy và được Git bỏ qua. Giữ chúng cùng checkout để dùng lại dữ liệu. Nếu đã đổi mật khẩu qua giao diện, dùng mật khẩu mới khi đăng nhập.

## Ca phục vụ mẫu cho nhóm kiểm tra

Trên máy đã cài, chạy `podman compose exec -T web python manage.py seed_demo --scenario < .env.demo` để bổ sung **Khu demo** một lần. Với bản cài mới, khối lệnh trên đã thực hiện bước này. Chạy lại giữ tiến độ thao tác của nhóm. Các bàn A/B vẫn dùng được cho kịch bản tự diễn từ đầu.

| Vai trò | Dữ liệu để kiểm tra ngay |
|---|---|
| Lễ tân | Phiếu D06 lúc 20:00 ngày nạp và D07 cùng giờ ngày kế tiếp. Chọn đúng ngày trên lịch. |
| Bếp và phục vụ | D01 có món Chờ, Đang làm và Xong để thử bắt đầu, hoàn tất và giao món. |
| Thu ngân | D02 sẵn sàng thu, D03 có tạm tính chờ duyệt giảm giá, D04 có hóa đơn đã thu kết hợp. |
| Quản lý | D03 có yêu cầu chờ duyệt. Ngày nạp có doanh thu D04, biên bản chốt ca và khoản thất thu D05 đã duyệt. |

## Tài khoản và màn hình

Để diễn nhiều vai trò đồng thời, mở năm hồ sơ trình duyệt riêng. Các tab trong cùng hồ sơ dùng chung phiên đăng nhập.

| Vai trò | Tài khoản | Công việc trong demo |
|---|---|---|
| Lễ tân | `le_tan` | Đặt bàn và check-in |
| Phục vụ | `phuc_vu` | Mở bàn, gọi và giao món, chuyển/gộp bàn, yêu cầu thanh toán, báo đã dọn |
| Bếp | `bep` | Nhận món, bắt đầu làm, báo hết, hoàn tất |
| Thu ngân | `thu_ngan` | Lập tạm tính, chia hóa đơn, thu tiền, in và đối soát |
| Quản lý | `quan_ly` | Duyệt ngoại lệ, xem doanh thu, chốt ca và quản trị danh mục, bàn, nhân viên |

## Diễn thử một ca P7

1. **Đặt và mở bàn.** Lễ tân chọn **Đặt bàn mới**, nhập thông tin khách giả và chọn bàn đủ chỗ. Để check-in ngay, chọn giờ hẹn sắp tới trong vòng 30 phút và trong giờ mở cửa 10:00–22:30. Lưu phiếu, chọn **Check-in** và nhập lại số điện thoại. Phục vụ chọn đúng bàn trên MH10, kiểm tra số khách rồi **Mở bàn**.
2. **Gửi bếp.** Trên MH11, gọi ba phần Đậu chiên và một phần Gà rang. Khi món còn Chờ, thử **Yêu cầu thanh toán** để kiểm tra BR13 hiển thị các món đang chặn. Bếp bắt đầu làm Đậu chiên và báo hết Gà rang kèm lý do. Phục vụ kiểm tra Gà rang chuyển sang Hết món.
3. **Hủy món trên MH21.** Phục vụ chọn **Hủy hoặc đổi món** tại dòng Đậu chiên đang làm, chọn **Hủy món**, nhập lý do và **Gửi quản lý duyệt**. MH21 hủy cả dòng, nên yêu cầu trong ví dụ là ba phần Đậu chiên. Quản lý mở **Duyệt món**, nhập lý do và thử **Từ chối**. Dòng vẫn Đang làm. Phục vụ gửi yêu cầu mới, quản lý chọn **Duyệt hủy**, cả ba phần chuyển sang Đã hủy. Để có món tính tiền, gọi thêm một phần Rau xào, cho bếp bắt đầu rồi **Hoàn tất**. Phục vụ **Xác nhận đã giao**.
4. **Chuyển và gộp bàn.** Mở thêm một bàn có khách. Từ bàn chính, chọn **Chuyển bàn** và kiểm tra bàn đang có khách nằm trong danh sách không chuyển được. Chọn một bàn Trống đủ chỗ và xác nhận. Tại bàn đích, chọn **Gộp bàn**, thêm bàn phụ đã mở rồi kiểm tra tổng khách. Sau khi gộp, thẻ bàn phụ dẫn về bàn chính.
5. **Chia và thu tiền.** Phục vụ yêu cầu thanh toán. Thu ngân vào MH30, chọn bàn và **Lập tạm tính**. Với một Rau xào giá 35.000 đồng, tổng gồm phí và VAT là 39.690 đồng. Thử **Chia đều** cho bốn người trên MH31 và kiểm tra tổng các phần. Nhập giảm 5.000 đồng kèm lý do. Mức này vượt 10% tiền món, cần quản lý duyệt trên MH33. Kiểm tra tổng mới 34.290 đồng và chia lại nếu khách cần. Chọn **Kết hợp**, nhập 20.000 đồng tiền mặt, đối chiếu 14.290 đồng chuyển khoản demo rồi thu một lần.
6. **In và dọn bàn.** Kiểm tra hóa đơn K80 và hai khoản thu. Khi in lại, bản in có nhãn **BẢN SAO**. Với máy in tương thích, chọn khổ 80 mm và tắt đầu/chân trang của trình duyệt. Phục vụ chọn **Báo đã dọn xong** cho từng bàn Đang dọn, kể cả bàn nguồn sau khi chuyển.
7. **Diễn nhánh ngoại lệ trên order riêng.** Với bàn mở nhầm chưa gọi món, phục vụ nhập lý do đóng order rỗng, quản lý duyệt đóng không thu. Với một hóa đơn thử khác đã thu, thu ngân nhập lý do và chọn **Đề nghị hủy hóa đơn**. Sau khi quản lý xác nhận hủy trên MH33, thu ngân mở hóa đơn **Đã hủy** trong lịch sử rồi chọn **Mở chứng từ thay thế**. Lần đầu, hệ thống tạo bản tạm tính. Các lần sau mở lại cùng chứng từ. Đối chiếu số hóa đơn gốc và trạng thái Tạm tính của chứng từ mới.
8. **Đối soát và chốt ca.** Quản lý kiểm tra doanh thu theo kỳ. Trên MH34 chọn thu ngân, nhập thời gian bắt đầu và thời gian kết thúc sau giao dịch cuối (kể cả lần duyệt hủy). Nhập quỹ đầu ca, tiền mặt thực đếm rồi **Tính đối soát**. Kiểm tra tổng tiền mặt, chuyển khoản, hóa đơn hủy và chênh lệch. Quản lý xác nhận chốt ca, mở biên bản đã khóa để in.

VietQR mặc định dùng tài khoản demo và thu ngân xác nhận thủ công. XML là chứng từ minh họa. Xem [biên bản nghiệm thu](docs/p7/nghiem-thu.md) về phạm vi kiểm tra thiết bị, [ma trận truy vết](docs/traceability.md) về ca kiểm thử và [PLAN.md](PLAN.md) về tiến độ.

## Kiểm tra, dừng và chạy lại

```bash
podman compose exec -T web python manage.py check
podman compose exec -T web python manage.py makemigrations --check --dry-run
podman compose exec -T web python manage.py test
python3 smoke.py
```

Django tạo cơ sở dữ liệu PostgreSQL riêng cho bộ test. Smoke test kiểm tra kết nối dịch vụ và đối chiếu Bootstrap qua HTTP với file tĩnh trong checkout.

Dừng bằng `podman compose stop`. Để chạy lại, dùng `podman compose up -d` trong cùng thư mục với cùng tên project và cấu hình cổng. Web có thể cần vài giây để nhận kết nối sau khi Compose báo đã khởi động. Chạy `python3 smoke.py` trước khi đăng nhập. Nếu kết nối bị ngắt ngay sau lúc khởi động, đợi vài giây rồi thử lại. Volume PostgreSQL giữ dữ liệu giữa các lần chạy. Lệnh `down -v` xóa volume.

## Cập nhật và xử lý sự cố

- Sau khi cập nhật checkout, chạy lại lệnh build cho web và worker, khởi động các dịch vụ và áp dụng migration như phần chạy lần đầu. Khi chỉ sửa Python trong thư mục được mount, dùng `podman compose restart web` để Daphne nạp lại. Worker lấy mã từ image.
- Nếu trang trả 503 hoặc không kết nối được, chạy `podman compose ps` và `podman compose logs --tail=60 web db redis`. Đợi DB và Redis báo healthy rồi thử lại. Khi dùng lại volume cũ, cần giữ thông tin đăng nhập DB đã cấp.
- Nếu Podman báo lỗi `newuidmap`, thử lại trong terminal đăng nhập người dùng và kiểm tra ánh xạ tài khoản trong `/etc/subuid`, `/etc/subgid` với quản trị viên.
- Để dùng máy in bếp dự phòng, đặt `KITCHEN_PRINTER_URI` trong `.env` thành URI của hàng đợi IPP/IPPS nhận `text/plain` UTF-8. Sau khi đổi cấu hình, chạy `podman compose up -d --no-deps --force-recreate web`. Nếu mất phản hồi khi gửi phiếu, đối chiếu mã lượt trong hàng đợi trước khi gửi lại.

## Môi trường nghiệm thu riêng

Để diễn lại trên DB mới, mở Bash tại gốc repo, tạo checkout riêng từ commit hiện tại và chọn một cổng trống:

```bash
p7_clone=$(mktemp -d)
git clone --local --no-hardlinks . "$p7_clone/src"
cd "$p7_clone/src"
export COMPOSE_PROJECT_NAME="biap7$(date +%s)"
export WEB_PORT=18770
```

Trong cùng terminal, làm tiếp phần **Chạy lần đầu**. Ghi lại thư mục clone, tên project và cổng để quay lại đúng môi trường khi kiểm tra hoặc dừng. Sử dụng dữ liệu giả riêng cho các nhánh hủy và đối chiếu theo [kịch bản P7](docs/traceability.md#kiem-thu-p7).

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
