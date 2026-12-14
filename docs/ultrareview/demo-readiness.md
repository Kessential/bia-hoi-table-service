# Sẵn sàng demo và bảo vệ · 3d7dec4

**Cập nhật sau 3d7dec4.** Hai S2 mới và nút In phiếu đã qua [kiểm tra sau sửa trên 18975](findings.md#kiem-tra-sau-sua), 198/198 test. Khánh đã duyệt riêng ba ca này. Nội dung dưới đây ghi nhận mốc trước sửa.

Căn cứ [nghiệm thu kỹ thuật](verification-report.md) ngày 14/12/2026, [31 mã](verification-matrix.md) và [quyết định demo](../decisions.md).

| Tiêu chí | Kết luận | Lý do |
|---|---|---|
| Demo | **READY WITH LIMITATIONS** | Đã diễn trọn UR10 trên Chrome và khớp DB. Chưa chứng minh thời lượng 5 phút. Chỉ dùng tiền, VietQR và XML giả lập. |
| Bảo vệ bài tập lớn | **READY WITH LIMITATIONS** | Có bằng chứng PostgreSQL, quyền, tải, rollback và chốt ca. Cần trình bày hai lỗi S2 mới, phần NFR chưa đo và quyết định khác ca kiểm thử trong PDF. Chờ Khánh và các thành viên xác nhận phần phụ trách. |
| Đáp ứng toàn bộ báo cáo | **INSUFFICIENT EVIDENCE** | Có đối chiếu FR, UC, BR nhưng còn điều kiện thiết bị, thời gian lưu, khả dụng, vùng chạm và giới hạn đối soát. |
| Vận hành thực tế | **NOT READY** | Nội dung chứng từ có thể thay đổi sau thu, tổng lớn gây lỗi chốt ca. Chưa chứng minh khôi phục độc lập, SLA, in thật và tích hợp tài chính thực. |

## Trước buổi bảo vệ

1. Khánh chạy [checklist trên môi trường sạch](manual-acceptance.md), đối chiếu bảy mốc và ghi nhận kết quả. TV1–TV4 rà từng vai trò. Đối chiếu bản báo cáo và tài liệu trình chiếu với D1–D4, đặc biệt một hóa đơn hiệu lực và hoàn khác ca.
2. Thống nhất với TV4 về lưu tên món lúc bán và miền tiền cộng dồn. Trong buổi diễn giữ nguyên tên món đã bán, dùng giá seed. Nếu có sửa, kiểm lại hai ca trong [bằng chứng](evidence/final/business.md), chạy regression và chốt SHA mới.
3. Kiểm tra máy chiếu, LAN, tablet, cỡ chạm và giấy K80. Nếu thiếu thiết bị, trình bày đúng phần Chrome đã đo. Dự phòng bằng ảnh MH34, kết quả truy vấn và hộp thoại in. Không tuyên bố đã in hoặc thanh toán ngân hàng thật.
4. Trước lượt mới dùng DB thử trống, làm theo [README](../../README.md) với seed cơ bản. Kiểm tra web, DB, Redis và reservations-clock. Seed lặp không đưa dữ liệu đã diễn về ban đầu. Khi mất phản hồi, tra cứu hóa đơn và mã lượt trước khi thao tác lại.
5. Tách kế hoạch vận hành dài hạn khỏi buổi diễn. Cần lịch 23:00, WAL trên thiết bị độc lập, diễn tập sự cố, theo dõi giờ mở cửa và chứng minh lưu kiểm toán 12 tháng. Đây là đề xuất kỹ thuật, chưa phải cam kết của nhóm.
