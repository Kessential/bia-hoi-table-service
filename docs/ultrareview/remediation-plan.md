# Kế hoạch sửa sau Ultra Review

Ngày 13/12/2026 · Căn cứ [báo cáo G](final-report.md), [sổ phát hiện](findings.md) và [ma trận hồi quy](UR08.md) tại `93e7bcf`. Đây là đề xuất để nhóm xem xét. Chưa triển khai bản sửa. TV1–TV5 dưới đây là đầu mối xác nhận theo [phân công](UR01.md).

## Đợt 1 · Bảo đảm thu đúng quyền và chốt được ca

**Bắt đầu bằng hai ca tái hiện trên PostgreSQL riêng.** Hiện [test đổi vai trò](../../apps/accounts/tests.py#L254), [test chốt ca](../../apps/billing/tests.py#L494) và [test hai thu ngân](../../apps/billing/tests.py#L564) kiểm từng phần. Cần kiểm cả chuỗi ở [B04 và D01](findings.md) trước khi đổi xử lý.

| Mã | Thử trước sửa | Đề xuất và điều kiện đóng |
|---|---|---|
| B04 | Thu 124.740 đ như bàn D14, đổi người thu sang bếp rồi xem và xác nhận ca cũ trên MH34 | TV4 và TV5 chọn chính sách. Đề xuất cho quản lý chốt theo người thu lịch sử, cùng điều kiện tại danh sách và service. Nếu chặn đổi khi chưa chốt, cần cả cách xử lý chứng từ cũ đã đổi vai trò. Thu ngân chỉ xem ca thuộc quyền. Kiểm hóa đơn hoàn khác ca, ca đã chốt, chốt lặp và biên bản không chồng lấn |
| D01 | Dùng TransactionTestCase, hai kết nối khác PID, đồng bộ để lần lượt cho đổi vai trò hoặc thu thắng trước | Kiểm lại quyền và trạng thái tài khoản trên bản ghi đã khóa trước khi ghi tiền. Nếu đổi vai trò thắng, từ chối thu và giữ nguyên hóa đơn, order, bàn, không ghi THU_TIEN. Nếu thu thắng, chỉ ghi một lần, chốt được theo chính sách B04. Thử gửi lại, kiểm nhật ký, thứ tự khóa và cả trường hợp khóa tài khoản |

Không chờ quyết định nghiệp vụ để viết ca mô tả hiện trạng. Trước khi chốt kỳ vọng B04, xác nhận cả giao dịch đúng mốc giao ca và hoàn tiền sau khi đổi vai trò. Chỉ đề xuất đóng hai S1 khi đã chạy cả hai thứ tự và đối chiếu MH05, MH30, MH34 với DB.

## Các đợt tiếp theo

Mỗi dòng có một kết quả cần kiểm sau sửa. Ưu tiên theo thứ tự đợt. Có thể chuẩn bị dữ liệu thử và lấy ý kiến về đợt 5 ngay từ đầu.

| Đợt | Mã | Thay đổi đề xuất và ca xác nhận |
|---|---|---|
| 2 · Tiền | C02 | Phân bổ làm tròn theo đồng. Với ba món 5.011, 1.001, 93.990 và giảm 105.001 đ, mọi phần không âm, tổng 1 đ, từng cột khớp. Thử hai nhóm, ba nhóm và đổi thứ tự |
| 2 | B06 | Kiểm miền kết quả chênh lệch trước lưu. Thử sát giới hạn hai phía, vượt miền báo lỗi có thể sửa, không tạo biên bản dở. Giữ quy tắc giải trình khi xác nhận |
| 2 | C01 | Sau quyết định TV3/TV4, xử lý miễn phí đang chờ khi Bỏ về. Đảo thứ tự duyệt, đối chiếu thất thu, yêu cầu còn hiệu lực và nhật ký. So sánh queue_orders với payment_blockers |
| 2 | D02 | Phát cập nhật sau commit bỏ giảm, không phát khi rollback. Hai phiên MH30 cùng tổng kể cả sau khi sửa nháp. Thử thêm [ca F](UR10.md) với tổng cũ trả 409, mở lại đúng tổng, thiếu 1 đ vẫn bị chặn, thu đúng một lần |
| 3 · Dữ liệu | B02 | Rà tên đăng nhập trùng theo quy tắc form trước migration. Hai kết nối cùng tạo hoặc đổi tên khác hoa thường, chỉ một lượt được lưu và lượt còn lại có lỗi dễ hiểu |
| 3 | B03 | Rà trùng tên món trong từng danh mục trước khi thêm ràng buộc. Thử tạo, đổi tên và chuyển danh mục đồng thời. Hai danh mục khác nhau được phép cùng tên món |
| 3 | B05 | Nhóm theo mã món, thêm thông tin phân biệt. Hai mã cùng tên khác danh mục xếp hạng riêng trong top 10 MH06, tổng tiền giữ nguyên |
| 3 | C06 | Dùng định danh dòng và giá thực tế của dòng trên MH11. Hai phiên gửi món đồng tên giá 10.000 và 20.000 đ, tổng nhất quán trước và sau tải lại |
| 3 | B01 | Dùng chung điều kiện giữ chỗ khi sửa sức chứa. Thử trước, đúng và sau giờ hẹn. Giữ đủ chỗ cho phiếu đã đến chưa mở order, loại phiếu đã dùng hoặc hủy |
| 3 | C04 | Giữ mốc 19:00:20 khi chỉ đổi bàn cho khách đã đến. Kiểm riêng trường hợp chủ động đổi giờ |
| 3 | C05 | Tìm giờ quá khứ phải có cảnh báo nhất quán trong HTML và JSON, vẫn xếp lại được bàn đúng ngoại lệ |
| 3 | C03 | Giữ định danh thao tác gốc qua gộp bàn. Lặp lệnh bếp cũ nhận đúng kết quả và giờ gốc, tác vụ chỉ ghi một lần. Từ chối đổi người hoặc nội dung |
| 4 · Phiên và giao diện | D03 | Đồng nhất ghi nhận thao tác thực ở MH01, MH06 và lịch sử thu. Thao tác phút 25 còn phiên ở phút 31, chỉ heartbeat vẫn hết hạn sau 30 phút nhàn |
| 4 | D05 | Sửa form D22 rồi chuyển D01, phiên khác thay đổi bàn. Sơ đồ tiếp tục cập nhật và giữ nháp khi quay lại, thử cả nối lại |
| 4 | D06 | MH11 còn nháp phải hỏi trước khi đăng xuất. Hủy thì giữ nguyên nháp, đồng ý thì kết thúc phiên và kiểm quy tắc giữ nháp theo người |
| 4 | C07 | MH20 hiển thị mã dòng và giờ gửi ở cột Xong. Phân biệt hai lượt cùng món trên một bàn ở 768 px |
| 4 | E01 | Đối chiếu PRODUCT.md với NFR08 cùng TV5. Đo lại vùng bấm 44×44 px cho nút chính trên tablet sau điều chỉnh |
| 4 | E02 | Đưa tương phản nhãn 13 px Chờ thanh toán lên ít nhất 4,5:1. Kiểm cả trạng thái có món chờ giao và khi rê chuột |
| 4 | E04 | Làm rõ cách xem cột thao tác bảng MH03/05 ở 375 px. Kiểm bằng vuốt và bàn phím |
| 5 · Phạm vi | B07 | Sau xác nhận TV1, thử ẩn và hiện danh mục, gọi từ trang cũ, giữ trạng thái món đã ngừng bán riêng |
| 5 | B08 | Nếu ngừng cả khu, xác định trước cách xử lý bàn bận và phiếu tương lai. Kiểm cả mở lại khu |
| 5 | B09 | Chốt chỉ số FR19 rồi đối chiếu kỳ trống, thanh toán kết hợp, hủy món và hủy hóa đơn khác ca |
| 5 | B10 | Đối chiếu XML demo từng trường với hóa đơn đã thu bằng dữ liệu giả. Ghi rõ phạm vi mô phỏng trong biên bản |
| 5 | C08 | Chốt phương thức chọn ưu đãi. Thử chương trình hết hạn, hết lượt và hai hóa đơn tranh lượt cuối |
| 5 | C09 | Chốt người lập và duyệt hủy. Kiểm từng vai trò tại giao diện và server cùng nhật ký quyết định |
| 5 | C10 | Thử máy in K80 hết giấy, mất kết nối và in lại. Đối chiếu thông báo, nhãn bản sao và số lần thu |
| 5 | D04 | Chốt hiệu lực phiên khi mở khóa tài khoản. Kiểm phiên cũ, đăng nhập mới và kết nối đã mở |
| 6 · Hiệu năng | E03 | Nạp sẵn người thu trên MH34. So với mốc 9 → 19 truy vấn khi tăng từ 1 lên 11 biên bản, kiểm số truy vấn không tăng theo từng dòng và giữ quyền xem |
| 6 | E05 | Đo lại sweep ở 30 bàn và quy mô lớn hơn. Chỉ tối ưu khi có số liệu, kiểm giải phóng phiếu và khởi động lại. Mốc 180 lệnh gồm giao dịch chưa chứng minh nghẽn |

Với B02 và B03, nếu có dữ liệu trùng, lập danh sách cần xử lý để nhóm duyệt trước migration. Không tự xóa hay gộp bản ghi. B05 và C06 có thể sửa độc lập với ràng buộc B03. Các khảo sát ngoài 31 mã gồm tên danh mục trùng, viền nhập liệu và chi phí nạp lịch sử MH22/30/33. Xem [UR02](UR02.md), [UR07](UR07.md) và [UR09](UR09.md).

## Câu hỏi cần nhóm xác nhận

- **TV1** có cần ngừng cả danh mục và khu vực trong demo không? Xử lý thế nào với bàn bận, phiếu tương lai và món vốn ngừng bán? Cùng TV4 chọn mẫu số và kỳ hủy của FR19.
- **TV2** khi rời bàn hoặc đăng xuất, nháp giữ đến khi nào? Xác nhận cách phân biệt hai món cùng tên khi phục vụ và kiểm nháp trên thiết bị dùng chung.
- **TV3** cần thông tin nào để nhận diện lượt bếp sau gộp bàn? Cùng TV4 chọn xử lý miễn phí trước hay khép yêu cầu có ghi lý do khi duyệt Bỏ về.
- **TV4** chọn cách chốt ca cũ với TV5. Mốc 15:30 và 22:30 là giờ bắt buộc hay lịch vận hành? Có yêu cầu chọn ưu đãi từ danh sách, quản lý tự lập đề nghị hủy hoặc gửi hóa đơn thật không? Ai kiểm máy in?
- **TV5** chốt chính sách phiên sau mở khóa, yêu cầu vùng chạm, tổ chức nghiệm thu UC08, thiết bị, tải 160/178 khách, kỳ quan sát và phục hồi độc lập. Có lịch diễn trực tiếp đủ năm người chưa?

## Kiểm tra sau từng bản sửa

Ghi SHA tái hiện và SHA sửa, test thất bại trước sửa, kết quả sau sửa, dữ liệu sau lỗi và bằng chứng đã lọc. Dùng môi trường PostgreSQL riêng theo [README](../../README.md). Có thể bắt đầu đợt 1 với các lớp hiện có dưới đây và thêm ca mới vào tập chạy nếu đặt ở lớp khác.

```bash
podman compose exec -T web python manage.py test apps.accounts.tests.StaffAdmin apps.billing.tests.DecisionTable apps.billing.tests.CashierContention
podman compose exec -T web python manage.py check
podman compose exec -T web python manage.py makemigrations --check --dry-run
podman compose exec -T web python manage.py test
git diff --check
git status --short
```

Trước khi đề xuất nghiệm thu, cài mới theo [A](00-baseline.md), kiểm nâng cấp khi đổi schema, chạy lại tranh chấp và quyền theo [D](UR05.md), kiểm giao diện và các NFR còn thiếu trong [báo cáo G](final-report.md), diễn lại [F](UR10.md) trên cùng SHA. Không còn S0/S1 mở. Mỗi điểm chờ xác nhận phải có kết luận hoặc giới hạn được nhóm chấp thuận.
