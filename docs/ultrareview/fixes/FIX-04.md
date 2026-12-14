# FIX-04 · Phiên, nháp và giao diện khi phục vụ

Ngày 13/12/2026, main tại `93e7bcf` cùng [FIX-01](FIX-01.md), [FIX-02](FIX-02.md), [FIX-03](FIX-03.md) chưa commit. Đã kiểm kỹ thuật bảy mã theo [kế hoạch sửa](../remediation-plan.md). Chờ nhóm nghiệm thu thiết bị và lựa chọn kích thước.

## Phiên và nháp

Căn cứ [báo cáo nhóm](../../../main-1.pdf), bảng 1.25 NFR07, UC02 1a và 1b tr. 43, [UR05-2](../UR05-2.md), [UR06](../UR06.md) và [UR08](../UR08.md).

- **D03.** Trước sửa, lọc MH06 hoặc mở lịch sử thu ở phút 25 vẫn bị đưa về đăng nhập ở phút 31. [Middleware](../../../apps/accounts/middleware.py) thay các lần gán `session.modified` rải rác trong accounts, orders, reservations và kitchen. Điều hướng có kích hoạt người dùng được tính riêng. Loại fragment, choices, prefetch và fetch nền. Với trình khách thiếu Fetch Metadata, coi yêu cầu trực tiếp không có Referer, Origin và X-Requested-With là thao tác. Đây là cách suy đoán cho trình khách cũ.
- [workspace.js](../../../static/workspace.js) dùng POST `/activity/` có CSRF cho pointerdown, keydown và input tin cậy, không gửi nội dung nhập. Không gửi định kỳ hay bù khi online. Giới hạn một lần mỗi 10 giây trên trang. Mốc nhàn tính từ lần máy chủ nhận hoạt động, có thể sớm gần 10 giây so với phím cuối trong một đợt nhập. Chỉ cập nhật hạn phiên còn sống, giữ dữ liệu phiên của tab khác.
- [Kiểm thử phiên](../../../apps/accounts/test_fix04.py) dùng đồng hồ giả. MH01, MH06 và lịch sử thu còn phiên ở phút 31 sau thao tác phút 25. Hai phiên cùng tài khoản hết hạn độc lập. Socket thật qua ASGI nhận heartbeat ở phút 25 và giây 1799, đóng 4403 tại giây 1800. Kiểm thêm sai quyền, CSRF, fragment và điều hướng tự động. Chrome xác nhận hạn cookie tăng khi lọc MH06 và nhấn Tab ở lịch sử thu. Thăm dò khi nhàn và sự kiện input do JS tạo không phát POST hoạt động. Không chờ 30 phút thực trên Chrome.
- **D06.** Trước sửa MH11 đăng xuất ngay. [Form chung](../../../templates/work_nav.html) kiểm nháp và lượt đang chờ theo tiền tố của nhân viên phục vụ trên thiết bị. Chrome thêm một món, hủy xác nhận ở MH11, số lượng vẫn là 1. Sang MH10 xác nhận đăng xuất, đăng nhập lại cùng người và mở D01 vẫn thấy 1 phần. Phiên phục vụ thứ hai đăng xuất độc lập. Nháp dùng localStorage như trước, không đồng bộ giữa thiết bị. Cần JavaScript cho bước hỏi lại.
- **D05.** Trước sửa, nháp D22 bị ẩn chặn cả sơ đồ. [MH10](../../../templates/floor.html) cập nhật fragment, giữ trường nhập khi cùng thao tác và phiếu, duy trì focus và trạng thái mở. Nếu ngữ cảnh đổi, nội dung cũ hiện riêng để xem, không gửi cho order hay phiếu mới. Hủy yêu cầu dở khi offline và khóa ghi tới khi đọc lại thành công. Nháp MH10 chỉ tồn tại trong trang, tải lại toàn trang sẽ mất.
- Chrome mở hai phiên độc lập. Nhập 2 khách ở D22, chọn D01, ngắt mạng phía phục vụ, bếp hoàn tất Gà rang. Khi nối lại, D01 từ 2 lên 3 món chờ giao và D22 vẫn có 2 khách. Lặp khi online với hai phiên phục vụ, một phiên giao món, phiên kia thấy D01 từ 3 xuống 2 và giữ 3 khách D22. Nhập 0 khách bị chặn và focus về trường lỗi. Thử thêm bằng fragment giả với HTTP 503, đổi phiếu, đổi order, rút bàn, giữ con trỏ và nháp cũ.

