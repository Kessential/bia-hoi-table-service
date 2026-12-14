# Nghiệp vụ và dữ liệu · 14/12/2026

Phiên bản `3d7dec4ad382fdbf94e0acb1ed0dc15bf40eac95`. Đã đối chiếu danh mục FR trong bảng 1.24 tr.33–36, BR trong bảng 1.20 tr.27–29, bảng quyết định 1.21, các mã đặc tả UC chương 2, Hình 3.15–18 tr.120–123 và các bảng 3.4–22 của `main-1.pdf`. Phần phân công, phạm vi và trình diễn theo kế hoạch nhóm mục 9. Quy ước thực thi theo `docs/decisions.md`. Khánh chốt cho demo, chưa suy ra nghiệm thu TV1–TV4.

## Hai phát hiện ngoài 31 mã gốc

Dùng Django trong container web thử, PostgreSQL mới `test_fva_2250e22f`, migrate và seed riêng. Kênh thông báo của tiến trình thử dùng bộ nhớ để tránh phát sự kiện sang phiên khác. Tạo món qua DishForm và save_dish, mở bàn, gửi, làm, giao, lập hóa đơn và thu qua service. Dùng Django Client để đọc chứng từ và POST xác nhận ca. Không cập nhật trực tiếp dữ liệu nghiệp vụ bằng SQL hoặc ORM. Giữ DB thử. Mức S2 đề xuất theo tiêu chí lỗi cục bộ hoặc ngoại lệ. Không thấy căn cứ gán hai lỗi cho các bản FIX mới do các đoạn đọc tên hiện hành và lưu tổng chuyển khoản đã có ở `93e7bcf`.

1. **OPEN · S2 · Bản in lại và XML đổi tên món sau thu.** FR16/21, UC23 tr.72, BR09. Thu món giá 50.000 đ rồi xem bản sao và tải XML. Đổi tên “Món cũ” thành “Món mới”, giá 60.000 đ ở quản trị. GET lại cùng hóa đơn, cả hai phản hồi 200 chỉ chứa tên mới. Tổng tiền trong DB vẫn 56.700 đ và chỉ có một THU_TIEN. `templates/bill_rows.html:4` và `apps/billing/views.py` hàm invoice_xml đọc tên từ MonAn hiện tại. Bản sao không giữ nguyên nội dung lúc thu. Tránh đổi tên món đã bán trong buổi diễn. Đề xuất chốt yêu cầu giữ tên trên chứng từ với TV4 và kiểm tra bản sao sau đổi tên. Chấp nhận XML minh họa ở B10 chỉ giới hạn việc phát hành.
2. **OPEN · S2 · Tổng chuyển khoản làm chốt ca lỗi 500.** FR20, MH34 tr.76–77. Hai bàn B03, B06 mỗi bàn một phần giá thử 500.000.000.000 đ trong miền của DishForm. Mỗi hóa đơn chuyển khoản 567.000.000.000 đ hợp lệ. Xem trước có tổng 1.134.000.000.000 đ, lệch két 0 đ. POST xác nhận trả HTTP 500, DataError, SQLSTATE 22003. Vẫn hai hóa đơn đã thu trong ca, 0 biên bản và 0 CHOT_CA. `apps/reports/services.py` hàm shift kiểm chênh lệch đã sửa ở B06 nhưng `apps/reports/models.py` giới hạn tổng chuyển khoản ở 12 chữ số. Đây là ca cực trị, không xuất hiện trong tải giá demo thông thường. Đề xuất kiểm miền từng tổng trước lưu và thống nhất giới hạn với TV4. Chưa thử tràn các cột tổng khác.

Trong log thử, hai cờ sau mã HTTP của receipt và invoice-xml lần lượt là có tên cũ và có tên mới. Kết quả trên không chứng minh đã in giấy.

## Kiểm tra PostgreSQL

- So sánh local_fields có cột với get_table_description trên cả 20 bảng nghiệp vụ, không có sai khác tên cột. Có 34 migration gồm 19 của dự án và 15 của Django. Tám app có migration, kitchen xử lý trên bảng dòng món và tác vụ của orders. Bảng luot_doi_ban bổ sung cho UC08, ngoài 19 bảng mô tả từ 3.4 đến 3.22. Đã kiểm trực quan quan hệ Order → ChiTietOrder, HoaDon → ChiTietHoaDon, yêu cầu duyệt, kiểm toán và chốt ca trong Hình 3.15–17.
- Truy vấn pg_indexes xác nhận one_open_order theo bàn khi DANG_MO, one_live_bill theo order khi TAM_TINH hoặc DA_THANH_TOAN, unique_shift, hai chỉ mục chuẩn hóa tên tài khoản và món theo danh mục. Trigger audit_append_only đang bật. Khóa unique_shift chỉ bắt khoảng giống hệt, chồng lấn do shift kiểm dưới khóa. BR12 dùng khóa bàn kết hợp truy vấn khoảng hẹn. Không suy từ số ràng buộc ra toàn bộ tính đúng của quy tắc liên bảng.
- accounts.0004 và menu.0002 kiểm trùng trước tạo chỉ mục. `test_upgrade_stops_on_conflicts_and_preserves_rows` kiểm cả trường hợp dừng và bảo toàn dữ liệu. tables.0004 thêm cờ khu mặc định bật. Kiểm tra DB thử không áp dụng thay đổi vào DB demo chính.

## Truy vết theo chức năng

Đối chiếu log 196 test PostgreSQL trong 119,049 giây. Các tên test dưới đây bỏ tiền tố test_. Tất cả mẫu được nêu đều có trong lượt chạy. Chúng cho thấy các nhánh đã kiểm, không bảo đảm mọi ngoại lệ hoặc nghiệm thu phần cứng. BR14 áp dụng cho cả bảng. Có đúng 28 mã UC01–20 và UC22–29 trong các dòng “Mã use case” của báo cáo, không gán UC21 cho MH31.

