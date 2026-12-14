# FIX-01 · Quyền thu tiền và đối soát người thu lịch sử

Ngày 13/12/2026 · Mốc trước sửa `93e7bcf` · [B04 và D01](../findings.md) · [Quyết định của Khánh](../../decisions.md)

Căn cứ [báo cáo](../../../main-1.pdf) BR09/14, UC19 tr. 65–68, UC25 tr. 74–75, FR20 tr. 76–77, UC28 tr. 80–81, bảng 3.20–21, TC09-1 đến TC09-5 và TC14-1/2. Các ca tranh chấp mở rộng kiểm thử của báo cáo.

## Nguyên nhân và thay đổi

- D01. [pay](../../../apps/billing/services.py) kiểm quyền sớm nhưng bỏ qua dữ liệu trả về khi khóa nhân viên. Nhật ký THU_TIEN chỉ kiểm tài khoản hoạt động nên vai trò BEP vẫn lọt. Giữ thứ tự khóa hiện có, kiểm lại is_active và THU_NGAN trên hàng vừa khóa trước mọi ghi tiền, kể cả hóa đơn thay thế. [UC28](../../../apps/accounts/services.py) đã khóa cùng hàng đến khi commit.
- B04. [MH34](../../../apps/billing/views.py) và [shift](../../../apps/reports/services.py) cùng lọc theo vai trò hiện tại. Nay cùng dùng shift_cashiers, nhận cả người có hóa đơn từng thu (kể cả đã hủy) hoặc biên bản. Khóa tác nhân và người thu theo mã tăng dần bằng FOR NO KEY UPDATE, kiểm lại quyền rồi đọc chứng từ sau khi chờ. Chặn tự xác nhận và chốt kỳ trống theo D4 bổ sung. Không chuyển người thu, không cập nhật lại biên bản cũ.

## Đối chiếu PostgreSQL

[Test hồi quy](../../../apps/billing/test_fix01.py) dùng TransactionTestCase, hai PID khác nhau và pg_blocking_pids để xác nhận bên thứ hai đang chờ trước khi commit bên thứ nhất. Dữ liệu giả bàn B03, tổng 124.740 đ.

| Tình huống | Trước sửa, 6 test | Sau sửa |
|---|---|---|
| Đổi sang BEP trước | Thu thành công sai quyền | PermissionDenied cả khi gửi lại. Hóa đơn, order, bàn giữ nguyên, không có THU_TIEN |
| Thu trước đổi vai trò | shift báo NhanVien.DoesNotExist | Một THU_TIEN trước DOI_VAI_TRO, đóng order, bàn DANG_DON, chốt đủ 124.740 đ |
| Khóa tài khoản trước hoặc sau thu | Cả hai đạt nhờ kiểm trạng thái khi ghi nhật ký | Vẫn đạt, từ chối ngay trước ghi nếu đã khóa |
| Thu xong rồi đổi vai trò | MH34 thiếu người thu | Hai phiên Django Client kiểm MH30 gửi lặp, MH05 đổi vai trò, thu lại trả 403, MH34 xem và xác nhận hai lần chỉ có một biên bản và một CHOT_CA. So toàn bộ hàng hóa đơn không đổi |
| Hoàn khác ca | shift báo NhanVien.DoesNotExist | Hoàn 50.000 đ tiền mặt và 74.740 đ chuyển khoản đúng một lần. Một DUYET, hai biên bản, két khớp, hàng biên bản đầu không đổi. Từ chối ca chồng lấn |

Hai test bổ sung kiểm giao dịch đúng mốc giao ca, từ chối kỳ trống của người đã đổi vai trò và yêu cầu quản lý khác xác nhận khi người thu lên quản lý.

## Giới hạn

Kiểm HTTP bằng Django Client, chưa diễn trên thiết bị thật. Tranh chấp được điều phối theo hai thứ tự cụ thể, chưa đo độ trễ khi nhiều ca cùng chờ một quản lý. Nếu chỉ còn một quản lý và người đó đã thu ca cũ, cần quản lý khác để xác nhận theo quyết định trên.

## Kiểm chứng ngày 13/12/2026

Dùng tiền tố `podman compose exec -T web python manage.py` với DB PostgreSQL test riêng. Không có test bỏ qua.

| Lệnh sau tiền tố | Kết quả |
|---|---|
| `test --keepdb apps.billing.test_fix01` | Trước sửa 2 đạt, 2 thất bại, 2 lỗi trong 8,087 giây. Sau sửa 8/8 trong 11,496 giây |
| `test --keepdb` | 120/120 trong 68,676 giây |
| `check` | 0 lỗi |
| `makemigrations --check --dry-run` | Không có thay đổi |

Đã kiểm tra `git diff --check` và khoảng trắng trong file mới. Đã dừng web, redis, db và giữ volume.