## Bếp và khả năng tiếp cận

- **C07 · UC12 bước 3 tr. 59, hình 3.27.** [MH20](../../../templates/board_kitchen.html) hiện mã dòng và giờ gửi ở cả ba cột, giữ giờ xong. [Test](../../../apps/kitchen/test_fix04.py) kiểm ba trạng thái trên trang và fragment, cả sáu tổ hợp từng thất bại. [Chrome 768 × 900](../evidence/FIX-04/MH20-D01.png) phân biệt hai lượt Rau xào D01, dòng #3 lúc 10:39 và #32 lúc 10:40.
- **E01 · NFR08, bảng 1.25 và TC-NFR08 bảng 4.5.** [PRODUCT.md](../../../PRODUCT.md) ghi 36/40 px ngày 11/12. Bản thử ưu tiên 44 × 44 px theo đặc tả trên cả năm khổ, giữ bố cục, kiểu nút và nhãn hiện có. Chưa thay quyết định trong PRODUCT.md. Ở 1024 × 768, Mở bàn cao 36 → 44 px, Gửi bếp 40 → 44 px, tăng giảm 36 × 36 → 44 × 44 px. Mở bàn đo được 194 × 44 px. Giữ nguyên chiều rộng thời gian trên lịch MH01.
- **E02.** [Màu trạng thái](../../../static/service.css) Chờ thanh toán 13 px chuyển từ #CC5F27 sang #C2541A. Tỷ lệ chữ trắng từ 4,012 lên 4,588. Khi hover còn 4,528. Nền có món chờ giao đạt 4,842 và 4,747 khi hover, huy hiệu đỏ đạt 4,829 và 4,757. Tính theo độ chói sRGB từ màu Chrome, làm tròn kênh màu sau brightness(0.97) cho cả nền và chữ. Ngưỡng chữ thường 4,5:1. Đã xem lại cảnh báo ở biểu đồ MH06, giá trị nằm trên nền trắng phía trên cột.
- **E04.** Ở 375 px, [MH03](../../../templates/admin_menu.html) chỉ cách tới cột Thao tác, [MH05](../../../templates/admin_staff.html) hướng dẫn chọn họ tên để sửa và cuộn xem Trạng thái. [Chỉ dẫn](../../../static/screens/admin.js) ẩn khi bảng vừa khung. Tab từ ô tìm tới vùng cuộn, ArrowRight dịch 40 px, vuốt trái qua Chrome DevTools Protocol dịch 451/259 px, Tab tới Sửa hoặc liên kết họ tên. Ở 1440 px chỉ dẫn ẩn. Kiểm thêm MH21 bằng Enter, focus trong modal, Escape trả focus về nút mở.

## So sánh Chrome trước và sau

Google Chrome 159.0.8154.58 headless qua Playwright với hasTouch, dữ liệu giả seed_demo --scenario và thêm một lượt Rau xào D01. Từng ảnh ghép giữ nguyên kích thước, trước bên trái, sau bên phải. Đồng hồ, thời gian chờ và số lượng nháp MH11 tăng theo lượt chụp. Không lưu thông tin xác thực.