| FR | UC | BR | App, xử lý và mẫu test đạt |
|---|---|---|---|
| 01 | 01–03 | 14 | accounts, đăng nhập, đăng xuất, đổi mật khẩu, tc14_1_roles, tc14_2_denied, uc01_lock, uc02_uc03 |
| 02 | 15 | 03,12 | reservations.save_ticket, br12_create_edit_and_move, br03_hold_grace_and_sweep_restart |
| 03 | 16 | 03,12 | reservations.cancel và sweep, cancel_release_and_audit_atomic, br03_restart_after_downtime_and_rollback |
| 04 | 17–18 | 02,03 | reservations.check_in và sơ đồ orders, d1_arrived_while_busy_then_reassign, wrong_customer_blocked_open_and_checkin. Theo D1, check-in và mở order tách hai bước |
| 05 | 04 | 01,02 | orders.open_table, br01_independent_postgresql_sessions, br02_other_states |
| 06 | 05 | 01,11 | orders.send_items và static/menu.js, br11_partial_all_sold_replay_price, batch_rollback_retry |
| 07 | 06–07 | 04,11 | kitchen.operate và approvals.decide, exchange_partial_retry_print_original, free_finished_and_delivered, kitchen_finish_races_approval |
| 08 | 08 | 05,06 | tables.change_tables, tc05_1_move_and_lost_response, tc05_2_to_5, tc06_1_all_five_lines_and_additional_table, tc06_2_group_rejected_and_audit_failure_rolls_back |
| 09 | 09–11 | 02,06,07,13 | kitchen.operate và billing.queue, request_close, clean. delivery_queue_and_permissions, r1, r6, r4_tc06_4. Theo D3, bàn phụ sang Đang dọn cùng bàn chính trước khi Trống |
| 10 | 12 | 11,14 | kitchen, uc12_same_dish_two_batches_on_page_and_fragment, board_socket_role_and_read_only |
| 11 | 13 | 04 | kitchen.operate, duplicate_commands_and_competing_decisions, c03_uc13_retry_keeps_original_order_and_time |
| 12 | 14 | 11 | kitchen.stock, br11_only_waiting_and_new_batches, stock_races_partial_cancellation |
| 13 | 19–20 | 10,13 | billing.draft, price và pay, r1, r2_tc10_1. Chờ, Đang làm hoặc Xong đều chặn thu |
| 14 | 19–20 | 07,10 | billing.split_items, divide và request_close, tc07_1_split_items_by_dish, tc07_2_divide_equally_for_four, tc07_3_unallocated_items_rejected, r5. D2 chỉ chia hiển thị, thu chung một lần |
| 15 | 22 | 08 | billing.discount, promotion_value, r3, voucher_conditions_and_final_recheck, c08_uc22_last_program_use |
| 16 | 19,23 | 06,09 | billing.pay và receipt, rollback_retry_and_reprint, two_cashiers_one_receipt. Tiền mặt, chuyển khoản, kết hợp có test. C10 chờ K80 |
| 17 | 06–07,10,19,24–25 | 04,07–09 | approvals và billing.decide, approval_rollback_split_and_duplicate, void_refund_next_shift_and_replace, loss_first. Theo C09 chỉ thu ngân lập hủy, quản lý khác quyết định |
| 18 | 26–28 | 01,02,05,11 | menu, tables, accounts, uc26_price_change_keeps_don_gia_of_existing_lines, uc27_grid_cell_cannot_hold_two_tables, uc28_lock_unlock_and_no_self_lock, B01–03, B07–08 |
| 19 | 29 | 09 | reports.views.revenue, mixed_and_same_day_void, later_void_and_change, partial_cancellation_by_ordered_quantity_and_date, no_orders_in_period |
| 20 | MH34, mở rộng 1 | 09 | reports.shift, b04_historical_cashier, b04_refund_after_role_change, tc09_5_shift_difference_requires_note_only_on_confirmation. Chọn khoảng ca đã kết thúc, chưa ép mốc 15:30 hoặc 22:30 như lịch tr.35 |
| 21 | 19 nhánh 5c | 09,10 | billing.views.invoice_xml, b10_tc10_3_demo_xml. Chỉ XML minh họa theo quyết định Khánh |

### Đối chiếu số học

- TC10-1, TC07. Phí 50.350 đ, giảm 100.700 đ đúng 10% của 1.007.000 đ. VAT 76.532 đ bằng 8% của 956.650 đ. Tổng 1.033.182 đ bằng 626.886 + 406.296 hoặc 3 × 258.295 + 258.297. Giảm 100.701 đ phải duyệt. Ca C02 kiểm tổng từng cột, không phần âm.
- UR10 theo giá nêu trong yêu cầu. 50.000 + 2.500 = 52.500 đ, trước giảm có VAT 4.200 đ thành 56.700 đ. Giảm 6.000 đ tức 12% tiền món nên cần duyệt. VAT mới là 8% × 46.500 = 3.720 đ. Tổng 50.220 đ khớp 20.000 + 30.220. Đây là phép tính kỳ vọng độc lập.
- MH06 tính hóa đơn còn hiệu lực theo ngày thu, số hủy theo ngày duyệt. MH34 giữ biên bản cũ, hoàn khác ca cho người thu gốc theo D4. Test B04 kiểm hoàn 50.000 đ tiền mặt và 74.740 đ chuyển khoản đúng một lần, biên bản gốc không đổi, từ chối ca chồng lấn. Đây là điều chỉnh đối soát trong ứng dụng, chưa chứng minh chuyển tiền hoàn qua ngân hàng.
