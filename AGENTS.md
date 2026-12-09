# Hướng dẫn chung cho Codex và Claude Code

Áp dụng cho toàn bộ repository `bia-hoi-table-service`. Khánh là TV5, phụ trách thiết kế chung và triển khai demo. Trả lời và viết tài liệu bằng tiếng Việt có dấu. Giữ nguyên tên kỹ thuật, mã nghiệp vụ và lệnh để người khác tìm lại được.

## 1. Bắt đầu mỗi phiên

1. Đọc yêu cầu hiện tại. Nếu chỉ được hỏi, yêu cầu review hoặc lập kế hoạch, giữ đúng phạm vi đó. Không tự chuyển sang cài đặt hay triển khai.
2. Đọc [PLAN.md](PLAN.md), đặc biệt mục 12 và mốc liên quan. Kiểm tra hướng dẫn riêng trong thư mục sắp sửa nếu có. Không phụ thuộc vào lịch sử chat riêng của một trợ lý.
3. Chạy `git status --short --branch`. Xem diff liên quan, kể cả phần đã stage, và kiểm tra file chưa được Git theo dõi. Phân biệt thay đổi có sẵn với phần mình sẽ làm.
4. Khi người dùng nói “tiếp tục”, đối chiếu nhật ký với code và test thực tế. Làm tiếp việc đang dở hoặc mốc sớm nhất đủ điều kiện. Nếu người dùng chỉ định công việc khác, ưu tiên yêu cầu đó.
5. Với việc nhiều bước, nói ngắn gọn phạm vi, cách kiểm tra và giả định quan trọng. Tự xử lý lựa chọn nhỏ có thể đảo ngược. Khi thiếu quyết định ảnh hưởng nghiệp vụ hoặc có nguy cơ mất dữ liệu, nêu rõ điểm cần xác nhận và tiếp tục phần độc lập.

## 2. Mỗi thông tin có một nơi cập nhật

| File | Nội dung |
|---|---|
| AGENTS.md | Quy tắc làm việc chung. Chỉnh tại đây khi đổi quy ước |
| CLAUDE.md | Nạp AGENTS.md cho Claude Code. Giữ file này ngắn |
| PLAN.md | Mốc P0–P7, checklist, tình trạng hiện tại và nhật ký bàn giao |
| README.md | Lệnh cài đặt, chạy và kiểm tra đã xác minh |
| docs/decisions.md | Quyết định thiết kế, căn cứ, ngày, trạng thái đề xuất hoặc đã chốt |
| docs/data-model.md | Ánh xạ lớp, bảng, khóa, trường và trạng thái |
| docs/traceability.md | Liên kết BR/NFR → UC → MH → code → test → kết quả |

Tạo tài liệu trong docs khi có nội dung thuộc mốc tương ứng. Không sao chép nhật ký sang nhiều file. Không ghi lựa chọn của trợ lý thành quyết định đã được nhóm duyệt.

## 3. Nguồn yêu cầu và xử lý mâu thuẫn

- Dùng [báo cáo nhóm](main-1.pdf) cho đặc tả và [kế hoạch nhóm](Kế-hoạch-bài-tập-lớn-Hệ-thống-quản-lý-phục-vụ-bàn.pdf) cho phân công, phạm vi và kịch bản demo. Nếu có bản mới được nhóm xác nhận, ghi rõ bản thay thế trong PLAN.md.
- Khi thay đổi nghiệp vụ, đọc đúng UC, nhánh ngoại lệ, BR, trạng thái, thiết kế dữ liệu và test liên quan. Kiểm tra trực quan sơ đồ nếu phần trích xuất văn bản thiếu quan hệ hoặc nhãn. Ghi số mục, hình hoặc trang in làm căn cứ.
- Khi hai nguồn khác nhau, ghi cả hai cách hiểu, ảnh hưởng và đề xuất. Chờ xác nhận cho phần không thể quyết định an toàn. Nếu thiếu PDF trên máy khác, nêu rõ phần chưa đối chiếu.
- Kế hoạch là dự kiến. Dùng code và kết quả chạy để xác định cái gì đã có. Ghi nhận sai lệch giữa code và đặc tả trước khi thay đổi hành vi.
- Không tự mở rộng phạm vi, đổi công nghệ chính hoặc ghi đè source Prism chung. Khi cần phối hợp TV1–TV4, soạn câu hỏi cho Khánh. Chỉ gửi ra ngoài khi được yêu cầu.

## 4. Quy ước triển khai

Theo kiến trúc dự kiến trong PLAN.md, dùng Django, PostgreSQL, Django Templates, Bootstrap, Channels và Redis trên Podman Compose. Kiểm tra cấu hình thực tế trước khi chạy lệnh.

