# Ma trận P0

Nguồn main-1.pdf trang 41, §2.5, bảng 1.21, 3.23–29, 4.1–7 và phụ lục A. Kế hoạch nhóm mục 9 giao TV5 triển khai toàn bộ. Cột TV là người cần xác nhận nội dung, gồm cả phân công đề xuất cho ca bổ sung. Các dòng có bằng chứng kỹ thuật ghi kết quả theo mốc. Nhóm chưa nghiệm thu. Khi triển khai thay dấu — cuối dòng bằng đường dẫn code, test và kết quả có ngày.

Có 28 UC. Danh mục bỏ qua UC21. Giữ tách tiền dưới UC19/20, chốt ca theo FR20. MH và TC ghi phần số, khoảng sau dấu … dùng cùng tiền tố. P là ca đề xuất. LT, PV, B, TN, Q lần lượt là lễ tân, phục vụ, bếp, thu ngân, quản lý. Mọi thao tác chịu BR14, thử cả gọi trực tiếp sai quyền. J là nhat_ky_kiem_toan khi duyệt, từ chối, hủy hoặc chuyển/gộp. Y là yeu_cau_duyet. H gồm hoa_don và chi_tiet_hoa_don khi lập chi tiết. D là chi_tiet_order. Xem [từ điển](data-model.md) và [quyết định](decisions.md).

