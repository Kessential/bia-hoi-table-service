# Final Verification · 14/12/2026

**Cập nhật sau 3d7dec4.** Hai S2 mới và nút In phiếu đã qua [kiểm tra sau sửa trên 18975](findings.md#kiem-tra-sau-sua), 198/198 test. Khánh đã duyệt riêng ba ca này. Nội dung dưới đây ghi nhận mốc trước sửa.

**Demo và bảo vệ có thể tiến hành với giới hạn. Chưa nghiệm thu toàn bộ.** PostgreSQL đạt 196/196. UR10 trên Chrome kết thúc với một khoản thu 50.220 đ và chênh lệch két 0 đ. Hai phát hiện mới liên quan đến chứng từ lịch sử và chốt ca cực trị. Nút in phiếu bếp còn nhỏ. Chờ Khánh trực tiếp nghiệm thu trên [stack riêng](manual-acceptance.md).

| Tiêu chí | Kết luận kỹ thuật |
|---|---|
| Demo | READY WITH LIMITATIONS |
| Bảo vệ bài tập lớn | READY WITH LIMITATIONS |
| Đáp ứng đầy đủ đặc tả | INSUFFICIENT EVIDENCE |
| Vận hành thực tế | NOT READY |

Xem [việc cần làm trước bảo vệ](demo-readiness.md), [ma trận từng mã](verification-matrix.md) và [sổ phát hiện](findings.md#final-verification).

## Phiên bản và căn cứ

`main` tại `3d7dec4ad382fdbf94e0acb1ed0dc15bf40eac95`, trạng thái đầu phiên `## main...origin/main`. Không có diff thường, staged hoặc file chưa theo dõi. Từ `1780127` có một commit [FIX-06](fixes/FIX-06.md) gồm hai file triển khai, hai file test và ba tài liệu. Chín ca mới giải thích mức tăng 187 lên 196. Lịch sử gần nhất theo chiều tích hợp là `ded8017`, `e068840`, `49c1dd2`, `1780127`, `3d7dec4`. Sao chép từ cây làm việc bằng danh sách Git sau khi xác minh trạng thái sạch. Thay đổi cuối phiên chỉ gồm hồ sơ xác minh. Không sửa source, migration, test hay DB demo 8000.

- [Báo cáo](../../main-1.pdf) bảng 1.20, 1.24–25, chương 2–3, bảng 4.5–6 trang in 177–178 và [kế hoạch nhóm](../../Kế-hoạch-bài-tập-lớn-Hệ-thống-quản-lý-phục-vụ-bàn.pdf) mục 9 trang 11 là căn cứ yêu cầu. [Bảng nghiệp vụ](evidence/final/business.md) liên kết 9 app, FR01–21, BR01–14, UC01–20 và UC22–29. Nguồn không có UC21. Đối chiếu có mẫu test cho từng nhóm, chưa bảo đảm mọi nhánh đều qua UI.
- [Quyết định demo](../decisions.md) tách check-in và mở bàn, chia để hiển thị rồi thu một hóa đơn, dọn cả nhóm sau thu, giữ biên bản cũ khi hoàn khác ca. FR20 cho phép chọn kỳ đã kết thúc. B10 chỉ xuất XML minh họa. Xác nhận trước đây của Khánh về V6, B07.2 và FIX-06 không thay thế quyết định nghiệm thu lần này.
- Ba nhánh kiểm tra độc lập phụ trách [dữ liệu](evidence/final/schema.txt), [giao dịch và quyền](evidence/final/transactions.md), [UI và tải](evidence/final/ui-performance.md). Điều phối viên chạy suite, kiểm lại S1, Chrome hiển thị, SQL, phục hồi và ngoại lệ. Hồ sơ [Ultra Review cũ](final-report.md) giữ nguyên kết quả tại mốc trước sửa.

## Cài đặt và kiểm thử

Dùng Podman Compose, project và thư mục cùng tên, web chỉ nghe trên loopback. Mỗi project dùng môi trường sinh mới, volume PostgreSQL 17 và Redis riêng. Build dùng được cache image. Không kiểm tải dependency từ mạng trên máy trắng.

| Project | Cổng | Phạm vi |
|---|---:|---|
| biafv71 | 18971 | Seed cơ bản, UR10, phục hồi. Suite và ca bổ sung dùng DB thử khác trong cùng project |
| biafv72 | 18972 | Scenario, Chrome headless, hiệu năng. Hai DB tải tách riêng |
| biafv73 | 18973 | Quyền, cạnh tranh, mất kết nối |
| biafv74 | 18974 | Bàn giao, 8 bàn trống, 0 order và 0 phiếu trước khi giao. DB nâng cấp fvupgrade tách riêng |

Chạy theo [README](../../README.md) với `init_env.py`, `init_demo.py`, `podman compose build web reservations-clock`, `up -d db redis web`, `migrate`, `seed_demo` hai lượt, `up -d reservations-clock`, `python3 smoke.py` với WEB_PORT tương ứng. Bốn stack phục vụ được ứng dụng. Trên 18974, `podman compose restart web reservations-clock` rồi smoke đạt, hai tệp Bootstrap khớp. Health kiểm PostgreSQL và Channels qua Redis. Kiểm riêng worker đang chạy.

Trên DB nâng cấp mới, migrate tới tables.0003, tạo khu giả bằng model lịch sử rồi migrate đầy đủ. Khu cũ giữ PK 1 và cờ sử dụng bật. Seed scenario hai lần cùng 30 bàn, 9 hóa đơn. Đây là thử schema cũ có fixture tối thiểu. Không phục hồi từ DB người dùng. [Đối chiếu schema](evidence/final/schema.txt) có 34 migration, 20 bảng nghiệp vụ, 0 sai khác tên cột. Có trigger kiểm toán và ràng buộc duy nhất order mở, hóa đơn hiệu lực. Kiểm nâng cấp xung đột tên bằng test `test_upgrade_stops_on_conflicts_and_preserves_rows`.

| Lệnh trong web | Kết quả |
|---|---|
| `python manage.py check` | 0 vấn đề |
| `python manage.py makemigrations --check --dry-run` | Không có thay đổi |
| `python manage.py showmigrations tables` | Đã áp dụng 0001–0004, cuối là 0004_khuvuc_dang_su_dung |
| `python manage.py test -v2` | [196 đạt](evidence/final/tests.txt), 0 thất bại, 0 lỗi, 0 bỏ qua, 119,049 giây |
| `python manage.py test apps.billing.test_fix01 -v2` | [8/8 chạy lại](evidence/final/s1.txt), 10,468 giây. Không cộng lại vào tổng |

## Kết quả 31 mã

27 VERIFIED FIXED, D04 VERIFIED NO CHANGE NEEDED, B10 ACCEPTED DEMO LIMITATION, C10 và E01 PARTIAL. Không có mã gốc OPEN, BLOCKED hay REGRESSION. B07.2 thuộc B07. Không có căn cứ xác định hồi quy mới do FIX-01–06.

| Mức | OPEN ngoài 31 | PARTIAL trong 31 | Tồn đọng |
|---|---:|---:|---|
| S0 | 0 | 0 | Chưa phát hiện |
| S1 | 0 | 0 | B04 và D01 đã kiểm lại |
| S2 | 2 | 1 | Tên món chứng từ, tổng chuyển khoản vượt miền, E01 ở phiếu bếp |
| S3 | 0 | 0 | Không ghi nhận |
| S4 | 0 | 0 | Không ghi nhận |
| Chưa phân mức | 0 | 1 | C10 thiếu phần cứng |

Mức S2 cho hai lỗi bổ sung là đề xuất kỹ thuật. [Tái hiện](evidence/final/probe.txt) cho thấy đổi tên sau thu làm bản sao và XML đổi tên theo dù tổng giữ nguyên. Hai hóa đơn chuyển khoản 567.000.000.000 đ mỗi hóa đơn làm MH34 trả 500, SQLSTATE 22003, không có biên bản hoặc CHOT_CA. B06 kiểm miền chênh lệch, không bao phủ tổng phương thức. Xem [phân tích và giới hạn](evidence/final/business.md).

**S1 và tranh chấp.** Khi đổi vai trò hoặc khóa trước, yêu cầu thu bị từ chối, dữ liệu không đổi. Thu trước thì có một THU_TIEN, đối soát vẫn nhận 124.740 đ đúng người thu lịch sử. Không tự chốt sau thăng quyền. Hoàn kỳ sau đúng 50.000 đ mặt và 74.740 đ chuyển khoản. [Thử với PID độc lập](evidence/final/transactions.md) xác nhận thứ tự chờ khóa khi gộp/gửi, chuyển/gửi, bếp/duyệt, hai thu ngân, lượt khuyến mãi cuối và chốt trùng/chồng lấn. Đã kiểm cả Bỏ về khi miễn phí chờ, lỗi nhật ký và phát sự kiện sau commit. Ma trận GET có 13 cho phép và 37 từ chối, WebSocket có 11 kết nối đúng và 44 bị từ chối. Chưa kiểm hết mọi tổ hợp POST.

## UR10

Năm cửa sổ Google Chrome có hiển thị, mỗi vai trò một profile thử. Người điều phối thao tác qua giao diện, đọc lại bằng [SQL](evidence/final/ur10-query.txt) và [kết quả PostgreSQL](evidence/final/ur10.txt). Ngày 14/12, giờ Việt Nam thật, đặt 22:00 thay 19:00 để check-in trong cửa sổ hợp lệ. Không chỉnh đồng hồ. Lượt có dừng để đối chiếu từ khoảng 21:46 đến 21:51, chưa phải phép bấm giờ demo 5 phút.

| Bước | Kết quả |
|---|---|
| 1 | B05, 4 khách, một phiếu Đã xác nhận. BR12 kiểm riêng bằng test |
| 2 | Lễ tân check-in 21:46, DB DA_CHECK_IN. Phục vụ mở order 1 gắn phiếu |
| 3 | Bếp nhận ba dòng Đậu chiên, Gà rang, Rau xào trên MH20 |
| 4 | Rau HET_MON, gà DANG_LAM khi xin hủy, sau duyệt DA_HUY. DUYET và HUY cùng yêu cầu 1, có lý do |
| 5 | A01 thêm 2 khách và Nước suối. B05 bị loại khỏi đích chuyển do bận. Chuyển A01 → B06, gộp vào B05. Order 2 DA_GOP, nước giữ nguồn 2. B05 có 6 khách |
| 6 | Giao đậu và nước. Hai dòng tính tiền 40.000 + 10.000, phí 2.500, VAT 4.200, tổng 56.700, chia đôi 28.350. Duyệt yêu cầu 2 giảm 6.000, VAT 8% × 46.500 = 3.720. Chia lại 25.110 mỗi người. Thu một lần 20.000 + 30.220 = 50.220 đ. Chrome có xem trước khi thu và In lại bản sao, đã hủy xem trước, không in giấy |
| 7 | Dọn A01, B05, B06 về TRONG. MH06 doanh thu 50.220 đ, hủy 1/4 phần. Thu ngân tính, quản lý chốt kỳ [21:40, 21:51), thu ngân mở lại biên bản 1. Quỹ đầu 2.000.000 đ, thực đếm 2.020.000 đ, lệch 0 đ. Đúng 1 THU_TIEN và 1 CHOT_CA |

[Ảnh MH34 sau chốt](evidence/final/mh34.png). Dữ liệu đọc lại sau in lại và sau gián đoạn PostgreSQL vẫn khớp.

### Ngoại lệ

Các nhánh [UR10-2](UR10-2.md) và [UR10-3](UR10-3.md) dùng test, script riêng và Chrome bổ sung. Chỉ kịch bản chính chạy trọn trên Chrome hiển thị. Xem [danh sách test](evidence/final/tests.txt), [phép thử thêm](evidence/final/exceptions.txt) và [bằng chứng giao dịch](evidence/final/transactions.md).

| Ca | Bằng chứng và kết quả |
|---|---|
| F-EX01 | br12_create_edit_and_move chặn 119 phút, cho phép 120. wrong_customer_blocked_open_and_checkin chặn sai khách |
| F-EX02 | br11_only_waiting_and_new_batches và thử riêng CHO, DANG_LAM, XONG đều ngăn thu trước giao, 0 hóa đơn |
| F-EX03 | Từ chối giữ DANG_LAM, đề nghị mới được duyệt ghi HUY và DUYET. stale_and_reject chặn duyệt khi bếp đã hoàn tất |
| F-EX04 | tc05_2_to_5 và tc06_pending_close_blocks_entire_merge chặn đích bận hoặc chờ đóng, không gộp một phần |
| F-EX05 | r5, r6, tc06_4_http_no_charge kiểm từ chối giữ mở, duyệt đóng không tạo hóa đơn hay thất thu |
| F-EX06 | Rau 35.000 đ, từ chối giảm 5.000 giữ 39.690 đ, duyệt yêu cầu mới còn 34.290 đ |
| F-EX07 | void_refund_next_shift_and_replace chặn lý do trống, từ chối giữ đã thu, duyệt lặp hoàn một lần, mở lại cùng chứng từ thay thế |
| F-EX08 | tc09_5_shift_difference_requires_note_only_on_confirmation chặn xác nhận lệch thiếu ghi chú, có giải trình lưu một CHOT_CA |
| UC04 sau UC17 | Hai kết nối PostgreSQL mở cùng phiếu đã check-in, đúng một order 4 khách |
| UC05, UC08/13 | Mất phản hồi gửi món vẫn một lượt, C03 lặp sau gộp giữ giờ và order nguồn |
| UC19/22, UC19 mất phản hồi | D02 đổi tổng 41.040 → 45.360 đ, trang cũ gặp 409, 0 lần thu. Chặn 302 sau commit và gửi lại vẫn một THU_TIEN |
| UC25 sau FR20 | B04 và void_refund_next_shift_and_replace giữ biên bản cũ, hoàn đúng kỳ mới |
| MH10/11 | D05 giữ nháp 3 khách qua cập nhật và reconnect. C06 hai Client đọc đúng giá cùng tên khác mã. Bàn thử có thể khác D22/D01 trong hướng dẫn |

## NFR01–09

Ngưỡng từ bảng 1.25 trang 36–37, bảng 4.5 trang 177 và [UR09](UR09.md). Chi tiết từng mẫu, RAM, CPU, 25 ô vai trò × kích thước và audit impeccable tại [UI và tải](evidence/final/ui-performance.md).

| Mã | Kết quả hiện tại | Giới hạn |
|---|---|---|
| NFR01 | 20/20 mỗi chiều trong 3 giây, P95 phục vụ → bếp 226 ms, ngược 223 ms, vượt ngưỡng 19/20 | Chrome cùng máy, chưa thử tablet qua LAN |
| NFR02 | 15 món, lập 222 ms, chia 156 ms, dưới 2 giây | Một mẫu. K80 ≤3 giây chưa đo |
| NFR03 | 30 bàn, 20 phiên. 160 khách P95 GET/POST 662,2/229 ms, 178 khách 689,7/222,7 ms. 400/400, 0 timeout. CPU host trung bình 18,02–23,83%, RSS Daphne lớn nhất lấy mẫu 140,32 MiB | Dưới 70% trong bài tải ngắn, cùng một vai trò, không thay 20 thiết bị thật |
| NFR04 | [61/61 mẫu](evidence/final/health.txt) cổng 18971 từ 21:48:55–21:51:56. Thêm 13/13 trên 18972 trong một phút | Có gián đoạn sau kỳ đo. Chưa chứng minh ≥99,5% giờ mở cửa cả tuần hoặc dưới 2 giờ gián đoạn/tháng |
| NFR05 | Hai lần offline hơn 30 giây, giữ nháp, bếp nhận sau 144 và 182 ms khi nối lại, dưới 5 giây, không trùng | Mô phỏng trong Chrome, chưa thử Wi-Fi thật hoặc máy in bếp |
| NFR06 | [Ngắt kết nối thật của client DB](evidence/final/disconnect.txt) sau ghi log trong atomic, trước commit. Chuyển, gộp, thu đều OperationalError, dữ liệu 5 bảng so sánh không đổi. Mỗi lệnh thử lại hai lần ghi đúng một log. 34.290 = 20.000 + 14.290 đ | Lỗi được tiêm qua script trong DB mới. Sai số 0 đ ở các mẫu, không suy rộng thành mọi giao dịch |
| NFR07 | BCryptSHA256, 5 lần sai khóa 900 giây, phiên nhàn 1.800 giây, kiểm quyền HTTP/WS và BR14 | Mốc thời gian có dùng đồng hồ giả trong test. Chưa chứng minh 12 tháng lưu hoặc bao phủ tuyệt đối |
| NFR08 | 60 tổ hợp màn hình và kích thước không tràn ngang toàn trang. MH10/11 đạt 44 px tại nút đã sửa, nút In phiếu dự phòng 63×21 px chưa đạt | Chưa thử tablet 8–11 inch, người mới sau ≤30 phút, hoặc mọi trạng thái ở từng khổ |
| NFR09 | Phục hồi logic khớp 26 bảng, PITR cục bộ phân biệt được hai marker | Chưa chạy lịch 23:00 lần này, chưa có thiết bị WAL độc lập mỗi ≤15 phút. Chưa chứng minh RTO ≤30 phút hoặc RPO ≤15 phút toàn hệ thống |

**Hiệu năng FIX-06.** Lịch sử 1/11/100 biên bản giữ 9 SQL quản lý và 8 SQL thu ngân. Sweep 30 và 120 bàn giữ 18 SQL, 3 câu khóa. Chưa đo tình huống đồng loạt đến hạn.

### Phục hồi và sự cố trong môi trường thử

[Log đã lọc](evidence/final/recovery.txt). Dùng createdb, pg_dump -Fc qua ống tới pg_restore --exit-on-error --single-transaction vào fvrestore. 429 ms cho ba bước, 735 ms gồm so sánh số dòng và băm nội dung từng bảng public đã sắp thứ tự cùng kết quả truy vấn UR10. Không lưu dump vào repository.

Trong container thử 18971, pg_basebackup -X stream và pg_verifybackup thành công. Dùng pg_receivewal cục bộ, bảng marker ở DB riêng. Ghi 71, tạo điểm phục hồi, ghi 72 rồi chuyển WAL. Cụm phục hồi dùng thư mục và socket riêng, chỉ có 71 và đã thoát recovery. Đọc được 1 hóa đơn 50.220 đ, 1 biên bản lệch 0 và 11 nhật ký. 3.398 ms tính từ lúc bật cụm phục hồi đến khi đọc xong, chưa gồm chuẩn bị bản nền hoặc đưa ứng dụng trở lại phục vụ.

Lúc 21:53:41, sau thử WAL, một tiến trình trong container PostgreSQL 18971 thoát mã 124, trùng thời điểm giới hạn 35 giây của tiến trình nhận WAL. PostgreSQL ngắt các kết nối khác rồi tự recovery, sẵn sàng lại lúc 21:53:41,437. Worker gặp OperationalError và Compose tự khởi động lại một lần. Chưa xác định độc lập nguyên nhân. Không coi đây là hồi quy ứng dụng. Khi thử tiếp nên tách tiến trình nhận WAL ra container riêng. Không có tác động quan sát được trên DB bàn giao 18974.