- Giữ thay đổi tập trung theo một luồng nghiệp vụ. Tận dụng cấu trúc hiện có. Tránh định dạng lại file không liên quan hoặc thêm thư viện khi chưa có lý do cụ thể.
- Theo PEP 8, dùng PascalCase cho lớp và snake_case cho hàm, biến, module. Giữ tên miền nghiệp vụ theo báo cáo, ánh xạ bảng/cột rõ ràng. Dùng nhãn tiếng Việt có dấu trên UI.
- Views nhận yêu cầu, forms kiểm tra đầu vào, services thực thi quy tắc, models giữ cấu trúc và ràng buộc. Dùng chung logic cho các đường gọi có cùng nghiệp vụ.
- Kiểm tra quyền và trạng thái phía server cho HTTP và WebSocket. Không dựa vào nút ẩn trên UI. Bảo vệ CSRF, phiên và thông tin đăng nhập. Ghi nhật ký duyệt/hủy đúng BR14.
- Thao tác nhiều bảng dùng giao dịch nguyên tử. Khóa dữ liệu cần thiết theo thứ tự ổn định, kiểm tra lại điều kiện và xử lý yêu cầu gửi lặp. Chỉ phát sự kiện sau commit. Khi kết nối lại, đọc trạng thái từ server.
- Tiền dùng Decimal hoặc số nguyên VND theo thiết kế. Không dùng float. Kiểm tra làm tròn, tổng sau tách và chống thu hai lần.
- Chốt AUTH_USER_MODEL trước migration đầu. Khi thay schema, thêm migration có thể kiểm tra. Tránh sửa lịch sử migration đã chia sẻ. Nêu cách bảo toàn dữ liệu khi chuyển đổi.
- Dùng dữ liệu giả cho demo và test. Không đưa .env, khóa, token, mật khẩu, dữ liệu khách thật hoặc bản sao DB vào Git, nhật ký hay câu trả lời.

## 5. Git và phối hợp giữa hai trợ lý

- Giữ nguyên công việc của người dùng và trợ lý trước. Không tự reset, clean, stash, xóa volume hoặc chạy lệnh phá dữ liệu. Không stage toàn bộ repo.
- Chỉ commit, push, tạo PR hoặc đổi nhánh khi phạm vi được giao cho phép. Nếu commit, chỉ chọn file liên quan và mô tả thay đổi cụ thể.
- Nếu hai phiên cùng hoạt động, chia theo module hoặc file và ghi phạm vi đang làm trong mục 12. Đọc lại file dùng chung trước khi ghi. Nếu cùng sửa một đoạn, giữ cả hai phần tương thích hoặc báo xung đột cụ thể.
- Không phụ thuộc đường dẫn tuyệt đối trên máy cá nhân. Dùng đường dẫn tương đối từ gốc repo trong tài liệu chung.

## 6. Kiểm tra trước khi bàn giao

Ưu tiên test nhỏ liên quan rồi mở rộng khi thay đổi ảnh hưởng nhiều module. Với lỗi, bổ sung ca tái hiện nếu khả thi. Kiểm tra cả luồng thành công, từ chối sai quyền, dữ liệu biên và dữ liệu sau lỗi. Dùng PostgreSQL cho test khóa và tranh chấp. Gắn mã BR/UC/TC vào test hoặc bảng truy vết.

Khi đã có service web đang chạy, chọn các lệnh phù hợp sau và điều chỉnh theo README.

```bash
podman compose exec web python manage.py check
podman compose exec web python manage.py makemigrations --check --dry-run
podman compose exec web python manage.py test
git diff --check
git status --short
```

- Với giao diện, kiểm tra màn hình theo vai trò và kích thước thiết bị liên quan. Với tài liệu, kiểm tra liên kết, tên file và lệnh mẫu. Không cần khởi động ứng dụng cho thay đổi thuần tài liệu.
- Chỉ đánh dấu hoàn thành khi đạt tiêu chí của mốc và có bằng chứng. Phân biệt đã viết code, đã chạy test và đã được nhóm nghiệm thu. Nếu chưa chạy được, ghi lý do và lệnh cần chạy lại.

## 7. Kết thúc phiên có thay đổi

1. Xem lại diff và file mới. Cập nhật tài liệu liên quan nếu thay đổi cách chạy, schema hoặc nghiệp vụ.
2. Cập nhật checklist, trạng thái đầu PLAN.md và mục 12 khi có thay đổi tiến độ. Tách dòng mốc gộp khi bắt đầu từng mốc. Giữ lịch sử cũ, thêm bản ghi mới theo mẫu trong PLAN.md.
3. Ghi ngày theo giờ Việt Nam, tên trợ lý, phạm vi, file, lệnh và kết quả thực tế, điểm còn vướng và bước tiếp theo đủ cụ thể để trợ lý khác làm ngay. Không tạo nhật ký rỗng cho phiên chỉ hỏi đáp.
4. Trả lời ngắn gọn cho người dùng về việc đã làm, cách kiểm chứng, hạn chế và bước tiếp theo. Nêu rõ giả định chưa được xác nhận.