| Quy tắc | UC và nhánh, xử lý dự kiến | Vai trò | MH | Bảng ghi | TC hoặc ca bổ sung | TV | Code, test, kết quả |
|---|---|---|---|---|---|---|---|
| BR14 | UC01 Đăng nhập, chặn tài khoản khóa trước kiểm tra khóa tạm | Tất cả | 40 | nhan_vien, phiên | 14-1…2 | TV5 | [Tài khoản](../apps/accounts/views.py), [hồi quy P7](p7/bang-chung/hoi-quy.txt) |
| BR14 | UC02 Đăng xuất, từ chối phiên cũ | Tất cả | chung | phiên | P02 tải lại | TV5 | [Tài khoản](../apps/accounts/views.py), [hồi quy P7](p7/bang-chung/hoi-quy.txt) |
| BR14 | UC03 Đổi mật khẩu, từ chối mật khẩu cũ sai | Tất cả | chung | nhan_vien | P03 thử lại | TV5 | [Tài khoản](../apps/accounts/views.py), [hồi quy P7](p7/bang-chung/hoi-quy.txt) |
| BR01/BR02 | UC04 Mở bàn Trống hoặc đúng phiếu đã check-in → Có khách, một order mở | PV | 10 | ban, orders | 01-1…2,02-1…4 | TV2 | [Code](../apps/orders/services.py), [test P3](../apps/reservations/tests.py), [kết quả](#kiem-thu-p3) |
| BR01/BR11 | UC05 Gọi thêm cùng order, gửi lại cùng lượt, cảnh báo món vừa hết | PV | 11 | D, luot_gui_bep, tac_vu_dong_mon nếu thay | 01-3,11-1…4, TC-TV3-10…14,16 | TV2/TV3 | [Code](../apps/orders/services.py), [test P3](../apps/reservations/tests.py), [kết quả](#kiem-thu-p3) |
| BR04 | UC06 Hủy Chờ trực tiếp, Đang làm chờ duyệt, đổi qua UC05, 4b miễn phí món lỗi Xong hoặc Đã phục vụ khi duyệt | PV/Q | 21/22/11 | D,Y,J,tac_vu_dong_mon | TC-TV3-01…09,14…16 (nhóm UC06/07/13) | TV3 | [P4](#kiem-thu-p4) |
| BR04/BR14 | UC07 Duyệt → Đã hủy, từ chối giữ món, chặn nếu đã Xong | Q | 22 | D,Y,J,tac_vu_dong_mon | 14-3, P07 tranh với bếp | TV3 | [P4](#kiem-thu-p4) |
| BR05 | UC08 Chuyển sang Trống đủ chỗ, nguồn Đang dọn, cấm chuyển nhóm | PV | 10/41 | ban,orders,J | 05-1…5 | TV5 | [P5](#kiem-thu-p5) |
| BR06 | UC08 Gộp bàn Có khách, phụ Đã gộp, sai một bàn giữ cả nhóm | PV | 10/42 | ban,orders,D,J | 06-1…5 | TV5 | [P5](#kiem-thu-p5) |
| BR04/BR13 | UC09 Xong → Đã phục vụ, ghi người và giờ một lần | PV | 11 | D | P09 giao lặp | TV2/TV3 | [P4](#kiem-thu-p4) |
| BR13 | UC10 Yêu cầu → Chờ thanh toán, liệt kê món chặn | PV | 10 | ban | 13-1…2 | TV2/TV4 | [P6](#kiem-thu-p6) |
| BR09/BR14 | UC10 3b đóng order chưa từng có món theo R6 | PV/Q | 10/33 | Y,J,orders,ban | P10 duyệt và từ chối | TV2/TV4 | [P6](#kiem-thu-p6) |
| BR06 | UC11 Đang dọn → Trống, từ chối bàn còn khách | PV | 10 | ban | 06-4 + P11 | TV2 | [P6](#kiem-thu-p6) |
| BR11 | UC12 Xem hàng bếp, tải lại khi nối mạng | B | 20 | đọc | P12 so với server | TV3 | [P4](#kiem-thu-p4) |
| BR04 | UC13 Chờ → Đang làm → Xong, chặn nhảy bước | B | 20 | D,tac_vu_dong_mon | P13 gửi lặp | TV3 | [P4](#kiem-thu-p4) |
| BR11 | UC14 Báo hết, dòng Chờ bị ảnh hưởng → Hết món, mở lại cờ bán | B | 20 | mon_an,D | 11-2…4 | TV3 | [P4](#kiem-thu-p4) |
| BR03/BR12 | UC15 Đặt, giữ từ −30 phút, từ chối cùng bàn cách dưới 2 giờ | LT/hệ thống | 01/02 | phieu_dat,ban | 03-5,12-1…3 | TV1 | [Code](../apps/reservations/services.py), [test P3](../apps/reservations/tests.py), [kết quả](#kiem-thu-p3) |
| BR03/BR12 | UC16 Sửa hoặc hủy phiếu đã xác nhận, giữ cũ nếu xung đột | LT | 01/02 | phieu_dat,ban,J | 12-4, P16 hủy | TV1 | [Code](../apps/reservations/services.py), [test P3](../apps/reservations/tests.py), [kết quả](#kiem-thu-p3) |
| BR02/BR03 | UC17 Check-in đúng phiếu, quá +15 phút chưa trình diện → Không đến, 3a bàn bận | LT/hệ thống | 01/10 | phieu_dat,ban nếu hết hạn | 03-1…4,02-1 | TV1/TV2 | [Code](../apps/reservations/services.py), [test P3](../apps/reservations/tests.py), [kết quả](#kiem-thu-p3) |
| BR02 | UC18 Xem sơ đồ, đối chiếu sau đổi bàn | LT | 10 | đọc | P18 tải lại | TV1 | [Code](../apps/orders/views.py), [test P3](../apps/reservations/tests.py), [kết quả](#kiem-thu-p3) |
| BR09/BR10/BR13 | UC19 Thu đủ → khóa hóa đơn, đóng order và chuyển nhóm sang dọn, chặn thu lặp | TN | 30 | H,orders,ban,khuyen_mai nếu dùng | 09-1…2,10-2…3 | TV4 | [P6](#kiem-thu-p6) |
| BR09/BR14 | UC19 3a đóng không thu R5, 7c Bỏ về ghi thất thu, từ chối giữ mở | TN/Q | 30/33 | Y,J,H,orders,ban | 09-6, P19 phân biệt R5/R6 | TV4 | [P6](#kiem-thu-p6) |
| BR07 | UC19/20 Tách món hoặc chia đều, chặn thiếu phân bổ | TN | 31 | H theo D2 | 07-1…3 | TV4 | [P6](#kiem-thu-p6) |
| BR10/BR13 | UC20 Lập tạm tính chỉ tính Đã phục vụ, R1 chặn cả khi xác nhận | TN | 30 | H | 10-1,13-1…2 | TV4 | [P6](#kiem-thu-p6) |
| BR08 | UC22 Kiểm tra hạn và lượt, R2 áp trực tiếp, R3 gửi duyệt | TN | 30 | H,Y | 08-1…2,08-5,14-4 | TV4 | [P6](#kiem-thu-p6) |
| BR09 | UC23 In K80, in lại không thu lại | TN | 32 | đọc | P23 lỗi in | TV4 | [P6](#kiem-thu-p6) |
| BR08/BR14 | UC24 Duyệt giảm vượt ngưỡng hoặc từ chối về 0 | Q | 33 | Y,H,J | 08-3…4 | TV4 | [P6](#kiem-thu-p6) |
| BR09/BR14 | UC25 Hủy có lý do, thay từ lịch sử nếu cần, giữ trạng thái bàn | Q/TN lập thay | 33/30 | H,Y nếu có,J | 09-3…4 | TV4 | [P6](#kiem-thu-p6) |
| BR11 | UC26 Quản lý thực đơn, giữ giá dòng cũ | Q | 03 | danh_muc,mon_an | P26 đổi giá | TV1/TV3 | — |
| BR01/BR05 | UC27 Quản lý bàn và khu vực, kiểm tra sức chứa | Q | 04 | ban,khu_vuc | P27 số chỗ sai | TV1 | — |
| BR14 | UC28 Quản lý nhân viên, khóa rồi thử đăng nhập | Q | 05 | nhan_vien | P28 | TV1/TV5 | — |
| BR09 | UC29 Xem doanh thu, loại hóa đơn hủy | Q | 06 | đọc | P29 đối chiếu ca | TV1/TV4 | [P6](#kiem-thu-p6) |
| BR09/BR14 | FR20 Chốt ca, Q xác nhận, chặn chốt lặp | TN/Q | 34 | bien_ban_chot_ca,hoa_don_huy_trong_ca,J | 09-5 | TV4 | [P6](#kiem-thu-p6) |

## Phi chức năng

Kết quả thực thi P7 có ở [biên bản chín ca](p7/nghiem-thu.md). TV5 đo và lưu bằng chứng cho từng TC-NFR cùng số theo bảng 4.5. Vai trò và bảng ghi kế thừa các UC tương ứng. Kết quả kỹ thuật NFR05 ghi ở [kiểm thử P4](#kiem-thu-p4).

| Mã | Luồng và phép kiểm | Ngưỡng |
|---|---|---|
| NFR01 | UC05→12, 20 lượt LAN | ≥19 lượt hiện trong 3 giây |
| NFR02 | UC20/23, 15 món, K80 | tải ≤2 giây, in ≤3 giây |
| NFR03 | đa vai trò, 20 thiết bị, 30 bàn, 160 khách | không timeout, CPU <70% |
| NFR04 | toàn hệ thống, tuần nghiệm thu 10:00–22:30 | ≥99,5% |
| NFR05 | UC05 ngắt Wi-Fi 30 giây lúc gửi | giữ nháp, đồng bộ ≤5 giây, không trùng |
| NFR06 | UC08/19 lỗi giữa giao dịch | hoàn tác, lệch 0 đồng. Mất phản hồi sau commit thì đọc lại |
| NFR07 | UC01/02 và nhật ký | sai 5 lần khóa 15 phút, nhàn 30 phút hết phiên, kiểm tra bcrypt và lưu nhật ký ≥12 tháng |
| NFR08 | MH10/11 trên tablet 8–11 inch | nút ≥44×44 px, học ≤30 phút |
| NFR09 | vận hành CSDL, phục hồi thử từ bản 23:00 và nhật ký giao dịch | RTO ≤30 phút, RPO ≤15 phút |

## Ca bổ sung theo quyết định TV5 ngày 09/12/2026

Kết quả theo từng mốc ở cuối tài liệu. Kế thừa vai trò, màn hình và bảng ghi của UC tương ứng.

- TV1, BR03, UC17. Hẹn 19:00, khách đến 19:15 khi bàn bận. Chạy hết hạn hai lần lúc 19:16 vẫn giữ phiếu, không đổi bàn đang bận. Đối chứng khách vắng theo TC03-2. Sau khi có bàn, check-in rồi UC04 mới tạo order. Áp dụng hai bước này cho TC02-1 và TC03-1.
- TV4, BR07/10, UC19/20. Điều chỉnh TC07-1 cho demo thành chia phần và thu chung đúng một lần. Kiểm tra 12,49 → 12 và 12,50 → 13 đồng. TC07-2 giữ ba phần 258.295 và phần cuối 258.297 đồng.
- TV4, BR08/09, UC25. Hủy hóa đơn đã dùng lượt cuối, kiểm tra còn một lượt và tra được mã cũ. Gửi lại không tăng lượt. Thử từ chối hủy và lỗi giữa giao dịch, cả hai giữ nguyên lượt. Hủy sau chốt chỉ điều chỉnh ở ca phát sinh.

## Chạy xuyên suốt

Theo kế hoạch nhóm và bảng 4.6, đặt B05 → check-in → mở → gọi → bếp báo hết và nhận món khác → quản lý duyệt hủy món Đang làm → mở B06 có món rồi gộp → thử BR13 trước khi giao hết → giao, tính giảm và tách theo tổng cuối, thu và in → kiểm tra cả hai bàn Đang dọn → thống kê và đối soát. Giữ ít nhất một món tính tiền. Chạy riêng chuyển bàn và các ngoại lệ để không đổi kịch bản năm phút.

## Bằng chứng P2 trên PostgreSQL ngày 09/12/2026

Các ca dưới đây ở apps/accounts/tests.py. Hai lớp Foundation và ConcurrentLogin dùng dữ liệu riêng với DB demo.

| Yêu cầu | Màn hình, code | Test và kết quả |
|---|---|---|
| UC01, BR14, TC14-1 | MH40, LoginForm, Backend, work | test_tc14_1_roles kiểm tra cả năm vai trò. test_disabled kiểm tra khóa quản trị. Đạt |
| UC01, NFR07 | Backend.authenticate | test_uc01_lock, test_uc01_parallel kiểm tra lần sai thứ năm, hạn khóa giữ nguyên, đăng nhập đúng tại hạn và 5 kết nối đồng thời. Đạt |
| UC02, UC03, NFR07 | LogoutView, Change, ChangeForm, session DB | test_uc02_uc03, test_csrf, test_nfr07_socket_idle. Đạt |
| BR14, TC14-2 | /work/THU_NGAN/, require_role, record_event | test_tc14_2_denied nhận 403 và từ chối ghi từ phục vụ. Đạt ở màn hình điều hướng P2. Kiểm tra lại endpoint thu tiền tại P6 |
| BR14, NFR07 | RoleSession, socket_actor, nhat_ky_kiem_toan | test_br14_websocket kiểm tra origin, vai trò, đăng xuất và heartbeat. test_br14_audit kiểm tra lý do và nhật ký chỉ ghi thêm. Đạt |
| BR01, NFR05, nền dữ liệu | Order, LuotGuiBep, Ban, seed_demo | test_br01_nfr05, test_seed_repeat kiểm tra khóa ghép, order mở duy nhất, sức chứa, mật khẩu băm và seed giữ dữ liệu đã sửa. Đạt |
| TC14-3, TC14-4 | UC07 hủy món đang làm, UC giảm giá vượt quyền | TC14-3 có kết quả ở [P4](#kiem-thu-p4). TC14-4 xem [P6](#kiem-thu-p6). |

<a id="kiem-thu-p3"></a>

## Kiểm thử P3 ngày 09/12/2026

Codex chạy 14 test P3 trên DB test PostgreSQL. Các tên dưới đây thuộc [bộ test P3](../apps/reservations/tests.py). Đạt kỹ thuật cho phần đã chạy, chờ TV1/TV2 nghiệm thu giao diện và nghiệp vụ.

| Quy tắc, ca gốc | Ca thực thi và kết quả quan sát |
|---|---|
| UC15–16, BR12, TC12-1…4 | `test_br12_create_edit_and_move` chặn 119 phút và nhận 120 phút khi tạo, sửa, đổi bàn. Giữ bàn và giờ cũ khi lỗi. `test_uc15_search_validation_and_calendar` kiểm tra lọc theo chỗ, lịch, điện thoại, giờ mở cửa. |
| UC16, BR03/BR14 | `test_cancel_release_and_audit_atomic` hủy phiếu tương lai vẫn giữ chỗ của phiếu hiện tại. Hủy đúng phiếu trả bàn Trống. Lỗi ghi nhật ký hoàn tác, hủy lại thành công chỉ có một bản ghi. |
| UC17, BR02/BR03, TC03, D1 | `test_br03_hold_grace_and_sweep_restart` kiểm tra trước và đúng −30 phút, đúng +15 phút và sau đó một micro giây. `test_worker_catches_up_after_process_restart` chạy hai tiến trình worker kế tiếp trên DB test. `test_d1_arrived_while_busy_then_reassign`, `test_arrived_wait_for_original_table` kiểm tra giữ thời điểm trình diện, xếp bàn khác hoặc chờ bàn cũ qua hạn. |
| UC04/17/18, TC01-1…2, TC02-1…4 | `test_wrong_customer_blocked_open_and_checkin`, `test_br02_other_states` và `test_http_reserved_and_walkin_to_waiting` kiểm tra đúng khách, tách hai vai trò, xem sơ đồ và trạng thái cấm. `test_br01_independent_postgresql_sessions` kiểm tra hai PID backend, một lần mở thành công và đúng một order. |
| UC05, TC01-3, phần P3 của TC11, BR11/BR14, NFR05/06 | `test_br11_partial_all_sold_replay_price` ghi món hợp lệ, trả cảnh báo món hết, giữ giá cũ, người và thời điểm gọi. Gửi lại sau đổi trạng thái trả kết quả gốc. Từ chối cùng mã khác nội dung hoặc người gửi. `test_batch_rollback_retry` gây lỗi giữa ghi dòng và lưu lượt, xác nhận hoàn tác rồi thử lại. Hai luồng HTTP có hai lượt riêng trên cùng order. |
| BR14, MH01/02/10/11 | `test_http_roles_validation_csrf` kiểm tra endpoint theo vai trò, CSRF và dữ liệu sau thao tác bị từ chối. Kiểm tra giao diện và hồi quy ghi ở [mục 12](../PLAN.md). |

Phần tích hợp MH20, đổi/làm lại và phục hồi sau commit có kết quả ở [P4](#kiem-thu-p4).

<a id="kiem-thu-p4"></a>

## Kiểm thử P4 ngày 09/12/2026

| BR/NFR và ca đối chiếu | UC, màn hình và code | Bằng chứng kỹ thuật |
|---|---|---|
| BR04, BR14 · TC-TV3-01…09, 15–16, TC14-3 | UC05/06/07, MH11/21/22 · [thao tác dòng](../apps/kitchen/services.py), [quyết định](../apps/approvals/services.py), [gửi thay thế](../apps/orders/services.py) | Hủy, đổi, tách một phần, từ chối, chặn duyệt khi bếp đã báo Xong. Miễn phí trước/sau giao và làm lại. Thử cùng mã, hai quyết định tranh chấp và lỗi ghi nhật ký. Kiểm tra cặp HUY trên dòng và DUYET trên yêu cầu có chung mã và lý do. |
| BR04, BR14 · P09, P12, P13 | UC09/12/13, MH10/11/20 · [HTTP](../apps/kitchen/views.py), [WebSocket](../apps/kitchen/consumers.py) | Chặn sai vai trò và lệnh ghi trên WebSocket. Kiểm tra người, thời điểm và kết quả khi gửi lại. Ba hồ sơ Firefox chạy qua bắt đầu, từ chối hủy, duyệt hủy một phần, hoàn tất và giao món. |
| BR11 · TC11-2…4, TC-TV3-10…14 | UC05/13/14, MH11/20 · [tình trạng bán](../apps/kitchen/services.py), [thực đơn](../static/menu.js) | Báo hết chỉ chuyển dòng Chờ, giữ dòng Đang làm và ghi cảnh báo cho quản lý. Lượt hỗn hợp ghi dòng còn bán. Mở lại cho lượt mới, giữ dòng Hết món cũ. |
| NFR05 · TC-NFR05 | UC05/06/12/13, MH11/20/21 · [lượt gửi](../apps/orders/services.py), [đồng bộ](../static/board.js), [phiếu dự phòng](../templates/slip.html) | Firefox mất phản hồi sau commit, ngoại tuyến 30 giây rồi nhận kết quả cùng mã. DB có một lượt duy nhất. Phiếu giữ số lượng ban đầu sau tách dòng. Kiểm thử hàng đợi IPP giả lập. |

Bộ [test P4 trên PostgreSQL](../apps/kitchen/tests.py) và [nhật ký chạy trong mục 12](../PLAN.md) ghi bằng chứng kỹ thuật. TV3 phụ trách nghiệm thu nghiệp vụ.

<a id="kiem-thu-p5"></a>

### Kiểm thử P5 · UC08

Nguồn là UC08 trang 62–64, hình 3.13–14 và 3.34–35, BR14 trang 132, bảng 4.3 và mục E của kế hoạch nhóm. Áp dụng [D3](decisions.md). [Giao dịch](../apps/tables/services.py), [MH41/42](../apps/tables/views.py), [test PostgreSQL](../apps/tables/tests.py).

| Ca | Điều kiện và bằng chứng |
|---|---|
| TC05-1, BR14 | B03 có 4 khách sang B07 có 6 chỗ. Giữ mã order và số khách, B03 Đang dọn. Gửi lại cùng mã chỉ có một nhật ký. |
| TC05-2…5 | B09 thiếu chỗ, B10 Có khách, B11 Đã đặt, B15 Chờ thanh toán đều bị chặn. Bộ MH41 riêng dùng B07 chỉ có 2 chỗ. |
| TC06-1 | Gộp 3 dòng và 2 dòng, đối chiếu cả 5 mã. Kiểm riêng dòng đã hủy, đổi món, yêu cầu miễn phí chờ duyệt và làm lại sau gộp. |
| TC06-2/3/5 | Một bàn phụ Trống hủy cả lượt. Bàn phụ chỉ dẫn về order chính, POST gọi riêng bị chặn. Bàn chính chỉ gộp thêm, bị chặn khi chọn làm phụ của nhóm khác. |
| TC06-4, D3 | Trong giao dịch đóng thử order, kiểm tra bàn chính và phụ cùng Đang dọn, xóa liên kết nhóm hiện hành và giữ liên kết order lịch sử. |
| BR14, UC08 6a/7a | Hai nhân viên, hai kết nối PostgreSQL tranh một đích. Thử sai vai trò qua HTTP/service, chọn lặp, chọn chính mình, sai mã order và lỗi khi ghi nhật ký. |
| Hai phiên Chrome | Hai phiên đăng nhập độc lập cùng chọn A02 từ B03 và B06. Chuyển từ B03 thành công, gửi lại đúng POST nhận 302. B06 nhận 409 và danh sách mới. Gộp B06 vào A02, mở thực đơn từ bàn phụ tới order chính. Phiên di động 390 × 844 không tràn ngang. |

**Sau P6.** Chạy lại TC06-4 qua thu tiền UC19 và đóng không thu UC10/UC19, cả nhánh duyệt, từ chối và gửi lại. Kiểm tra đúng số lần thu, trạng thái order, hóa đơn và mọi bàn trong nhóm. Chạy UC11 để trả bàn về Trống sau dọn, kiểm tra lịch sử gộp sau khi mở lượt mới.

Ngày 09/12/2026, bộ Django/PostgreSQL đạt 51/51, gồm 10 test P5 và 41 test P2–P4. Smoke P1 đạt. Chi tiết môi trường tại [nhật ký bàn giao](../PLAN.md#12-nhật-ký-bàn-giao-giữa-các-phiên).

<a id="kiem-thu-p6"></a>
## Kiểm thử P6 ngày 09/12/2026

Đối chiếu báo cáo trang in 22–23, bảng 1.21 trang 29–30, UC19–25, UC29, hình 3.30–32 trang 161–162 và bảng 4.4. Áp dụng [D2–D4](decisions.md) cho khác biệt với TC07-1 và quy trình E trong kế hoạch nhóm. Sáu ca R1–R6 được viết trước [service thanh toán](../apps/billing/services.py). Xem [test PostgreSQL](../apps/billing/tests.py), [HTTP](../apps/billing/views.py), [đối soát](../apps/reports/services.py) và [thống kê](../apps/reports/views.py).

| Luật, ca | Bằng chứng kỹ thuật |
|---|---|
| R1 · TC13-1…2 | Kiểm tra ba trạng thái chặn ở UC10. Đưa lại dòng Xong sau lập tạm, cả lập lại và thu đều bị chặn. |
| R2 · TC07, TC08-1, TC10-1 | Bảy dòng mẫu, loại hủy và miễn phí. T 1.007.000, P 50.350, G 100.700, VAT 76.532, tổng 1.033.182 đồng. Tách theo số lượng ra 626.886 và 406.296. Thiếu phân bổ bị từ chối. Chia bốn ra 258.295 ba lần và 258.297 lần cuối. |
| R3 · TC08-2…5, TC14-4 | Vượt ngưỡng một đồng phải duyệt. Kiểm tra từ chối, duyệt, rút, hạn, giờ, số khách, mức tối thiểu, cộng dồn và lượt cuối. |
| R4 · TC09-1…4, TC14-2 | Sai quyền HTTP 403. Hai thu ngân trên hai kết nối tranh cùng order, một người thu thành công. Lỗi ghi nhật ký hoàn tác thu hoặc hủy. Gửi lại POST sau commit và mở bản sao giữ một lần thu. Duyệt hủy, hoàn lượt và lập thay khi bàn đã mở lượt mới. |
| R5/R6 · TC06-4 | UC19 do thu ngân đề nghị khi chỉ còn hủy, hết, miễn phí. UC10 do phục vụ đề nghị khi chưa từng có dòng. Từ chối giữ mở, duyệt đóng không thu và không thất thu. Cả hai nhánh và nhánh thu dùng closing_group, trả từng bàn qua UC11. |
| TC09-6 | Quay lại phục vụ hủy tạm tính. Duyệt Bỏ về ghi riêng khoản thất thu. |
| TC09-5, UC29, D4 | Bộ dữ liệu tổng hợp MH34 có 28 hóa đơn hiệu lực, 1 hủy, tiền mặt 14.650.000, chuyển khoản 18.920.000, giảm 1.420.000. Quỹ 2.000.000, đếm 16.650.000, lệch 0. Kiểm tra quyền chốt, chốt lặp, hủy khác ca và doanh thu loại bản hủy. |
| TC10-2…3, UC23 | Thu kết hợp 500.000 và 533.182. Kiểm tra nội dung VietQR và ảnh SVG với dữ liệu giả. Lưu dữ liệu doanh nghiệp, tải XML demo. Chưa xác minh ngân hàng, máy in vật lý, phát hành hoặc gửi email. |

### Kết quả thực thi

- Bộ hồi quy PostgreSQL đạt 67/67 trong 212,719 giây, gồm 51 ca P2–P5 và 16 ca P6. Smoke P1 đạt sau khi nạp lại web.
- PostgreSQL đã chạy riêng 16/16 ca trong `DecisionTable` và `CashierContention`. Lượt sau cập nhật tổng hủy trên MH34 mất 14,485 giây. TC09-5 dùng dữ liệu tổng hợp để kiểm tra phép cộng của ca. Hóa đơn bị hủy trị giá 1.033.182 đồng. TC10-1 kiểm tra công thức riêng từ bảy dòng món.
- Hai phiên Chrome độc lập ở 1.024 và 390 px trên ASGI, PostgreSQL tạm và Redis. Thu ngân gửi đề nghị vượt ngưỡng, quản lý từ chối, thu ngân áp KM10 và chia đều. Nhận 1.100.000 đồng, trả 66.818 đồng. Mở bản sao, gửi hủy, duyệt hủy, chốt và đọc lại biên bản có một hóa đơn hủy, lệch 0. Lượt này dùng một dòng giả có cùng tổng B05. Kiểm tra riêng phần hiển thị tổng hủy bổ sung sau lượt Chrome bằng Django Client.
- PDF do Chrome in có một trang 227,04 × 567,12 pt, nhãn Bản sao, tiền món, phí, giảm, VAT, tổng và tiền thừa đọc được. NFR02 về tốc độ in trên thiết bị thực vẫn chờ đo.

### Câu hỏi để Khánh trao đổi với TV4

1. TV4 xác nhận R1–R6 và MH30–34 theo D2–D4 được chứ? MH31 đang chia theo tỷ trọng tiền món, làm tròn tổng lũy kế từng nhóm đến đồng rồi lấy hiệu. Cách này giữ đúng tổng kể cả khi chia số lượng một dòng.
2. Khi hoàn ở ca sau, demo ghi điều chỉnh tại thời điểm duyệt hủy cho thu ngân trên hóa đơn gốc. Nếu người trả tiền ở két khác, nhóm muốn ghi nhận ở két nào?
3. Với TC10-2…3, nhóm có nghiệm thu VietQR dữ liệu giả, xác nhận thủ công, XML demo và PDF qua hộp in không? Nếu cần phát hành và gửi thật, nhóm dùng môi trường thử của nhà cung cấp nào?

<a id="kiem-thu-p7"></a>

## Nghiệm thu kỹ thuật P7 ngày 09/12/2026

Người chạy tất cả các dòng dưới đây là **Codex**, trên PostgreSQL P7. Năm vai trò dùng năm browser context đăng nhập thật. Lệnh ghi qua HTTP có phiên và CSRF, Chrome hiển thị kết quả. Hồi quy chạy trên DB test khác. Nguồn nghiệp vụ là bảng 4.4, bảy bước bảng 4.6, bảng 4.7, phụ lục A và mục 9 kế hoạch nhóm. Kịch bản dùng giờ hẹn sắp tới trong giờ mở cửa, cùng 4 khách trên B05 thay cho mốc minh họa 19:00. Áp dụng D1–D4. [Số liệu SQL sau ca](p7/bang-chung/doi-soat.txt) · [67 ca hồi quy](p7/bang-chung/hoi-quy.txt).

| Mã gốc / bước | Dữ liệu, mong đợi | Thực tế và trạng thái | Bằng chứng |
|---|---|---|---|
| E2E-1 · TC12, BR12 | LT đặt B05, 4 khách rồi gửi trùng giờ. Chỉ một phiếu hợp lệ | Đạt. Phiếu Đã xác nhận, lần sau báo cách dưới 2 giờ | [MH01](p7/hinh/MH01.png), [phiếu](p7/hinh/MH02.png) |
| E2E-2 · TC02-1, TC03-1, BR01–03 | LT xác minh số thử, PV mở đúng phiếu B05 | Đạt. Order #1 gắn B05, ban đầu 4 khách. Hồi quy kiểm một order khi tranh mở | [MH11](p7/hinh/MH11.png), [test P3](../apps/reservations/tests.py) |
| E2E-3 · TC11, TC-TV3, BR11 | B05 gọi Đậu chiên, Gà rang và Rau xào. A01 gọi Nước suối. Bếp báo hết rau | Đạt. MH20 hiện dòng Chờ, rau chuyển Hết món và bị loại khỏi tiền món | [MH20](p7/hinh/MH20.png), [HĐ #1](p7/hinh/MH32.png) |
| E2E-4 · TC14-3, BR04/14 | Bếp bắt đầu gà. PV xin hủy, Q duyệt, giữ đậu để thu | Đạt. Yêu cầu HUY_MON của #1 đã duyệt, gà không tính tiền. Ca ghi đủ người, giờ và lý do ở mẫu nhật ký | [MH22](p7/hinh/MH22.png), [đối soát](p7/bang-chung/doi-soat.txt) |
| E2E-5 · TC05, TC06, BR05/06 | Chuyển A01 sang B05 đang có khách phải bị chặn. Chuyển sang B06, rồi gộp B06 vào B05 | Đạt. Đích sai trả 409. Order #2 giữ 2 khách khi chuyển, sau gộp #2 Đã gộp, #1 có 6 khách, mang cả nước suối sang | [MH41](p7/hinh/MH41.png), [MH42](p7/hinh/MH42.png), [MH10](p7/hinh/MH10.png) |
| E2E-6a · TC13-1…2, BR13 | Yêu cầu thu khi còn món chưa giao. Sau đó bếp hoàn tất và PV giao đậu, nước | Đạt. Yêu cầu sớm nhận 409. Sau giao, lập HĐ #1 với 2 dòng, tiền món 50.000 đồng | [MH30](p7/hinh/MH30.png) |
| E2E-6b · TC07-2, TC08-2…3, BR07/08/10 | Chia hai, đề nghị giảm 6.000 trên 50.000 (>10%), duyệt rồi chia lại | Đạt theo D2. Phí 2.500, VAT 3.720. Hai phần 25.110, tổng 50.220. Một hóa đơn hiệu lực trên #1 | [MH33](p7/hinh/MH33.png), [MH31](p7/hinh/MH31.png) |
| E2E-6c · TC09-1…2, TC10-2, TC06-4 | Tiền mặt 20.000 + chuyển khoản 30.220. Mở bản in, kiểm cả nhóm và dọn | Đạt trong demo. VietQR giả, K80 PDF một trang. B05/B06 cùng Đang dọn. PV dọn cả hai và bàn chuyển đi A01, hết liên kết nhóm | [MH32](p7/hinh/MH32.png), [trước dọn](p7/hinh/MH10-don.png), [sau dọn](p7/bang-chung/doi-soat.txt) |
| P7-R6 · UC10/11 | A02 #3 chưa có món. Q từ chối đề nghị đầu, duyệt đề nghị tiếp | Đạt. Lưu cả hai quyết định. #3 đóng không thu, dọn được, không phát sinh HĐ hoặc thất thu | [đối soát](p7/bang-chung/doi-soat.txt) |
| P7-R5 · UC19/11 | B02 #4 có một dòng đã hủy. TN đề nghị đóng không thu | Đạt. Q duyệt, #4 đóng không thu, B02 về Trống, không phát sinh HĐ hoặc thất thu | [đối soát](p7/bang-chung/doi-soat.txt) |
| P7-HUY · TC08-4, TC09-3…4 | A03 #5, nước 10.000. Q từ chối giảm 2.000, thu rồi hủy HĐ #2 riêng | Đạt. HĐ #2 giữ lịch sử 11.340 đồng, giảm 0 và Đã hủy. HĐ #1 vẫn hiệu lực | [đối soát](p7/bang-chung/doi-soat.txt) |
| E2E-7 · TC09-5, UC29, FR20 | TN đối soát, Q xem doanh thu và chốt. Quỹ 2.000.000, đếm 2.020.000 | Đạt. 1 hóa đơn hiệu lực, 1 hủy, doanh thu 50.220, tiền mặt 20.000, chuyển 30.220, giảm 6.000, lệch 0 | [MH06](p7/hinh/MH06.png), [MH34](p7/hinh/MH34.png) |

Kết quả trên là một bộ dữ liệu E2E riêng. Bộ bảy dòng với tổng 1.033.182 đồng của bảng 4.4 được chạy lại qua hồi quy P6. Mã gốc TC07-1 yêu cầu thu từng hóa đơn con, nghiệm thu demo dùng một lần thu theo D2. Bảng 4.7 thống kê mã ca thiết kế, còn 67 là số phương thức test Django thực thi. Xem [TC-NFR01…09, lỗi và câu hỏi nghiệm thu](p7/nghiem-thu.md) và [gói ghép báo cáo](p7/bao-cao.md).

### Hồi quy sau review P7 ngày 09/12/2026

Khánh chốt [ba quy tắc demo](decisions.md). Codex tái hiện đủ bốn ca lỗi trên bản trước sửa. Sau sửa, 30/30 test của hai module đạt trên PostgreSQL. Lượt Chrome dùng dữ liệu giả và các phiên riêng trên stack kiểm thử. Xem mục 12 của [PLAN](../PLAN.md) để đối chiếu lượt toàn dự án.

| BR, UC, MH | Hồi quy và kết quả |
|---|---|
| BR06/14, UC08/10, MH42, mở rộng TC06 | [test_tc06_pending_close_blocks_entire_merge](../apps/tables/tests.py) kiểm yêu cầu ở bàn chính và bàn phụ cuối danh sách. HTTP 409 giữ nguyên cả nhóm, sau từ chối có thể gộp. Chrome hiện lý do khi gửi biểu mẫu mở từ trước. |
| BR04/13, UC06/19, MH30, mở rộng TC13 | [test_uc19_pending_free_blocks_payment_until_denied và test_uc19_approved_free_requires_repricing](../apps/billing/tests.py) kiểm từ chối rồi thu, duyệt rồi lập lại tạm tính. Chrome hiển thị yêu cầu và khóa nút dù tiền khách đưa đã đủ. |
| BR09/14, FR20, MH34, mở rộng TC09-5 | [test_tc09_5_shift_difference_requires_note_only_on_confirmation](../apps/billing/tests.py) kiểm thừa và thiếu 20.000 đồng, xem trước, từ chối ghi chú trắng, nhật ký và chốt lặp. Chrome chốt được sau khi bổ sung giải trình. |

## FIX-05 · 14/12/2026

[Đối chiếu tám mã, bằng chứng và giới hạn](ultrareview/fixes/FIX-05.md). Các ca mở rộng chạy trên PostgreSQL với dữ liệu giả.

| Căn cứ | Màn hình và code | Test và kết quả |
|---|---|---|
| FR18, UC26, BR11/14 | MH03, MH11 · menu.services.set_category_visible, orders.services.send_items | [test_b07_*](../apps/menu/tests.py) đạt, giữ món cũ và cờ riêng, kiểm quyền, rollback và tranh chấp |
| FR18, UC27, BR01/02/05/14 | MH04/10 · tables.services.set_area_active, Ban.in_service | [AreaAdmin và AreaRace](../apps/tables/test_fix05.py) đạt 7/7, kiểm quyền, gửi lặp, rollback, tranh chấp, cập nhật sơ đồ, giữ cờ bàn |
| FR19, UC29, TC09-4/5 | MH06 · reports.views.revenue | [RevenueTests](../apps/reports/test_fix05.py) đạt cho tiền kết hợp và ngày hủy. Hủy một phần tính theo số phần và ngày gọi, kỳ trống không chia cho 0 |
| FR15, UC22/24, BR08/14, TC08 | MH30 · billing.services.available_programs, discount, promotion_value, decide, pay | [test_c08_*](../apps/billing/tests.py) đạt kể cả hai hóa đơn tranh lượt cuối |
| FR21, UC19 5c, UC23, TC10-3, TC-NFR02 | MH30/32 · billing.views.invoice_xml, receipt | [test_b10_*, test_c10_*](../apps/billing/tests.py) đạt cho XML demo và in lại. Đã chấp nhận XML cho demo, chưa nghiệm thu K80 hay phát hành thật |
| FR17, UC25, BR09/14, TC09-3/4 | MH30/33 · billing.services.request_void, decide | [test_c09_*](../apps/billing/tests.py) đạt cho thu ngân lập, quản lý quyết định, lỗi nhật ký và lặp. Cấm tự quyết định sau khi đổi vai trò |
| UC01/28, TC-NFR07 | MH05 · accounts.services.set_locked, socket_actor | [AccountSessions](../apps/accounts/test_fix05.py) đạt khi khóa và rollback. Mở khóa giữ phiên còn hạn, phiên đã hết hạn bị từ chối |

## Final Verification · 14/12/2026 · main 3d7dec4

| Yêu cầu | Đối chiếu hiện tại | Bằng chứng |
|---|---|---|
| FR01–21, UC01–20 và UC22–29, BR01–14 | 9 app, 20 bảng nghiệp vụ, 196/196 test. Không thêm UC21 | [Ánh xạ FR → UC → BR → code và test](ultrareview/evidence/final/business.md), [suite](ultrareview/evidence/final/tests.txt) |
| BR01–14, UR10, MH01/02/10/11/20/22/30–34/06 | Chrome năm vai trò, B05 thu 50.220 đ, chênh 0 đ | [Đối chiếu](ultrareview/verification-report.md#ur10), [DB](ultrareview/evidence/final/ur10.txt) |
| FR16/17/20/21, UC19/23/25, TC09, TC14 | B04/D01 kiểm riêng 8/8, hoàn khác kỳ. Còn hai lỗi S2 đề xuất về chứng từ cũ và tổng chuyển khoản | [Giao dịch](ultrareview/evidence/final/transactions.md), [tồn đọng](ultrareview/findings.md#final-verification) |
| TC-NFR01–09, FIX-01–06 | Đã đo UI, tải, mất mạng, rollback và khôi phục cục bộ. Chưa đủ căn cứ nghiệm thu mọi NFR | [Báo cáo](ultrareview/verification-report.md), [ma trận](ultrareview/verification-matrix.md) |

## Sau Final Verification · Bản làm việc 14/12/2026

| Yêu cầu | Triển khai | Kiểm chứng |
|---|---|---|
| FR16/21, BR09, UC23 | billing.pay lưu ten_mon_khi_thu, MH30/32, tra cứu và XML dùng tên đã lưu | test_uc23_reprint_preserves_name_at_payment đạt |
| FR20, TC09-5 | reports.BienBanChotCa và shift, mở rộng tổng, giữ kiểm tra B06 | test_fr20_shift_total_exceeds_single_bill_limit đạt |
| NFR08, E01 | templates/slip.html | [Chrome 5 khổ và hai ca S2](ultrareview/findings.md#kiem-tra-sau-sua). Suite PostgreSQL 198/198 |
