# FIX-03 · Đặt bàn, định danh và gửi lại thao tác

Ngày 13/12/2026 trên main tại `93e7bcf`, gồm [FIX-01](FIX-01.md) và [FIX-02](FIX-02.md) chưa commit. Theo [kế hoạch sửa](../remediation-plan.md), [sổ phát hiện](../findings.md), [báo cáo nhóm](../../../main-1.pdf) và [D1, D3, D5](../../decisions.md). Kết quả kỹ thuật, chờ nhóm nghiệm thu.

## Tái hiện trước sửa và kiểm chứng sau sửa

| Mã và căn cứ | Trước sửa | Sau sửa |
|---|---|---|
| B01 · UC17 tr.78, UC27, BR02–03 | Hai PID PostgreSQL cùng check-in 4 khách và giảm xuống 2 chỗ thành công. Có trường hợp phiếu đã dùng vẫn chặn sửa. | `pending_reservations` dùng chung khi giữ bàn và sửa sức chứa dưới khóa bàn. Chỉ check-in thành công. Thử trước, đúng, sau giờ hẹn, mốc +15 phút, khách chờ, phiếu hủy, đã dùng và mở UC04. |
| B02 · UC28 2a tr.81 | Hai form hợp lệ trước ghi tạo hoặc đổi tên khác hoa thường đều commit. ORM cũng lọt. | Một lượt ghi, một lỗi tên trùng, một nhật ký tương ứng. ORM bị chặn. |
| B03 · UC26 3a tr.79 | Tạo, đổi tên hoặc chuyển hai món vào cùng danh mục đều ghi được tên trùng. | Mỗi cặp tranh chấp chỉ ghi một lượt. Kiểm cả dấu tiếng Việt, tab và khoảng trắng. Giữ hai món cùng tên khác danh mục. |
| B05 · UC29 tr.81 | MH06 cộng thành 6 phần. | Top 10 tách hai mã thành 4 và 2 phần, hiện mã cạnh tên, doanh thu khớp hóa đơn. |
| C03 · UC06 5a tr.57, UC13 tr.61, UC08 3a4 tr.64, bảng 3.19 tr.144–145 | Lặp lệnh bắt đầu làm qua URL cũ trả 409 sau gộp. | Trả 200, cùng thời điểm và một tác vụ. Đổi người, order hoặc nội dung bị từ chối. Hoàn tất trên bàn chính, kiểm MH22 duyệt và MH21 thay thế, gửi lại nhận liên kết hiện tại. |
| C04 · UC17 3a | Mất 20 giây khi xếp lại, POST trả 200 thay vì 302. Lượt bổ sung còn mất phần lẻ giây. | MH02 nhập đến giây, giữ 19:00:20 và cả 19:00:20.123456 của khách đang chờ. Từ chối đổi sang 19:00:21. |
| C05 · UC15 4b tr.46 | Gợi ý bàn cho giờ đã qua. | HTML và nút làm mới báo quá khứ, JSON trả 400. Khách đã trình diện được xếp lại đúng giờ gốc. |
| C06 · UC05 tr.53–54 | Fragment thiếu giá, JS tra theo tên. [UR07](../UR07.md) ghi lệch 10.000 đ. | Dùng mã dòng, số lượng và giá đã chụp. Hai Django Client đổi giá danh mục sau gửi vẫn tính 10.000 rồi 50.000 đ. |

Ba agent chạy test trước sửa. [B02/B03](../../../apps/accounts/test_fix03.py) thất bại 7/7, [B01/C04/C05](../../../apps/reservations/test_fix03.py) có 10 lần thất bại tính cả subTest và một lỗi trong 6 test đầu, [B05/C03/C06](../../../apps/orders/test_fix03.py) thất bại 3/3. Bổ sung [kiểm tra duyệt và làm lại sau gộp](../../../apps/tables/tests.py).

