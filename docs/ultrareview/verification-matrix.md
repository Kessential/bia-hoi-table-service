# Kiểm chứng 31 phát hiện · 14/12/2026

Mỗi dòng dùng cùng phiên bản `3d7dec4ad382fdbf94e0acb1ed0dc15bf40eac95` trên main, không có thay đổi source ngoài commit. Mức gốc theo [bảng G](final-report.md). “Chờ chốt” hoặc “Chờ thiết bị” là cách phân loại ban đầu, không gán mức S hồi tố.

Tra tên ca trong [196 test](evidence/final/tests.txt) và [8 ca S1 chạy lại](evidence/final/s1.txt). Phép thử ngoài suite được ghi theo [nghiệp vụ B/C](evidence/final/business.md), [giao dịch D](evidence/final/transactions.md), [Chrome và tải E](evidence/final/ui-performance.md) và [UR10](verification-report.md#ur10). Hai lỗi mới nằm ở [sổ phát hiện](findings.md), không thay mẫu số. B07.2 nằm trong B07.

## FIX-01

[Hồ sơ sửa](fixes/FIX-01.md)

| Mã | Mức gốc | Tái hiện ban đầu | Kỳ vọng | Ca đã chạy và kết quả | Trạng thái | Rủi ro còn lại |
|---|---|---|---|---|---|---|
| B04 | S1 | Thu xong 124.740 đ rồi đổi người thu sang bếp trước khi chốt. | Quản lý khác chốt được theo người thu gốc, bảo toàn ca cũ và hoàn đúng kỳ. | `test_b04_historical_cashier`, `test_b04_refund_after_role_change` và hai ca biên B04 đạt. Gửi hai lần chỉ một THU_TIEN và một CHOT_CA cho ca thu, lệch 0 đ. Phiên cũ nhận 403. | VERIFIED FIXED | Người vừa lên quản lý cần quản lý khác xác nhận ca mình. |
| D01 | S1 | Đổi vai trò trong lúc UC19 đang chờ khóa. Trước sửa vẫn có thể thu sau đổi. | Kiểm lại quyền khi khóa nhân viên, bảo toàn khoản thu trước đổi. | PaymentRights.test_d01_* cả 4 thứ tự đổi vai trò hoặc khóa với thu. Thu trước ghi 1 log và chốt được 124.740 đ. Thu sau bị chặn, dữ liệu không đổi. | VERIFIED FIXED | Chỉ kết luận cho giao dịch thu và thứ tự đã thử. |

## FIX-02

[Hồ sơ sửa](fixes/FIX-02.md)

| Mã | Mức gốc | Tái hiện ban đầu | Kỳ vọng | Ca đã chạy và kết quả | Trạng thái | Rủi ro còn lại |
|---|---|---|---|---|---|---|
| C01 | S2 | Duyệt Bỏ về trước miễn phí đang chờ. | Khép đề nghị tồn, ghi lý do, thất thu và BR14 nguyên tử. | `test_loss_first`, `test_loss_locks_first`, `test_free_first_reprice_then_loss`, `test_journal_failure_rolls_back_then_replay` đạt. Thất thu 453.600 đ nếu Bỏ về trước, không nhân đôi HUY, DUYET. | VERIFIED FIXED | Không tự xử lý hồ sơ tồn trước sửa. |
| C02 | S2 | Chia món 5.011, 1.001, 93.990 đ sau giảm 105.001 đ sinh phần −1 đ. | Mọi phần không âm, tổng từng cột khớp. | `test_c02_near_full_discount` đạt với 48 tổ hợp. Ca gốc tổng 1 đ, không phần âm. `test_split_reprice_collect_and_reconcile` lệch 0 đ. | VERIFIED FIXED | Ba phần thử tại service. MH31 chia theo món chuẩn có hai phần. |
| B06 | S2 | Quỹ lớn cộng tiền thu hoặc hoàn làm chênh lệch vượt 12 chữ số. | Xác nhận ngoài miền báo lỗi, không tạo biên bản. | `test_b06_negative_limit_after_payment`, `test_b06_positive_limit_after_refund` đạt. Lưu đúng ±999.999.999.999 đ, vượt 1 đ không tạo CHOT_CA. | VERIFIED FIXED | Tổng chuyển khoản có thể vượt 12 chữ số dù chênh 0 đ. Xem phát hiện ngoài B06. |
| D02 | S2 | Bỏ giảm ở một phiên, MH30 phiên kia giữ tổng cũ. | Phát refresh sau commit, bảo vệ dữ liệu đang sửa. | DiscountRefresh 2 ca và 3 phiên Chrome B05. Tab sạch tự đổi 41.040 → 45.360 đ, tab sửa giữ 50.000 đ, cảnh báo, POST cũ 409 và 0 log thu. | VERIFIED FIXED | Khi mất kết nối phải đợi đồng bộ lại. |

## FIX-03

[Hồ sơ sửa](fixes/FIX-03.md)

| Mã | Mức gốc | Tái hiện ban đầu | Kỳ vọng | Ca đã chạy và kết quả | Trạng thái | Rủi ro còn lại |
|---|---|---|---|---|---|---|
| B01 | S2 | Giảm bàn đã check-in 4 khách xuống 2 chỗ khi qua giờ hẹn. | Giữ đủ chỗ tới UC04, bỏ phiếu đã dùng, hủy hoặc hết hạn. | `test_b01_check_in_protects_capacity_until_uc04`, `test_b01_check_in_vs_resize` đạt. Từ −1, 0, +1 tới +16 phút vẫn chặn giảm và mở được 4 khách. | VERIFIED FIXED | Giờ hẹn được mô phỏng trong test. |
| B02 | S2 | Hai form tạo hoặc đổi tên đăng nhập chỉ khác hoa thường. | Chỉ lưu một lần, không ghi thừa nhật ký. | `test_b02_create`, `test_b02_rename`, `test_b02_direct_update` đạt. Một bên thắng, ghi DB trực tiếp trùng bị chặn bởi unique. | VERIFIED FIXED | Cần xử lý dữ liệu trùng trước khi nâng cấp DB cũ. |
| B03 | S2 | Thêm, đổi tên hoặc chuyển hai món cùng tên vào một danh mục. | Duy nhất sau chuẩn hóa trong từng danh mục. | `test_b03_create`, `test_b03_rename`, `test_b03_move_from_distinct_categories`, `test_b03_direct_write` đạt. Một thao tác thành công, khác danh mục được phép trùng. | VERIFIED FIXED | Chưa có ràng buộc tương tự cho tên danh mục. |
| B05 | S2 | Bán hai mã cùng tên ở hai danh mục rồi xem MH06. | Tách hạng theo mã, giữ tổng tiền. | `test_b05_uc29_rank_by_dish_across_batches` đạt. Hai mã có số lượng 4 và 2, doanh thu bằng hóa đơn. | VERIFIED FIXED | Tên hiển thị theo danh mục hiện tại, mã vẫn phân biệt. |
| C03 | S2 | Gửi lại lệnh bắt đầu làm qua URL bàn phụ sau gộp nhận 409. | Lặp đúng lệnh trả kết quả cũ, đổi nội dung hoặc người gửi bị chặn. | `test_c03_uc13_retry_keeps_original_order_and_time` đạt. Lặp trả 200, giữ giờ gốc, lệnh khác trả 409. Sau khi làm xong có đúng hai tác vụ. | VERIFIED FIXED | Django Client mô phỏng gửi lại. |
| C04 | S2 | Chỉ đổi bàn cho người đã đến làm mất giây của giờ hẹn 19:00:20. | Giữ đúng giờ gốc kể cả phần lẻ, từ chối đổi giờ. | `test_b01_c04_waiting_arrival_preserves_exact_time`, `test_c04_keep_fractional_time_on_reassignment` đạt. Xếp A01 giữ cả microsecond, tìm lệch 1 giây trả 400. | VERIFIED FIXED | Thử HTTP với thời gian mô phỏng. |
| C05 | S3 | Tìm bàn mới cho 19:00 ngày 01/01/2020 vẫn thấy gợi ý. | Cảnh báo sớm trên HTML và JSON. | `test_c05_uc15_past_rejected_in_all_searches` đạt. GET và POST làm mới không gợi ý, JSON 400. | VERIFIED FIXED | Khách đã trình diện vẫn có ngoại lệ xếp lại bàn. |
| C06 | S2 | Hai phiên MH11 cùng tên món khác giá làm lệch tổng hiển thị. | Dùng mã và giá từng dòng sau cập nhật và tải lại. | `test_c06_mh11_two_sessions_use_line_prices` đạt. Hai Client thấy đúng thuộc tính dòng và tổng 10.000 rồi 50.000 đ sau khi thay giá. | VERIFIED FIXED | Test kiểm HTML và fragment, không tự chứng minh DOM chạy JavaScript. |

## FIX-04

[Hồ sơ sửa](fixes/FIX-04.md)

| Mã | Mức gốc | Tái hiện ban đầu | Kỳ vọng | Ca đã chạy và kết quả | Trạng thái | Rủi ro còn lại |
|---|---|---|---|---|---|---|
| D03 | S2 | Thao tác MH06 hoặc lịch sử thu phút 25, bị hết phiên phút 31. | Tính nhàn từ thao tác thật, bỏ qua tải nền. | SessionActivity.test_navigation_at_minute_25 nhận 200 phút 31. SocketActivity.test_heartbeat_does_not_keep_idle_socket_alive đóng 4403 giây 1.800. | VERIFIED FIXED | Đồng hồ giả. Gộp sự kiện nhập trong 10 giây. |
| D05 | S2 | Ẩn form MH10 đã nhập, phiên khác mở bàn. Sơ đồ ngừng cập nhật. | Làm mới cả khi form ẩn và giữ nháp đúng bàn khi nối lại. | Chrome 2 phiên cổng 18973. A02 và A03 chuyển Có khách khi trực tuyến và sau nối lại, A01 vẫn 3 khách trong nháp. | VERIFIED FIXED | Tải lại toàn trang sẽ mất nháp MH10. |
| D06 | S2 | MH11 còn nháp, đăng xuất ngay không hỏi. | Hỏi lại và giữ nháp theo tài khoản. | Chrome A03 hủy đăng xuất ở MH11 giữ 1 phần, đồng ý tại MH10 về đăng nhập. Đăng nhập lại vẫn 1 phần. test_logout_checks_only_current_waiter_drafts đạt. | VERIFIED FIXED | Cần JavaScript và localStorage của trình duyệt đó. |
| C07 | S3 | Hai lượt cùng món trên MH20 thiếu mã dòng và giờ gửi khi Xong. | Hiện định danh và giờ gửi cả ba trạng thái. | `test_uc12_same_dish_two_batches_on_page_and_fragment` đạt. Hai mã, giờ gửi 18:25 và 18:27, Xong 18:30 trên trang và fragment. | VERIFIED FIXED | Chưa xác nhận khả năng đọc ở khoảng cách bếp thật. |
| E01 | S2 | MH10/11 ở 1024×768, nút Mở bàn cao 36, Gửi bếp cao 40, chỉnh số lượng 36×36. | Nút cảm ứng ≥44×44 CSS px theo NFR08. | Chrome 159 hasTouch, Mở bàn 194×44, Gửi bếp 290×44, chỉnh số lượng 44×44. Phiếu bếp dự phòng vẫn có nút 63×21 ở 5 khổ (templates/slip.html:6). | PARTIAL | Các nút gốc đã sửa. Còn ngoại lệ In phiếu và chưa thử tablet vật lý. |
| E02 | S2 | MH10 nhãn trắng 13 px trên #CC5F27 chỉ 4,012:1. | Tương phản chữ thường ≥4,5:1 cả hover và chờ giao. | Đọc CSS đã render, tính sRGB. #C2541A đạt 4,588 và 4,528 khi hover. Chờ giao 4,842 và 4,747. | VERIFIED FIXED | Biên hover nhỏ, chưa kiểm mọi cặp màu khác. |
| E04 | S3 | MH03/05 tại 375 px, bảng tràn vùng cuộn, thiếu hướng dẫn. | Chỉ rõ cách xem cột cuối bằng vuốt và phím. | Hai bảng 810/600 px trong 341 px đều có chỉ dẫn. ArrowRight tới 40 px, vuốt giả lập tới 360/259 px. | VERIFIED FIXED | Cần thử cử chỉ thật. |

## FIX-05

[Hồ sơ sửa](fixes/FIX-05.md)

| Mã | Mức gốc | Tái hiện ban đầu | Kỳ vọng | Ca đã chạy và kết quả | Trạng thái | Rủi ro còn lại |
|---|---|---|---|---|---|---|
| B07 | S2 | Ẩn danh mục MH03 rồi gửi món từ tab MH11 cũ, gửi lại và bật lại danh mục. | Chặn món ẩn, giữ cờ từng món và chỉ đếm lượt có dòng thành công. | `test_b07_uc26_hide_preserves_serving_and_individual_flags`, `test_b07_concurrent_hide_records_one_event` và B07.2 `test_b07_2_mh11_counts_only_batches_that_sent_dish_lines` đạt. Sau lượt bị từ chối toàn bộ, bộ đếm giữ ở 1, lượt hỗn hợp lên 2. | VERIFIED FIXED | Lượt bị từ chối vẫn có bản ghi chống gửi lặp. |
| B08 | Chờ chốt | Ngừng cả khu có bàn đang dùng hoặc phiếu tương lai. | Chặn khi bận, giữ cờ từng bàn khi mở lại khu. | `test_b08_reject_occupied_reserved_cleaning_and_merged`, `test_b08_closing_races_with_opening_and_booking` và 5 test B08 khác đạt. Khu đóng từ chối thao tác cũ. | VERIFIED FIXED | DB đích cần tables.0004 khi triển khai. |
| B09 | Chờ chốt | MH06 thiếu cơ cấu thu, tỷ lệ hủy món và số hóa đơn hủy. | Tách tiền thực thu, tỷ lệ theo kỳ gọi và số hủy theo kỳ duyệt. | `test_mixed_and_same_day_void`, `test_later_void_and_change`, `test_partial_cancellation_by_ordered_quantity_and_date`, `test_no_orders_in_period` đạt. Hủy 1/3 ra 33,33%, kỳ trống có thông báo. | VERIFIED FIXED | Hủy muộn cập nhật tỷ lệ kỳ cũ theo quy ước demo. |
| B10 | Chờ chốt | Thu có thông tin doanh nghiệp, tải XML thay vì phát hành thật. | Khánh chấp nhận XML minh họa, kiểm dữ liệu và quyền. | `test_b10_tc10_3_demo_xml` đạt. Dữ liệu công ty, dòng món, VAT và hai khoản thu khớp lúc xuất. Trước thu hoặc sau hủy trả 404, quản lý nhận 403. | ACCEPTED DEMO LIMITATION | Không phát hành hay gửi thư. Đổi tên món sau thu làm đổi XML khi tải lại. |
| C08 | Chờ chốt | MH30 chỉ nhập mã, không chọn chương trình hiệu lực. | Cho chọn hoặc nhập voucher, kiểm lại khi duyệt và thu. | `test_c08_uc22_select_program_or_enter_voucher`, `test_c08_uc22_stale_program`, `test_c08_uc24_recheck_program_before_approval`, `test_c08_uc22_last_program_use` đạt. Tranh lượt cuối chỉ một hóa đơn được thu, một còn tạm tính. | VERIFIED FIXED | Gợi ý có thể cũ khi phiên khác vừa dùng lượt cuối. |
| C09 | Chờ chốt | UC25 cho quản lý lập, demo chỉ thu ngân lập. Sau đổi vai trò người lập có thể tự duyệt. | Theo Khánh, thu ngân lập và quản lý khác quyết định. | `test_c09_uc25_void_permissions_and_audit`, `test_c09_uc25_requester_cannot_decide_after_role_change` đạt. Chặn tự quyết, rollback khi lỗi nhật ký, duyệt lặp đúng một DUYET. | VERIFIED FIXED | Quyền lập hẹp hơn UC25 bước 1 theo phạm vi demo. |
| C10 | Chờ thiết bị | In khi mất kết nối hoặc hết giấy, sau đó in lại. | Báo kết quả K80, bản sao không sinh lần thu mới. | `test_c10_uc23_reprint_without_payment` đạt. UR10 mở hộp thoại Chrome khi thu và in lại, hủy xem trước. Bản sao 50.220 đ, [DB](evidence/final/ur10.txt) một THU_TIEN. | PARTIAL | Hộp thoại không xác nhận kết quả vật lý. Chưa thử K80, máy hết giấy hoặc đứt kết nối. |
| D04 | Chưa xếp mức | Khóa rồi mở, phiên bếp cũ còn dùng được. | Giữ hạn gốc theo quyết định UC28. Chặn khi khóa quản trị. | AccountSessions 5 ca HTTP và WS. Khi khóa gặp 302 hoặc 4403. Mở khóa cho phép phiên còn hạn, không hồi sinh phiên hết hạn. | VERIFIED NO CHANGE NEEDED | Đúng chính sách demo. Khóa tạm do sai mật khẩu chỉ chặn đăng nhập mới. |

## FIX-06

[Hồ sơ sửa](fixes/FIX-06.md)

| Mã | Mức gốc | Tái hiện ban đầu | Kỳ vọng | Ca đã chạy và kết quả | Trạng thái | Rủi ro còn lại |
|---|---|---|---|---|---|---|
| E03 | S3 | MH34 tăng từ 1 lên 11 biên bản làm 9 SQL thành 19. | SQL không tăng theo từng biên bản, giữ quyền. | ShiftHistoryTests đạt 2/2. Đo 10 GET/mức/vai trò tại 1, 11, 100 bản, quản lý 9 SQL, thu ngân 8 SQL, đủ liên kết. | VERIFIED FIXED | Chi phí dựng HTML vẫn tăng. |
| E05 | S4 | Vòng sweep 30 bàn từng dùng 180 SQL và khóa 30 bàn. | Chỉ khóa bàn cần xử lý, giữ đúng hạn và trạng thái. | SweepTests và SweepRaceTests 7/7. Đo 10 vòng/mức ở 30 và 120 bàn, cùng 18 SQL, 3 khóa. | VERIFIED FIXED | Chưa đo 120 bàn đồng thời đến hạn. |
