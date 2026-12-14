# Ultra Review toàn bộ hệ thống phục vụ bàn

**Cập nhật sau 3d7dec4.** Hai S2 mới và nút In phiếu đã qua [kiểm tra sau sửa trên 18975](findings.md#kiem-tra-sau-sua), 198/198 test. Khánh đã duyệt riêng ba ca này. Nội dung dưới đây ghi nhận mốc trước sửa.

**14/12/2026 · Kết quả sau FIX-01–06 trên main 3d7dec4.** Xem [Final Verification](verification-report.md), [31 mã](verification-matrix.md), [điều kiện bảo vệ](demo-readiness.md), [checklist của Khánh](manual-acceptance.md) và [bằng chứng](evidence/final/). Hai S1 ban đầu đã xác minh sửa. Các mục A–G bên dưới giữ nguyên kết quả trước sửa.

**Ngày 12/12/2026 · [Giai đoạn A đã đạt](00-baseline.md).** Mốc đã kiểm tra là `main` tại `93e7bcf`. Mục tiêu là xác định độ khớp báo cáo, khả năng phục vụ đồng thời của năm vai trò và mức sẵn sàng bảo vệ.

**Đã rà xong A–G, còn phát hiện mở.** Xem [UR01 đặc tả](UR01.md), [UR02 kiến trúc](UR02.md), [UR03 dữ liệu](UR03.md) và [danh sách phát hiện](findings.md). Đã rà [C, UR04](UR04.md). Đã rà [D, UR05–06](UR05.md). Đã rà E gồm [giao diện](UR07.md), [kiểm thử](UR08.md) và [hiệu năng, triển khai](UR09.md). Đã diễn tập kỹ thuật [F, UR10](UR10.md) ngày 13/12. Đã hoàn tất [G, báo cáo tổng kết](final-report.md) và [kế hoạch sửa](remediation-plan.md). Còn hai S1 mở, chưa đề xuất nghiệm thu.

## Giai đoạn A — Chốt phiên bản và đo trạng thái ban đầu

Dự kiến 20–40 phút. Người điều phối chịu trách nhiệm ghi kết quả vào `docs/ultrareview/00-baseline.md` khi thực hiện. Mọi đường dẫn lệnh tính từ gốc repo.

- [x] Đọc [nhật ký mục 12](../../PLAN.md), chạy các lệnh dưới đây. Ghi SHA đầy đủ của phiên bản được chọn, phân biệt thay đổi đã stage, chưa stage và file mới. Nếu HEAD đã đổi, ghi rõ phiên bản dùng để review. Clone chỉ lấy nội dung đã commit.
- [x] Kiểm kê 9 app, config, migration, URL, WebSocket, template, static, script, test, hai PDF và tài liệu. Tách đề xuất canvas khỏi giao diện Django đang chạy.
- [x] Theo mục **Môi trường nghiệm thu riêng** rồi **Chạy lần đầu** trong [README](../../README.md). Dùng clone, tên project Compose, cổng trống và volume riêng. Đối chiếu SHA trong clone và kiểm tra đúng stack trước khi nạp ca giả D01–D22. Giữ nguyên stack demo chính.
- [x] Trong cùng terminal của clone, chạy kiểm tra Django, migration và toàn bộ test PostgreSQL. Ghi số test đạt, lỗi, bỏ qua, thời lượng và lỗi môi trường. Mốc 112/112 trong nhật ký chỉ dùng để so sánh.
- [x] Chạy smoke theo README, kiểm tra đăng nhập và màn hình đầu của năm vai trò. Ghi mã màn hình và lỗi tái hiện được. Không lưu bí mật, dữ liệu thật hay bản sao DB vào bằng chứng.

Tại checkout đang làm việc, chạy trước khi clone

```bash
git status --short --branch
git rev-parse HEAD
git diff --stat
git diff --cached --stat
```

Trong clone riêng đã khởi động, chạy

```bash
git rev-parse HEAD
podman compose ps
podman compose exec -T web python manage.py check
podman compose exec -T web python manage.py makemigrations --check --dry-run
podman compose exec -T web python manage.py test
```

**Điều kiện kết thúc A** — Có SHA, phạm vi, thông tin môi trường, kết quả từng lệnh và bằng chứng cho năm vai trò. Lỗi tái hiện được chuyển vào danh sách phát hiện. Nếu thiếu môi trường, ghi rõ phần bị chặn, giữ A mở và tiếp tục phần đọc tĩnh của B.

## Lộ trình vòng review

| Giai đoạn | Dự kiến | Công việc và kết quả cần có |
|---|---:|---|
| A | 20–40 phút | Chốt phiên bản và lập `00-baseline.md` |
| B | 60–90 phút | UR01–03, lập ma trận yêu cầu, kiến trúc và ràng buộc dữ liệu |
| C | 90–150 phút | UR04, kiểm tra từng module và vòng đời một ca phục vụ |
| D | 60–120 phút | UR05–06, kiểm chứng tranh chấp, realtime và ma trận quyền |
| E | 60–120 phút | UR07–09, đo giao diện, độ bao phủ test, hiệu năng và khả năng cài mới |
| F | 45–90 phút | UR10, diễn tập năm phiên độc lập và kiểm chứng chéo |
| G | 30–60 phút | Loại trùng, tổng hợp bằng chứng, xếp ưu tiên sửa và kết luận mức sẵn sàng |

Thời lượng là ước tính, chưa gồm sửa lỗi. Theo yêu cầu của Khánh, giai đoạn B dùng ba sub-agent chạy song song, agent chính điều phối và kiểm chứng chéo. Áp dụng cách này cho các giai đoạn tiếp theo khi phù hợp. Mỗi agent phụ trách chuyên đề riêng, dùng chung SHA và tách dữ liệu khi chạy thử. Điều phối viên kiểm chứng chéo các lỗi nghiêm trọng và tổng hợp báo cáo.

## Phạm vi 10 chuyên đề

| Mã | Nội dung cần kiểm chứng |
|---|---|
| UR01 | Đối chiếu [báo cáo](../../main-1.pdf), [kế hoạch nhóm](../../Kế-hoạch-bài-tập-lớn-Hệ-thống-quản-lý-phục-vụ-bàn.pdf), [quyết định](../decisions.md) và [truy vết](../traceability.md). Gắn từng UC, BR, NFR, ngoại lệ và sơ đồ với MH, code, TC và kết quả. Ghi trang hoặc hình cho điểm lệch. |
| UR02 | Kiểm tra trách nhiệm views, forms, services, models, phụ thuộc chéo, code lặp, xử lý lỗi và khả năng bảo trì Python, JS, CSS, HTML. |
| UR03 | Đối chiếu [mô hình dữ liệu](../data-model.md) với schema, migration, khóa, constraint, index, on_delete, tiền VND, thời gian và lịch sử sau rollback. |
| UR04 | Rà accounts, reservations, tables, menu, orders, kitchen, approvals, billing, reports. Đi từ đặt bàn đến chốt ca, gồm UC08, BR14, tách hóa đơn, giảm giá, hủy, gửi lặp và dữ liệu biên. |
| UR05 | Dùng PostgreSQL với kết nối độc lập để thử trùng đặt, mở bàn, gửi món, duyệt, hủy khi bếp xử lý, chuyển khi gọi món, gộp khi thu và thu hai lần. Đối chiếu DB, sự kiện sau commit, rollback và reconnect. |
| UR06 | Lập ma trận vai trò × hành động HTTP/WebSocket, kiểm tra quyền server, CSRF, phiên, khóa tài khoản, cấu hình và nhật ký trên môi trường riêng. |
| UR07 | Thử năm vai trò ở 375, 390, 768, 1440 px. Kiểm tra điều hướng, thao tác thực, bàn phím, tương phản, vùng bấm, trạng thái trống, chờ, lỗi. Đo lại MH01 qua nửa đêm, bảng quản trị và NFR08 theo [biên bản P7](../p7/nghiem-thu.md). |
| UR08 | Đối chiếu TC với từng nhánh, kiểm tra assertion về dữ liệu sau lỗi, quyền, tranh chấp, hồi quy và phụ thuộc giờ chạy. Liệt kê ca còn thiếu. |
| UR09 | Đo số truy vấn, N+1, thời gian phản hồi, tài nguyên và tải đồng thời theo NFR. Kiểm tra Compose, seed lặp, khởi động lại, sao lưu và khôi phục vào DB thử riêng. |
| UR10 | Chạy kịch bản chuẩn, ngoại lệ và thao tác ngoài kịch bản ở năm phiên. Đối chiếu món, tiền, bàn, báo cáo cuối ca. Chuẩn bị câu hỏi bảo vệ và giới hạn cần công bố. |

## Ghi nhận và bàn giao

Trong vòng đầu chỉ ghi tài liệu và bằng chứng đã lọc thông tin nhạy cảm. Không sửa source, thay đổi stack demo hay ghi đè báo cáo chung. Lưu chi tiết từng chuyên đề theo mẫu `UR01.md` đến `UR10.md` và bằng chứng trong `evidence/`.

Mỗi dòng trong `findings.md` có mã, mức độ, trạng thái xác minh, SHA, file và dòng, căn cứ BR/UC/TC/NFR, bước tái hiện, kỳ vọng, thực tế, bằng chứng, nguyên nhân nếu biết, hướng sửa và test hồi quy. Phân biệt lỗi đã xác nhận, rủi ro chưa tái hiện, mâu thuẫn cần nhóm chốt và đề xuất cải thiện.

| Mức | Tiêu chí |
|---|---|
| S0 | Mất dữ liệu, thu hai lần hoặc sai lệch nghiêm trọng |
| S1 | Sai nghiệp vụ chính, vượt quyền hoặc chặn demo |
| S2 | Lỗi chức năng cục bộ hoặc ngoại lệ |
| S3 | Lỗi nhỏ về hiển thị hoặc thông báo |
| S4 | Cải thiện chất lượng và bảo trì |

Kết thúc G bằng `final-report.md` và `remediation-plan.md`. Ghi phạm vi đã kiểm, phần chưa kiểm, bằng chứng, ưu tiên sửa, phụ thuộc và câu hỏi cho TV1–TV5. Chỉ chuyển sang vòng sửa khi được giao. Sau sửa, chạy lại từng ca lỗi, toàn bộ test, cài mới và diễn tập năm vai trò trên SHA mới.

**Điều kiện đề xuất nghiệm thu** — Đã phân loại toàn bộ module, UC, BR, NFR và khoảng trống kiểm thử. Không còn S0/S1 mở. Test, migration, cài mới, tranh chấp trọng yếu, phân quyền, giao diện và demo có bằng chứng đạt. Ghi riêng các tiêu chí cần thiết bị, kỳ quan sát hoặc xác nhận của nhóm.