| Màn hình | 375×844 | 390×844 | 768×900 | 1024×768 | 1440×900 |
|---|---|---|---|---|---|
| Lễ tân · MH01 | [375](../evidence/FIX-04/reservations375.webp) | [390](../evidence/FIX-04/reservations390.webp) | [768](../evidence/FIX-04/reservations768.webp) | [1024](../evidence/FIX-04/reservations1024.webp) | [1440](../evidence/FIX-04/reservations1440.webp) |
| Phục vụ · MH10 | [375](../evidence/FIX-04/floor375.webp) | [390](../evidence/FIX-04/floor390.webp) | [768](../evidence/FIX-04/floor768.webp) | [1024](../evidence/FIX-04/floor1024.webp) | [1440](../evidence/FIX-04/floor1440.webp) |
| Phục vụ · MH11 | [375](../evidence/FIX-04/menu11375.webp) | [390](../evidence/FIX-04/menu11390.webp) | [768](../evidence/FIX-04/menu11768.webp) | [1024](../evidence/FIX-04/menu111024.webp) | [1440](../evidence/FIX-04/menu111440.webp) |
| Bếp · MH20 | [375](../evidence/FIX-04/kitchen375.webp) | [390](../evidence/FIX-04/kitchen390.webp) | [768](../evidence/FIX-04/kitchen768.webp) | [1024](../evidence/FIX-04/kitchen1024.webp) | [1440](../evidence/FIX-04/kitchen1440.webp) |
| Thu ngân · Thanh toán | [375](../evidence/FIX-04/billing375.webp) | [390](../evidence/FIX-04/billing390.webp) | [768](../evidence/FIX-04/billing768.webp) | [1024](../evidence/FIX-04/billing1024.webp) | [1440](../evidence/FIX-04/billing1440.webp) |
| Quản lý · MH03 | [375](../evidence/FIX-04/menu375.webp) | [390](../evidence/FIX-04/menu390.webp) | [768](../evidence/FIX-04/menu768.webp) | [1024](../evidence/FIX-04/menu1024.webp) | [1440](../evidence/FIX-04/menu1440.webp) |
| Quản lý · MH05 | [375](../evidence/FIX-04/staff375.webp) | [390](../evidence/FIX-04/staff390.webp) | [768](../evidence/FIX-04/staff768.webp) | [1024](../evidence/FIX-04/staff1024.webp) | [1440](../evidence/FIX-04/staff1440.webp) |

Rà theo impeccable ở chế độ Operate và [UR07](../UR07.md). Quét thêm vùng chạm, màu và độ rộng trang trên tổng cộng 15 URL × 5 khổ, gồm cả tạo phiếu, giao món, lịch sử bếp, lịch sử thu, đối soát, quản lý bàn, báo cáo và duyệt món. Đo label của radio/checkbox và vùng ::after phủ thẻ của liên kết MH01. Không phát hiện tràn ngang toàn trang hay vùng bấm dưới 44 px trong mẫu đo. Bảng và lịch vẫn cuộn nội bộ. Chưa kiểm mọi tổ hợp dữ liệu và trạng thái.

## Kiểm tra và bàn giao

Podman Compose riêng trên loopback cổng 18984 với bản sao source, PostgreSQL 17 và Redis. Không dùng DB đang chạy của nhóm. Các lệnh Python dưới đây chạy trong container web.

```sh
python manage.py test --keepdb apps.accounts.test_fix04 apps.kitchen.test_fix04
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py migrate --check
python manage.py test --keepdb
```

- Trước sửa, 5 test đầu của accounts và 6 tổ hợp của kitchen thất bại. Sau tích hợp lần đầu đạt 156/156. Khi bổ sung ca socket, Channels đóng kết nối chung của TestCase. Tách ca này sang TransactionTestCase. Bản cuối đạt 8/8 mục tiêu và 158/158 toàn bộ trong 85,131 giây. Các kiểm tra Django đạt, không đổi schema.
- Từ gốc repo, `node --check static/workspace.js`, `node --check static/screens/admin.js`, `git diff --check` và `git diff --cached --check` đạt. Đã khởi động lại web thử sau khi thay tệp tĩnh để WhiteNoise đọc đúng phiên bản.
- TV5 và nhóm cần thử trên tablet ngang 8–11 inch, kiểm vùng bấm thực tế, độ dễ đọc và khả năng gọi món, thanh toán sau tối đa 30 phút hướng dẫn. Xác nhận lựa chọn 44 px trước khi cập nhật PRODUCT.md. Chưa nghiệm thu NFR08 trên thiết bị vật lý.