Trên DB nâng cấp, mở cùng MH11 ở hai hồ sơ Chrome headless riêng, 1440 × 900 và 768 × 900. Phiên A gửi một phần mã 1, phiên B gửi một phần mã 4 cùng tên khác danh mục. Cả hai hiển thị 0 → 10.000 → 30.000 đ khi nhận cập nhật, sau tải lại vẫn 30.000 đ với hai đơn giá 10.000 và 20.000 đ. Chưa nghiệm thu thiết bị thật. MH02 kiểm qua Django Client.

## Schema và nâng cấp

[Ánh xạ](../../data-model.md) ghi hai unique index biểu thức. Rà chỉ đọc DB hiện có trước khi thêm constraint cho kết quả 0 nhóm trùng ở cả hai truy vấn. Trong 502 tác vụ, không có dòng có `ma_order_nguon` khác order của tác vụ. Nếu bản cũ từng ghi đè order khi gộp, gửi lại qua URL gốc có thể vẫn trả 409. Không sửa hồi tố vì không đủ căn cứ phân biệt thao tác trước và sau gộp.

Chạy trên DB đích trước nâng cấp, chỉ lấy nhóm mã để đối soát.

```sql
SELECT array_agg(ma_nhan_vien ORDER BY ma_nhan_vien)
FROM nhan_vien GROUP BY UPPER(TRIM(ten_dang_nhap)) HAVING count(*) > 1;

SELECT array_agg(ma_mon ORDER BY ma_mon)
FROM mon_an
GROUP BY ma_danh_muc, UPPER(TRIM(REGEXP_REPLACE(ten_mon, '[[:space:]]+', ' ', 'g')))
HAVING count(*) > 1;
```

1. Nếu có nhóm trùng, dừng và hỏi Khánh duyệt phương án đổi tên từng mã, giữ PK, FK, lịch sử và chứng từ. Không tự đổi tên, xóa hay hợp nhất.
2. Sao lưu theo quy trình vận hành và chọn khoảng ít ghi. Dùng tiền tố `podman compose exec -T web python manage.py` cho `migrate --plan`, `migrate --noinput`, rồi `migrate --check`. [accounts.0004](../../../apps/accounts/migrations/0004_unique_names.py) và [menu.0002](../../../apps/menu/migrations/0002_unique_names.py) mỗi migration khóa SHARE bảng tương ứng, rà lại và tạo index trong cùng giao dịch. Đọc vẫn được, ghi phải chờ. Nếu lỗi, migration đó rollback, migration trước có thể đã commit. Kiểm tra `showmigrations accounts menu` trước khi thử lại.
3. Đã chạy từ schema cũ accounts.0003 và menu.0001 có dữ liệu giả, hai migration đều OK. Test `test_upgrade_stops_on_conflicts_and_preserves_rows` tạo xung đột giả trong giao dịch riêng, kiểm cả hai migration dừng và giữ nguyên mọi trường. Hoàn tác dữ liệu xung đột thử, nâng cấp thành công và so lại toàn bộ nhân viên, món. Chưa migrate DB đang dùng.

## Kiểm thử PostgreSQL 17

Dùng tiền tố trên với DB test riêng, Redis và cùng source mount. Lệnh mục tiêu tạo DB mới từ đầu.

```sh
python manage.py test apps.accounts.test_fix03 apps.reservations.test_fix03 apps.orders.test_fix03 apps.billing.test_fix01 apps.billing.test_fix02_c01 apps.billing.test_fix02_money apps.billing.test_fix02_realtime
```

- Mục tiêu đạt 38/38 trong 27,883 giây, gồm 18 FIX-03, 8 FIX-01 và 12 FIX-02.
- Hồi quy từng nhóm đạt 41/41 accounts và menu trước khi thêm test migration, 42/42 reservations và tables, 40/40 orders, tables và kitchen.
- Lượt toàn bộ đầu đạt 148/149 khi chưa tích hợp giữ phần lẻ giây. Bản cuối `test --keepdb` đạt 150/150 trong 86,154 giây.
- Django `check`, `makemigrations --check --dry-run` và `migrate --check` trên DB nâng cấp đạt.
