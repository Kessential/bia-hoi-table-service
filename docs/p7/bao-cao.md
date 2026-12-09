# Nội dung để ghép vào báo cáo nhóm

Khánh xác nhận PDF ngày 08/12/2026 là bản nhóm mới nhất. File `main-1.pdf` cục bộ có 201 trang PDF, SHA-256 `a52e4a94d02742a91c195a6dd6eed910bff0433376ef86c982b97ba0d1f64d15`. Bản xuất `PTTKHT 2026.1.zip` ngày 03/12 có `main.tex` còn TODO cho kiến trúc, CSDL và phần lớn thiết kế mà PDF đã có. Chưa có source tương ứng để cập nhật và build PDF chính thức. Khi nhận đúng source, đối chiếu diff, lấy các ảnh chọn dưới đây vào `Khanh/hinh/`, cập nhật số tham chiếu theo bản nhóm rồi build và rà PDF.

## 4.1. Công nghệ sử dụng

Theo kiến trúc mục 3.1, trình duyệt phục vụ năm vai trò gửi lệnh HTTP tới ứng dụng Django 5.2.20 trên Python 3.13.18. Django Templates và Bootstrap 5.3.8 hiển thị cùng dữ liệu nghiệp vụ cho từng vai trò. Phiên đăng nhập lưu ở server, mật khẩu băm bằng bcrypt. PostgreSQL 17.12 là nguồn dữ liệu cho các giao dịch liên quan nhiều bảng, khóa bàn/order và đối soát tiền đến đồng. Daphne 4.2.3 phục vụ ASGI, Channels 4.3.2 và Redis 7.4.12 thông báo thay đổi sau commit để màn hình bếp và phục vụ tải lại dữ liệu. Podman Compose tách các dịch vụ web, DB, Redis và worker giữ chỗ. Môi trường nghiệm thu có mạng, tài khoản và volume riêng. Công cụ AI dùng trong lượt P7 là Codex, hỗ trợ dựng môi trường, thực hiện ca, đọc số đo, sửa giao diện và soạn biên bản. Quyền xác nhận nghiệp vụ thuộc thành viên phụ trách.

## 4.2. Ảnh thật, chú thích và điểm ghép

Ảnh PNG lấy trực tiếp từ Chrome. Các mã cùng một hàng có thể đặt cạnh nhau tùy khổ trang. Ảnh `MH30-sau-sua` và `MH32-sau-sua` dùng bộ 15 món để minh họa hồi quy NFR08. Các ảnh còn lại của hóa đơn #1 thuộc kịch bản thu 50.220 đồng.

| MH · UC | Chú thích dưới hình |
|---|---|
| [MH40](hinh/MH40.png) · UC01 | Đăng nhập bằng tài khoản theo vai trò trước khi vào màn hình làm việc. |
| [MH02 – biểu mẫu](hinh/MH02-form.png) · UC15 | Lễ tân nhập phiếu thử B05 cho bốn khách. Ảnh bổ sung minh họa biểu mẫu, chụp sau buổi chạy. |
| [MH01](hinh/MH01.png), [chi tiết phiếu](hinh/MH02.png) · UC15/17 | Phiếu B05 đã xác nhận xuất hiện trong lịch. Lễ tân mở phiếu để check-in. |
| [MH11](hinh/MH11.png), [MH20](hinh/MH20.png) · UC05/12/13/14 | Các dòng món của B05 và bàn đi cùng xuất hiện ở bếp, mỗi dòng có mã và trạng thái xử lý. |
| [MH21](hinh/MH21.png), [MH22](hinh/MH22.png) · UC06/07 | Phục vụ nhập lý do cho món Đang làm. Quản lý nhận yêu cầu hủy gà trong kịch bản chính. MH21 là ảnh bổ sung trên order đo đồng bộ. |
| [MH41](hinh/MH41.png), [MH42](hinh/MH42.png), [MH10](hinh/MH10.png) · UC08/18 | Chọn đích chuyển cho A01, sau đó chọn bàn phụ để gộp vào B05. Sơ đồ sau gộp dẫn B06 về bàn chính. |
| [MH33](hinh/MH33.png), [MH30](hinh/MH30.png), [MH31](hinh/MH31.png) · UC19/20/22/24 | Quản lý xem đề nghị giảm 6.000 đồng. Sau duyệt, thu ngân chia tổng 50.220 thành hai phần bằng nhau. |
| [MH32](hinh/MH32.png), [MH10 sau thu](hinh/MH10-don.png) · UC19/23/11 | Bản sao HĐ #1 ghi hai phương thức thu. Bàn chính và phụ đều chờ dọn trước khi phục vụ trả bàn về Trống. |
| [MH06](hinh/MH06.png), [MH34](hinh/MH34.png) · UC29/FR20 | Doanh thu loại bản hủy. Biên bản chốt ca ghi tiền mặt, chuyển khoản, giảm, tổng hủy và chênh lệch 0 đồng. |

