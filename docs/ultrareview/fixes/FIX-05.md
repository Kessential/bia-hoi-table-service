# FIX-05 · Quản trị, báo cáo, thanh toán và phiên

14/12/2026 · Codex · Mốc kiểm tra lại `main` tại `49c1dd2`, cây sạch, đã có FIX-01–04 và UI V6. [Sổ phát hiện](../findings.md) giữ bằng chứng lịch sử ở `93e7bcf`. Số trang dưới đây là trang in của [báo cáo](../../../main-1.pdf). [Kế hoạch nhóm](../../../Kế-hoạch-bài-tập-lớn-Hệ-thống-quản-lý-phục-vụ-bàn.pdf) mục 9 kết thúc demo bằng thống kê sau thanh toán. Kịch bản này không chứng minh đã phát hành hóa đơn điện tử hoặc in thành công.

## Đối chiếu trước khi sửa

Bảng này ghi nhận phương án **trước khi Khánh trả lời**. Xem [quyết định ngày 14/12](../../decisions.md) và [kết quả sau khi chốt](#sau-khi-khánh-chốt).

| Mã và căn cứ | Thực tế và [quyết định đã có](../../decisions.md) | Sai lệch, lựa chọn và khuyến nghị | Ảnh hưởng và phần cần Khánh chốt |
|---|---|---|---|
| B07 · FR18 tr.35, UC26 tr.79, bảng 3.6 tr.134, MH03 tr.149, BR11/14, TC14-2 về quyền | MH03 chỉ sửa tên, xếp danh mục và ngừng từng món. UC05 đã kiểm cờ danh mục. Ngày 11/12 chốt giữ giá lịch sử. | Thiếu thao tác rõ trong FR18. Đổi riêng cờ danh mục để giữ cờ bán, hết món và đơn giá của từng món. | Chặn lượt mới kể cả trang cũ. Bếp tiếp tục xử lý dòng cũ. Không cần đổi bảng hay chốt thêm. |
| B08 · FR18, UC27 2a tr.80, bảng 3.4–5 tr.133–134, BR01/02/05/14, P27 | Quyết định 11/12 áp dụng cho bàn. MH04 có thêm, sửa khu. Khu chưa có cờ. | Mô tả cho ngừng khu nhưng luồng chính chỉ thêm/sửa. Có thể giữ từng bàn. Nếu cần đóng cả khu, nên thêm cờ riêng mặc định bật để giữ được khu rỗng và trạng thái từng bàn khi mở lại. | Cần chốt phạm vi. Đề xuất khóa khu rồi các bàn theo mã, từ chối toàn bộ nếu có khách, chờ thanh toán, đang dọn, gộp, đã đặt, phiếu tương lai hoặc khách còn chờ. Cần kiểm cả việc chuyển bàn, đặt chỗ và thêm bàn trong lúc đóng. |
| B09 · FR19 tr.35, UC29 tr.81, Hình 3.24 tr.151, UC25 tr.75, BR09/14, TC09-4/5 | MH06 khớp mockup nhưng thiếu ba chỉ số FR19. D4 giữ biên bản và điều chỉnh ở ca duyệt hủy. | Tách tiền theo hai khoản thực thu trên hóa đơn còn hiệu lực. Đếm riêng số hóa đơn được duyệt hủy theo ngày duyệt, không trừ lần nữa. Đề xuất đo số phần hủy trên số phần gọi cùng kỳ vì hủy một phần có thể tách dòng. | Giữ nguyên MH34. Cần chốt mẫu số và mốc kỳ. Lý do hủy hiện theo ngày ghi HUY, có thể khác ngày gọi. |
| B10 · FR21 tr.36, UC19 5c tr.68, BR09/10, TC10-3 tr.175 | README xác định XML minh họa. MH30 lưu thông tin doanh nghiệp, MH32 cho tải HoaDonDemo. | UC19 còn yêu cầu phát hành và gửi. Chỉ kiểm XML với chứng từ đã thu, không kết nối dịch vụ. | Đề xuất chấp nhận giới hạn demo. PLAN §10 còn chờ TV4 về nghiệm thu. |
| C08 · FR15 tr.35, UC22 tr.71–72, UC24, BR08/14, TC08-1…5 tr.173–174 | MH30 chỉ có nhập mã hoặc số tiền. Mã chương trình và voucher mẫu cùng là KM10. | UC22 nêu rõ hai đường. Thêm lựa chọn riêng, giữ nhập tay cho voucher. Không đưa mã dùng một lần ra danh sách. | Không cần chốt thêm. Kiểm lại sau khóa khi áp, duyệt, thu. Giữ ngưỡng 10% và lịch sử. |
| C09 · FR17 tr.35, UC25 tr.74–75, MH30/33 tr.160–162, BR09/14, TC09-4 | request_void nhận thu ngân, decide nhận quản lý. D4 chốt hoàn lượt và ca, chưa chốt tự duyệt. | UC25 bước 1 còn cho quản lý lập. Có thể giữ phân vai demo hoặc mở quyền lập và yêu cầu quản lý khác quyết định. Đề xuất cách sau để tránh tự duyệt kể cả sau đổi vai trò. | Cần chốt. Nếu quản lý lập cần quản lý thứ hai. Giữ người lập, người quyết định, thời gian và lý do trong giao dịch. |
| C10 · FR16, UC23 3a tr.72–73, UC19 6a tr.68, BR09, TC-NFR02 tr.177 | MH32 gọi window.print(). Không có phản hồi hàng đợi K80. D4 cấm thu lại khi in lại. | Hướng dẫn kiểm giấy, kết nối rồi in bản sao. Đóng hộp thoại không cho biết kết quả. Máy in bếp là luồng riêng. | Không cần chốt để bổ sung hướng dẫn. Cần máy thật thử mất kết nối, hết giấy, phục hồi và đo thời gian. |
| D04 · UC01 tr.43, UC28 2b tr.80–81, bảng 3.9 tr.135–136, BR14, TC-NFR07 tr.177 | Quyết định 11/12 cấm tự khóa và giữ nhật ký. Backend lọc trạng thái, hash phiên theo mật khẩu. FIX-04 gia hạn theo hoạt động. | Khóa quản trị chưa làm đổi hash. Có thể giữ phiên còn hạn hoặc buộc đăng nhập lại. Đề xuất thu hồi phiên cũ bằng phiên bản đăng nhập, giữ khóa tạm 5 lần sai trong 15 phút độc lập. | Cần chốt hiệu lực sau mở khóa. Nếu thu hồi cần kiểm cả kết nối im lặng, quyền thu sau khi chờ khóa và nâng cấp tài khoản đã khóa. |

## Bằng chứng vòng đầu

- **B07** · Hai test ban đầu thất bại do POST trả 400 và thiếu ghi nhật ký. Thêm ca nhãn ẩn khi sửa món. Sửa `apps/menu/{forms,views,services,tests}.py` và `templates/admin_menu.html`. Gửi đích ẩn/hiện tường minh. Khóa danh mục, chỉ ghi nhật ký khi đổi cờ. Bốn ca mới kiểm quyền, rollback, trạng thái từng món, gửi từ trang cũ và hai yêu cầu ẩn đồng thời. Bộ menu, orders, kitchen đạt 34/34.
- **B09** · Hai test trước sửa thiếu khóa cash trong context, sau sửa đạt 2/2. `apps/reports/views.py`, `apps/reports/test_fix05.py`, `templates/revenue.html`, `static/screens/mh06.css`. Cộng tiền mặt sau trả thừa và chuyển khoản trong cùng truy vấn với doanh thu. Kiểm quyền, thu kết hợp gửi lặp, hủy cùng ngày, khác ngày và kỳ trống. Số hủy đếm mã hóa đơn khác nhau, chỉ lấy yêu cầu HUY_HOA_DON đã duyệt.
- **B10, C08, C10** · `apps/billing/tests.py` kiểm XML trước sửa đã đạt, gồm ký tự đặc biệt, quyền và trạng thái. Hai test chọn chương trình và một test hướng dẫn in thất bại. Sửa `apps/billing/{services,views}.py`, `templates/bill.html`, `static/screens/mh30.css`, `templates/receipt.html`. Bốn ca đầu đạt sau sửa. XML giữ nguyên, không phát hành hay gửi email.
- **D04** · `apps/accounts/test_fix05.py` đạt 3/3 khi khóa quản trị, khóa tạm và lỗi ghi nhật ký. Phép thử riêng trên hai phiên bếp và socket mở trước khóa cho thấy sau mở khóa GET /kitchen/ trả 200 cả hai lần và socket nhận heartbeat.ack. Trong lúc khóa, HTTP chuyển hướng và WebSocket đóng 4403 khi kiểm quyền. Heartbeat không gia hạn phiên.
- **B08** · Phép thử riêng trên bản sao với tài khoản quản lý gửi `area-off` tới MH04 nhận 400. Sau thu, bàn Đang dọn nhận `table-off` và trả 302. `apps/tables/services.py` chặn bàn có khách, chờ thanh toán, đã đặt, nhóm gộp và phiếu tương lai nhưng không chặn riêng Đang dọn. Không dùng vòng lặp ngừng từng bàn để thay thao tác cấp khu vì sẽ mất thông tin bàn nào ngừng từ trước. Chưa sửa schema.
- **C09** · Phép thử riêng xác nhận chỉ thu ngân lập, chỉ quản lý quyết định. Đổi người lập sang vai trò quản lý rồi gọi `decide` thành công, cùng mã nhân viên ở hai trường và có một DUYET. Đây là đường tự duyệt cần chốt. Test mới `test_c09_uc25_void_permissions_and_audit` trong `apps/billing/tests.py` đạt với luồng hai người, sai quyền, lý do trống, lỗi ghi nhật ký, gửi lặp và giữ đúng người, giờ, lý do. Chưa mở thêm quyền.

## Trạng thái bàn giao

| Mã | Trạng thái | Phần còn lại |
|---|---|---|
| B07 | FIXED AND VERIFIED | MH03 và bảo toàn dữ liệu đã kiểm kỹ thuật |
| B08 | FIXED AND VERIFIED | Cờ khu độc lập, chặn khu bận và giữ cờ bàn |
| B09 | FIXED AND VERIFIED | Đủ ba chỉ số FR19 theo kỳ đã chốt |
| B10 | ACCEPTED DEMO LIMITATION | Khánh chấp nhận XML minh họa đã đối chiếu. Không phát hành thật |
| C08 | FIXED AND VERIFIED | Đã kiểm chọn chương trình, nhập tay và tranh lượt cuối |
| C09 | FIXED AND VERIFIED | Thu ngân lập, quản lý khác quyết định |
| C10 | BLOCKED BY HARDWARE | Đã có hướng dẫn và kiểm in lại. Chưa có tín hiệu trạng thái máy in hoặc nghiệm thu K80 |
| D04 | FIXED AND VERIFIED | Hành vi sẵn có phù hợp, đã kiểm phiên còn hạn và hết hạn |

## Kiểm chứng vòng đầu

Bản sao `git archive HEAD` riêng, cấu hình sinh mới, Podman Compose `biafix05kh` trên cổng 18951, PostgreSQL 17, Redis 7.4 và image web đã kiểm UI V6. Mount bản sao apps, templates, static và config. Chỉ chạy migrate, seed_demo --scenario trên DB thử. Không sửa lịch sử migration, không thêm thư viện. Dùng DB test khác nhau cho các nhóm chạy song song.

- Trước sửa `python manage.py test --noinput` đạt 158/158. Hồi quy accounts và billing.test_fix01 đạt 51/51, billing đạt 52/52 trước khi thêm test C09. TC08 đổi điều kiện trước duyệt giữ yêu cầu chờ, hai thu ngân tranh lượt cuối chỉ một hóa đơn được thu. Chặn nhập đồng thời mã và tiền giảm, trước trả 302, sau trả 409.
- FIX-01 giữ quyền thu và biên bản theo người thu gốc. FIX-02 giữ luồng cập nhật giảm giá, kiểm tổng cũ và tính chia. FIX-03 giữ khóa dữ liệu, tách món theo mã và xử lý lệnh bếp cũ. FIX-04 giữ gia hạn theo thao tác, kiểm quyền socket và CSS vùng chạm V6.
- Chrome headless, quản lý và thu ngân, mỗi bản 8 màn hình hoặc trạng thái × 5 chiều rộng 375, 390, 768, 1024 và 1440 px. Không tràn chiều ngang toàn trang. Kiểm Enter, Escape, xác nhận ẩn và hiện lại, ArrowDown chọn KM10, Tab sang voucher. Thử áp rồi bỏ giảm bằng cả hai cách trên D02 ở cả năm khổ. Nút danh mục, xác nhận và ô chọn cao 36 px ở 1440, 44 px khi giả lập cảm ứng. Giữ CSS chung 32/36/40 px trên desktop.
- MH06 dữ liệu giả hiển thị 478.340 đ tiền mặt + 224.740 đ chuyển khoản = 703.080 đ, bằng doanh thu trước sửa. MH32 D14 dùng hàm thay thế để đếm một lần gọi print khi mở bản sao. Chế độ CSS print ẩn hướng dẫn. Chỉ có POST /activity/ theo FIX-04, không có POST thu tiền. Kiểm riêng hai GET in lại giữ nguyên hóa đơn và đúng một THU_TIEN.
- Để thử tiếp C10, dùng K80 với hóa đơn giả đã thu. Kiểm từng tình huống hết giấy và mất kết nối, xem thông báo hàng đợi, khôi phục, kiểm lệnh còn treo trước khi in lại. Đối chiếu nhãn Bản sao, số bản thực in, thời gian và một lần thu duy nhất. Chưa có căn cứ để ứng dụng tự báo lỗi thiết bị từ window.print().

Lượt tích hợp đầu chưa thu được tổng kết nên không tính làm bằng chứng. Sau khi thêm ca C09, chạy lại trên bản sao cùng mã nguồn bằng `podman compose exec -T web python manage.py` với các lệnh sau.

| Lệnh | Kết quả |
|---|---|
| `check` | Không có lỗi |
| `makemigrations --check --dry-run` | No changes detected |
| `test --noinput` | 174/174 trong 100,567 giây, gồm 158 test gốc và 16 test mới |
| `git diff --check` và `git diff --cached --check` tại repo | Đạt, không stage |

Đã dừng web, Redis và PostgreSQL của biafix05kh, giữ volume. Bốn dịch vụ demo ban đầu vẫn chạy. Sau khi nhận quyết định, mở lại stack này để thử nâng cấp trên dữ liệu đã tạo.

## Sau khi Khánh chốt

Ngày 14/12/2026, tiếp tục cùng mốc `49c1dd2`. Khánh xác nhận năm lựa chọn. Căn cứ nghiệp vụ tại [decisions.md](../../decisions.md), ánh xạ tại [data-model.md](../../data-model.md). B07, C08 và giới hạn C10 giữ kết quả vòng đầu.

### B08 · Ngừng khu vực

- Trước sửa, sáu ca B08 thất bại. Sau sửa đạt 6/6 và 82/82 khi chạy cùng tables, reservations, orders, kitchen, menu. Kiểm thêm phát hiện MH10 cập nhật lưới nhưng thanh khu vực còn dữ liệu cũ. Ca thứ bảy thất bại trước sửa và bộ B08 đạt 7/7 sau khi cập nhật cả thanh khu vực.
- `apps/tables/{models,services,forms,views,test_fix05}.py` và `templates/admin_tables.html` giữ độc lập hai cờ. Khi đổi cờ khu, khóa khu rồi khóa các bàn theo mã. Kiểm trạng thái, nhóm gộp, order mở, phiếu chưa dùng còn cần chỗ theo FIX-03. Từ chối toàn bộ nếu vướng. Không thay đổi cờ bàn, không phát sự kiện trước commit. Kiểm gửi lặp, rollback khi lỗi BR14, biểu mẫu cũ và tranh chấp với đặt hoặc mở bàn. Nếu một bàn đang dọn đã bị ngừng riêng, cần dùng lại bàn và báo dọn xong trước khi ngừng khu.
- `apps/orders/{services,views}.py`, `apps/reservations/{forms,services,views}.py`, `apps/kitchen/views.py` lọc khu ở các luồng phục vụ. Kiểm lại cờ khi ghi kể cả từ trang cũ. `templates/floor.html`, `templates/floor_grid.html`, `templates/floor_areas.html` cập nhật danh sách khu khi nhận trạng thái mới.
- Nâng cấp trên volume thử đã nạp ca mẫu. `python manage.py migrate --plan` chỉ có [tables.0004](../../../apps/tables/migrations/0004_khuvuc_dang_su_dung.py). Sau `python manage.py migrate`, 3/3 khu bật. So số dòng và mã kiểm tra nội dung từng bảng theo thứ tự ổn định, bỏ riêng cột mới. Cả 23 bảng ngoài nhóm django_* khớp, gồm 30 bàn, 8 phiếu, 13 order, 31 dòng, 9 hóa đơn và 33 bản ghi kiểm toán. Chưa áp dụng vào DB demo. Khi triển khai cần nâng cấp schema trước khi dùng mã mới và nạp lại web, worker theo README. Không hạ migration khi cần giữ trạng thái ngừng khu.

### B09 · Tỷ lệ hủy theo số phần

Hai ca mới thất bại trước sửa vì thiếu dữ liệu tỷ lệ. Sau sửa `apps.reports.test_fix05` đạt 4/4. Dùng tổng có điều kiện trên cùng tập dòng theo ngày gọi, kể cả phần đã hủy. Gọi hôm qua ba phần, hủy một hôm nay rồi gửi lại cùng mã cho 1/3 = 33,33% ở hôm qua, 0/2 ở hôm nay. Lý do hủy chỉ xuất hiện hôm nay. Kỳ không gọi món hiển thị thông báo, không chia cho 0. MH06 trên dữ liệu giả cho 1/42 = 2,38%. Không đổi doanh thu hoặc biên bản chốt ca.

### B10, C09 và D04

- B10 đạt tiêu chí XML demo Khánh chấp nhận dựa trên test đối chiếu vòng đầu. FR21 ngoài demo chưa được triển khai.
- C09 bổ sung kiểm tra mã người lập ở `apps/billing/services.py`, hiển thị lý do ở `apps/billing/views.py` và `templates/billing_desk.html`. Trước sửa, POST tự quyết định sau đổi vai trò trả 302. Sau sửa, cả duyệt và từ chối trả 403, yêu cầu còn chờ, không có nhật ký quyết định sai. Quản lý khác từ chối có nhật ký BR14. Hai ca C09 trong `apps/billing/tests.py` đạt.
- D04 không cần đổi cách xác thực. Sửa chú thích `apps/accounts/services.py` và bổ sung hai ca trong `apps/accounts/test_fix05.py`. Trước mốc hết hạn 10 giây, phiên HTTP cũ và socket im lặng trong thời gian khóa dùng lại được sau mở. Đúng hạn, HTTP 302 và socket 4403, đăng nhập mới thành công. `apps.accounts.test_fix05 apps.accounts.test_fix04` đạt 12/12.

### Kiểm tra Chrome bổ sung

- Cùng năm khổ vòng đầu, so MH04, MH06, MH10 và MH33 với UI V6. Dùng web tạm từ `49c1dd2` trên cổng 18952 cho ảnh trước của MH10 và MH33, chỉ trên stack thử. Nút ngừng khu cao 36 px ở desktop và 44 px khi giả lập cảm ứng. Enter mở, Escape đóng hộp xác nhận. Khu demo bận trả 409.
- Quản lý ngừng Sân trong khi phục vụ đang xem khu đó. MH10 về Tất cả, giảm 30 xuống 27 bàn, bỏ tên khu và tham số lọc cũ. Dùng lại khu hiển thị 30 bàn. Thử lại với nháp hai khách A01, cảnh báo nháp cũ vẫn hiện. Kiểm cả năm khổ.
- MH33 trước sửa hiện nút quyết định cho cả hai quản lý sau khi đổi vai trò thu ngân. Sau sửa người lập chỉ xem cảnh báo. Quản lý khác vẫn có hai nút, Enter khi lý do trống đưa tiêu điểm về ô nhập. Không có lỗi JavaScript hoặc tràn ngang toàn trang ở các lượt kiểm tra.

### Kết quả cuối

`podman compose exec -T web python manage.py check` không báo lỗi, `makemigrations --check --dry-run` không phát hiện thay đổi còn thiếu. `test --noinput` đạt **186/186** trong 104,938 giây trên PostgreSQL, gồm 158 test gốc và 28 test mới. Không xóa hay nới test cũ. Kiểm tra Git và liên kết tệp đạt. Đã dừng các dịch vụ thử, giữ volume. Bốn dịch vụ demo vẫn chạy, DB demo chưa nâng cấp. C10 còn chờ thiết bị.

## Nghiệm thu trực tiếp trên Chrome ngày 14/12/2026

Khánh quan sát Chrome có cửa sổ hiển thị, dùng phiên riêng cho năm vai trò. Chỉ thao tác trên `biafix05kh` cổng `18951`, đã xác minh `tables.0004` có trên DB thử. Khánh cho phép thu và duyệt hủy D02, thử năm lần đăng nhập sai và yêu cầu để lỗi B07.2 sửa sau. Trạng thái `PENDING REVIEW` nghĩa là Khánh chưa xác nhận đạt ca trong phiên này. Các xác nhận cho phép thao tác được ghi riêng với kết quả kỹ thuật.

| Mã và màn hình | Vai trò | Kết quả mong đợi và quan sát trực tiếp | Đánh giá kỹ thuật | Ý kiến và trạng thái nghiệm thu |
|---|---|---|---|---|
| B07.1–3 · MH03/11/20 | Quản lý, phục vụ, bếp | MH03 ẩn danh mục Món ăn. MH11 chỉ còn hai đồ uống để gọi. MH20 giữ ba dòng cũ của D01. Tab cũ tự khóa món. Khi gửi nháp Rau xào sau lúc ẩn, máy chủ trả 0 dòng, order giữ dòng #1–3 và tổng 470.000 đ. Trong lần chạy đầu, MH11 tăng Đã gọi từ 1 lên 2 lượt. Khi hiện lại danh mục, Rau xào vẫn ngừng bán riêng, Nấm xào demo vẫn hết món. Đã khôi phục Rau xào và danh mục. | PASS TECHNICAL cho B07.1 và B07.3. B07.2 thất bại lần đầu ở bộ đếm và đã đạt sau sửa. | Khánh xác nhận đạt B07.2 sau [khi chạy lại](#hồi-quy-bộ-đếm-lượt-b072). B07.1 và B07.3 còn PENDING REVIEW. |
| B08.1–5 · MH04/10, đặt bàn | Quản lý, phục vụ, lễ tân | Sân có A01–A03 đều trống. Escape đóng hộp xác nhận và giữ trạng thái. Xác nhận ngừng làm MH10 tự cập nhật 30 → 27, phiếu đặt mới bỏ Sân. Dùng lại đưa số bàn về 30. A01 vẫn ngừng riêng sau khi mở lại khu, đã khôi phục. Khu demo bị chặn vì D01 Có khách, trạng thái các bàn giữ nguyên. Nháp 2 khách tại A01 hiện cảnh báo chưa gửi. Đã mở lại Sân. | PASS TECHNICAL cho năm ca. | PENDING REVIEW. |
| B09.1–2, đối chiếu sau hủy · MH06/34 | Quản lý, thu ngân | Kỳ 14/12 trước thu có 703.080 đ, gồm 478.340 đ tiền mặt và 224.740 đ chuyển khoản. D04 thu kết hợp 353.600 đ và 100.000 đ. Tỷ lệ hủy món 1/42 = 2,38%, có biểu đồ, món bán chạy và lý do. Kỳ 01/12 trả các số 0 và trạng thái trống. Sau duyệt hủy D02, doanh thu và cơ cấu tiền trở lại mốc đầu, số hóa đơn duyệt hủy là 1, tỷ lệ vẫn 2,38%. Các số trên biên bản #1 giữ nguyên. | PASS TECHNICAL. | PENDING REVIEW. |
| C08.1–4 · MH30 | Thu ngân | D02 chọn KM10 hoặc nhập voucher đều giảm 40.000 đ tiền món, tổng từ 453.600 đ xuống 410.400 đ. Chặn mã sai, nhập kèm voucher, nhập kèm số tiền và áp KM10 ở D12 có 3 khách. Đã bỏ giảm D02 trước thanh toán. | PASS TECHNICAL. | PENDING REVIEW. |
| B10.1–3 · MH30/32 | Thu ngân | Hồ sơ chỉ có MST bị từ chối trước thu. Sau khi Khánh đồng ý, thu D02 kết hợp 200.000 đ tiền mặt và 253.600 đ chuyển khoản. Đối chiếu `HD0001-demo.xml` trên Chrome với K80. Khớp mã hóa đơn, 13 trường và hai dòng món Đậu chiên 2 phần, 80.000 đ và Gà rang 2 phần, 320.000 đ. Phí 20.000 đ, VAT 33.600 đ và tổng 453.600 đ. | PASS TECHNICAL cho luồng đã chạy. ACCEPTED DEMO LIMITATION cho XML minh họa. | Khánh chấp nhận phạm vi minh họa. PENDING REVIEW cho ca trực tiếp. |
| C10.1–2 · MH32 | Thu ngân | Chrome mở hộp in thật khi thu và khi chọn In lại bản sao. Đã chọn Cancel ở cả hai lượt, thấy tùy chọn Save as PDF và nhãn BẢN SAO. Giao diện hướng dẫn kiểm giấy, kết nối và in lại. HĐ #1 có đúng một `THU_TIEN`. | PASS TECHNICAL cho trình duyệt. BLOCKED BY HARDWARE cho hết giấy, mất kết nối và phục hồi trên K80 thật. | PENDING REVIEW. |
| C09.1–4 · MH05/06/30/33 | Thu ngân, quản lý | Sau thu, doanh thu 1.156.680 đ gồm 678.340 đ tiền mặt và 478.340 đ chuyển khoản. Thiếu lý do bị chặn với cả hai vai trò. Doanh thu giữ nguyên khi đề nghị #11 còn chờ. Sau xác nhận của Khánh, `quan_ly` duyệt hủy HĐ #1 lúc 20:21, có một `DUYET` với đúng lý do ở nhật ký BR14. Thấy nút chứng từ thay thế, chưa tạo. Trên đề nghị D14 #10, `thu_ngan` đăng nhập lại sau đổi vai trò thấy cảnh báo và không có nút tự duyệt, tự từ chối. Quản lý khác có hai nút. Đã trả lại vai trò thu ngân, #10 vẫn chờ. | PASS TECHNICAL theo luồng giao diện và đối chiếu chỉ đọc nhật ký. | Khánh xác nhận cho duyệt D02. PENDING REVIEW. |
| D04.1–3 · MH05/20, đăng nhập | Quản lý, bếp | Khóa quản trị đóng socket, phiên cũ truy cập MH20 bị đưa về đăng nhập, đăng nhập mới bị từ chối. Mở khóa giữ hạn phiên cũ, Chrome vào lại MH20 mà không nhập mật khẩu và socket kết nối lại. Sau lần sai thứ năm, mật khẩu đúng vẫn bị chặn ở phiên mới, MH20 cũ vẫn trực tuyến và nhận `heartbeat.ack`. Tài khoản thử tự hết khóa tạm sau 15 phút. | PASS TECHNICAL cho ca trực tiếp. Hành vi của phiên đã hết hạn dựa trên hồi quy có sẵn với đồng hồ giả. | Khánh xác nhận cho thử năm lần sai. Cần xem lại câu “Nhân viên sẽ bị đăng xuất” vì phiên còn hạn dùng lại được sau khi mở khóa. PENDING REVIEW. |

### Đối chiếu UI V6

Trên cùng Chrome hiển thị, kiểm MH02/03/04/05/06/10/11/20/30/32/33 ở các độ rộng viewport 375, 390, 768, 1024 và 1440 px. Giả lập cảm ứng ở bốn khổ đầu và dùng con trỏ desktop ở 1440 px. Cả 55 lượt đo không tràn ngang toàn trang. Các điều khiển lấy mẫu đạt ít nhất 44 × 44 px ở chế độ cảm ứng. Ở desktop, các mẫu đạt ngưỡng cao 32, 36 hoặc 40 px theo loại. Bảng quản trị vẫn có vùng cuộn riêng ở khổ hẹp. Đã kiểm Escape trên modal ngừng khu, thông báo khi thiếu lý do duyệt hủy và trạng thái bị khóa khi chương trình không phù hợp. Đây là kiểm tra trên Chrome, chưa thay cho tablet vật lý hoặc đánh giá độ tương phản toàn bộ màn hình.

**Trước khi chốt commit.** Đề xuất sửa bộ đếm lượt B07.2 và kiểm tra ca toàn bộ món bị từ chối. Bản ghi gửi có 0 dòng phục vụ việc nhận diện lượt gửi lại. Số lượt trên MH11 nên phản ánh lượt có món đã gửi bếp. Nội dung hộp khóa D04 có thể sửa riêng sau khi chốt câu chữ. Phép thử K80 vật lý vẫn là việc riêng của C10. Không sửa source trong phiên này.

## Hồi quy bộ đếm lượt B07.2

14/12/2026. Khánh giao sửa mục **Đã gọi** trên MH11. [Ca hồi quy](../../../apps/menu/tests.py) tái hiện lượt nháp toàn món thuộc danh mục ẩn trả về 0 dòng. Thử gửi lại cùng mã nhận kết quả cũ. Lượt hỗn hợp chỉ có một món hợp lệ vẫn tăng số lượt đúng một lần. Trước sửa, test thất bại vì MH11 hiển thị 2 lượt sau lần gửi bị từ chối. [Bộ đếm MH11](../../../apps/orders/views.py) nay dựa trên dòng đã gửi thành công trong kết quả lưu của từng lượt. Bản ghi trả 0 dòng vẫn phục vụ việc gửi lại.

Trên PostgreSQL riêng `biafix05kh`, test mục tiêu đạt 1/1 sau sửa. Toàn bộ `python manage.py test --noinput` đạt 187/187 trong 109,845 giây. Django `check` và `makemigrations --check --dry-run` đạt. Đã nạp lại riêng web thử cổng `18951`. Chrome hiển thị **Đã gọi · 1 lượt**, 3 món, 470.000 đ ở D01 dù còn bản ghi 0 dòng từ buổi nghiệm thu trước. Danh mục Món ăn vẫn đang hiện. **PASS TECHNICAL, PENDING REVIEW**. Chưa commit.

Thử lại trực tiếp theo yêu cầu của Khánh trên Chrome cổng `18951`. Thêm một phần Rau xào vào nháp D01 ở MH11, ẩn Món ăn ở MH03 rồi gửi từ tab MH11 đã mở trước đó. Màn hình báo “Đã gửi bếp 0 dòng. Rau xào đã hết hoặc ngừng bán.” D01 vẫn **Đã gọi · 1 lượt**, giữ các dòng #1–3 và tổng 470.000 đ. Đã hiện lại danh mục, Rau xào chọn được và nháp trống. **PASS TECHNICAL**.

Ngày 14/12/2026, Khánh (TV5) xác nhận **B07.2 đạt nghiệm thu trực tiếp**. Xác nhận áp dụng cho B07.2.

## Đánh giá trước commit ngày 14/12/2026

Đủ điều kiện kỹ thuật để commit phạm vi demo. Cả tám mã đã được chạy trực tiếp, lỗi bộ đếm B07.2 đã sửa và được Khánh nghiệm thu. Lượt test PostgreSQL sau sửa đạt 187/187. B10 đạt trong phạm vi XML minh họa đã chấp nhận. C10 đạt thao tác in và in lại trên Chrome, còn chờ thử hết giấy, mất kết nối và phục hồi trên K80 vật lý. Câu “Nhân viên sẽ bị đăng xuất” của D04 là góp ý nội dung giao diện có thể xử lý sau. Các ca còn lại giữ trạng thái chờ xác nhận và toàn bộ FIX-05 chưa được chốt nghiệm thu. `tables.0004` đã kiểm trên DB thử và còn chờ áp dụng khi triển khai bản mới lên DB demo. Chưa stage hoặc commit.
