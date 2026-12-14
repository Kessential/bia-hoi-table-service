# FIX-02 · Thanh toán, thất thu và đối soát

Ngày 13/12/2026 trên main tại `93e7bcf`, gồm các thay đổi [FIX-01](FIX-01.md) chưa commit. Căn cứ [kế hoạch sửa](../remediation-plan.md), [UR04-3](../UR04-3.md), [UR05](../UR05.md), [UR08](../UR08.md), [UR10](../UR10.md) và [quyết định của Khánh](../../decisions.md). Giữ D1–D6. Đặc tả trong [báo cáo](../../../main-1.pdf), UC06 4b, UC19 7c, bảng 4.4 và 4.6.

## Bằng chứng hồi quy

Ba nhánh chạy test trước sửa trên PostgreSQL riêng. Các ca dùng dữ liệu giả.

### C01 · UC06, UC19, FR17, BR14

Trước sửa, 3/4 ca đầu đạt. Khi Bỏ về được duyệt trước, order đã đóng với thất thu 453.600 đ nhưng MIEN_PHI vẫn CHO_DUYET. [Test vòng đời](../../../apps/billing/test_fix02_c01.py) đối chiếu danh sách của queue_orders và payment_blockers.

Khi mở rộng lên sáu test trước sửa, ba đạt, hai thất bại và một lỗi. Sau sửa đạt 6/6. Hai kết nối được kiểm bằng pg_blocking_pids theo cả hai thứ tự.

- Bỏ về giữ khóa trước, ghi thất thu 453.600 đ. Mỗi MIEN_PHI chờ chuyển DA_HUY, có người duyệt, thời điểm, lý do gắn mã Bỏ về và một HUY. Gửi lại không nhân đôi DUYET hay HUY. Kiểm cả hai dòng đang chờ và lý do quản lý dài 255 ký tự.
- Miễn phí giữ khóa trước, chặn duyệt Bỏ về với tạm tính cũ. Lập lại còn 226.800 đ, áp giảm mới 5.000 đ rồi duyệt đề nghị mới ghi thất thu 221.400 đ. Miễn hết đi theo R5, không ghi thất thu. Từ chối Bỏ về hoặc quay lại phục vụ giữ yêu cầu miễn phí.
- Gây lỗi DUYET sau khi HUY đã ghi vào DB. Giao dịch hoàn tác cả nhật ký, trạng thái yêu cầu, tạm tính và bàn, không phát sự kiện. Thử lại thành công. Chỉ xử lý giao dịch mới, chưa sửa hồi tố dữ liệu đã đóng.

### C02 · BR07, BR10, TC07-1

Trước sửa, ba dòng 5.011, 1.001 và 93.990 đ với phí 5.000 đ, giảm 105.001 đ cho ra 1, −1, 1 đ. Sau sửa được 0, 0, 1 đ. Nếu giảm phân bổ vượt tiền món cộng phí của một phần, split_items chia lại cột giảm theo tiền món cộng phí đã làm tròn. Vì tổng giảm không vượt tổng trọng số nguyên, chênh lệch giữa hai mốc cộng dồn làm tròn không vượt trọng số của phần đó. Giữ một hóa đơn theo D2.

[Test tiền](../../../apps/billing/test_fix02_money.py) kiểm 48 tổ hợp gồm sáu hoán vị, hai hoặc ba nhóm, giảm 0, 104.995, 105.001 và 105.002 đ. Kiểm từng cột tiền món, phí, giảm, VAT, tổng, cả khi phải thu 0 đ. Ca ba phần chạy ở service, MH31 chuẩn hiển thị hai phần.

### B06 · FR20, TC09-5, BR14

Trước sửa, cả hai ca POST MH34 đều lỗi PostgreSQL numeric field overflow ở ±1.000.000.000.000 đ. Sau sửa, vẫn xem trước được. Xác nhận vượt miền trả form HTTP 200 kèm lỗi, không tạo biên bản, liên kết hoàn hay CHOT_CA. Đúng ±999.999.999.999 đ có giải trình thì lưu được. Kiểm cả tiền mặt đã thu và hoàn khác ca.

### D02 · UC19, UC22, UC24

Trước sửa, [hai test](../../../apps/billing/test_fix02_realtime.py) đều thất bại vì thiếu refresh sau bỏ giảm và thiếu hướng dẫn mở lại form. Sau sửa, hai Django Client cùng tài khoản thu ngân, một WebsocketCommunicator và Redis kiểm tổng 50.220 → 56.700 đ. Rollback không phát, commit phát một refresh qua notify và transaction.on_commit. Hai phiên đọc lại cùng tổng.

Chiều duyệt giảm 56.700 → 50.220 đ trả HTTP 409 hai lần khi gửi tổng cũ. MH30 khóa nút thu và có liên kết GET mở lại hóa đơn. Thiếu 1 đ vẫn bị chặn. Thu kết hợp 20.000 đ tiền mặt và 30.220 đ chuyển khoản từ hai phiên chỉ ghi một THU_TIEN. Node chạy billing-live.js với DOM và WebSocket giả lập, phiên chưa sửa tự tải lại, phiên đã nhập giữ nháp và hiện liên kết đối chiếu. Chưa kiểm hai trình duyệt thật.

## Tích hợp

MH31 → MH30 → MH34 kiểm bỏ giảm từ tổng 1 đ về 113.402 đ, phân bổ lại, thu kết hợp và chốt ca lặp. Một hóa đơn, một THU_TIEN, một CHOT_CA, không còn giảm và két khớp. Lượt đầu chạy cùng 8 test FIX-01 đạt 12/12.

## Chạy lại trên PostgreSQL và Redis

Dùng tiền tố `podman compose exec -T web python manage.py`. Lượt mục tiêu chạy qua call_command trên DB test riêng, tương đương lệnh test dưới đây.

| Lệnh sau tiền tố | Kết quả |
|---|---|
| `test --keepdb apps.billing.test_fix01 apps.billing.test_fix02_money apps.billing.test_fix02_c01 apps.billing.test_fix02_realtime` | 20/20 trong 22,216 giây, gồm 8 FIX-01 và 12 FIX-02 |
| `check` | Không có lỗi |
| `makemigrations --check --dry-run` | Không thay đổi |
| `test --keepdb` | Bản cuối đạt 132/132 trong 75,525 giây |

Lượt toàn bộ khởi chạy trước khi tích hợp C01 có 131 test, một thất bại và một lỗi ở hai ca Bỏ về trước. Lượt cuối đã nạp đủ sáu ca C01. Đã kiểm git diff --check, git diff --cached --check, khoảng trắng file mới và liên kết. Đã dừng web, redis, db, giữ volume và DB test.