## 4.3. Kết quả thực nghiệm

Ngày 09/12/2026, Codex chạy từ clone sạch tại mốc P6. Hồi quy PostgreSQL đạt 67/67 trước và sau sửa lỗi nút thu ngân. Kịch bản năm vai trò hoàn tất đặt và mở bàn, xử lý món, chuyển/gộp, duyệt, thu, in điện tử, dọn và chốt ca. HĐ #1 có tiền món 50.000 đồng, phí 2.500, giảm 6.000, VAT 3.720. Thực thu 50.220 đồng. HĐ #2 trị giá 11.340 đồng đã hủy. Hai order đóng không thu và một quyết định từ chối đóng để lại lịch sử riêng. Biên bản cuối ca ghi đúng một hóa đơn hiệu lực, lệch 0. [Bảng từng bước và bằng chứng](../traceability.md#kiem-thu-p7).

Thay cột Thực tế của bảng 4.5 bằng kết quả từng phép đo trong [biên bản TC-NFR01…09](nghiem-thu.md). Ghi cả phạm vi mô phỏng và điều kiện còn chờ bên cạnh số đo. Dùng kết quả E2E cho bảng 4.6, kết quả theo BR và ca đối chiếu cho bảng 4.4/4.7. TC07-1 áp dụng D2; TC10-2…3 mới kiểm QR, XML và PDF demo. Chưa xác nhận thanh toán qua ngân hàng, phát hành hay gửi hóa đơn điện tử thực. Buổi tự động hóa chưa đo thời lượng thuyết trình năm phút của nhóm.

## Phụ lục A · Đối chiếu kê khai BR

Mã lấy từ bảng 4.2–4.4, 4.7 và đặc tả ca chi tiết TV3 của bản 08/12. Giữ tên TC gốc, ghi riêng ca điều chỉnh cho demo. Các liên kết đến code, bảng dữ liệu và test theo UC ở [ma trận](../traceability.md).

| BR | UC · MH hoặc thành phần | Ca cần ghi |
|---|---|---|
| BR01 | UC04/05 · MH10/11 | TC01-1…3 |
| BR02 | UC04/17 · MH01/10 | TC02-1…4, D1 |
| BR03 | UC15/16/17 · MH01/02/10, worker giữ bàn | TC03-1…5 |
| BR04 | UC06/07/09/13 · MH11/20/21/22 | TC-TV3-01…09 và 14…16 |
| BR05 | UC08 · MH10/41 | TC05-1…5 |
| BR06 | UC08/11/19 · MH10/42/30 | TC06-1…5, kiểm cả bàn chính và phụ |
| BR07 | UC19/20 · MH30/31 | TC07-1…3, TC07-1 theo D2 |
| BR08 | UC22/24 · MH30/33 | TC08-1…5 |
| BR09 | UC19/23/25/29, FR20 · MH30/32/33/06/34 | TC09-1…6 |
| BR10 | UC19/20/22/23 · MH30/31/32 | TC10-1…3, đối chiếu thêm TC07-1 và TC08-1 |
| BR11 | UC05/13/14 · MH11/20 | TC11-1…4, TC-TV3-10…13. Ca 14 và 16 cũng ghi BR11 trong đặc tả chi tiết |
| BR12 | UC15/16 · MH01/02 | TC12-1…4 |
| BR13 | UC10/19/20 · MH10/30 | TC13-1…2 |
| BR14 | UC01 và quyền theo tác nhân, FR20 · MH40/22/30/33/34 | TC14-1…4, cùng kiểm quyền ở ca duyệt và chốt |

Bảng 4.7 liệt kê TC-TV3-10…13 cho BR11 và 01…09, 14…16 cho BR04. Đặc tả TV3 gắn cả hai BR cho 14 và 16. Cách đánh số trong D6 ban đầu khác bản 08/12; TV3 rà chéo trước khi ghép. Ghi số ca chức năng, NFR và E2E theo đơn vị tương ứng của từng bảng. TV1–TV4 đều đang chờ xác nhận.
