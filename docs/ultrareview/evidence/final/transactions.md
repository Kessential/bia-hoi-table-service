# Kiểm chứng giao dịch, quyền và phiên

Ngày 14/12/2026, main `3d7dec4ad382fdbf94e0acb1ed0dc15bf40eac95`. Đọc bảng 1.25 trang in 36–37, UC02 trang 43, UC05 nhánh 8a và §3.1 trang 104 của main-1.pdf. D04 theo quyết định UC28 trong docs/decisions.md. Các phép bổ sung dùng stack riêng `biafv73`, Google Chrome headless với context riêng, dữ liệu mẫu. Không tính các phép này vào 196 test Django của suite chung. Không ghi nhận nghiệm thu cá nhân.

## Tranh chấp PostgreSQL

Chạy script tạm bằng `python manage.py shell` trên web thử, dùng `setup_databases` tạo mới `test_fvbrdfaca2` và `seed_demo`. Mỗi cặp dùng `PaymentRights.contend` trong apps/billing/test_fix01.py. Server xác nhận PID khác nhau và bên sau đã chờ khóa bằng `pg_blocking_pids` trước khi commit bên đầu. Không thay giá hoặc trạng thái trực tiếp để tạo kết quả. Dùng service thật để mở bàn, gửi, chế biến, giao, tạm tính và thu. Riêng phép thử tranh lượt dùng fixture chương trình FVB giảm 10%, giới hạn 1 lượt.

| Thứ tự giữ khóa | Kết quả đọc lại sau giao dịch và retry |
|---|---|
| A02 gửi trước khi gộp vào A01, A03 gộp trước khi gửi | Dòng A02 thuộc order A01, truy ngược đúng order A02. Gửi A03 bị từ chối. Cả hai order phụ DA_GOP. Gửi lại lệnh gộp vẫn 2 log GOP_BAN, 1 dòng và 1 lượt gửi. |
| Chuyển B01 → B02 khi đang gửi bằng dữ liệu cũ | Gửi bị chặn. Order thuộc B02, B01 DANG_DON. Retry chuyển vẫn 1 CHUYEN_BAN. |
| Đang làm, quản lý duyệt hủy trước bếp hoàn thành | DA_HUY và DA_DUYET, đúng 1 HUY và 1 DUYET. Lệnh hoàn thành bị từ chối. |
| Bếp hoàn thành trước duyệt hủy | XONG và CHO_DUYET, 0 log quyết định tại thời điểm xung đột. Sau đó từ chối yêu cầu và giao món. |
| Hai thu ngân cùng hóa đơn B02, bên thắng thử lại | Một bên bị chặn. 1 hóa đơn DA_THANH_TOAN, 1 THU_TIEN. 20.000 đ mặt + 25.360 đ chuyển khoản = 45.360 đ. |
| Chốt trùng, sau đó thử khoảng chồng lên kỳ vừa chốt trong lúc đọc lại kỳ này | Trùng trả cùng biên bản. Chồng lấn bị từ chối. 1 CHOT_CA, 1 biên bản, chênh 0 đ. |
| B05 và B06 cùng tranh lượt FVB cuối | B05 thu 41.040 đ, B06 TAM_TINH. 1 THU_TIEN cho hai mã hóa đơn thử. |

Các service thay đổi bàn khóa bàn theo mã rồi order theo mã. Khi ghi thu, apps/billing/services.py kiểm lại vai trò trên nhân viên đã khóa. apps/reports/services.py khóa nhân viên và xét ca nửa mở. apps/orders/events.py đăng ký phát qua transaction.on_commit. Kết quả trên chỉ bao phủ các thứ tự đã ép.

Đối chiếu thêm suite 196/196 của phiên chính, cụ thể

- FIX-01, `PaymentRights` kiểm đủ 4 thứ tự D01. Khi quyền hoặc khóa thay đổi trước, không ghi THU_TIEN và snapshot hóa đơn, order, bàn không đổi. Khi thu trước, một log THU_TIEN đứng trước log đổi, chốt 124.740 đ. B04 bảo toàn lịch sử dù đổi vai trò, kiểm hoàn khác ca và không tự chốt.
- FIX-02, `FreeAndLoss` kiểm Bỏ về trước khép miễn phí, thất thu 453.600 đ, có HUY cho từng yêu cầu miễn và DUYET cho Bỏ về. Miễn trước buộc tính lại. Lỗi ghi nhật ký hoàn tác, không phát sự kiện. `DiscountRefresh` kiểm rollback không phát refresh và sau commit phát đúng một lần khi bỏ giảm.
- `test_tc06_2_group_rejected_and_audit_failure_rolls_back`, `test_batch_rollback_retry`, `test_rollback_retry_and_reprint` đạt. Lỗi ghi nhật ký lúc thu giữ DANG_MO, TAM_TINH và bàn phụ DA_GOP. Đây là tiêm lỗi trong transaction, chưa thử cắt nguồn máy chủ.

## Quyền và NFR07

Django Client với năm phiên riêng đã xác thực bằng force_login, kiểm độc lập với test đăng nhập thật `test_tc14_1_roles`. GET 10 đường × 5 vai trò, 13 mã 200 và 37 mã 403, không sai kỳ vọng. Lễ tân vào lịch và sơ đồ, phục vụ vào sơ đồ, bếp vào bếp, quản lý vào duyệt món, doanh thu và ba trang quản trị. Quản lý và thu ngân cùng vào thanh toán và đối soát. Chưa quét toàn bộ quyền POST cho từng tổ hợp.

ASGI và Redis với WebsocketCommunicator, 5 work + 3 board + 2 billing + 1 service cho mỗi phiên. Đúng vai trò nhận 11 kết nối, sai vai trò có 44 lần bị từ chối 4403. RoleSession nạp lại phiên khi có thông điệp, BoardSession kiểm lại trước refresh.

- D03, SessionActivity và SocketActivity dùng giờ giả. Thao tác phút 25 ở MH06, lịch sử thanh toán và lịch đặt vẫn nhận 200 phút 31. Heartbeat giây 1.799 hợp lệ, giây 1.800 đóng 4403. Thao tác nhập được gộp trong 10 giây theo static/workspace.js, có thể lệch gần 10 giây so với phím cuối.
- D04, 5 test AccountSessions. Khóa quản trị chặn đăng nhập, HTTP, heartbeat và reconnect, mở khóa giữ hạn cũ. Khóa tạm chỉ ngăn đăng nhập mới. `test_uc01_lock` và `test_uc01_parallel` kiểm khóa sau 5 lần sai, mốc 900 giây. BCryptSHA256PasswordHasher trong config/settings.py và test_seed_repeat xác minh kiểu hash.
- BR14 kiểm giao dịch, người thực hiện, thời điểm, lý do theo test_br14_audit, các ca D01 và C01. Constraint nhat_ky_kiem_toan_check_0 chặn lý do trống với DUYET, TU_CHOI, HUY. Chưa chứng minh 100% mọi nhánh và lưu 12 tháng. NFR07 còn thiếu bằng chứng.

## Chrome bổ sung và đối chiếu DB cổng 18973

- D05, hai phiên phục vụ. Nhập 3 khách A01, chuyển A02, phiên hai mở A02. Sơ đồ cập nhật CO_KHACH và giữ 3 khách A01. Khi offline nút mở bị khóa, phiên hai mở A03. Khi nối lại A03 thành CO_KHACH, A01 vẫn 3 khách. Nháp form MH10 chỉ trong trang.
- D06, thêm Đậu chiên A03. Hủy đăng xuất ở MH11 giữ 1 phần, đồng ý ở MH10 về đăng nhập. Đăng nhập lại cùng người vẫn 1 phần. Cần JavaScript và localStorage.
- NFR05, thử đầu A03 tìm thông báo sau nối lại hết thời gian chờ, DB ghi đúng 1 dòng và 1 lượt. Đo lại B01 với tiêu chí dòng xuất hiện tại bếp và giỏ phục vụ về 0. Bật offline bằng Playwright ở context phục vụ, gửi Đậu chiên, sau 30.043 ms giỏ còn 1 phần. Từ khi bật mạng lại tới HTTP 200 là 39 ms, bếp có dòng sau 182 ms, giỏ về 0 sau 210 ms. Trong ngưỡng 5 giây ở mẫu này. Chưa thử Wi-Fi thật. `test_fallback_slip_to_ipp_queue` dùng hàng đợi mô phỏng.
- NFR06, B01 gửi Rau xào, nhận HTTP 200 ở lớp mô phỏng mạng sau đó bỏ phản hồi trước khi tới trang. Trang tự gửi lại. Hai POST, đúng 1 dòng Rau xào. DB của cả A03, B01 và B05 có 4 lượt, 4 dòng, trong đó B01 chỉ có 1 Đậu chiên và 1 Rau xào.
- D02, mở B05 cho 4 khách, gọi và phục vụ Đậu chiên, áp dụng KM10 qua service. Ba context thu ngân cùng mở MH30 ở tổng 41.040 đ. Phiên đầu bỏ giảm. Phiên chưa sửa tự chuyển 45.360 đ, phiên đang nhập giữ 50.000 đ và hiện cảnh báo. Cố thu tổng cũ trả 409 và vô hiệu nút thu. DB TAM_TINH 45.360 đ, 0 THU_TIEN.
- NFR06, dùng hai phiên mới của cùng thu ngân mở lại B05, nhập 50.000 đ ở cả hai. Sau POST đầu nhận 302 tới trang in ở lớp mô phỏng mạng, chặn phản hồi này trước trình duyệt rồi gửi lại từ phiên hai. Nhận 302 tới trang in. DB chỉ có 1 hóa đơn và 1 THU_TIEN, tiền khách đưa 50.000 đ, thực thu 45.360 đ đúng tổng, cả order và hóa đơn DA_THANH_TOAN, bàn DANG_DON. Sai số 0 đ trong các mẫu kiểm tra. Không suy rộng thành cam kết cho mọi giao dịch.
