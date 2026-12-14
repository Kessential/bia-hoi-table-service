# Kế hoạch triển khai hệ thống quản lý phục vụ bàn

**Bản 1 · 08/12/2026 · Người triển khai là Khánh (TV5)**

**Trạng thái hiện tại:** P0 hoàn thành ngày 09/12/2026. Đã lập [ma trận](docs/traceability.md), [ánh xạ dữ liệu](docs/data-model.md) và [quyết định](docs/decisions.md). Khánh đã chốt các điểm nghiệp vụ cho demo. P1 hoàn thành ngày 09/12/2026. P2 đạt tiêu chí kỹ thuật ngày 09/12/2026. P3 đạt tiêu chí kỹ thuật ngày 09/12/2026, chờ TV1/TV2 nghiệm thu. P4 đạt tiêu chí kỹ thuật ngày 09/12/2026, chờ TV3 nghiệm thu. P5 đạt tiêu chí kỹ thuật trong phạm vi UC08 ngày 09/12/2026, chờ Khánh nghiệm thu. P6 đã triển khai luồng demo và chạy lại TC06-4, chờ TV4 xác nhận. Xem mục 10, 12 và [kết quả P6](docs/traceability.md#kiem-thu-p6).

**P7 ngày 09/12/2026.** Đã tinh chỉnh giao diện dùng trong ca, kiểm tra Chrome với năm vai trò ở các cỡ màn hình 390, 768 và 1440 px. Đã sửa ba lỗi ưu tiên P1 sau review, hồi quy PostgreSQL đạt 71/71. Đã chạy nghiệm thu kỹ thuật trên stack riêng, sửa lỗi nút và hoàn tất hồi quy. Đã xác minh phục hồi từ bản sao theo lịch 23:00. Chờ thiết bị, kỳ quan sát, source tương ứng PDF 08/12 và TV1–TV4. [Biên bản kỹ thuật](docs/p7/nghiem-thu.md).

**Demo nhóm ngày 11/12/2026.** README hướng dẫn nạp ca mẫu D01–D22 cho năm vai trò.

**P7 ngày 12/12/2026.** Đã kiểm tra lại bốn lỗi HTTP 500 và điều hướng năm vai trò trên nhánh codex/fix-demo. Đã sửa giao diện theo vai trò, phiếu giao bàn gộp, hiển thị đề xuất giảm và đổi chỗ trên sơ đồ. Đã gộp tra cứu, bổ sung Chờ giao, chuẩn hóa modal và kiểm tra ảnh năm vai trò. Đã chỉnh phân trang, modal, màu nền và kiểm tra giờ khi chọn bàn. Hồi quy PostgreSQL đạt 111/111. Khánh đã yêu cầu tích hợp bản sửa vào main. Xem mục 12.

**Bản góp ý ngày 12/12/2026.** Nhánh codex/ui-review từ 7b82e2e đã chạy riêng trên cổng 18788. Đã kiểm tra sáu thay đổi giao diện, ba góp ý bổ sung và 112 kiểm thử. Khánh đã yêu cầu tích hợp bản 18788 vào main.

**Ultra Review ngày 12/12/2026.** [Giai đoạn A](docs/ultrareview/00-baseline.md) đạt trên main tại 93e7bcf. Đã rà B, còn [phát hiện mở](docs/ultrareview/findings.md). Đã rà [C, UR04](docs/ultrareview/UR04.md). Ngày 13/12 đã rà [D, UR05–06](docs/ultrareview/UR05.md). Đã rà E, [UR07–09](docs/ultrareview/README.md). Đã diễn tập kỹ thuật [F, UR10](docs/ultrareview/UR10.md) ngày 13/12. Đã hoàn tất [G, báo cáo tổng kết](docs/ultrareview/final-report.md) và [kế hoạch sửa](docs/ultrareview/remediation-plan.md). Tại mốc G còn hai S1 mở.

**13/12/2026 · [FIX-01](docs/ultrareview/fixes/FIX-01.md)** đã sửa B04 và D01, PostgreSQL đạt 120/120. Chưa nghiệm thu nhóm.

**13/12/2026 · [FIX-02](docs/ultrareview/fixes/FIX-02.md)** đã sửa C01, C02, B06 và D02. PostgreSQL đạt 132/132. Chờ nghiệm thu hai phiên MH30 trên trình duyệt thật.

**13/12/2026 · [FIX-03](docs/ultrareview/fixes/FIX-03.md)** đã sửa B01, B02, B03, B05 và C03–C06. Đã thử nâng cấp trên DB riêng và MH11 hai phiên Chrome. Chưa áp dụng migration vào DB hiện có.

**13/12/2026 · [FIX-04](docs/ultrareview/fixes/FIX-04.md)** đã sửa D03, D05, D06, C07, E01, E02 và E04. PostgreSQL đạt 158/158. Đã kiểm Chrome giả lập năm vai trò trên năm khổ. Chờ nghiệm thu tablet và xác nhận kích thước theo NFR08.

**14/12/2026 · UI V6.** Khánh đã chốt giao diện cho năm vai trò trên nhánh codex/ui-ux-refinement. Bản kiểm tra độc lập đạt 112/112 test PostgreSQL.

**14/12/2026 · Tích hợp FIX-01–04 và UI V6.** Nhánh codex/integrate-fixes-ui-v6 đã đạt 158/158 test PostgreSQL. Khánh đã duyệt bản tích hợp và main đã cập nhật đến e068840.

**14/12/2026 · [FIX-05](docs/ultrareview/fixes/FIX-05.md)** đã kiểm chứng B07–09, C08–09 và D04. Khánh chấp nhận XML minh họa cho B10. C10 chờ K80 thật. PostgreSQL đạt 186/186 trên stack riêng. Chưa áp dụng tables.0004 lên DB demo.

**14/12/2026 · [Nghiệm thu trực tiếp FIX-05](docs/ultrareview/fixes/FIX-05.md#nghiệm-thu-trực-tiếp-trên-chrome-ngày-14122026).** Đã thao tác cả tám mã trên stack thử `18951`, chờ Khánh xác nhận đạt. B07.2 chặn gọi món nhưng MH11 đếm lượt 0 dòng. Khánh yêu cầu sửa sau. Đã hủy hai hộp thoại in thật của Chrome, còn phép thử máy in K80 vật lý.

**14/12/2026 · [Hồi quy B07.2](docs/ultrareview/fixes/FIX-05.md#hồi-quy-bộ-đếm-lượt-b072).** MH11 chỉ tính lượt có món gửi thành công. PostgreSQL riêng đạt 187/187. Khánh đã nghiệm thu B07.2 sau khi Chrome trên cổng `18951` xác nhận gửi nháp Rau xào từ tab cũ không thêm dòng và D01 vẫn **Đã gọi · 1 lượt**.

**14/12/2026 · [FIX-06](docs/ultrareview/fixes/FIX-06.md).** Đã kiểm chứng E03, E05 trên PostgreSQL với 196/196 test. Khánh đã nghiệm thu đạt F06.1–F06.6 trên Chrome cổng 18961. Đã chuyển sang Final Verification.

**14/12/2026 · [Final Verification](docs/ultrareview/verification-report.md)** trên main 3d7dec4 đạt 196/196 test, UR10 chốt 50.220 đ, lệch 0 đ. Không còn S0/S1 đã biết. E01, C10 còn một phần và hai S2 mới cần xử lý. Chờ Khánh [nghiệm thu trực tiếp](docs/ultrareview/manual-acceptance.md).

**14/12/2026 · Sau Final Verification.** Bản làm việc trên 3d7dec4 đã sửa hai S2 mới và vùng chạm In phiếu. PostgreSQL 198/198, Khánh đã duyệt [ba ca trên Chrome 18975](docs/ultrareview/findings.md#kiem-tra-sau-sua).

**14/12/2026 · MH21.** Đã sửa nút tăng giảm khi số lượng sai và đổi nút đóng thành Quay lại. PostgreSQL đạt 202/202 test và 8/8 ca bổ sung của Chương 4. Đã kiểm tra Chrome trên cổng 18980.

## 1. Cách dùng với Claude Code hoặc Codex

Quy tắc làm việc chung nằm trong [AGENTS.md](AGENTS.md). Claude Code nạp file này qua [CLAUDE.md](CLAUDE.md). Mở terminal tại gốc repository. Khi muốn bắt đầu, gửi cho trợ lý đoạn sau.

> Đọc PLAN.md và kiểm tra git status trước khi sửa. Đối chiếu tài liệu gốc ở các mục liên quan. Thực hiện mốc chưa xong đầu tiên, chạy kiểm tra của mốc đó và cập nhật nhật ký cuối PLAN.md. Nếu thiếu thông tin nghiệp vụ, ghi rõ nguồn mâu thuẫn và tiếp tục phần độc lập. Giữ nguyên thay đổi của người khác. Báo file đã sửa, lệnh đã chạy, kết quả và việc tiếp theo. Không tự push hay ghi đè báo cáo chung.

File này đọc được trực tiếp dưới dạng Markdown UTF-8. Nhắc tên PLAN.md khi mở phiên mới. Không cần lịch sử Claude cũ để tiếp tục. Nếu chỉ muốn review, yêu cầu đọc và nhận xét, chưa sửa code.

### Mục tiêu bàn giao

Từ bản checkout sạch, người khác làm theo README để chạy ứng dụng, nạp dữ liệu giả, đăng nhập theo vai trò và diễn lại kịch bản mục 9 của kế hoạch nhóm. Mỗi quy tắc có kiểm tra phía máy chủ, ca kiểm thử và bằng chứng. TV5 viết toàn bộ demo. TV1–TV4 xác nhận nghiệp vụ và nghiệm thu phần tương ứng.

### Nguồn và thứ tự đối chiếu

| Nguồn | Dùng khi nào |
|---|---|
| [Báo cáo nhóm](main-1.pdf), 201 trang PDF | Chương 1 cho BR, phân quyền, bảng quyết định 1.21 và NFR bảng 1.25. Chương 2 cho UC, ngoại lệ và trạng thái. Chương 3 cho sơ đồ, dữ liệu, mockup. Chương 4 và phụ lục A cho test |
| [Kế hoạch phân công](Kế-hoạch-bài-tập-lớn-Hệ-thống-quản-lý-phục-vụ-bàn.pdf) | Vai trò, thời hạn, phạm vi và kịch bản demo |
| Bản Prism chung được nhóm xác nhận sau này | So sánh thay đổi trước khi thay thế căn cứ hiện tại. Ghi ngày và quyết định vào nhật ký |

Số trang dưới đây theo số in trong báo cáo. SHA-256 của main-1.pdf khi lập kế hoạch là `a52e4a94d02742a91c195a6dd6eed910bff0433376ef86c982b97ba0d1f64d15`. Bản PDF 68 trang cũ của Claude thiếu nhiều phần. Hai PDF hiện là file cục bộ chưa được Git theo dõi. Nếu chuyển máy, mang theo bản được phép chia sẻ. Chưa có source LaTeX trong checkout này.

## 2. Lộ trình và phụ thuộc

Ước lượng cho một người, tính theo ngày làm việc tập trung. Điều chỉnh sau khi chạy được luồng đầu tiên. Mỗi mốc gồm cả test, giao diện và cập nhật hướng dẫn liên quan.

| Mốc | Ngày dự kiến | Điều kiện bắt đầu | Kết quả có thể trình diễn |
|---|---|---|---|
| P0 | 1 | Hai PDF | Ma trận yêu cầu và danh sách quyết định |
| P1 | 2 | Có thể làm song song P0 | Máy chạy được web, PostgreSQL và Redis |
| P2 | 3–4 | P1, chốt mô hình tài khoản | Migration, dữ liệu mẫu, đăng nhập đúng quyền |
| P3 | 5–6 | P2 | Đặt bàn, check-in, mở bàn và gọi món |
| P4 | 7–8 | P3 | Bếp nhận món, duyệt hủy, phục hồi kết nối |
| P5 | 9 | P3, có thể làm trước phần đồng bộ của P4 | Chuyển và gộp bàn an toàn |
| P6 | 10–12 | P3–P5 | Thanh toán, đóng order, chốt ca |
| P7 | 13–15 | Chạy xuyên suốt | Nghiệm thu, sửa lỗi, ảnh và báo cáo |

Dành thêm 2–3 ngày dự phòng cho lỗi tích hợp, máy in và kiểm thử tải. Bắt đầu thu số liệu độ sẵn sàng ngay khi có môi trường ổn định. Nếu chỉ còn một tuần, ưu tiên chạy xuyên suốt một ca phục vụ trước, báo nhóm những tiêu chí chưa đo hoặc chưa hoàn thành.

## 3. P0 — Khóa phạm vi trước khi viết migration

- [x] Tạo `docs/traceability.md`. Mỗi dòng gồm BR/NFR, UC và nhánh, vai trò, MH, phương thức xử lý, bảng bị ghi, test, người xác nhận, kết quả. Lập đủ danh sách UC từ báo cáo, kể cả UC ngắn.
- [x] Tạo `docs/data-model.md` theo mục 3.3–3.4 (mô hình quan hệ từ trang 130). Ghi khóa, kiểu, quan hệ, cột nullable, ràng buộc và cách ánh xạ từng lớp. Đối chiếu từng chuyển trạng thái với tác nhân, điều kiện, dữ liệu đổi và lỗi.
- [x] Ghi quyết định và soạn câu hỏi trong `docs/decisions.md`.
- [x] Khánh chốt hướng triển khai D1, D2 A, D4 và D5.
- [x] Chốt giữ phiếu khách đã đến, làm tròn VND, phân bổ dư và hoàn lượt khi hủy (D1, D2, D4).

Khi chỉnh báo cáo ở P7, lấy source Prism mới nhất khi cần sửa báo cáo. Chỉ ghép phần thay đổi của mình sau khi xem diff.

**Đạt khi** mọi BR có người phụ trách và ít nhất một ca dự kiến. Các quyết định ảnh hưởng schema đã rõ trước P2.

## 4. P1 — Cài môi trường và tạo ứng dụng

### 4.1 Lựa chọn kỹ thuật cho demo

Giữ kiến trúc ba lớp mục 3.1. Một ứng dụng Django phục vụ giao diện HTML và xử lý nghiệp vụ. PostgreSQL giữ dữ liệu chính. Redis chuyển thông báo giữa các kết nối. Màn hình luôn có thể tải lại dữ liệu đã ghi từ server.

| Thành phần | Chọn | Lý do |
|---|---|---|
| Runtime | Python 3.13 trong container, Django 5.2 LTS | Tách khỏi Python 3.15 của máy, có ORM, phiên, migration và test |
| UI | Django Templates, Bootstrap 5 lưu cục bộ, JavaScript | Chạy được trong LAN khi không có Internet |
| CSDL | PostgreSQL 17, psycopg 3 | Giao dịch, ràng buộc và khóa hàng |
| Thời gian thực | Daphne ASGI, Channels, channels-redis, Redis | Bếp và phục vụ nhận thay đổi sau khi ghi thành công |
| Tài khoản | Django Session, mô hình NhanVien, bcrypt | Khớp BR14 và NFR07 |
| Đóng gói | Podman rootless và Compose | Máy Fedora đã có executable Podman |

Kiểm tra phiên bản bản vá tương thích lúc triển khai, khóa phụ thuộc đã test. Tham khảo [Django](https://docs.djangoproject.com/en/5.2/), [custom user](https://docs.djangoproject.com/en/5.2/topics/auth/customizing/), [Channels](https://channels.readthedocs.io/en/stable/topics/channel_layers.html) và [Podman Compose](https://docs.podman.io/en/latest/markdown/podman-compose.1.html).

### 4.2 Checklist triển khai

Lệnh cài đặt, chạy và xử lý lỗi ở [README](README.md).

- [x] Kiểm tra Fedora, Podman rootless và Compose provider.
- [x] Tạo mẫu env, sinh bí mật riêng, loại dữ liệu cục bộ khỏi Git và image.
- [x] Khóa phụ thuộc Python 3.13, cấu hình Django ASGI, Templates và Bootstrap cục bộ.
- [x] Khai báo mạng mặc định Compose, volume PostgreSQL, healthcheck thử lại và cổng web loopback.
- [x] Kiểm tra truy vấn DB, gửi nhận Channels qua Redis và HTTP 503 khi mất từng dịch vụ trên môi trường tạm.
- [x] Build và kiểm tra cả ba container, HTTP, static và dữ liệu sau khi dừng rồi chạy lại.

**Chưa chạy migrate** cho đến khi cấu hình AUTH_USER_MODEL ở P2. Khi chia sẻ demo qua LAN, giới hạn mạng, cấu hình host/origin cụ thể, tắt DEBUG, bảo vệ phiên và chỉ cho thiết bị cần thiết truy cập. Không công khai cổng DB hoặc Redis.

**Đạt khi** trang kiểm tra mở được tại localhost:8000, web kết nối đúng PostgreSQL và Redis, khởi động lại vẫn giữ dữ liệu. Ghi lệnh thực tế vào README.

## 5. P2 — Dữ liệu, tài khoản và nền tảng kiểm thử

### Phân module dự kiến

| Thư mục dưới apps/ | Bảng theo mục 3.4 |
|---|---|
| accounts | vai_tro, nhan_vien, nhat_ky_kiem_toan |
| tables | khu_vuc, ban |
| reservations | phieu_dat |
| menu | danh_muc, mon_an |
| orders | orders, chi_tiet_order, luot_gui_bep, tac_vu_dong_mon |
| kitchen | Màn hình và thao tác bếp dùng dữ liệu orders |
| approvals | yeu_cau_duyet |
| billing | khuyen_mai, voucher, hoa_don, chi_tiet_hoa_don |
| reports | bien_ban_chot_ca, hoa_don_huy_trong_ca |

Trong mỗi app, models định nghĩa lưu trữ, services xử lý nghiệp vụ, views kiểm tra yêu cầu và trả kết quả, forms kiểm tra đầu vào, tests chứa ca theo mã báo cáo. Giao diện dùng templates/ và static/ dùng chung. Chỉ tạo phần cần thiết cho từng mốc.

- [x] Khai báo NhanVien trong migration đầu của accounts. Ánh xạ trường password của Django sang mat_khau_bam, dùng set_password. Đặt BCryptSHA256PasswordHasher ưu tiên. VaiTro là nguồn quyền nghiệp vụ duy nhất. Ghi riêng các bảng kỹ thuật Django.
- [x] Giữ tên bảng qua db_table và tên cột qua db_column khi cần. Đối chiếu khóa ghép, khóa tự tham chiếu, lịch sử và chính sách xóa. Tách migration nếu có phụ thuộc vòng.
- [x] Dùng Decimal hoặc số nguyên VND theo thiết kế. Lưu đơn giá tại thời điểm gọi. Khai báo trạng thái tập trung, giữ nhãn tiếng Việt của báo cáo.
- [x] Xây MH40, đăng xuất, đổi mật khẩu và điều hướng. Kiểm tra quyền tại HTTP, service và WebSocket. Chống CSRF. Khóa 15 phút sau 5 lần sai, hết phiên sau 30 phút không thao tác. Không tính heartbeat là hoạt động người dùng. Lưu nhật ký duyệt/hủy tối thiểu 12 tháng.
- [x] Viết seed_demo chạy lại không nhân bản dữ liệu hoặc ghi đè nghiệp vụ. Tạo tài khoản giả từng vai trò, khu vực, bàn, menu và dữ liệu kiểm thử riêng theo tình huống. Không đưa mật khẩu thật lên Git.

```bash
# Sau khi đã tạo app, model và lệnh seed_demo
podman compose exec web python manage.py makemigrations
podman compose exec web python manage.py migrate --plan
podman compose exec web python manage.py migrate
podman compose exec -T web python manage.py seed_demo < .env.demo
podman compose exec web python manage.py check
podman compose exec web python manage.py test
```

**Đạt khi** tạo được DB mới từ migration, chạy seed hai lần không trùng, đăng nhập từng vai trò, gọi trực tiếp URL trái quyền bị chặn và không đổi dữ liệu. Chạy TC14-1…4 khi đủ các màn hình liên quan.

## 6. Quy tắc chung khi code P3–P6

1. Với thao tác thay đổi nhiều bản ghi, dùng transaction.atomic, khóa bản ghi liên quan bằng select_for_update theo thứ tự ổn định, đọc lại trạng thái và kiểm tra quyền trước khi ghi. Dùng ràng buộc DB cho các bất biến có thể biểu diễn được.
2. Với yêu cầu gửi lại, giữ mã thao tác và kết quả theo thiết kế. Nếu cần thêm trường hay bảng, ghi đề xuất trước. Không tính tiền hoặc thêm món lần hai khi client mất phản hồi.
3. Phát sự kiện qua transaction.on_commit. Khi kết nối lại, tải trạng thái hiện hành. Không coi thông báo Redis là bằng chứng giao dịch thành công.
4. Với mỗi nhánh lỗi, hiển thị lý do và cách tiếp tục. Test xác nhận dữ liệu nghiệp vụ không bị đổi một phần. Dùng PostgreSQL và TransactionTestCase với kết nối độc lập cho tranh chấp.
5. Mỗi mốc cập nhật migration, test, dữ liệu mẫu và ma trận truy vết. Kiểm tra giao diện trên kích thước thiết bị của vai trò tương ứng.

## 7. P3 — Đặt bàn, mở bàn và gọi món

- [x] MH01–02 đã triển khai tạo, sửa, hủy phiếu, check-in đúng khách. BR12 chặn hai phiếu cùng bàn cách dưới 2 giờ. Test 119 và 120 phút, kể cả khi sửa phiếu.
- [x] BR03 giữ bàn trống từ 30 phút trước hẹn, xử lý ngay phiếu lập trong khoảng giữ. Giữ phiếu khách đã trình diện đúng hạn dù bàn còn bận. Quá 15 phút chưa đến thì đánh dấu Không đến và giải phóng đúng bàn. Viết lệnh định kỳ chạy lặp an toàn, cấu hình lịch chạy và kiểm tra sau khi khởi động lại.
- [x] MH10 hiển thị trạng thái bằng chữ và màu, xử lý mở bàn theo BR02. BR01 bảo đảm tối đa một order mở trên mỗi bàn. Test hai nhân viên cùng mở.
- [x] Gọi nhiều lượt vào cùng order, lưu số lượng, ghi chú, đơn giá, người và thời gian. Chặn món hết ở server dù màn hình cũ vẫn cho chọn.

- [ ] TV1 nghiệm thu MH01–02 và D1. TV2 nghiệm thu MH10–11.

**Đạt khi** đi được cả luồng khách đặt và khách đến trực tiếp đến lúc có dòng món Chờ. Test biên giờ hẹn bằng đồng hồ giả lập.

## 8. P4 — Bếp, phục vụ và phê duyệt

- [x] Đã kiểm thử luồng Chờ → Đang làm → Xong → Đã phục vụ. Kiểm tra đúng người được chuyển từng bước. Cập nhật màn hình bếp và phục vụ theo thời gian thực.
- [x] BR11 xử lý báo hết và mở bán lại. Phân biệt trạng thái Hết món trên dòng cũ với khả năng gọi món mới.
- [x] BR04 cho hủy món Chờ theo quyền. Món Đang làm giữ nguyên khi chờ duyệt. Chặn hủy thông thường khi Xong hoặc Đã phục vụ. Xử lý miễn phí, đổi và làm lại theo UC. Giữ liên kết dòng cũ.
- [x] Tạo cơ chế phê duyệt dùng chung, chống duyệt hai lần, lưu người yêu cầu, người duyệt, thời điểm, lý do và kết quả.
- [x] NFR05 lưu bản nháp và lượt xác nhận bằng localStorage trên thiết bị. Giữ cùng mã gửi khi thử lại, tách theo nhân viên và order. Xóa bản chờ khi server xác nhận. Nếu order đã đóng, hiển thị xung đột. Chuẩn bị in phiếu bếp dự phòng.

- [ ] TV3 nghiệm thu MH20–22 và đối chiếu với phục vụ trên MH11.

**Đạt khi** hai trình duyệt thấy cùng trạng thái, từ chối duyệt giữ đúng món, ngắt mạng sau khi server đã ghi rồi kết nối lại vẫn chỉ có một lượt gọi.

## 9. P5 — UC08 chuyển và gộp bàn của TV5

| Tác vụ | Kiểm tra trước khi ghi | Kết quả |
|---|---|---|
| MH41, BR05 | Nguồn có khách, order mở, đủ điều kiện UC08. Đích khác nguồn, Trống, đủ chỗ | Order chuyển sang đích, giữ món và số khách. Nguồn Đang dọn |
| MH42, BR06 | Bàn chính và mọi bàn phụ còn hợp lệ, không lặp, không gộp vòng. Kiểm tra lại toàn bộ danh sách | Gộp dòng món và khách theo UC08, lưu liên kết order, bàn phụ Đã gộp và trỏ bàn chính |
| Đóng nhóm bàn | Order chính đóng theo UC10 hoặc UC19 | Cả nhóm Đang dọn. Hoàn tất dọn mới trả Trống |

- [x] Khóa cả nguồn và đích trước khi xác nhận. Nếu một bàn vừa đổi trạng thái, hủy toàn bộ thao tác và tải lại lựa chọn.
- [x] Chặn gọi riêng trên bàn phụ, chỉ dẫn tới bàn chính. Đối chiếu điều kiện cấm chuyển bàn đang thuộc nhóm.
- [x] Chạy TC05-1…5 và TC06-1…5. Bổ sung hai nhân viên tranh cùng đích, một bàn phụ không hợp lệ trong nhóm và thử lại sau khi mất phản hồi.

**Đạt khi** không mất hoặc nhân đôi món, không còn hai order mở cùng bàn, truy được nguồn và giải phóng đúng nhóm. Kiểm tra lại ca đóng bàn sau P6.

## 10. P6 — Thanh toán, đóng order và đối soát

- [ ] TV4 xác nhận MH30–34, bảng 1.21 và ví dụ tính tiền. Xem [câu hỏi đã soạn](docs/traceability.md#kiem-thu-p6).
- [x] Viết sáu ca R1–R6 trước service.
- [x] BR13 chặn cả yêu cầu, lập và xác nhận thanh toán khi còn Chờ, Đang làm hoặc Xong. Liệt kê món chặn.
- [x] BR07 chỉ có một hóa đơn hiệu lực mỗi order. Tách theo món hoặc chia đều phải bảo toàn tổng và xử lý phần dư. Không tạo nhiều hóa đơn hiệu lực trái BR07.
- [x] Phân biệt order chưa từng có món (UC10 nhánh 3b) với order chỉ có món đã hủy, hết hoặc miễn phí (UC19 nhánh 3a). Đóng có duyệt, không lập hóa đơn, không ghi doanh thu hay thất thu cho hai nhánh này.
- [x] BR08 kiểm tra điều kiện, hạn và lượt voucher. Test đúng 10% và vượt 10% tiền món. Vượt ngưỡng cần quản lý duyệt.
- [x] BR10 dùng công thức demo trong báo cáo. T là tiền món Đã phục vụ, P là phí 5% theo đặc tả, G là giảm giá. VAT mẫu bằng 8% × (T + P − G). Tổng bằng T + P − G + VAT. Đối chiếu cơ sở tính phí và quy tắc làm tròn với ví dụ gốc. Đây là tham số bài tập.
- [x] UC19 xác nhận thu, kiểm tra phương thức, tiền thừa và dữ liệu hóa đơn. Xử lý in K80 và in lại không thu lần hai. BR09 khóa hóa đơn đã thu, hủy có duyệt và lý do, bảo toàn lịch sử.
- [x] Đóng nhóm bàn theo BR06. Làm thống kê và biên bản chốt ca, đối chiếu tiền mặt, chuyển khoản, giảm giá, hủy và chênh lệch.
- [ ] Xác nhận phạm vi TC10-2…3 với TV4. Đã thử QR, XML và bản in trong demo. Chưa thử máy in vật lý, giao dịch ngân hàng hoặc phát hành và gửi e-Invoice.

**Đạt khi** số liệu khớp ví dụ tính tay, bấm thanh toán hai lần chỉ thu một lần, lỗi giữa giao dịch không tạo hóa đơn dở dang. Chạy cả ca không thu tiền và ca hủy có duyệt.

## 11. P7 — Nghiệm thu và báo cáo

Đã chạy luồng năm vai trò, đóng/thu trên các order độc lập và đo TC-NFR01…09 theo phạm vi ghi trong [biên bản](docs/p7/nghiem-thu.md). [Mã ca và đối soát](docs/traceability.md#kiem-thu-p7) · [ảnh và nội dung ghép báo cáo](docs/p7/bao-cao.md).

- [x] Final Verification sau FIX-06, kiểm lại 31 mã và chạy UR10 trên Chrome, xem [ma trận](docs/ultrareview/verification-matrix.md).
- [x] Kiểm thử hai S2 bổ sung và nút In phiếu, stack riêng 18975.
- [ ] Khánh xác nhận lượt cuối, nhóm xử lý [tồn đọng](docs/ultrareview/demo-readiness.md) và kiểm các điều kiện trên thiết bị thật.

### Kiểm thử phi chức năng

Đọc nguyên văn bảng 1.25 và TC-NFR01…09 khi đo. Ghi môi trường, cỡ mẫu, thời gian, số đo và bằng chứng. Phân biệt mô phỏng với kiểm thử trên thiết bị thật.

| Mã | Cách kiểm tra |
|---|---|
| NFR01 | Gửi 20 lượt order, đo từ tablet đến bếp. Ít nhất 95% trong 3 giây |
| NFR02 | Hóa đơn 15 món, đo riêng tải, tính, tách và in K80 theo ngưỡng báo cáo |
| NFR03 | Dữ liệu 30 bàn, 178 khách, 20 thiết bị đồng thời. Theo dõi timeout, CPU mục tiêu dưới 70% |
| NFR04 | Ghi thời gian hoạt động và gián đoạn theo kỳ đo. Chưa đủ kỳ thì để chưa xác minh mục tiêu 99,5% |
| NFR05 | Ngắt Wi-Fi rồi nối lại, không mất hoặc trùng món, đồng bộ lại trong 5 giây. Thử in dự phòng |
| NFR06 | Gây lỗi có kiểm soát giữa giao dịch trên DB test, kiểm tra rollback và thử lại |
| NFR07 | Kiểm tra bcrypt, khóa, hết phiên, quyền, nội dung và thời hạn lưu nhật ký |
| NFR08 | Thử trên tablet 8–11 inch, nút tối thiểu 44 × 44 px, kiểm tra các tiêu chí còn lại của bảng |
| NFR09 | Lượt 23:00 ngày 09/12 đã sao lưu và phục hồi vào DB riêng. Hóa đơn, chi tiết và biên bản khớp từng dòng trong 1,054 giây kể cả đối chiếu. Chờ xác minh lịch hằng ngày và RPO trên thiết bị độc lập. [Bằng chứng](docs/p7/bang-chung/sao-luu-2300.txt) |

### Buổi chạy thử

1. Nạp bộ dữ liệu demo riêng. Mở các hồ sơ trình duyệt tách phiên cho lễ tân, phục vụ, bếp, quản lý và thu ngân.
2. Đặt bàn, check-in, mở order, gọi nhiều món. Bếp báo hết một món, bắt đầu món khác. Thử hủy có duyệt. Giữ ít nhất một món Đã phục vụ để thanh toán.
3. Chuẩn bị thêm một bàn có order và một bàn trống đủ chỗ. Thử chuyển sai, chuyển đúng rồi gộp. Xác minh món và bàn phụ.
4. Thử yêu cầu thanh toán sớm để thấy BR13. Hoàn tất món, tách tiền, thử giảm vượt ngưỡng, duyệt, thu, in và dọn bàn. Đối chiếu thống kê và chốt ca.
5. Dùng bộ dữ liệu độc lập cho nhánh từ chối, hủy hóa đơn và đóng không thu. So khớp thêm từng bước với kịch bản mục 9.

### Điều kiện bàn giao

- [x] Chạy từ DB sạch trong môi trường test riêng. Không xóa volume đang dùng. Kiểm tra migration và bộ test.
- [x] Các ca thực thi P7 ghi mã gốc, dữ liệu đầu vào, mong đợi, thực tế, trạng thái, người chạy và bằng chứng. Phân biệt Chưa chạy, Bị chặn, Đạt, Không đạt. Không tự điền Đạt.
- [x] Kiểm lại ba quy tắc Khánh chốt sau review trên MH42, MH30 và MH34. Hồi quy đạt 71/71.
- [x] Kiểm tra căn hàng mở bàn, thời gian và lưới Chờ giao, modal Xử lý bàn hai bước.
- [x] Kiểm tra modal, ngày giờ Việt Nam, thanh Theo dõi món, phân trang bên phải, thông tin bàn và lưới gán bàn 4/3/2 cột trên bản 18788.
- [x] Kiểm tra giờ 10:00–22:30 khi gợi ý bàn, phân trang dưới lưới và màu ô khóa trên Chrome.
- [x] Kiểm tra lại lịch, phân trang, modal, thông báo, Chờ giao, báo hết món và Tra cứu bằng ảnh Chrome ngày 12/12/2026.
- [x] Rà giao diện thao tác theo vai trò trên Chrome ở cỡ điện thoại, máy tính bảng và máy tính. Kết quả kiểm tra trên thiết bị thật vẫn theo NFR08.
- [ ] TV1–TV4 nghiệm thu từng phần. TV5 rà chéo phần TV1 theo phân công. Sửa và chạy lại lỗi cùng các luồng liên quan.
- [ ] Mục 4.1 ghi công nghệ, phiên bản thực tế, lý do, công cụ AI đã dùng và liên hệ mục 3.1. Mục 4.2 đặt ảnh thật trong Khanh/hinh/ của source Prism, chú thích MH và UC. Mục 4.3 cập nhật kết quả.
- [ ] Hoàn thiện phụ lục A và bỏ TODO đã xử lý. Nhờ TV1 rà kết luận, tài liệu tham khảo. Build lại PDF, kiểm tra hình, số bảng và tham chiếu.
- [x] README có cách cài mới, chạy, dừng, nạp demo, khôi phục và xử lý lỗi. Thử theo README từ checkout riêng. Ghi rõ thiếu thiết bị hoặc phép đo nếu có.

### Lệnh kiểm tra định kỳ sau P2

```bash
podman compose exec web python manage.py check
podman compose exec web python manage.py makemigrations --check --dry-run
podman compose exec web python manage.py showmigrations
podman compose exec web python manage.py test
git diff --check
git status --short
podman compose stop
# Khởi động lại khi cần
podman compose up -d
```

Dùng cấu hình test tạo DB riêng và tài khoản đủ quyền tạo DB test. Nếu có lỗi, lưu tên test và thông báo đã ẩn bí mật. Không xóa dữ liệu để làm test qua.

## 12. Nhật ký bàn giao giữa các phiên

Chỉ đánh dấu hoàn thành sau khi có bằng chứng. Cập nhật ngay phần này khi dừng giữa mốc. Giữ lịch sử quyết định để người sau biết vì sao thiết kế thay đổi.

| Mốc | Trạng thái | Bằng chứng hoặc việc kế tiếp |
|---|---|---|
| P0 | Hoàn thành | Khánh chốt phạm vi demo. Xem mục 3 và D1–D6 |
| P1 | Hoàn thành | Xem nhật ký cuối mục 12 |
| P2 | Đạt tiêu chí kỹ thuật | Xem kết quả PostgreSQL và bàn giao bên dưới |
| P3 | Đạt tiêu chí kỹ thuật, chờ nghiệm thu | Xem kiểm thử P3 cuối mục 12 |
| P4 | Đạt tiêu chí kỹ thuật, chờ TV3 nghiệm thu | [Kiểm thử P4](docs/traceability.md#kiem-thu-p4) |
| P5 | Đạt tiêu chí kỹ thuật trong phạm vi UC08, chờ TV5 nghiệm thu | [Kiểm thử P5](docs/traceability.md#kiem-thu-p5), TC06-4 đã tích hợp tại P6 |
| P6 | Đã triển khai demo, chờ TV4 xác nhận | [Kiểm thử P6](docs/traceability.md#kiem-thu-p6) |
| P7 | Đã chạy kỹ thuật, chờ nghiệm thu nhóm | [Kết quả và phần bị chặn](docs/p7/nghiem-thu.md), [gói ghép Prism](docs/p7/bao-cao.md) |
| Ultra Review | Hoàn tất A–G và kiểm thử kỹ thuật FIX-01, FIX-02, [FIX-03](docs/ultrareview/fixes/FIX-03.md), [FIX-04](docs/ultrareview/fixes/FIX-04.md) | [Kết luận](docs/ultrareview/final-report.md) và [thứ tự sửa](docs/ultrareview/remediation-plan.md) |
| FIX-05 | Đủ điều kiện kỹ thuật cho commit demo, Khánh đã nghiệm thu B07.2, C10 chờ K80 thật | [Kết quả trên Chrome](docs/ultrareview/fixes/FIX-05.md#nghiệm-thu-trực-tiếp-trên-chrome-ngày-14122026), [đánh giá trước commit](docs/ultrareview/fixes/FIX-05.md#đánh-giá-trước-commit-ngày-14122026) |
| FIX-06 | Khánh đã nghiệm thu đạt F06.1–F06.6 | [Số liệu và giới hạn](docs/ultrareview/fixes/FIX-06.md) |
| UI/UX P7 | Khánh đã duyệt FIX-01–04 và UI V6 | Đã tích hợp vào main tại e068840 |

Mẫu ghi cho mỗi phiên tiếp theo:

```text
Ngày / người thực hiện / nhánh / commit nếu có
Mốc và việc đã xong
File đã thay đổi
Lệnh kiểm tra và kết quả thực tế
Quyết định mới và căn cứ
Việc bị chặn / người cần xác nhận
Bước tiếp theo cụ thể
```

### 09/12/2026 — Codex · main · Thiết lập quy tắc cộng tác

Thêm AGENTS.md và CLAUDE.md, liên kết từ kế hoạch. Kiểm tra đường dẫn import, liên kết Markdown và khoảng trắng. Chưa thử nạp trong phiên Claude Code mới. Chưa thay đổi ứng dụng hoặc tiến độ P0–P7. Khi bắt đầu P0, lập docs/traceability.md từ báo cáo.

### 09/12/2026 — Codex · main · P0

- Đầu phiên Git chỉ theo dõi README.md. Hướng dẫn, PLAN và hai PDF có sẵn ngoài Git. Không có code, migration hay test. Không commit.
- Trích văn bản toàn bộ hai PDF bằng pdftotext -layout, xem chọn lọc hình 3.16–17 bằng pdftoppm. SHA-256 báo cáo khớp mục 1. Chưa rà trực quan từng trang.
- Cập nhật PLAN và tạo docs/traceability.md, docs/data-model.md, docs/decisions.md. Kiểm tra Python về mã UC/BR/NFR, bảng 3.4–22, đường dẫn và khoảng trắng đạt. git diff --check chỉ xét file Git theo dõi. Không chạy Django vì chỉ sửa tài liệu.
- Chưa liên hệ nhóm hoặc sửa Prism. Khánh lấy ý kiến D1, D2, D4 và xác nhận D5. Phiên sau bắt đầu kiểm tra máy theo §4.2 khi được giao P1. Trước migration kiểm tra user, khóa ghép và quyết định còn mở.

### 09/12/2026 — Codex · main · Khánh xác nhận hướng demo

Cập nhật PLAN.md và docs/decisions.md theo phản hồi TV5 về D1, D2 A, D4 và D5. Kiểm tra đường dẫn nội bộ và khoảng trắng bằng Python, git diff --check đạt. Chỉ sửa tài liệu, chưa chạy ứng dụng hay commit. P1 có thể bắt đầu ở §4.2 khi được giao. Các nhánh còn mở ở mục 3 không cản P1.

### 09/12/2026 — Codex · main · Hoàn thành P0

Khánh xác nhận ba điểm còn lại ở D1, D2, D4. Cập nhật PLAN.md và docs/{decisions,data-model,traceability}.md. Bổ sung ca dự kiến và đề xuất trường thời điểm đến cho P2. Kiểm tra liên kết, khoảng trắng bằng Python, git diff --check và git status --short. Không lỗi tài liệu. Chưa chạy test ứng dụng, chưa commit. Không còn quyết định chặn P1. Khi được giao P1, bắt đầu từ §4.2 và hoãn migrate đến P2. Việc đồng bộ Prism và nghiệm thu nhóm vẫn ở P7.

### 09/12/2026 — Codex, main, chưa commit

P1 đạt tiêu chí §4. Tạo Dockerfile, compose.yaml, requirements.in và requirements.txt, .gitignore, .dockerignore, .env.example, init_env.py, manage.py, config/, templates/, static/ và smoke.py. Cập nhật README và PLAN. Dùng WhiteNoise để Daphne phục vụ Bootstrap khi tắt DEBUG. Đây là lựa chọn triển khai của Codex. .env chỉ có trên máy.

Fedora 45, Podman rootless 6.2.1, podman-compose 1.6.0 cài qua uv. Phiên trực tiếp bị chặn newuidmap. Chạy qua systemd người dùng, giữ unit khi khởi động theo README vì dịch vụ từng nhận SIGTERM khi phiên ngắn kết thúc.

podman compose build web và up -d đạt. Web chạy uid 1000. pip check và python manage.py check đạt. DB và Redis healthy. curl localhost:8000 và python3 smoke.py đạt trước hoặc sau khi khởi động lại, riêng smoke.py đạt cả hai lần. Sau compose stop và up -d, TABLE p1_probe vẫn trả 42. Đây là bảng thử duy nhất trong public, giữ lại để đối chiếu. Không tạo migration hay migrate. Trên môi trường tạm riêng với PostgreSQL 17.6 và Redis 7.4.2, khi dừng từng dịch vụ trang trả 503. Đã dừng môi trường tạm. Phiên bản container ở README.

git diff --check đạt, đã xem git status và file mới, .env được bỏ qua. Chưa nghiệm thu nhóm. Khi được giao P2, bắt đầu §5 với accounts.NhanVien và AUTH_USER_MODEL trước migration đầu. Chưa có WebSocket nghiệp vụ.

### 09/12/2026 — Codex · main · P2 đạt tiêu chí kỹ thuật

Đã đối chiếu main-1.pdf §3.4, MH40 hình 3.33, TC14 và kịch bản bảng 4.6 với tài liệu P0. Thêm apps/, migration, init_demo.py, templates/account.html và templates/403.html. Cập nhật config/, Compose, Dockerfile, .dockerignore, README và ba tài liệu trong docs/. Source và migration nằm trên host. Hai PDF vẫn là file cục bộ. Chưa commit hoặc nghiệm thu nhóm.

Trước migrate, DB chỉ có p1_probe = 42. Đã xem migrate --plan và sqlmigrate cho các app dự án. Django test dựng schema mới trên PostgreSQL riêng. DB demo đã migrate và showmigrations đánh dấu toàn bộ đã áp dụng. Seed chạy hai lần, có 5 nhân viên, 8 bàn, 5 món, p1_probe vẫn là 42. File .env.demo quyền 0600 được Git bỏ qua.

Compose build web đạt. Kiểm tra trực tiếp image có migration và template. Django check đạt, makemigrations --check --dry-run báo No changes detected. Bộ test cuối chạy 12/12 đạt trong 10,369 giây, gồm tranh chấp bằng kết nối riêng và ASGI WebSocket. smoke.py đạt sau khi tạo lại riêng container web, DB và Redis healthy. Đăng nhập HTTP thực bằng vai trò Bếp đạt. Đã xem bản kết xuất Firefox của MH40 và điều hướng Bếp ở 390×844 và 1280×800. git diff --check đạt.

Bước tiếp theo khi Khánh giao P3 là §7, bắt đầu với phiếu đặt, kiểm tra trùng dưới hai giờ, check-in và quy tắc giữ bàn theo D1. TC14-2 cần chạy lại ở endpoint thu tiền thật. TC14-3 và TC14-4 chờ P4/P6.

### 09/12/2026 — Codex · main tại 41a3ab3 · P3 đạt tiêu chí kỹ thuật

- Đối chiếu báo cáo §2.3 (UC04/05/15–18), §3.4, hình 3.19–20, 3.25–26, bảng 3.24/3.26, 4.1–2/4.6 và kịch bản mục 9 kế hoạch nhóm. Áp dụng D1 của Khánh cho kết quả TC02-1/TC03-1. Chưa liên hệ TV1/TV2.
- Thêm forms, views, services ở apps/reservations và apps/orders, lệnh sync_reservations, bộ test P3, template MH01/02/10/11, static/availability.js và static/menu.js. Cập nhật điều hướng tài khoản, config/urls.py, compose.yaml, README và bảng truy vết. P3 dùng schema P2. Worker riêng quét lại ngay lúc khởi động và chờ 5 giây sau mỗi lượt. Đây là lựa chọn triển khai của Codex.
- showmigrations đã đánh dấu toàn bộ migration P2. Django check đạt, makemigrations --check --dry-run báo No changes detected. Bộ test cuối trên PostgreSQL chạy 26/26 đạt trong 17,421 giây (14 P3, 12 P2). Hai PID backend PostgreSQL độc lập, hai nhân viên và cùng B05 cho đúng một order mở. Ca lỗi giữa giao dịch hủy phiếu và gửi món xác nhận rollback. Chi tiết theo [ma trận P3](docs/traceability.md#kiem-thu-p3).
- BR03 đã kiểm tra bằng đồng hồ giả lập tại −31, −30, +14, +15 phút và ngay sau hạn. Khách đã trình diện khi bàn bận giữ nguyên thời điểm đến dù qua hạn. Đã thử chờ bàn cũ và đổi sang bàn trống. Trên DB test, dừng tiến trình worker, cho phiếu quá hạn rồi khởi động tiến trình mới đã trả đúng bàn Trống. Trên Compose, restart riêng reservations-clock và gọi sync_reservations thành công.
- Firefox headless trên web và DB test riêng đã chạy hai luồng từ đăng nhập qua MH11 đến dòng Chờ. Lượt ở B05 giả lập mất phản hồi sau commit, hai POST cách nhau khoảng 4 giây trả cùng kết quả, chỉ một dòng số lượng 2. Lượt khách vãng lai ở A01 cũng có đúng một dòng. Đã xem bản kết xuất MH01 (1280×800), MH02 (768×1024), MH10 theo vai trò (820×1180 và 390×844), MH11 (1024×768). Chưa thử tablet vật lý.
- Một lượt test trung gian bị ngắt khi restart web. Đã xác nhận DB test đó có 0 kết nối, chạy lại thành công và Django thu hồi DB test. Container thử trình duyệt dùng bind mount riêng nhãn SELinux `:Z` khiến web demo mất quyền đọc source. Đã tạo lại riêng web bằng `podman compose up -d --no-deps --force-recreate web`. Django check và smoke.py sau phục hồi đều đạt, gồm CSS, JS, PostgreSQL và Channels qua Redis. Worker dùng source trong image.
- Trước và sau phiên trên DB demo đều có p1_probe = 42, 5 nhân viên, 8 bàn, 5 món, 0 phiếu và 0 order. Không seed lại demo. Chưa stage, commit hay push. Hai PDF vẫn cục bộ, .env và .env.demo được Git bỏ qua.
- Bước tiếp theo của Khánh là nghiệm thu hai luồng theo README cùng TV1 (MH01–02 và trình diện khi bàn bận) và TV2 (MH10–11, mở đúng phiếu và gửi lại lượt). Chưa có kết quả nghiệm thu nhóm.

### 09/12/2026 — Codex · main · Rà soát cuối P3

Sửa MH02 ở apps/reservations/views.py và static/availability.js để bàn vừa đủ điều kiện xuất hiện lại sau khi đổi giờ trên form đã lọc. Bổ sung kiểm tra trong apps/reservations/tests.py cho mốc 120 phút. Kiểm tra JavaScript bằng Node xác nhận thêm lại bàn và khóa lựa chọn đã hết hiệu lực. Django check đạt, makemigrations --check --dry-run báo No changes detected, bộ test PostgreSQL P3/P2 đạt 26/26 trong 16,751 giây, smoke.py đạt. Khánh cho phép commit và push P3 lên main. TV1/TV2 còn nghiệm thu theo mục 7.

### 09/12/2026 — Codex · main tại 0c322da · P4 đạt tiêu chí kỹ thuật

- Đối chiếu báo cáo UC05/06/07/09/12/13/14, bảng 3.12–13, 3.18–19, nhật ký trang 147, hình 3.27–29, TC14-3, TC-TV3-01…16 và TC-NFR05. Kế hoạch nhóm mục 7, 9 và phân công TV3 mô tả luồng demo. Kế hoạch liệt kê miễn phí sau giao, báo cáo UC06 (4b) còn cho miễn phí khi Xong trước giao. Đã áp dụng D3 hiện có cho cả hai trường hợp và giữ dấu giao tương ứng.
- Thêm dịch vụ, forms, HTTP, WebSocket và test trong apps/kitchen, dịch vụ quyết định trong apps/approvals. Mở rộng UC05 trong apps/orders, config, static và templates cho MH10/11/20–22. Giao tác duyệt hủy ghi DUYET trên yêu cầu và HUY trên dòng theo trang 147. Dùng lại schema P2 và hàng đợi theo nhân viên/order bằng localStorage của P3. Hướng dẫn chạy và cấu hình in ở [README](README.md#chạy-demo-p4), dữ liệu JSON tại [ánh xạ](docs/data-model.md), ca kiểm tra tại [ma trận P4](docs/traceability.md#kiem-thu-p4).
- `podman compose exec -T web python manage.py check` đạt. `showmigrations` cho thấy các migration hiện có đã áp dụng. `makemigrations --check --dry-run` báo No changes detected. Lệnh `podman compose exec -T web python manage.py test` đạt 40/40 trong 35,612 giây trên PostgreSQL (14 P4, 14 P3, 12 P2). Đã kiểm tra hai kết nối tranh cùng mã, quản lý quyết định đồng thời, hoàn tất tranh với duyệt hủy, báo hết tranh với tách dòng. Gây lỗi khi lưu thao tác và khi ghi nhật ký để kiểm tra rollback.
- Firefox headless, ba hồ sơ riêng với Daphne, PostgreSQL và Redis. Giả lập mất phản hồi sau commit, chuyển riêng Firefox phục vụ sang ngoại tuyến 30 giây. Sau khi bật mạng, nhận kết quả bằng mã gửi cũ trong 32 ms ở lần đo này. DB thử có đúng 1 lượt. Quản lý từ chối lần đầu, duyệt hủy 1/3 ở yêu cầu sau. Bếp và phục vụ cùng hiển thị hai mã dòng với 1 phần Đã hủy và 2 phần Đã phục vụ. Phiếu dự phòng vẫn in nội dung ban đầu 3 phần. Có 2 yêu cầu và 2 quyết định.
- Kịch bản Firefox độc lập thứ hai đi qua báo hết, mở lại, đổi món Chờ, duyệt miễn phí trước giao và gửi làm lại. DB thử cuối có 4 lượt, bốn dòng lần lượt Hết món, Đã hủy, Miễn phí và Chờ. Đã xem kết xuất MH11/20/22 và kiểm tra chiều rộng giao diện tablet. Lỗi URL nút thao tác trên MH20 phát hiện ở lượt thử đầu đã được sửa và kiểm tra lại. Test phiếu dự phòng nhận được nội dung UTF-8 bằng hàng đợi IPP mô phỏng. Chưa thử máy in hoặc tablet vật lý.
- Đã restart riêng web để nạp bản P4. `python3 smoke.py` đạt với Bootstrap, PostgreSQL và Redis. DB demo trước/sau đều có p1_probe = 42, 5 nhân viên, 8 bàn, 5 món, 0 order, 0 phiếu đặt. DB kiểm thử được runner thu hồi. Không seed lại demo. Hai PDF ngoài Git, .env và .env.demo được bỏ qua. Chưa stage, commit hay push.
- Bước tiếp theo của Khánh là cùng TV3 nghiệm thu mảng bếp và duyệt theo README, đối chiếu kết quả với TC-TV3 và thử máy in bếp thực tế nếu có. TV1/TV2 còn nghiệm thu P3. Chưa liên hệ thành viên nhóm.

### 09/12/2026 — Codex · rà soát P4 trước khi đưa lên main

- Sửa UC05 ở apps/orders/services.py để từ chối lượt thay thế thiếu một trong hai mã thao tác và dòng gốc. Test hồi quy xác nhận không phát sinh lượt hoặc dòng món. Sửa static/board.js để khi mất phản hồi UC14, bếp đọc lại trạng thái bán, tránh gửi lại lệnh cũ sau khi đồng nghiệp vừa mở bán lại. Kiểm tra JavaScript bằng Node cho cả báo hết, mở lại và gửi lại UC13.
- Django check đạt, makemigrations --check --dry-run báo No changes detected. Bộ test PostgreSQL đạt 41/41 trong 178,844 giây, gồm 15 P4 và 26 hồi quy P2/P3. Smoke P1 đạt trước và sau bộ test. Các container đang dừng lúc bắt đầu đã được khởi động qua systemd người dùng để kiểm tra rồi dừng lại, giữ volume.
- Khánh cho phép commit và push riêng P4. P4 chờ TV3 nghiệm thu, P3 chờ TV1/TV2. P5 có thể bắt đầu theo phụ thuộc mục 2 và phạm vi mục 9.

### 09/12/2026 · Codex · P5 UC08

- Xuất phát từ main tại b6ca3e8. Đối chiếu UC08 trang 62–64, hình 3.13–14, 3.34–35, bảng 4.3 và mục E của kế hoạch nhóm. Áp dụng D3 cho trạng thái sau khi đóng nhóm và dùng hai fixture sức chứa riêng cho B07.
- Triển khai MH41/MH42 từ MH10. `apps/tables/` khóa các bàn rồi khóa các order theo PK, kiểm lại mã order đã chọn, ghi trạng thái, BR14 và lượt xác nhận trong cùng giao dịch. Dòng món giữ PK và lưu order nguồn khi gộp. Các yêu cầu duyệt và thao tác đổi/làm lại đi theo order chính. Phiếu bếp cũ giữ khóa gốc. Cập nhật views, routes, templates, [ánh xạ dữ liệu](docs/data-model.md), [truy vết](docs/traceability.md#kiem-thu-p5) và README.
- Đã áp dụng orders.0002 và tables.0002 vào volume hiện có. Django check đạt, makemigrations --check --dry-run báo No changes detected. Smoke P1 đạt trang sức khỏe, PostgreSQL, Channels qua Redis và hai file Bootstrap. Trước/sau có 5 nhân viên, 8 bàn, 0 order và p1_probe = 42. Không seed DB demo.
- Hai phiên Chrome độc lập trên DB PostgreSQL tạm, cùng vai trò phục vụ, kiểm tra chuyển/tranh đích, gửi lại nguyên POST, gộp và liên kết từ bàn phụ. Kiểm tra HTTP bằng web WSGI thử riêng, WebSocket nằm trong bộ hồi quy ASGI. Lần đầu chạy hồi quy song song với web tạm bị lỗi đọc source/static do mount SELinux :Z. Đã thu hồi DB thử trình duyệt, tạo lại riêng container web rồi chạy lại. Lần cuối `podman compose exec -T web python manage.py test` đạt 51/51 trong 197,197 giây (41 ca hồi quy và 10 ca P5). Ca tranh chấp PostgreSQL dùng hai nhân viên và hai kết nối thực. Đã dừng các container về trạng thái ban đầu, giữ volume. Kiểm tra diff và liên kết tài liệu đạt.
- P5 chờ Khánh nghiệm thu từ sơ đồ bàn. Sau P6, bao giao dịch thu/đóng của UC10/UC19 trong `closing_group`, chạy lại TC06-4 cả nhánh từ chối, gửi lại và UC11. P3 tiếp tục chờ TV1/TV2, P4 chờ TV3. Khánh đã cho phép commit và push riêng P5 lên main.

### 09/12/2026 · Codex · main tại 46a8e77 · P6, chưa commit

- Đọc hai PDF, đối chiếu bảng 1.21, ví dụ trang 22–23, MH30–34, bảng 4.4, quy trình E và kịch bản nhóm với D2–D4. Viết sáu test quyết định trước service. Triển khai trong apps/billing, apps/reports, MH10, seed_demo, config, templates và static. Cập nhật README, ánh xạ, ma trận và quy tắc bỏ qua nguồn cục bộ.
- UC10/19 dùng `closing_group` của P5 trong giao dịch đóng. TC06-4 bao gồm thu, từ chối và duyệt đóng R5/R6, gửi lại, dọn từng bàn qua UC11. Thử hai thu ngân tranh cùng order, rollback khi ghi nhật ký lỗi, hoàn lượt và thay hóa đơn sau khi mở lượt bàn mới. Đối chiếu ví dụ tính tay và ca MH34 trong [bảng truy vết](docs/traceability.md#kiem-thu-p6).
- Đã kiểm tra `migrate --plan`, áp dụng billing.0002 và reports.0002 trên volume hiện có. `showmigrations` xác nhận cả hai cùng orders.0002 và tables.0002. `check` đạt, `makemigrations --check --dry-run` báo No changes detected. Seed bổ sung KM10. Trước và sau đều có 5 tài khoản, 8 bàn, 5 món, 0 phiếu, 0 order và p1_probe = 42. Web đã nạp P6, smoke P1 đạt. Giữ các dịch vụ đang chạy như đầu phiên.
- Hai phiên Chrome trên ASGI và DB tạm kiểm tra cập nhật qua WebSocket, từ chối giảm, áp KM10, chia bốn, thu và trả thừa 66.818 đồng, in lại, duyệt hủy và chốt ca lệch 0. Lượt đầu tải lại thủ công trùng cập nhật tự động. Lượt cuối chờ thông tin mới trên màn hình và đọc lại biên bản khóa thành công. Đã xem PDF bản sao rộng khoảng 80 mm. DB thử trình duyệt của lượt cuối đã được thu hồi.
- Lượt hồi quy đầu bị ngắt khi restart web. Lượt đầy đủ dùng Django `python manage.py test` trong web đạt 67/67 trong 212,719 giây, gồm 51 ca P2–P5 và 16 ca P6. Sau bổ sung tổng hủy trên MH34, chạy riêng lại 16/16 ca P6 đạt trong 14,485 giây. Đã restart riêng web và chạy lại `python3 smoke.py` đạt. PostgreSQL đã thu hồi các DB test. `git diff --check`, kiểm tra liên kết tương đối, cú pháp hai file JS và Ruff trên module nghiệp vụ P6 đều đạt.
- Khánh chuyển [ba câu hỏi cho TV4](docs/traceability.md#kiem-thu-p6) khi phù hợp. Chờ xác nhận cách phân bổ lẻ, két ghi hoàn khác ca và phạm vi tích hợp TC10-2…3. Chưa liên hệ nhóm, stage, commit hoặc push. Chưa bắt đầu P7.

### 09/12/2026 · Codex · rà lại P6 trước khi đưa lên main

Khánh cho phép commit và push P6. Đã khởi động lại Compose để kiểm tra bản cuối sau thay đổi MH34. `podman compose exec -T web python manage.py test` đạt 67/67 trong 42,443 giây trên PostgreSQL, DB test được thu hồi. `makemigrations --check --dry-run`, smoke P1 và kiểm tra diff đã stage đều đạt. Hai PDF, môi trường riêng và công cụ cục bộ nằm ngoài commit. Bằng chứng Chrome và K80 dùng lượt đã ghi ở trên.

Có thể bắt đầu phần kỹ thuật P7 theo mục 11 từ checkout riêng. Ưu tiên chạy xuyên suốt năm vai trò, lập bảng kết quả thực tế và đo NFR trong môi trường cô lập. Cần source Prism mới nhất cho báo cáo, thiết bị và kỳ đo cho các chỉ tiêu tương ứng, cùng xác nhận của nhóm trước khi kết luận nghiệm thu.

### 09/12/2026 · Codex · P7 trên main tại dc98fba

- Git sạch khi bắt đầu. Kiểm kê Podman, migration demo và mốc p1_probe. Clone riêng tên project biap7zt, bind loopback 18770, tạo bí mật riêng, migrate, seed, chạy worker, check, makemigrations và test PostgreSQL. Smoke P1 đạt. Hồi quy 67/67 trong 45,994 giây, sau sửa cuối 67/67 trong 47,483 giây.
- Năm phiên Chrome chạy bảng 4.6 và mục 9. Chốt đúng 50.220 đồng, chênh lệch 0. Có bộ riêng cho từ chối, hủy và đóng không thu. Lưu [bằng chứng theo ca](docs/traceability.md#kiem-thu-p7), kết quả TC-NFR01…09, phục hồi logic và phục hồi bằng WAL. Sửa chiều cao nút ở templates/account.html, templates/billing_base.html và templates/receipt.html, đo lại trên Chrome. README, compose.yaml và smoke.py hỗ trợ cổng riêng. Không thay schema.
- Khánh xác nhận PDF 08/12 là bản mới nhất. ZIP 03/12 cũ hơn nội dung PDF, chưa có source khớp. Đã chuẩn bị ảnh và chú thích thật, nội dung 4.1–4.3, ma trận phụ lục A và câu hỏi cho nhóm trong docs/p7. PDF báo cáo chính thức chưa build. Không liên hệ thành viên.
- Bàn giao: giữ DB P7 để timer thử một lần chạy lúc 23:00 giờ Việt Nam ngày 09/12. Đối chiếu journal sau mốc này. Kiểm đủ kỳ uptime và lưu nhật ký, chạy lại trên LAN/tablet/K80, thử người mới và thiết bị lưu độc lập. Khi có source tương ứng, ghép và build theo gói báo cáo, gửi Khánh rà soát trước khi nhóm xác nhận. TV1–TV4 chưa nghiệm thu.


### 09/12/2026 · Codex · TC-NFR09, xác minh lượt 23:00

- Đọc `journalctl --user -u biap7zt-night.service` và đối chiếu thời điểm tạo file với TOC `pg_restore -l`. Timer chạy đúng 23:00. Service xác minh nền dừng vì mất trường thời điểm thực thi sau khi unit sao lưu kết thúc. Dùng mốc journal và đúng file lượt 23:00 để chạy lại.
- Tạo `p7_night_restore_230348` trong PostgreSQL P7. `pg_restore --single-transaction --exit-on-error` đạt. So từng dòng COPY ở bốn bảng, 3 hóa đơn, 18 chi tiết, 1 biên bản và 1 liên kết hủy đều khớp. Chênh lệch ca 0 đồng. Tạo DB, phục hồi và đối chiếu mất 1,054 giây. Truy vấn kiểm tra demo trả `p1_probe = 42`.
- Cập nhật [TC-NFR09](docs/p7/nghiem-thu.md) và [bằng chứng sao lưu](docs/p7/bang-chung/sao-luu-2300.txt). Kiểm tra tài liệu bằng `git diff --check`. Mốc một lần đã xác minh. Còn lịch hằng ngày và RPO trên thiết bị độc lập.

### 09/12/2026 · Codex · Sửa ba lỗi ưu tiên P1 sau review P7

- Theo [quyết định của Khánh](docs/decisions.md), sửa services của tables, billing và reports, cùng forms và views của billing. Thêm bốn ca vào tests của tables và billing. Xem [truy vết](docs/traceability.md#kiem-thu-p7).
- Dựng riêng project biafixiy6, cổng 18972, từ snapshot workspace gồm P7. Trước sửa, bốn ca mới đều tái hiện lỗi. Sau sửa, build lại web và worker, migrate DB sạch, seed giả. Trong web, lệnh python manage.py test apps.tables apps.billing đạt 30/30 trong 7,398 giây. Lệnh python manage.py test -v 2 đạt 71/71 trong 45,836 giây. Mốc 67/67 thuộc lượt trước.
- check, migrate --check, makemigrations --check --dry-run, smoke.py và git diff --check đạt. Chrome xác minh MH42, MH30 và MH34. Mã ứng dụng trong snapshot khớp workspace. Đã dừng riêng stack kiểm thử.
- Tiếp theo rà các lỗi P2 còn lại, ưu tiên giỏ bị khóa khi quay lại phục vụ và hạn phiên thu ngân. Nạp bản mới vào môi trường diễn tập trước khi nhóm chạy lại năm vai trò. Chờ nghiệm thu nhóm và các điều kiện thực địa ở mục 11.

### 09/12/2026 · Codex · Tinh chỉnh UI/UX P7

- Xác nhận skill `impeccable` 4.13.2 đã có cục bộ và chạy được `impeccable context`. Dựa trên giao diện hiện có để tinh chỉnh theo tông xanh và giữ Bootstrap cục bộ. Ưu tiên MH10 và MH11 cho thao tác trong ca.
- Thêm `static/service.css` và `templates/work_nav.html` cho giao diện chung. Chỉnh mẫu đăng nhập, sơ đồ bàn, thực đơn và lượt gọi, lịch đặt bàn, bảng bếp và khung thu ngân. `apps/orders/views.py` bổ sung mã trạng thái vào số đếm để hiển thị màu cùng nhãn. `apps/accounts/forms.py` sửa nhãn tiếng Việt. `static/menu.js` cập nhật hiển thị lượt đang gọi, định dạng tiền và giữ tiêu điểm khi sửa số lượng.
- Stack Podman riêng dùng dữ liệu giả. `python manage.py check`, `makemigrations --check --dry-run`, `python manage.py test` (71/71), `WEB_PORT=18974 python3 smoke.py`, `node --check static/menu.js` và `git diff --check` đạt. Chrome kiểm tra năm vai trò, lọc khu vực, mở bàn, lưu nháp và gửi một lượt, bếp nhận món và bắt đầu làm, cùng tiêu điểm lúc đăng nhập và sửa số lượng. Sơ đồ bàn kiểm ở 390, 768 và 1440 px. Màn gọi món kiểm ở 390 và 1440 px.
- Thay đổi ở workspace trên main, chưa commit. Lượt kiểm tra UI dùng Chrome giả lập kích thước màn hình. Khi nghiệm thu thực địa, thử lại trên tablet 8–11 inch và chụp ảnh mới cho các màn đã đổi nếu dùng trong báo cáo.

### 11/12/2026 10:30 · Claude Code · Giao diện canvas: CSS dùng chung và MH10, chưa commit

- Làm tiếp trên thay đổi chưa commit của Codex, không reset hay stash. Bản tham chiếu `.impeccable/reference/canvas/Main.dc.html`. Thứ tự tiếp theo: MH11, MH42, MH20, MH22, MH30, MH34, MH01, MH40.
- `static/service.css` viết lại phần đầu thành lớp token và thành phần dùng chung: than chì `#2F343D`, nền `#F3F4F6`, viền `#E4E6EA`, bo 4/6 px, nút và ô nhập 36 px (nút lớn 40 px), cụm tab 36/32 px, chip trạng thái bàn (Bảng 3.26) và món, panel, ghi chú, danh sách thao tác khóa kèm lý do. Biến cũ (`--green`, `--paper`…) trỏ sang token mới để các màn chưa chuyển vẫn chạy. Độ đậm tối đa 600.
- Font Be Vietnam Pro 400/500/600/700 tự lưu trong `static/fonts` (woff2 từ Fontsource, kèm OFL.txt), tách vietnamese, latin-ext, latin bằng `unicode-range`.
- Khung chung: `templates/service.html` thành rail 80 px + cột nội dung, khối `topbar` tùy chọn. `templates/work_nav.html` thành rail theo vai trò, avatar mở menu Đổi mật khẩu/Đăng xuất. Filter `initials` ở `apps/accounts/templatetags/work_ui.py`. Dưới 600 px rail thành thanh tab dưới đáy.
- MH10: `templates/floor.html` có top bar (cụm tab khu vực kèm số bàn, tìm bàn, trạng thái kết nối, giờ), dải mất kết nối. `templates/floor_grid.html` có chip lọc kiêm chú giải, lưới 4 cột (2 cột trên điện thoại), ô bàn theo trạng thái, huy hiệu chuông, panel bàn đang chọn tối đa 360 px với thông tin, nút thao tác và “Thao tác đang khóa (n)”. Chọn bàn, lọc, tìm chạy phía trình duyệt, giữ trong `?table=`/`?filter=`, lưới vẫn làm mới bằng `?fragment=1` và WebSocket. Giữ nguyên URL, tên trường `guests`, `ticket`, `reason`. `apps/orders/views.py` bổ sung order, số phút, bàn trong nhóm gộp, số bàn mỗi khu, `ready_tables` và `floor_locks()` (lý do khóa bằng lời, chỉ hiện cho phục vụ).
- Kiểm tra trong container web: `python manage.py check` đạt, `makemigrations --check --dry-run` báo No changes detected, `python manage.py test` 71/71 trong 43,285 giây, `git diff --check` đạt. Restart riêng web và `python3 smoke.py` đạt. DB demo không bị ghi.
- So canvas trên trình duyệt trong app ở 1280×800 và 390×844 bằng trang dựng từ dữ liệu giả trong bộ nhớ (`render_to_string`, không ghi DB) vì DB demo không có order. Ô bàn 198×124 px, panel 320 px, nút 36 px, top bar 64 px khớp số đo canvas. Đã thử chọn bàn, “Xem bàn chính”, lọc “Có món chờ giao” và vai trò lễ tân. Chưa đăng nhập thật trên stack để thử luồng ghi.
- Còn khác canvas: top bar chưa có ca làm việc; nút xác nhận giao món dẫn sang trang theo dõi món thay vì giao ngay và hoàn tác; panel chưa có tổng “Đã phục vụ” và tên món trong ghi chú; “Chuyển bàn” và “Gộp bàn” là hai nút vì hai URL riêng (MH42 sẽ gộp); khóa “Yêu cầu thanh toán” khi còn món đang làm chưa hiển thị trước, server vẫn kiểm tra. Nút 36 px theo canvas, thấp hơn mức 44 px trong PRODUCT.md. Trên điện thoại không còn menu tài khoản vì canvas ẩn avatar. Các màn khác đã nhận rail và token mới nhưng chưa chỉnh theo canvas, chưa kiểm tra trực quan.
- Bước tiếp theo: MH11 theo `.impeccable/reference/canvas/MH11.dc.html`, tái dùng `.topbar`, `.seg`, `.chip.mon-*`, `.panel`, `.locks`. Trước đó nên đăng nhập vai trò phục vụ trên stack demo để thử MH10 với dữ liệu thật.

### 11/12/2026 10:38 · Claude Code · MH41/42 Chuyển và gộp bàn theo canvas, chưa commit

- Phiên con, chạy song song với phiên MH11. Chỉ sửa `templates/table_change.html`, `apps/tables/views.py`, thêm `static/screens/mh42.css` và `static/screens/mh42.js`. Không đụng `service.css`, `service.html`, `work_nav.html`, `floor*.html`, `apps/orders`. Bản tham chiếu `.impeccable/reference/canvas/MH42.dc.html`.
- Hộp thoại `<dialog>` (JS nâng lên `showModal`, Esc về sơ đồ bàn) trên nền sơ đồ bàn làm mờ, nền dựng lại từ ô `.tile` và để `inert`. Tiêu đề, dòng order · khách · món, cụm tab `.seg` 36 px điều hướng giữa hai URL `table-move`/`table-merge` (bàn chính nhóm gộp thấy tab Chuyển bàn bị khóa kèm lý do), nút đóng 36 px. Nhóm chọn được: lưới 4 cột, viền `#2457D6`, đang chọn nền `#E3EAFC`, viền than chì 2 px, dấu tích. Nhóm không chọn được: nền `#EEF0F3`, khóa, lý do bằng lời từ `blocked_reason()`. Dòng tóm tắt, Hủy và “Gộp n bàn”/“Chuyển bàn”. Dưới 600 px: bảng trượt từ dưới lên, lưới 2 cột.
- Tranh chấp: khi POST bị từ chối, view giữ các bàn còn hợp lệ trong lựa chọn cũ, bỏ chọn bàn vừa đổi trạng thái, đưa bàn đó lên đầu nhóm không chọn được với “Vừa chuyển sang …” và hiện thông báo lỗi kèm “Đã bỏ chọn … ”. Giữ nguyên tên trường `snapshot`, `table`, khóa context `choices`/`enabled`/`snapshot`/`error`, quyền, khóa dữ liệu và `change_tables()`.
- Kiểm tra: `podman compose exec web python manage.py check` đạt, `git diff --check` đạt. Không chạy `manage.py test` theo phân công (phiên chính chạy toàn bộ). Stack demo đang dừng khi bắt đầu nên đã `podman compose up -d` qua `systemd-run --user --remain-after-exit`. Xem trên trình duyệt trong app ở 1280×800 và 390×844 bằng trang dựng qua `django.test.Client` trong giao dịch rollback (dữ liệu giả, DB demo vẫn 0 order): gộp, chuyển, chọn nhiều bàn, lỗi tranh chấp. Dialog 720 px cách đỉnh 56 px, tab 36/32 px, nút đóng 36 px, ô 76–79 px.
- Còn khác canvas: thông báo tranh chấp ghép câu lỗi của server với câu “Đã bỏ chọn …” thay vì một câu như canvas; nền sơ đồ không có huy hiệu, khách, phút và ô bàn chính tô xanh đậm; bàn đang giữ cho khách đặt ghi “Đang giữ cho khách đặt”, chưa có giờ hẹn; chuyển bàn không chọn sẵn bàn đích. Nên chuyển vào `service.css`: hộp thoại và lớp phủ (`.mh42`, `.mh42-scrim`, bảng trượt dưới 600 px), nút đóng vuông 36 px, thông báo lỗi có biểu tượng (`.mh42-alert`), ô lựa chọn hẹp có dấu tích và ô bị khóa kèm lý do (`.mh42-opt`, `.mh42-no`), khối tóm tắt (`.mh42-sum`). Bước tiếp theo: phiên chính chạy `python manage.py test` (đặc biệt `apps.tables`), thử POST thật trên stack với vai trò phục vụ.

### 11/12/2026 10:39 · Claude Code · MH11 Gọi món theo canvas, chưa commit

- Phiên con, chạy song song với phiên MH41/42. Chỉ sửa `templates/menu.html`, `static/menu.js`, hàm `menu()` trong `apps/orders/views.py` (thêm `vnd()`, `ORDERED_CHIPS`, `NOT_CHARGED`), thêm `static/screens/mh11.css`. Không đụng `floor()`, `floor_locks()`, `service.css`, `service.html`, `work_nav.html`. Bản tham chiếu `.impeccable/reference/canvas/MH11.dc.html`.
- Top bar: nút quay lại 36 px về `floor?table=…`, “B05 · Gọi món”, dòng order · khách · giờ mở, trạng thái kết nối và giờ. Trái: ô tìm tối đa 360 px, cụm tab danh mục `.seg` (role tab, phím mũi tên), lưới 4 cột thẻ món bấm cả thẻ để thêm, huy hiệu số lượng, viền than chì 2 px khi đã chọn; món hết có chip “Hết món” và “Gợi ý: …” cùng danh mục, vẫn theo dõi `#stock-state` sống. Phải (tối đa 360 px, dính khi cuộn): “Lượt mới” với giá từng dòng, nút −/+ 36 px (còn 1 phần thì − thành xóa), ô số lượng gõ được, nút “…” mở ghi chú và “Xóa món khỏi lượt”, tạm tính theo số phần, “Gửi bếp” 40 px; “Đã gọi · n lượt” thu gọn kèm chip trạng thái món, cập nhật theo bảng trực tiếp; “Yêu cầu thanh toán” (POST `billing-order … queue`) khóa kèm lý do khi còn lượt chưa gửi, bàn đã chờ thu hoặc chưa có món, server vẫn kiểm tra. Dưới 600 px: lưới 2 cột, cột “Lượt mới” xuống dưới, thêm thanh tắt “Lượt mới · n phần” dính đầu trang.
- Giữ nguyên URL, form `#batch` (`data-key`, `token`, `items`), `data-dish`/`data-category`/`data-name`/`data-price`, `#search`, `#cart`, `#total`, `#notice`, `#cart-count`, cơ chế lưu nháp, gửi lại và xung đột. Bảng trực tiếp `live_board.html` vẫn nằm dưới trang (mục “Giao, hủy hoặc đổi món đã gọi”) để giữ thao tác giao, hủy, đổi và phiếu bếp.
- Kiểm tra: `podman compose exec web python manage.py check` đạt, `node --check static/menu.js` đạt, `git diff --check` đạt. Không chạy `manage.py test` theo phân công. Xem trên trình duyệt trong app ở 1280×800 và 390×844 bằng trang dựng qua `django.test.Client` trong giao dịch rollback (order, 14 món và danh mục giả theo canvas; DB demo sau đó vẫn 0 order, 5 món). Đã thử thêm món, tăng/giảm/xóa, ghi chú, lọc tab, tìm, món hết không thêm được, khóa/mở nút thanh toán, mục “Đã gọi”. Chưa gửi bếp thật trên stack.
- Còn khác canvas: dòng phụ ghi “Order #19” thay vì “ORD-1024”; “Đã gọi · n lượt” đếm lượt chứ không đánh số lượt; giờ trong chip “Đã giao HH:MM” chỉ có khi tải trang (cập nhật trực tiếp chỉ ghi “Đã giao”); có thêm khối thao tác món đã gọi dưới trang và thanh tắt trên điện thoại. Nên chuyển vào `service.css`: `.seg-item` dạng `<button>` (hiện nút chung thêm viền và cao 36 px), nút biểu tượng 36 px (`.mh11-back`, `.st`), chip món cỡ nhỏ `.ord-chip`, dòng lý do khóa `.why`, kiểu nút khóa theo `aria-disabled`; đồng thời bỏ các lớp cũ `.menu-*`, `.dish-*`, `.cart-*`, `#cart-count` ở mục 7. Bước tiếp theo: phiên chính chạy `python manage.py test`, đăng nhập vai trò phục vụ trên stack để gửi một lượt thật.

### 11/12/2026 10:50 · Claude Code · MH20 Món cần làm và MH22 Duyệt yêu cầu về món theo canvas, chưa commit

- Phiên con. Chỉ sửa `templates/board.html`, `templates/board_rows.html` (bọc thêm nhánh), `board_context()` trong `apps/kitchen/views.py`, thêm `templates/board_kitchen.html`, `templates/board_approvals.html`, `static/screens/mh20.css`, `mh22.css`, `board-live.js`, `mh20.js`, `mh22.js`. Không đụng `service.css`, `service.html`, `work_nav.html`, `live_board.html`, `board.js`, `apps/orders`, `apps/tables`. Bản tham chiếu `.impeccable/reference/canvas/MH20.dc.html`, `MH22.dc.html`.
- `board_rows.html` dùng chung với “Theo dõi món” và MH11: nhánh phục vụ giữ nguyên từng dòng, chỉ bếp (không có `order_id`) chuyển sang `board_kitchen.html` và quản lý sang `board_approvals.html`. `board_context()` thêm `lanes`, `settled`, tham số lọc `sort=table` và `manager_context()` (yêu cầu chờ cũ nhất trước, hoạt động đã duyệt/từ chối và báo hết/thiếu trong ngày); khóa context cũ giữ nguyên.
- MH20: top bar có ba ô chọn Khu vực/Bàn/Thứ tự 36 px (đổi là lọc ngay, nút “Lọc danh sách” chỉ hiện khi không có JS), trạng thái kết nối lấy từ `#connection` của board.js, giờ. Kanban ba cột tối đa 340 px, nền `#E9EBEF`, chip đếm theo thang màu món; thẻ trắng viền `#DADDE2`, đệm 10/12, cách dòng 9 px, chữ 500, nút 400. “Bắt đầu làm”/“Hoàn tất” nút chính, “Báo hết món này” nút phụ mở khối lý do (POST `stock` choice=out) kèm “Báo quản lý” (action=shortage). Thông báo xin hủy/miễn phí nền `#FFF1E6`; cột Xong có chip “Chờ phục vụ mang ra”. Dưới bảng: “Tình trạng bán và mở bán lại” và “Đã giao, hủy hoặc hết món”. Dưới 720 px còn một cột với cụm tab chọn cột.
- MH22: cột trái thẻ yêu cầu (đệm 12/14) với chip loại, bàn · order, người gửi · thời gian chờ, món ×SL, chip trạng thái món, món đổi sang, lời nhắn. Ô “Lý do quyết định *” trống thì viền `#B91C1C`, hiện lỗi và khóa Từ chối/Duyệt bằng `aria-disabled` (chặn cả gửi bằng Enter và chuỗi toàn khoảng trắng); máy chủ vẫn kiểm tra lý do và ghi nhật ký BR14 như cũ. Cột phải “Hoạt động trong ca” tối đa 420 px.
- Giữ nguyên URL, tên trường (`expected`, `original`, `action`, `reason`, `choice`), `data-operation`, `data-line`, `data-state`, WebSocket và cơ chế làm mới. Số phút chờ tính ở trình duyệt để HTML fragment không đổi theo phút; `board-live.js` giữ mục `<details data-keep>` đang mở và ô đang nhập khi board.js dựng lại danh sách.
- Kiểm tra: `podman compose exec web python manage.py check` đạt, `git diff --check` đạt, `node --check` ba file JS đạt. Không chạy `manage.py test` theo phân công. Restart riêng web hai lần để WhiteNoise nhận file tĩnh mới. Dữ liệu giả dựng bằng service trong giao dịch rollback (2 order, 6 dòng, 2 yêu cầu chờ, 1 đã duyệt, 1 báo hết); trước/sau DB demo 0 order, 0 dòng. Xem `/kitchen/` và `/approvals/` thật ở 1280×800 và 390×844 trên trình duyệt trong app (HTML lấy bằng `django.test.Client`, bỏ board.js khi xem tĩnh): cột 340 px, ô chọn và nút 36 px, top bar 64 px, tab cột trên điện thoại, mở “Báo hết món này”, giữ khối mở và tiêu điểm sau khi thay fragment, khóa/mở nút duyệt theo lý do. “Theo dõi món”, fragment phục vụ và MH11 vẫn trả 200 với đủ dòng món. Chưa bấm thao tác thật qua WebSocket trên stack.
- Còn khác canvas: “Order #22” thay vì “ORD-1024”; top bar chưa có ca; thứ tự chỉ có “Gọi trước làm trước” và “Theo bàn”; “Báo hết món này” mở khối nhập lý do thay vì báo ngay vì máy chủ bắt buộc lý do; “Hoạt động trong ca” lấy theo ngày, chưa theo ca; thêm hai khối dưới bảng bếp để giữ báo hết/mở bán lại; bếp không còn danh sách “Theo dõi hủy, đổi và miễn phí” riêng (yêu cầu chờ hiện trên thẻ). Nên chuyển vào `service.css`: thông báo cam `.mh20-alert`, ô nhập lỗi và dòng lỗi `.mh22-error`, nút khóa theo `aria-disabled`, `.seg-item` dạng nút, ẩn `#connection` và đồng bộ `.net`/giờ (`board-live.js` cùng đoạn tương tự trong `menu.js`), bỏ kiểu cũ `#board …` ở mục 7. Bước tiếp theo: phiên chính chạy `python manage.py test` (đặc biệt `apps.kitchen`), thử bắt đầu/hoàn tất/báo hết và duyệt/từ chối thật trên stack với hai vai trò.

### 11/12/2026 16:28 · Claude Code · MH01 Lịch đặt bàn và MH40 Đăng nhập theo canvas, chưa commit

- Phiên con, chạy song song với phiên MH30/MH34. Chỉ sửa `templates/calendar.html`, `templates/account.html` (nhánh đăng nhập/đổi mật khẩu), hàm `calendar()` trong `apps/reservations/views.py`, `error_messages` của `LoginForm` trong `apps/accounts/forms.py`; thêm `templates/calendar_card.html`, `static/screens/mh01.css`, `static/screens/mh40.css`. Không đụng `service.css`, `service.html`, `work_nav.html`, `apps/billing`, `apps/orders`, `apps/tables`, `apps/kitchen`. Bản tham chiếu `.impeccable/reference/canvas/MH01.dc.html`, `MH40.dc.html`.
- MH01: top bar có bộ chọn ngày 36 px (nút ngày trước/sau là liên kết `?day=`, nhãn “Thứ Sáu, 27/11/2026” phủ ô `type=date` trong suốt, đổi ngày là gửi form), ô tìm “Tìm phiếu, tên, SĐT” (`q`, giữ `day`), nút “Đặt bàn mới”, trạng thái kết nối theo `navigator.onLine`, tên · vai trò, giờ. Lịch là lưới 15 phút (`schedule()`): cột tiêu đề 30 phút, bắt đầu từ mốc 30 phút trước phiếu sớm nhất, tối thiểu 7 cột; chỉ các bàn có phiếu trong ngày; khối phiếu dài 6 ô như canvas (chỉ để hiển thị, không phải `GAP` 2 giờ). Màu khối/chip theo trạng thái `.rs-*`, phiếu đang chọn viền than chì, chú giải dưới lịch. Cột phải tối đa 400 px: “Thứ … dd/mm · n phiếu”, nhóm Sắp đến / Đã đến / “Đã xử lý” (`<details>` có mũi tên, thẻ nền `#F7F8F9`, lý do hủy lấy từ `NhatKyKiemToan`, không đến ghi giờ trả bàn = giờ hẹn + `GRACE`). Chọn phiếu bằng `?ticket=` (mặc định phiếu sắp đến sớm nhất); thẻ chọn có Check-in, Sửa, Hủy (chữ `#B91C1C`) dẫn tới URL cũ `ticket-arrive`/`ticket-edit`/`ticket-cancel`; phiếu đã đến/đã xử lý có “Xem phiếu”. Khi tìm, cột phải thành “Kết quả cho “…” · n phiếu” trên mọi ngày kèm mã phiếu. Giữ nguyên URL, tham số `q`/`day`, quyền lễ tân.
- MH40: `account.html` (nhánh không có `actor`, dùng chung cho Đổi mật khẩu) thành thẻ 400 px giữa trang: logo “SV”, “Nhà hàng Sen Việt”, tiêu đề “Hệ thống quản lý phục vụ bàn”, ô 40 px, nút hiện/ẩn 36 px (`aria-pressed`, chỉ hiện khi có JS), dòng lỗi có biểu tượng `role=alert`, nút “Đăng nhập” 40 px, “Quên mật khẩu hoặc bị khóa? Liên hệ quản lý ca.”. Thông báo sai đổi thành “Sai tên đăng nhập hoặc mật khẩu. Sai 5 lần liên tiếp, tài khoản tạm khóa 15 phút.” đúng `Backend.authenticate()`; thông báo khóa (`lock_notice`) giữ nguyên. Giữ tên trường `username`/`password`, CSRF, `required`, khóa tài khoản.
- Kiểm tra: `podman compose exec web python manage.py check` đạt, `git diff --check` đạt. Không chạy `manage.py test` theo phân công. Stack đang dừng nên đã `podman compose up -d` qua `systemd-run --user --remain-after-exit --setenv=PATH=…`. MH40 xem trực tiếp tại `/login/` ở 1280×800 và 390×844, thử đăng nhập bằng tên không tồn tại (không ghi DB), bấm hiện/ẩn mật khẩu: thẻ 400 px, ô và nút 40 px, nút mắt 36 px. MH01 và thông báo khóa dựng bằng `django.test.Client` trong giao dịch rollback (6 phiếu giả theo canvas ngày 27/11/2026, một nhật ký hủy, một tài khoản tạm khóa), xem ở 1280×800 và 390×844: top bar 64 px, bộ chọn ngày/ô tìm/nút 36 px, chữ thẻ 500, nút 400, vị trí khối khớp canvas, thu gọn “Đã xử lý”, chế độ tìm; điện thoại không tràn ngang, lịch cuộn ngang. DB demo sau đó vẫn 0 phiếu.
- Còn khác canvas: top bar chưa có ca (chưa có khái niệm ca cho lễ tân); DB demo chỉ có vài bàn nên khi xem dữ liệu giả nhiều phiếu dồn chung một dòng bàn; ô lỗi đăng nhập chỉ tô đỏ ô mật khẩu như canvas; “Đổi mật khẩu” dùng cùng thẻ; `--error` trong `service.css` là `#B42318`, màn này dùng `#B91C1C` theo token đã chốt; logo đậm 600 thay vì 700. Nên chuyển vào `service.css`: màu trạng thái phiếu `.rs-*`, bộ chọn ngày `.mh01-day`, nhóm thu gọn có mũi tên `.mh01-done`, thẻ chọn được bằng liên kết phủ `.tk-link`, ô mật khẩu có nút hiện/ẩn `.mh40-pass`, dòng lỗi có biểu tượng `.mh40-alert`, đồng thời bỏ `.account-*`, `.schedule-table`, `.booking`, `.calendar-search` cũ. Bước tiếp theo: phiên chính chạy `python manage.py test` (đặc biệt `apps.accounts`, `apps.reservations`), đăng nhập vai trò lễ tân trên stack để check-in/hủy một phiếu thật; có thể chỉnh `ticket.html`/`ticket_detail.html` theo cùng phong cách.

### 11/12/2026 16:35 · Claude Code · MH30 Thanh toán và MH34 Đối soát và chốt ca theo canvas, chưa commit

- Phiên con, chạy song song với phiên MH01/MH40. Chỉ sửa `templates/billing_base.html`, `billing_desk.html`, `bill.html`, `shift.html`, `apps/billing/views.py`, `static/billing-live.js` và hai assert hiển thị tiền trong `apps/billing/tests.py`; thêm `templates/billing_queue.html`, `billing_queue_card.html`, `shift_diff.html`, filter `vnd` ở `apps/billing/templatetags/billing_ui.py`, `static/screens/mh30.css`, `mh34.css`, `mh30.js`, `mh34.js`, `billing-ui.js`. Không đụng `service.css`, `service.html`, `work_nav.html`, `bill_rows.html`, `receipt.html`, `revenue.html`, `billing.js` (không còn được nạp) và các app khác. Bản tham chiếu `.impeccable/reference/canvas/MH30.dc.html`, `MH34.dc.html`.
- Khung chung: `billing_base.html` thêm top bar (tiêu đề, trạng thái kết nối, người dùng, giờ) và dải mất kết nối; MH30/MH34 dùng `main` `.bl-main`, các trang khác (doanh thu, lỗi) giữ `.work-main`. `billing-ui.js`: đồng hồ, trạng thái mạng, ô tiền `[data-money]` hiển thị 1.033.182 và gửi lên 1033182. `billing-live.js` giữ query `?order=` khi tải lại và bật dải mất kết nối khi WebSocket đóng.
- MH30: `queue_orders()` trong view dựng cột “Chờ thanh toán · n” (thẻ trắng, chip “Chờ thu” `#CC5F27`, thẻ đang chọn viền than chì 2 px, chip xám kèm lý do khi có yêu cầu chờ duyệt, còn món chưa phục vụ hoặc không có món). Bấm thẻ: có tạm tính thì mở hóa đơn, đủ điều kiện thì POST `draft`, còn lại mở `/billing/?order=` để xem món và lý do khóa. Cột giữa: bảng món đã phục vụ, tiền món, phí phục vụ, khuyến mãi xanh `#15803D`, VAT, tổng 28 px; dòng khuyến mãi “Nhập mã/Đổi mã” (mở form giảm giá hoặc “Bỏ mức giảm” vì máy chủ không cộng dồn), “Chia đều”/“Theo món” mở form chia, kết quả chia thành các ô phần; ô “Xuất hóa đơn điện tử” bật các ô doanh nghiệp gắn `form="payment"`. Cột phải: cụm tab radio Tiền mặt/VietQR/Kết hợp (giữ `name=method`), ô “Tiền mặt khách đưa” chữ “đ” cố định mép phải, VietQR thật từ `bill-qr` kèm “tài khoản demo” và nội dung chuyển khoản, dòng “Đã đủ số tiền”/“Còn thiếu”/“trả lại khách”, nút “Thu <tổng> đ” 40 px, “In phiếu tạm tính”. Khóa nút thu kèm lý do khi còn món hoặc yêu cầu chờ duyệt. Hóa đơn đã thu/đã hủy hiện thông tin thu, hủy hoặc chứng từ thay thế như cũ. Bàn của thu ngân (`/billing/`) cùng bố cục, cột phải “Xử lý bàn”; dưới là “Yêu cầu và kết quả duyệt” và “Lịch sử hóa đơn”. Quản lý thấy doanh thu, “Duyệt thanh toán” và lịch sử.
- MH34: top bar hai dòng (thu ngân · ngày · giờ ca), dải 4 ô số liệu (“Hủy sau khi thu” đỏ kèm dòng phụ), panel “Đối soát két tiền mặt” với thu ngân (quản lý chọn trong danh sách, thu ngân bị ép về chính mình như máy chủ), giờ ca, quỹ đầu ca, tiền mặt thu, cần có, ô “Thực đếm” 40 px, chip chênh lệch tính lại ngay khi nhập; khớp két thì ẩn ô giải trình, lệch thì hiện và chặn chốt ca khi trống, máy chủ vẫn kiểm tra. Cột phải “Sẵn sàng chốt ca” (bàn chờ thu, yêu cầu chờ duyệt, két), “Tính lại đối soát”, “Quản lý xác nhận chốt ca” (thu ngân thấy nút khóa kèm lý do), “In biên bản” (khóa tới khi chốt). Biên bản đã chốt chỉ đọc, có “Đối soát ca mới”. View: khi chốt ca bị từ chối vẫn hiện số liệu tạm; đếm hóa đơn có giảm giá trong ca. Dưới 720 px dải số liệu thành 2×2, dưới 600 px các cột xếp dọc.
- Giữ nguyên URL, tên trường (`method`, `cash`, `transfer`, `expected`, `ma_so_thue`…, `code`, `amount`, `reason`, `count`, `group_*`, `cashier`, `start`, `end`, `opening`, `counted`, `note`, `action`), `#payment`, `data-blocked`, `data-total`, `data-qr`, `#live-state`, quyền, khóa dữ liệu và chống thu hai lần trong `services.pay`. Test `test_tc09_5…` từng kiểm chuỗi số thô “Tổng hủy 1033182 đ”, “Cần có 16650000 đ”; đã đổi sang số có dấu chấm và `data-expected="16650000"`.
- Kiểm tra: `podman compose exec web python manage.py check` đạt, `git diff --check` đạt, `node --check` các JS đạt. Không chạy `manage.py test` theo phân công. Restart riêng `web` hai lần để WhiteNoise nhận file tĩnh mới và kích thước file đã sửa. Dữ liệu giả dựng bằng service trong giao dịch rollback (4 bàn chờ thu, giảm giá chờ duyệt, món đang làm, thu kết hợp, hủy hóa đơn đã thu, chốt ca lệch két); trước/sau DB demo 0 order, 0 hóa đơn. Xem HTML lấy bằng `django.test.Client` ở 1280×800 và 390×844 trên trình duyệt trong app: chọn Kết hợp và nhập 500.000 ra QR phần chuyển khoản, nút thu 40 px, tab 36/32 px, chia đều 4 phần, khóa thu khi chờ duyệt; MH34 đổi “Thực đếm” cho chip chuyển khớp/lệch và ẩn/hiện giải trình. Đã thử POST chốt ca lệch két thiếu giải trình (200, có thông báo, không tạo biên bản). Chưa đăng nhập thật trên stack để thu tiền qua trình duyệt.
- Còn khác canvas: top bar chưa có ca; không có mục “Lịch sử” trên rail (rail thuộc `work_nav.html`), lịch sử hóa đơn nằm dưới màn bàn; mã hóa đơn hiện “HĐ #5” thay vì “HĐ 20261115-0042”; dòng khuyến mãi ghi tên chương trình thay vì “giảm 10% tiền món”; máy chủ không có mã PIN nên ghi chú dưới nút chốt ca nói xác nhận bằng tài khoản quản lý; “Sẵn sàng chốt ca” chỉ là nhắc, máy chủ không chặn chốt khi còn bàn chờ thu. Nên chuyển vào `service.css`: `.bl-main`, ô tiền `.money` (chữ “đ” cố định), form gọn `.mh30-form`, dòng lý do khóa `.mh30-why`/`.mh34-why`, cụm tab dạng radio `.mh30-methods`, chip chênh lệch, `billing-ui.js` (đồng hồ, mạng, định dạng tiền) dùng chung với `menu.js`/`board-live.js`, và bỏ khối `.billing .work-main` ở mục 7 khi doanh thu chuyển sang canvas. Bước tiếp theo: phiên chính chạy `python manage.py test` (đặc biệt `apps.billing`), đăng nhập thu ngân và quản lý trên stack để thu một bàn thật và chốt ca.

### 11/12/2026 16:41 · Claude Code · Gom thành phần giao diện lặp vào service.css, chưa commit

- Phiên chính, sau khi các phiên MH10, MH11, MH41/42, MH20/22, MH30/34, MH01/40 đã xong. Gom các khối đánh dấu “[chung]” trong `static/screens/*.css` vào mục 5b mới của `static/service.css`: `.screen` (khung đệm 16/24 px), `.icon-btn` và `.icon-btn.plain` (nút vuông 36 px), `button.seg-item`, nút khóa theo `aria-disabled` kèm `.lock-icon`, dòng lý do `.why`, thông báo `.note-error`/`.note-warn`, ô lỗi `[aria-invalid]` và `.field-error`, `.chip-sm` (3/8 px, 13 px, đậm 500), `.empty`, `.card-link`, nhóm thu gọn `.fold`, form gọn `.form-row`, ô tiền `.money`, màu phiếu đặt `.rs-*`. Token mới: `--error` đổi sang `#B91C1C` theo canvas, thêm `--error-ink`, `--error-line`, `--warn-soft`, `--warn-ink`, `--ok`, `--card-line`, `--row-line`.
- Template đổi tên lớp theo thành phần chung: `menu.html`, `table_change.html`, `board.html`, `board_kitchen.html`, `board_approvals.html`, `billing_desk.html`, `bill.html`, `shift.html`, `billing_queue_card.html`, `calendar.html`, `calendar_card.html`, `account.html` (ví dụ `.mh11-back`/`.mh42-close` → `.icon-btn`, `.mh30-form` → `.form-row`, `.mh30-why`/`.q-why` → `.why`, `.mh22-error`/`.mh40-err`/`.mh34-err` → `.field-error`, `.mh01-done` → `.fold`, `.tk-link` → `.card-link`). Giữ các lớp mà JS đang tìm (`.mh22-error`, `.ord-chip`, `.st`, `.mh40-eye`). File CSS từng màn chỉ còn phần riêng.
- JS: thêm `static/topbar.js` (nạp trong `<head>` của `service.html`) giữ đồng hồ `[data-clock]` và trạng thái mạng `[data-net]`, có `topbar.setNet(online, nhãn)` cho màn tự biết kết nối. Bỏ phần đồng hồ/mạng trùng trong `floor.html`, `calendar.html`, `menu.js`, `billing-ui.js`, `board-live.js`; `billing-live.js` gọi `topbar.setNet`.
- Dọn mục 7: bỏ các lớp cũ không còn template nào dùng (`.account-*`, `.menu-*`, `.dish-*`, `.cart-*`, `#cart-count`, `.schedule-table`, `.booking`, `.DA_*`, `.filter-*`, `.calendar-search`, khối panel trùng). Giữ `#board …`, `.cards`, `.empty-state`, `.billing .work-main` vì các màn cũ (theo dõi món, doanh thu, hóa đơn in) còn dùng.
- Kiểm tra: restart `web`, `podman compose exec web python manage.py check` đạt, `manage.py test --noinput` 71/71 đạt (50,2 giây), `git diff --check` đạt, `node --check` các JS đạt. Dựng HTML thật theo từng vai trò bằng `django.test.Client` (không ghi DB) cho `/tables/`, `/kitchen/`, `/approvals/`, `/billing/`, `/billing/shifts/`, `/reservations/`, `/login/`, chụp ở 1280×800 và 390×844: top bar, rail, cụm tab, nút 36 px, ô lỗi và nút mắt hiển thị đúng. DB demo không có order nên chưa xem lại MH11, MH42 và hóa đơn với dữ liệu.
- Bước tiếp theo: đăng nhập từng vai trò trên stack demo để chạy luồng thật; vẽ canvas cho MH02, MH06, MH21, MH31, MH32, MH33; MH03–MH05 chưa có chức năng (UC26–UC28), cần nhóm quyết định phạm vi.

### 11/12/2026 17:25 · Claude Code · Canvas các màn còn lại, chưa commit

- Chỉ vẽ canvas, không sửa code Django. Canvas [Xem trước giao diện Phục vụ bàn](https://claude.ai/artifact/9pdGZSMTkHY2cksnxMvfG1) có thêm page "Màn bổ sung". 9 artboard cũ chuyển sang page "Đã chốt" và giữ nguyên vị trí. Bản đăng `1796984604-3e2b`, dùng `publish_files` chế độ patch trên `1796963533-ee02`, không có xung đột.
- Artboard mới, xếp thành 3 hàng: MH02 Phiếu đặt bàn (có công tắc Phiếu mới/Sửa phiếu trong Tweaks, chọn bàn được), MH21 Hủy hoặc đổi món (hộp thoại trên nền MH11, chuyển được Hủy/Đổi), MH31 Chia hóa đơn (theo món có ô chọn số lượng từng dòng, đúng TC07-1 626.886 + 406.296 đ; chia đều đúng TC07-2 3 × 258.295 + 258.297 đ; khóa "Xác nhận tách" khi còn món chưa phân bổ như TC07-3), MH32 Hóa đơn in K80 (bản gốc và bản sao, VietQR minh họa), MH33 Duyệt giảm giá và hủy hóa đơn (Tweaks `thieuLyDo` hiện lỗi thiếu lý do), MH06 Thống kê doanh thu, MH03 Thực đơn, MH04 Bàn và khu vực, MH05 Nhân viên. Sticky note cạnh MH03–MH05 ghi các trường, thao tác và câu hỏi để nhóm chốt phạm vi.
- Giả định Khánh duyệt ngày 11/12 theo đề xuất mặc định: rail quản lý thêm "Doanh thu" và "Quản trị" (Quản trị có cụm tab Thực đơn / Bàn và khu vực / Nhân viên). Chia theo món tách được số lượng trong một dòng. Thu ngân thống nhất là Phạm Thu Hà · `tn_thuha`, vì Hình 3.23 ghi "Trần Thu Hà" còn Hình 3.31 ghi "Phạm Thu Hà". MH21 chỉ hủy cả dòng. Bỏ mã CT-005 khỏi giao diện.
- Dữ liệu giả lấy từ báo cáo và canvas: phiếu ngày 27/11 theo MH01 (B01 Trần Thị B 20:00, B02 Anh Nam 19:45, B12 Chị Lan 19:30, B09 Nguyễn Văn A 19:00), hóa đơn B05 1.033.182 đ, đề nghị giảm giá B12 820.000 → 797.040 đ, doanh thu 14–16/11 là 10/14/12 triệu. Tên đăng nhập `lt_maichi`, `ql_quanghuy` và số điện thoại là dữ liệu giả mới.
- Kiểm tra: dựng cục bộ bằng `.impeccable/reference/canvas/support.js`, chụp từng màn ở 1280×800. Chụp ở 390×844 bằng trang nhúng iframe: rail chuyển thành thanh tab dưới đáy, hộp thoại chiếm toàn màn hình, bảng rộng của MH03/MH05 cuộn ngang trong khung riêng. Đã bấm thử phần tương tác của MH31. Chưa xem trên trình chỉnh canvas thật.
- Bản sao: `.impeccable/reference/canvas/MH02, MH03, MH04, MH05, MH06, MH21, MH31, MH32, MH33.dc.html`.
- Bước tiếp theo: Khánh duyệt hoặc góp ý từng artboard trên canvas. Nhóm trả lời câu hỏi trong sticky note MH03–MH05. Sau đó chuyển MH02, MH06, MH21, MH32, MH33 vào `templates/ticket.html`, `revenue.html`, `menu.html`, `receipt.html`, `billing_desk.html`. MH31 cần thêm service tách hóa đơn (BR07) vì Django chưa có.

### 11/12/2026 · Claude Code · Chuyển MH02, MH21, MH31, MH32, MH33 vào Django, chưa commit

- Khánh duyệt canvas và chia việc cho 2 phiên Sonnet chạy song song, dùng chung thư mục và chia theo file. Phiên A làm MH02 và MH21. Phiên B làm MH31, MH32 và MH33. Phần quản lý (MH03–MH06, mục Doanh thu và Quản trị trên rail) hoãn lại, chờ Khánh xem lại.
- **MH02:** `templates/ticket.html` và `ticket_detail.html`, `apps/reservations/views.py`, `static/availability.js`, file mới `static/screens/mh02.css`.
  - Form 2 cột, ngày và giờ tách làm hai ô rồi ghép lại vào `ngay_gio_den`.
  - Lưới radio `ma_ban` kèm lý do khóa lấy từ `services.conflicts`.
  - Chế độ sửa phiếu có nút "Hủy phiếu". Khi không có JS, nút "Xem bàn trống" vẫn dựng lại panel.
- **MH21:** `templates/menu.html`, `apps/orders/views.py`, `static/menu.js`, file mới `static/screens/mh21.css/js`.
  - Hộp thoại hủy hoặc đổi món, chỉ hủy cả dòng.
  - Khi không có JS, `?line=<pk>` mở sẵn hộp thoại và dùng chung `kitchen.services.operate`.
  - Chưa có ô số lượng món thay thế, vì backend luôn đặt số lượng thay thế bằng số lượng hủy.
- **MH31:** `apps/billing/services.py` thêm `allocate()` và `split_items()` dùng Decimal ROUND_HALF_UP, phần cuối nhận phần dư.
  - Hộp thoại Chia đều (2–10 người) và Theo món (tách được số lượng trong một dòng).
  - Theo quyết định D2, chỉ chia phần hiển thị và vẫn thu một lần, nút ghi "Áp dụng cách chia". Kết quả chia mất khi trang tải lại.
- **MH32:** `templates/receipt.html`. Tờ K80 302 px kèm VietQR thật từ `bill-qr`. Thêm `?print=1` để in lại bản sao.
  - Dòng hóa đơn điện tử ghi là bản demo kèm link XML, vì hệ thống chưa gửi email thật.
- **MH33:** `templates/billing_desk.html`, thêm `reason_source=request` vào view `decision` (chỉ dùng khi duyệt giảm giá).
  - Hiện là panel trong trang thanh toán của quản lý, chưa phải hộp thoại như canvas.
  - Lý do hủy hóa đơn bắt buộc, nút hủy màu `#B91C1C`.
- **Kiểm tra:** restart `web`. `manage.py check` đạt, `makemigrations --check --dry-run` không có thay đổi, `manage.py test --noinput` 71/71 đạt (49,7 giây), `git diff --check` đạt. Đã phục vụ đủ 9 file tĩnh mới. Hai phiên đã dựng HTML bằng `django.test.Client` theo vai trò và chụp ở 1280×800 và 390×844. Chưa có test mới cho `split_items`, `allocate` và `reason_source`.
- **Bước tiếp theo:**
  - Khánh xem MH33 dạng panel hay cần hộp thoại.
  - Thêm test cho các ca TC07-1…3 qua `split_items` và cho đường duyệt `reason_source`.
  - Quyết định phạm vi phiên C (MH06, MH03–MH05 và rail quản lý).

### 11/12/2026 · Claude Code · Phiên C: MH06 doanh thu, MH03–MH05 quản trị và rail quản lý, chưa commit

- Khánh chốt ngày 11/12, các quyết định đã ghi vào `docs/decisions.md`:
  - Cho đổi tên đăng nhập sau khi tạo. Quản lý đặt lại mật khẩu bằng mật khẩu tạm.
  - Danh mục có thứ tự hiển thị. Cho sửa giá khi món đang trong order mở; giá mới chỉ áp cho lượt gọi sau.
  - Vị trí bàn lưu theo lưới hàng/cột. Ngừng sử dụng bàn bằng cột `dang_su_dung`, khóa khi bàn có khách hoặc chờ thanh toán, có phiếu đặt từ hiện tại trở đi, hoặc thuộc nhóm gộp.
- **Migration:** `apps/tables/migrations/0003_ban_dang_su_dung.py` thêm `ban.dang_su_dung` (mặc định True) và ràng buộc `ban_unique_o` (khu, cột, hàng). Đã `migrate` lên DB demo.
- **Rail quản lý:** thêm Doanh thu và Quản trị. Ba màn quản trị dùng chung `templates/admin_base.html`, có cụm tab Thực đơn / Bàn và khu vực / Nhân viên.
- **MH06:** `templates/revenue.html`, `static/screens/mh06.css`. Biểu đồ cột làm bằng HTML/CSS, trục chia theo dữ liệu thật, giữ form lọc `start`/`end`.
- **MH03:** `apps/menu/{forms,services,views,tests}.py`, `templates/admin_menu.html`. Thứ tự danh mục đổi bằng nút lên/xuống. Thêm, sửa, ngừng bán và bán lại món. Xóa bị khóa khi món đã từng được gọi. Báo lỗi khi trùng tên món trong cùng danh mục.
- **MH04:** `apps/tables/{forms,services,views,tests}.py`, `templates/admin_tables.html`.
  - Kéo thả dùng pointer events, kèm fallback ô Hàng/Cột.
  - Bàn ngừng dùng bị loại khỏi sơ đồ phục vụ, đặt bàn, chuyển và gộp bàn.
- **MH05:** `apps/accounts/{forms,services,views,tests}.py`, `templates/admin_staff.html`.
  - Đổi tên đăng nhập, không phân biệt hoa thường khi kiểm tra trùng.
  - Khóa và mở khóa tài khoản; quản lý không tự khóa chính mình. Đặt lại mật khẩu tạm.
  - Mọi thao tác ghi vào `NhatKyKiemToan`.
- **Kiểm tra:** restart `web`. `makemigrations --check --dry-run` không có thay đổi, `manage.py test --noinput` 94/94 đạt (71 ca cũ và 23 ca mới, 56,8 giây), `git diff --check` đạt. Phiên C đã dựng thử giao diện ở 1280×800 và 390×844.
- **Cần Khánh xác nhận:** phiên C khóa thêm thao tác ngừng sử dụng khi bàn đang Đã đặt, theo UC27 nhánh 2a.
- **Khoảng hở còn lại:** `orders/services.open_table` chưa kiểm tra lại `dang_su_dung` sau khi khóa dòng. `kitchen/views.py` vẫn liệt kê bàn ngừng dùng trong bộ lọc.
- **Bước tiếp theo:** vá hai khoảng hở trên kèm test. Thêm test cho chia hóa đơn TC07-1…3 và `reason_source`. Sau đó commit theo từng luồng khi Khánh đồng ý.

### 11/12/2026 · Claude Code · Vá khoảng hở bàn ngừng dùng và thêm test chia hóa đơn, chưa commit

- Phiên C làm theo yêu cầu của Khánh:
  - `apps/orders/services.py`: `open_table` kiểm tra lại `dang_su_dung` sau `select_for_update`.
  - `apps/kitchen/views.py`: thêm `filter_tables()`, ẩn bàn ngừng dùng trừ khi bàn còn món Chờ hoặc Đang làm.
- Test mới (8 ca):
  - `apps/orders/tests.py` (file mới): `OpenInactiveTable`.
  - `apps/kitchen/tests.py`: `KitchenTableFilter`.
  - `apps/billing/tests.py`: lớp `SplitBill` gồm TC10-1 fixture, TC07-1, TC07-2, TC07-3, `allocate` ROUND_HALF_UP (12,49 → 12, 12,50 → 13), `reason_source` chỉ dùng cho giảm giá.
- Kiểm tra lại ở phiên chính: `makemigrations --check --dry-run` không có thay đổi, `manage.py test --noinput` 102/102 đạt (60,9 giây), `git diff --check` đạt.
- Khánh xác nhận giữ khóa ngừng sử dụng khi bàn Đã đặt, đã cập nhật `docs/decisions.md`. Bước tiếp theo: commit theo từng luồng (giao diện canvas, MH02/MH21, thanh toán MH31–MH33, quản trị MH03–MH06 kèm migration `tables.0003`).

### 11/12/2026 · Codex · Chạy kịch bản P7 bằng năm phiên Chrome

- Kiểm tra commit 3271a9f trên clone riêng, project Compose p7browser11. Chạy migrate, seed_demo, rồi dùng Chrome headless và Playwright thao tác qua giao diện năm vai trò. Đã dừng riêng stack thử sau khi chốt ca.
- Đặt và check-in A01, mở order, gọi hai món, chặn thanh toán sớm theo BR13, báo hết, từ chối rồi duyệt hủy món đang làm, giao món khác. UI loại A02 đang có khách khỏi danh sách đích. Chuyển A01 sang A03, gộp A02 vào A03, xác minh liên kết bàn chính.
- Chia đều 39.690 đồng thành 9.922 × 3 + 9.924. Duyệt giảm 5.000 đồng, thu 34.290 đồng bằng hai phương thức, mở bản in K80 và in lại có nhãn Bản sao. Duyệt đóng order rỗng B01. Hủy riêng HĐ #2 trị giá 11.340 đồng, mở được chứng từ thay thế #3. Cuối lượt 8 bàn Trống, doanh thu 34.290 đồng. Biên bản #1 đã khóa, két 2.020.000 đồng, chênh lệch 0 đồng.
- Điểm cần đồng bộ tài liệu: README phần P4 vẫn mô tả hủy 1/3 trong khi MH21 theo canvas đã duyệt chỉ hủy cả dòng. MH33 hướng dẫn thu ngân lập hóa đơn thay thế, nhưng chưa chỉ rõ thao tác **Mở chứng từ thay thế** trên hóa đơn đã hủy. Bước tiếp theo là thống nhất câu hướng dẫn demo. Chỉ kiểm bản in trên trình duyệt, chưa kiểm K80 vật lý.

### 11/12/2026 · Codex · Hoàn thiện hướng dẫn bàn giao demo

- Viết lại README theo trình tự cài mới, đăng nhập năm vai trò, chạy P7, kiểm tra và phục hồi. Cập nhật MH21 hủy cả dòng và câu hướng dẫn MH33 trong templates/billing_desk.html theo kết quả chạy trình duyệt ở bản ghi trước.
- Kiểm tra cú pháp Bash, đích liên kết nội bộ và git diff --check. Thay đổi chỉ gồm tài liệu và câu chữ trên giao diện.

### 11/12/2026 · Codex · Kiểm chứng cài mới theo README

- Clone riêng với bản README và template MH33 hiện tại, project Compose riêng, cổng 18843, file môi trường và volume mới. Chạy nguyên hai khối lệnh cài đặt và kiểm tra trong README. Build dùng cache image trên máy. Migration, seed, smoke, check và kiểm tra migration đều đạt. Năm tài khoản đăng nhập HTTP đúng vai trò. Bộ test PostgreSQL đạt 102/102 trong 55,396 giây.
- Thử khối lệnh sao lưu/phục hồi trên dữ liệu vừa seed, chưa có hóa đơn hoặc biên bản. Sau stop và up -d, yêu cầu HTTP đầu tiên bị ngắt trong lúc web khởi động. Thử lại smoke và năm tài khoản đều đạt, đã dừng stack thử. README bổ sung cách xác minh web sẵn sàng và đưa lựa chọn cổng lên trước lệnh cài đặt. Bước tiếp theo là nghiệm thu nhóm theo P7.

- Rà soát trước commit: đối chiếu hàm `replace` trong `apps/billing/services.py`. Hệ thống tạo bản tạm tính khi thu ngân chọn **Mở chứng từ thay thế** lần đầu sau khi duyệt hủy. Các lần sau mở lại cùng chứng từ. Đã chỉnh README và MH33 cho đúng thời điểm tạo.

### 11/12/2026 · Codex · Bổ sung ca phục vụ mẫu

- [x] Thêm tùy chọn `--scenario` vào seed_demo, tạo dữ liệu trong apps/accounts/demo_scenario.py và cập nhật README.
- Đã nạp trên stack demo bằng `python manage.py seed_demo --scenario`. Chạy lại giữ nguyên số order, dòng món, hóa đơn, biên bản, phiếu đặt và yêu cầu duyệt. Truy vấn PostgreSQL xác nhận D01–D03 đang mở, D04 đã thu 453.600 đồng và D05 bỏ về. Django check và git diff --check đạt.
- Nhóm có thể đăng nhập năm vai trò theo README để nghiệm thu giao diện với ca mẫu.

### 11/12/2026 · Codex · Kiểm tra ca mở rộng trên clone

- [x] Bổ sung D08–D22 trong apps/accounts/demo_scenario.py, hướng dẫn kiểm từng vai trò và cách tách hai checkout trong README.
- Trên project biahoi_clone cổng 18770, chạy seed_demo --scenario hai lần và smoke.py đạt. Đăng nhập HTTP năm vai trò bằng tài khoản của clone, kiểm tra nội dung lịch, sơ đồ, bảng bếp, bàn thu ngân, duyệt món và đối soát. Quản lý mở được biên bản đã khóa và tính thử két 124.740 đồng.
- Bước tiếp theo là nhóm kiểm tra tương tác trên trình duyệt. Mốc phiếu hẹn và hoạt động trong ngày phụ thuộc thời điểm nạp.

### 12/12/2026 · Codex · codex/fix-demo từ fb7f8e2

- [x] Sửa điều hướng sau đăng nhập và đổi mật khẩu, nút đăng xuất, ô Lý do, lọc bàn và đóng order theo BR07. B05 cần mở bàn theo BR02.
- [x] Sửa bốn ca HTTP 500 trong config/urls.py, apps/accounts, billing, menu, reservations và các template liên quan. Kế thừa bản seed UUID và test có sẵn từ checkout chính. Phiếu bếp hỗ trợ mã cũ ngay trước khi chạy lại seed. Đơn vượt giới hạn bị chặn trước khi vào hàng chờ, dữ liệu cũ có cảnh báo riêng.
- Kiểm tra trên bản sao worktree với PostgreSQL và Redis riêng. python manage.py test đạt 106/106, check đạt, makemigrations --check --dry-run không có thay đổi. Ma trận Django Client cuối gồm 1.110 lượt GET theo vai trò và quyền, không gặp 500. Chrome kiểm tra Thanh toán ở 390, 768, 1280 và 1836 px, đăng nhập năm vai trò và giao món D08. git diff --check đạt.
- Bước tiếp theo là Khánh xem nhánh riêng trước khi tích hợp vào main. Stack chính vẫn chạy bản cũ.

### 12/12/2026 · Codex · Hồi quy giao diện năm vai trò trên codex/fix-demo

- [x] Lịch cuộn hai vùng, modal phiếu, phân trang sơ đồ, tài khoản và toast giữa phía trên 5 giây. Xem templates, static/workspace.css, static/workspace.js và apps/reservations/views.py.
- [x] UC08/BR06 hiển thị sức chứa nhóm và bàn giao hiện tại trên phiếu dự phòng. Tách bảng ba cột và lịch sử bếp, giữ lý do chặn thanh toán tại màn thao tác. Xem apps/orders, apps/kitchen, static/board.js và config/urls.py.
- [x] Tách Yêu cầu và Lịch sử hóa đơn. Hiện số tiền đề xuất cạnh trạng thái chờ, giữ khóa thu, có đường về Xử lý bàn. Quản trị thực đơn và nhân viên dùng modal. UC27 kiểm tra bàn đích dưới khóa trước khi hoán đổi vị trí trong apps/tables/services.py.
- Đã chạy python manage.py check, makemigrations --check --dry-run, test --noinput và git diff --check. Không có thay đổi schema. PostgreSQL đạt 109/109, gồm test mới trong apps/accounts/tests.py và apps/tables/tests.py. Ma trận Django Client cuối 1.125 lượt theo quyền năm vai trò, không ghi nhận HTTP 500. Đã thử lại marker cũ D01/D08/D09, ngày biên, tìm món bằng ² và số tiền vượt giới hạn trên dữ liệu cô lập.
- Chrome thử 1836 px và thanh tài khoản ở 390 px. Đã kiểm tra đổi A03 với A02 sau tải lại, giao món, phiếu #7, hủy phiếu trong modal và thời gian toast. Chưa thử máy in vật lý.
- Cổng 18783 giữ dữ liệu đã thao tác. Cổng 18785 dùng bản sao mã worktree và dữ liệu mẫu riêng để Khánh thử D02, D03, D13 trước khi tích hợp. Không thay đổi stack chính.

### 12/12/2026 · Codex · P7 · Phản hồi bản 18785

- Sửa templates, static/workspace.*, static/pager.js và static/screens để đưa chú giải lên trên lịch, sửa phân trang, lỗi nhập liệu, modal và màu toast. Thống nhất thẻ duyệt, đề xuất giảm và Xử lý bàn. Tra cứu có hai tab thay cho hai mục điều hướng riêng.
- Thêm Chờ giao trong apps/orders, config/urls.py và templates/delivery.html. Đối chiếu UC13 nhánh 5b và UC14 trang 60–62 cho báo thiếu nguyên liệu và báo hết món. Kiểm tra trên Chrome với dữ liệu riêng, gồm giao hết bốn dòng và báo hết khi đang làm.
- Kiểm thử bổ sung trong apps/accounts/tests.py. python manage.py test đạt 110/110 trên PostgreSQL, chạy lại 32 ca liên quan sau chỉnh giao diện đạt 32/32. python manage.py check và makemigrations --check --dry-run đạt. git diff --check đạt.
- Đã xem 78 ảnh Chrome, gồm một số màn hình 390 px, phân trang với 1.200 thẻ mô phỏng và thông báo mẫu. Ảnh bàn giao ngoài Git. Đã cập nhật web 18785, kiểm tra HTTP 200 trang đăng nhập và tệp JS. Giữ nguyên dữ liệu cổng này và stack chính. Chờ Khánh nghiệm thu trước khi tích hợp.

### 12/12/2026 · Codex · P7 · Kiểm tra giờ và giao diện sau phản hồi

- UC15, báo cáo trang 2 và 46, nhánh 4b. Trước đây chỉ chặn giờ ngoài giờ mở cửa khi lưu. Dùng chung điều kiện khi tìm bàn và lưu tại apps/reservations, bỏ bàn đã chọn khi giờ sai trong static/availability.js và thêm hướng dẫn tại templates/ticket.html.
- Đưa phân trang xuống cuối lưới tại templates/floor_grid.html, căn giữa cả ở quản trị, thu gọn modal phiếu và giãn bảng, đổi nền tab và ô khóa sang #E5E7EB trong static/service.css và static/workspace.*.
- python manage.py test --noinput đạt 111/111 trên PostgreSQL. check, makemigrations --check --dry-run và git diff --check đạt. Đã xem 66 ảnh Chrome năm vai trò ngoài Git, gồm kiểm tra 07:00, 10:00, 22:30, 22:31 và 1–100 trang mô phỏng. Cập nhật web riêng 18785, xác minh HTTP 200 và đối chiếu bốn tệp tĩnh. Chờ Khánh xem trước khi tích hợp.

### 12/12/2026 · Codex · P7 · Tích hợp bản sửa năm vai trò

- Khánh yêu cầu hợp nhất codex/fix-demo vào main và đẩy lên origin/main. Phạm vi gồm apps, config/urls.py, templates và static của bản 18785. Đã đối chiếu bản sửa UUID và hai ca kiểm thử có sẵn tại main.
- Đã so sánh mã với stack thử độc lập, chạy lại python manage.py check và python manage.py test --noinput đạt 111/111 trên PostgreSQL. git diff --cached --check đạt. Không chạy lại seed trên stack chính.

### 12/12/2026 · Codex · P7 · Bản góp ý 18788

- Nhánh codex/ui-review từ main 7b82e2e. Sửa templates, static/workspace.*, static/screens/admin.js, static/screens/mh21.js và static/board.js. Thu gọn modal, giữ Hủy khi nhập, bỏ nút phụ khi chỉ xem. Căn phải phân trang, duy trì chi tiết bàn, dùng thanh tiêu đề chung và chia phiếu theo tỉ lệ 57/43. static/local-date.js hiển thị ngày Việt Nam và giờ 24h, giữ giá trị ISO khi gửi.
- Bổ sung kiểm tra vùng trạng thái kết nối trên Gọi món và Theo dõi món trong apps/accounts/tests.py. python manage.py check và makemigrations --check --dry-run đạt, python manage.py test --noinput đạt 111/111 trên PostgreSQL. git diff --check đạt.
- Chrome kiểm tra 83 ảnh của năm vai trò, gồm 390, 1100 và 1536 px, xác minh chọn bàn trang 2, phân trang mô phỏng 1–100 trang với panel đồng bộ và giờ biên. Ảnh bàn giao ngoài Git. Không thấy lỗi JS hoặc HTTP 500 trong lượt cuối. Chưa kiểm tra thiết bị thật.
- Bản sao worktree chạy trên stack khui18788, gồm web, DB, Redis và reservations-clock. Giữ dữ liệu demo tách biệt, giờ của phiếu mẫu tương đối có thể ngoài giờ mở cửa khi nạp buổi tối. Chờ Khánh góp ý, chưa merge.

### 12/12/2026 · Codex · P7 · Góp ý tiếp trên 18788

- Căn ô số khách và nút Mở bàn trong static/service.css. Việt hóa thời gian chờ ở apps/kitchen/views.py và templates/board_rows.html. Chỉnh lưới tối đa bốn cột trong static/workspace.css. Tách danh sách thao tác và bước nhập lý do tại templates/bill.html và static/screens/billing-ui.js.
- Bổ sung ca thời gian chờ trong apps/accounts/tests.py. python manage.py test --noinput đạt 112/112 trên PostgreSQL, check, makemigrations --check --dry-run và git diff --check đạt. Sau tinh chỉnh viền và khai báo type nút gửi, chạy lại Chrome. Đã đo hai ô cùng cao 36px, kiểm tra 15 ảnh gồm ba bàn demo, mô phỏng 1–5 và 8 bàn, thử quay lại, Hủy, Escape và lý do trống. Không gửi yêu cầu bỏ về thực tế trên dữ liệu demo.
- Đã cập nhật stack riêng 18788, trang đăng nhập HTTP 200. Chờ Khánh góp ý trước khi tích hợp.

### 12/12/2026 · Codex · P7 · Tích hợp bản 18788

- Khánh yêu cầu đưa các thay đổi giao diện trên codex/ui-review vào main và đẩy lên origin/main. Phạm vi gồm apps, static và templates đã kiểm tra trên cổng 18788.
- Đối chiếu tệp với stack riêng, chạy lại python manage.py check, makemigrations --check --dry-run và test --noinput. PostgreSQL đạt 112/112, không có thay đổi schema. node --check cho sáu tệp JS và git diff --cached --check đạt.

### 12/12/2026 · Claude Code · Rà giao diện năm vai trò và sửa lỗi 500 ca mẫu

- Rà trên clone riêng tại fb7f8e2 (project biahoi_uicheck, cổng 18780, nạp `--scenario` lúc 23:58 ngày 11/12): chụp 82 trang × 3 khổ (375, 768, 1366) bằng Chrome headless qua CDP, chỉ dùng GET. Chạy bộ dò impeccable trên trang đã đăng nhập, kiểm Tab, landmark và tương phản. Không cuộn ngang, quyền chéo vai trò đều 403, không lỗi JS ngoài lỗi 500 dưới đây.
- Lỗi 500 đã sửa: MH11 `/orders/<id>/` và MH22 `/orders/<id>/board/` của D01, D08 lỗi `NoReverseMatch` vì ca mẫu đặt `ma_gui` là `ca-mau-D01-v1`, `ca-mau-D08-v2`, còn URL phiếu bếp chỉ nhận UUID. apps/accounts/demo_scenario.py đổi sang UUID cố định `INITIAL_MARKER`, `REVIEW_MARKER` và tự đổi mã cũ khi chạy lại `seed_demo --scenario`. Thêm `DemoScenarioPages` (2 ca) trong apps/accounts/tests.py.
- Kiểm tra: test mới thất bại trước khi sửa, đạt sau khi sửa. `check`, `makemigrations --check --dry-run`, `git diff --check` đạt, bộ test 104/104 (57,8 giây). Trên DB thử còn mã cũ, chạy lại seed đổi hết mã, 5 trang từng lỗi và phiếu bếp D08 trả 200.
- Stack demo chính chưa chạy lại seed. Cần `podman compose exec -T web python manage.py seed_demo --scenario < .env.demo` để đổi mã trên dữ liệu đang dùng.
- Chưa sửa, chờ Khánh quyết:
  - Trục giờ MH01 chồng chữ khi phiếu trải qua nửa đêm. Nạp ca mẫu gần nửa đêm tạo phiếu D16, D17, D21 ngoài giờ mở cửa.
  - Chữ trắng trên nền `--thu-bg` #CC5F27 chỉ đạt 4,01:1, chưa đủ WCAG AA.
  - docs/p7/nghiem-thu.md vẫn ghi nút 44 px (đo trên dc98fba), trong khi `--h-ctl` là 36 px từ 2884093 theo quyết định 11/12. NFR08 cần ghi lại kết luận.
  - Bảng quản trị ở 375 px ẩn cột, không có gợi ý cuộn. Viền ô nhập #C5C9D1 chỉ đạt 1,66:1. Nhãn đơn ở cột bếp khổ 768 xuống ba dòng.

### 12/12/2026 · Claude Code · Đề xuất cải thiện UI/UX trên canvas, chưa chuyển vào Django

- Chỉ sửa canvas [Xem trước giao diện Phục vụ bàn](https://claude.ai/artifact/9pdGZSMTkHY2cksnxMvfG1). Không đụng code Django. Bản đăng `1797011636-b925`, dùng `publish_files` chế độ patch trên `1797011289-1f82`.
- Khánh chọn ngày 12/12:
  - Trục cải thiện: phản hồi và trạng thái, luồng thao tác, đồng bộ với Django.
  - Phạm vi: cả 18 artboard, chỉ làm các mục P1 và P2.
  - Cách giữ mockup: tạo page mới “Đề xuất cải thiện” gồm 18 bản sao `*-v2.dc.html`. Hai page “Đã chốt” và “Màn bổ sung” giữ nguyên.
  - Giữ “Ca tối” trên top bar, code sẽ thêm khái niệm ca sau.
  - MH21 theo backend: số lượng món thay thế bằng số lượng hủy.
  - MH34 chỉ cảnh báo, không chặn chốt ca khi còn bàn chờ thu.
- Đánh giá bằng skill impeccable critique, hai assessment độc lập, được 25/40. Báo cáo lưu tại `.impeccable/critique/2026-12-11T17-30-02Z__claude-ai-artifact-9pdgzsmtkhy2cksnxmvfg1.md`.
- Đã xử lý 4 điểm treo của bản ghi trước:
  - Cam đổi sang #C2541A (4,59:1).
  - Viền ô nhập đổi sang #858C99.
  - Bảng MH03 và MH05 có cột dính và gợi ý cuộn ngang. MH05 hết tràn ngang ở 390 px.
  - Trục MH01 có cột tối thiểu 36 px, mốc 00:00 kèm ngày, vạch giờ hiện tại và phiếu mẫu 23:30.
- Lỗi tìm thêm và đã sửa: `a:hover` làm chữ rail còn 1,47:1.
- Thay đổi theo màn:
  - Banner mất kết nối có ở mọi màn làm việc. Thêm toast Hoàn tác, trạng thái đang gửi và đang ghi nhận, trạng thái rỗng.
  - Các thao tác “Báo khách bỏ về”, “Hủy phiếu”, “Khóa tài khoản” phải qua hộp thoại xác nhận.
  - MH11 có “Bỏ lượt mới” và nút “Hủy hoặc đổi” để sang MH21.
  - MH30 phải xác nhận đã nhận chuyển khoản mới thu được.
  - MH31 đổi lời theo D2. MH32 bỏ QR trên hóa đơn đã thu, thêm trạng thái Đã hủy.
  - MH34 bỏ “mã PIN”. MH04 có ô Hàng/Cột và bàn Ngừng sử dụng. MH05 thêm Đặt lại mật khẩu.
  - Dữ liệu demo: bếp đổi thành Lê Hải An, tài khoản bị khóa là Vũ Thị Hoa, MH40 dùng `nv_minhanh`. Thời gian MH11/MH20/MH21 khớp lượt 2 gửi 19:25.
- Kiểm tra: dựng cục bộ bằng `support.js` và Chrome headless ở 1280×800 và 390×844.
  - Cả 18 bản không lỗi JS, không còn `{{…}}` lộ ra, không tràn ngang.
  - Đã bấm thử hộp thoại, toast, ô Hàng/Cột, xác nhận chuyển khoản, chọn tab bếp. Các trạng thái chọn qua Tweaks đã được kiểm.
  - `impeccable detect` không còn lỗi tương phản. Còn lại là false positive đã biết (tím Đã gộp, stepper, trục biểu đồ) và flat-type-hierarchy có từ trước.
  - Chưa xem trên trình chỉnh canvas thật.
- Cần nhóm xác nhận:
  - MH34 khóa nút chốt ca khi két lệch mà chưa nhập giải trình. Đây là đề xuất, server hiện chưa chặn.
  - MH01 thêm phiếu mẫu Phạm Tú 23:30 ở B11.
- Bước tiếp theo: Khánh duyệt page “Đề xuất cải thiện”. Phần được duyệt sẽ chuyển vào template Django. Trước hết là `--thu-bg` #C2541A và viền ô nhập trong `static/service.css`, `a:hover` của rail, `schedule()` trong `apps/reservations/views.py` khi qua nửa đêm, và gợi ý cuộn bảng quản trị.

### 12/12/2026 · Codex · Xuất kế hoạch Ultra Review

- Đã tạo [kế hoạch A–G](docs/ultrareview/README.md). Chưa bắt đầu review, giữ nguyên trạng thái P0–P7.
- Đã kiểm tra liên kết bằng Python, đối chiếu lệnh với README và chạy `git diff --check`. Chưa chạy ứng dụng hay test.
- Bước tiếp theo khi thực hiện là chốt SHA, tạo môi trường riêng và ghi kết quả giai đoạn A vào `docs/ultrareview/00-baseline.md`.

### 12/12/2026 · Codex · Ultra Review A

- [x] Đã kiểm kê, cài mới và kiểm tra trên clone 93e7bcf. Cập nhật PLAN.md, docs/ultrareview/README.md và [00-baseline.md](docs/ultrareview/00-baseline.md).
- Podman Compose build, migrate, seed_demo --scenario, smoke.py, check, makemigrations --check --dry-run đạt. PostgreSQL 112/112, đủ D01–D22, năm phiên HTTP vào đúng màn hình. Đã dừng stack thử, giữ volume.
- Chưa kiểm tra trực quan. Bước B đọc hai PDF ở checkout gốc vì Git bỏ qua, đối chiếu UR01–03 với cùng SHA.

### 12/12/2026 · Codex · Ultra Review B tại 93e7bcf

- [x] Ba sub-agent UR01, UR02, UR03 rà song song. Agent chính đối chiếu hai PDF bằng pdftotext, xem Hình 3.15–18 bằng pdftoppm, kiểm chứng code và chạy thử qua podman compose exec -T web python manage.py shell trên biaurkuszqr. Đã dừng stack thử. Không sửa ứng dụng, không chạy lại toàn bộ test ở B.
- Đã ghi [ba báo cáo](docs/ultrareview/README.md) và [B01–B10](docs/ultrareview/findings.md). Khớp tên cột 20 bảng với ORM, tái hiện 6 ca bằng giao dịch hoàn tác. Đính chính ghi chú canvas cũ, MH34 đã bắt giải trình lúc xác nhận nếu lệch két.
- C tiếp tục UR04 trên cùng SHA. Ưu tiên B04 đổi vai trò trước chốt ca và B01 giảm sức chứa sau check-in. Chia ba agent khi phù hợp, điều phối viên kiểm chứng chéo. Chờ trao đổi TV1/TV4 về phạm vi B07–B10, chưa sửa hay gửi ra ngoài.

### 12/12/2026 · Codex · Ultra Review C tại 93e7bcf

- [x] Ba agent rà song song UR04-1, UR04-2, UR04-3. Điều phối viên rà UC08, kiểm chứng chéo, cập nhật [UR04](docs/ultrareview/UR04.md), [findings](docs/ultrareview/findings.md) và mục lục Ultra Review.
- Stack riêng biaurkuszqr. Lệnh test bảy app trong UR04 đạt 112/112 trên PostgreSQL. Qua manage.py shell, Django Client và rollback đã tái hiện B01, B04, C01–C05, kiểm tra chuyển/gộp gửi lặp và luồng giao, thu, dọn. Đã dừng stack. Chưa sửa source.
- D tiếp tục ba agent chia giao dịch đồng thời, realtime và phân quyền. Ưu tiên B02/B03, C01/C03. C06–C10 chờ kiểm tra UI, thiết bị hoặc nhóm xác nhận.

### 13/12/2026 · Codex · Ultra Review D tại 93e7bcf

- [x] Ba agent song song rà giao dịch, realtime và phân quyền. Báo cáo UR05-1, UR05-2, UR06, [kiểm chứng chéo UR05](docs/ultrareview/UR05.md), [phát hiện D01–D06](docs/ultrareview/findings.md) và mục lục Ultra Review.
- podman compose exec -T web python manage.py test với tập lệnh trong UR05 đạt 32/32. Django shell dùng DB thử riêng, kiểm 50 GET, 55 kết nối ASGI, giao dịch hai kết nối PostgreSQL, phiên và khôi phục. Đã dừng stack biaurkuszqr. Không sửa ứng dụng.
- E chia ba agent UR07–09 cho giao diện, độ bao phủ test, hiệu năng và vận hành. Kiểm chứng D02, D03, D05, D06 ở trình duyệt và C06–C10. D01 liên quan B04 cần ưu tiên khi lập kế hoạch sửa. Chưa đo NFR trên thiết bị thật.

### 13/12/2026 · Codex · Ultra Review E tại 93e7bcf

- [x] Ba agent song song, điều phối viên kiểm chứng. Cập nhật [UR07](docs/ultrareview/UR07.md), [UR08](docs/ultrareview/UR08.md), [UR09](docs/ultrareview/UR09.md), [findings](docs/ultrareview/findings.md) và mục lục Ultra Review.
- Stack riêng biaurekuszqr. Build, migrate, seed_demo --scenario hai lần, smoke.py, khởi động lại, pg_dump và pg_restore theo README. manage.py test đạt 112/112. Chrome headless kiểm 16 màn × 5 khổ, 20/20 lượt MH11 → DOM MH20 dưới 3 giây cùng máy. Đo 60 GET từ 20 phiên, CaptureQueriesContext và podman stats. Đã dừng stack, không sửa ứng dụng.
- Chưa nghiệm thu thiết bị thật, kỳ quan sát và WAL độc lập. F dùng stack mới vì DB E có dữ liệu biên. Chia ba agent cho luồng chuẩn, ngoại lệ và thao tác ngoài kịch bản, điều phối viên đối chiếu năm vai trò, tiền và bàn trước khi tổng hợp G.

### 13/12/2026 · Codex · Ultra Review F tại 93e7bcf

- [x] Ba agent rà song song UR10-1 đến UR10-3. Điều phối viên chạy năm phiên Chrome, ghi [UR10 và bằng chứng](docs/ultrareview/UR10.md), cập nhật mục lục và findings.
- Hai stack riêng dùng podman compose, migrate, seed_demo cơ bản, smoke.py và manage.py shell. Mô phỏng giờ web từ 18:50. Lượt hai chạy liền mạch, doanh thu 50.220 đ, két khớp, tám bàn trống, một hóa đơn thay thế tạm tính. Đã dừng cả hai stack. Không sửa ứng dụng.
- Chưa diễn trực tiếp năm người trong năm phút hoặc thử máy in. G đối chiếu các phát hiện trùng nhau, ưu tiên B04/D01, lập final-report.md và remediation-plan.md trong docs/ultrareview. Chưa chuyển sang sửa.

### 13/12/2026 · Codex · Ultra Review G tại 93e7bcf

- [x] Hoàn tất vòng rà A–G. Ba agent kiểm kê mã, kiểm bằng chứng và rà phụ thuộc song song. Điều phối viên đối chiếu code, test, hồ sơ A–F, ghi [báo cáo](docs/ultrareview/final-report.md) và [kế hoạch sửa](docs/ultrareview/remediation-plan.md), cập nhật mục lục và sổ phát hiện.
- git rev-parse HEAD, git status --short --branch -uall, git diff --check và git diff --cached --check. Python kiểm 31 mã khớp giữa ba tài liệu, đường dẫn liên kết, khoảng trắng và đếm 112 phương thức test trong 7 tệp. G không chạy lại suite, không sửa ứng dụng. Kết quả 112/112 từ E.
- Chưa đề xuất nghiệm thu. Nếu được giao sửa, bắt đầu bằng hồi quy B04 và D01 trên PostgreSQL, TV4 và TV5 chốt cách đối soát người thu lịch sử. Chưa có nghiệm thu thiết bị, kỳ quan sát và diễn trực tiếp của nhóm.

### 13/12/2026 · Codex · Ultra Review FIX-01 trên nền 93e7bcf

- [x] Ba agent song song rà accounts, billing/reports và viết apps/billing/test_fix01.py. Điều phối viên chạy 6 test trước sửa, xác nhận B04 và D01, tích hợp sau khi Khánh chốt bổ sung D4 trong docs/decisions.md.
- [x] apps/billing/services.py kiểm quyền khi giữ khóa, apps/billing/views.py và apps/reports/services.py đối soát người thu lịch sử. Cập nhật [findings](docs/ultrareview/findings.md) và [bằng chứng trước/sau](docs/ultrareview/fixes/FIX-01.md).
- Podman Compose, python manage.py test --keepdb apps.billing.test_fix01 đạt 8/8, test --keepdb đạt 120/120. check, makemigrations --check --dry-run và git diff --check đạt. Đã dừng ba dịch vụ vừa khởi động, giữ DB test.
- Chờ nhóm nghiệm thu MH30 → MH05 → MH34 trên thiết bị thật theo FIX-01. Phiên này dùng Django Client và PostgreSQL. Chưa commit, chưa bắt đầu FIX-02.

### 13/12/2026 · Codex · Ultra Review FIX-02 trên main tại 93e7bcf

- [x] Giữ thay đổi FIX-01 chưa commit. Ba agent chạy hồi quy trước sửa ở apps/billing/test_fix02_money.py, test_fix02_c01.py và test_fix02_realtime.py. Điều phối viên kiểm tra chéo, bổ sung tích hợp MH31 → MH30 → MH34.
- [x] apps/billing/services.py, apps/billing/views.py, apps/reports/services.py và templates/bill.html xử lý C01, C02, B06, D02. Khánh chốt tự khép miễn phí khi duyệt Bỏ về, ghi BR14. Xem [quyết định](docs/decisions.md), [sổ phát hiện](docs/ultrareview/findings.md) và [bằng chứng trước/sau](docs/ultrareview/fixes/FIX-02.md).
- Podman Compose, Django test --keepdb mục tiêu 20/20 gồm FIX-01. Lượt toàn bộ trước tích hợp C01 còn hai lỗi, sau tích hợp 132/132. check, makemigrations --check --dry-run, git diff --check và git diff --cached --check đạt. Đã dừng ba dịch vụ, giữ DB test.
- Chưa xử lý hồi tố order đã đóng. TV4/TV5 thử hai trình duyệt MH30, bỏ giảm ở phiên thứ nhất khi phiên thứ hai đã nhập tiền, đối chiếu cảnh báo, mở lại và kiểm tổng. Chưa commit, chưa bắt đầu FIX-03.

### 13/12/2026 · Codex · Ultra Review FIX-03 trên main tại 93e7bcf

- [x] Giữ FIX-01 và FIX-02 chưa commit. Ba agent chạy test tái hiện trước sửa. A phụ trách accounts, menu và hai migration. B phụ trách reservations, sức chứa trong tables và MH02. C phụ trách orders, kitchen, reports, gộp bàn trong tables, MH06, MH11, MH21 và MH22.
- [x] Điều phối viên rà DB trước constraint, không có nhóm trùng. Kiểm tra schema mới và nâng cấp, thêm kiểm thử migration xung đột giả, thử MH11 hai phiên Chrome. Cập nhật [mô hình](docs/data-model.md), [phát hiện](docs/ultrareview/findings.md) và [bằng chứng, lệnh chạy](docs/ultrareview/fixes/FIX-03.md).
- [x] PostgreSQL 17 đạt 38/38 mục tiêu gồm 20 ca FIX trước. Lượt đầu 148/149, sau sửa phần lẻ giây và thêm ca nâng cấp, python manage.py test --keepdb đạt 150/150. check, makemigrations --check --dry-run, migrate --check trên DB nâng cấp, node --check static/menu.js và git diff --check đạt.
- Đã khôi phục nhãn SELinux của mount web và dừng ba dịch vụ đã khởi động, giữ volume và DB thử. Chưa commit hay triển khai. Khi triển khai, rà lại hai nhóm tên theo FIX-03, nâng cấp trong khoảng ít ghi và nghiệm thu MH02, MH11 trên thiết bị thật. Không sửa hồi tố tác vụ cũ đã bị ghi đè order. Dừng ở FIX-03.

### 13/12/2026 · Codex · Ultra Review FIX-04 trên main tại 93e7bcf

- [x] Giữ FIX-01–03 chưa commit. Ba agent chạy song song. A xử lý D03/D06 ở accounts, config, views, work_nav và workspace.js. B xử lý D05/C07 ở floor.html và board_kitchen.html. C xử lý E01/E02/E04 ở CSS, admin.js và bảng MH03/05 theo impeccable.
- [x] Điều phối viên bổ sung ca heartbeat, rà hai phiên phục vụ, bếp, offline và reconnect, đăng xuất có nháp, focus, lỗi nhập và modal. Kiểm Chrome 159 năm vai trò với năm khổ từ 375×844 tới 1440×900. Xem [35 cặp ảnh, lệnh và kết quả](docs/ultrareview/fixes/FIX-04.md) và [sổ phát hiện](docs/ultrareview/findings.md).
- [x] PostgreSQL 17 riêng, python manage.py test --keepdb apps.accounts.test_fix04 apps.kitchen.test_fix04 đạt 8/8, test --keepdb đạt 158/158. check, makemigrations --check --dry-run, migrate --check, node --check cho workspace.js và screens/admin.js, git diff --check và git diff --cached --check đạt.
- Dừng ba dịch vụ thử, giữ volume, bốn dịch vụ ban đầu vẫn chạy. TV5 thử tablet ngang 8–11 inch và xác nhận vùng chạm 44 px so với PRODUCT.md 36/40 px. Chưa nghiệm thu người mới, chưa commit, push hoặc chuyển FIX-05.

### 13/12/2026 · Codex · UI/UX P7 trên codex/ui-ux-refinement

- [x] Từ 93e7bcf, mang theo thay đổi chưa commit FIX-01–04. Đối chiếu SHA-256 các file đang sửa và chưa theo dõi trên main trước và sau phiên, không đổi.
- [x] Sửa templates và static cho đăng nhập, modal phiếu, sơ đồ bàn, gọi món, món đã xử lý, xác nhận quản trị, tra cứu hai tab, chia hóa đơn, đề nghị hủy và đối soát. Thêm templates/reason_dialog.html. apps/billing/views.py mở tạm tính sẵn có khi vào Thanh toán, giữ URL xử lý bàn có order cho chế độ tắt JS. apps/accounts/tests.py kiểm tra chuyển hướng. apps/billing/forms.py hiển thị giờ phút, giữ khoảng tính ca từ lúc bắt đầu đến trước thời điểm kết thúc.
- [x] Tái hiện Chrome chặn VietQR do ô tiền mặt ẩn vẫn required. Sửa static/screens/mh30.js, kiểm tra ba cách thu đều mở bản in K80 trên DB giả. Kiểm tra toast khi dọn sai trạng thái, đổi dòng và lọc rỗng khi tra cứu, Escape đóng modal. Chụp 472 ảnh sau sửa thuộc 116 trạng thái ở 390, 768, 1440 px, hai tab riêng của bếp chỉ có trên điện thoại. Đã đối chiếu liên kết ảnh trong thư viện ngoài repo.
- [x] Sửa lỗi biến context của template dùng chung. Lần test đầu bị ngắt do khởi động lại web, chạy lại trên PostgreSQL 17 bằng python manage.py test --keepdb đạt 158/158. check, makemigrations --check --dry-run, migrate --check, node --check cho workspace.js, screens/admin.js, screens/mh30.js và git diff --check đạt. Đã dừng ba dịch vụ demo riêng.
- [ ] Khánh xem ảnh trước/sau, thử ca trên thiết bị thật trước tích hợp. Bộ ảnh trước lấy từ phiên trước FIX-04. Chưa commit, chưa triển khai.

### 13/12/2026 · Codex · P7 · UI V3 trên codex/ui-ux-refinement

- [x] Theo xác nhận TV5, static/service.css dùng 32/36/40 px cho chuột và 44 px cho cảm ứng, tăng độ đậm viền. Đây là ngoại lệ desktop so với FIX-04 E01. Đảo vị trí danh mục trong templates/menu.html. templates/billing_desk.html, static/workspace.css, static/screens/mh33.css áp dụng tra cứu A, cuộn độc lập, thu gọn dòng và chia hai cột duyệt ngoại lệ.
- [x] DB demo riêng, python manage.py test --keepdb đạt 158/158, check và makemigrations --check --dry-run đạt. git diff --check đạt. Chrome đo 32/36/40 và 44/44/44, lịch sử 49 px, cuộn danh sách 100 px không cuộn trang. Thu ba phương thức mở K80. Sau timeout đăng nhập, Playwright dùng trực tiếp file static cùng bản sao. 465 PNG gồm 116 trạng thái, 43 trạng thái có modal, so sánh với 344 ảnh chính phiên trước. Đã kiểm ZIP và bộ lọc. Dừng dịch vụ riêng, chưa commit hay tích hợp main.
- [ ] Khánh xem V3, thử màn hình cảm ứng thật và kiểm tra vùng cuộn trong ca.

### 14/12/2026 · Codex · P7 · UI V4 trên codex/ui-ux-refinement

- [x] Cập nhật apps/{billing,kitchen}/views.py, templates, static/workspace.*, static/service.css, static/{board,menu}.js và static/screens/{admin.js,mh42.css}. Gọi món và theo dõi dùng chung ba cột trạng thái. Bổ sung chi tiết tra cứu và cuộn riêng, chỉnh chuyển bàn, đóng bàn, báo bếp, chia tiền, đối soát, màu và modal quản trị.
- [x] Trên bản sao demo độc lập, python manage.py test --keepdb đạt 158/158, check và makemigrations --check --dry-run đạt. node --check và git diff --check đạt. Chrome kiểm tra tiền mặt, VietQR, kết hợp, chụp 390 ảnh gồm modal và vùng cuộn ở 1440, 768, 390 px. Hai tab bếp riêng chỉ có ở 390 px.
- [x] Khởi động lại riêng web của biauitestv3 tại cổng 18876. Chrome kiểm tra cuộn giỏ, cuộn chi tiết không dịch danh sách, sau chỉnh JS đổi hóa đơn đưa chi tiết về đầu.
- [ ] Khánh duyệt ảnh V4 và thử thiết bị cảm ứng thật trước tích hợp. Chưa commit.

### 14/12/2026 · Codex · P7 · UI V5 trên codex/ui-ux-refinement

- [x] Chốt 1A, 2A, bỏ chuẩn hóa viền toàn hệ thống. Sửa static/service.css, static/workspace.css, static/screens/mh11.css, static/screens/admin.css và templates/admin_menu.html cho khoảng cách sơ đồ bàn, cảnh báo hết món, màu ba cột bếp, món chọn và vị trí nút danh mục.
- [x] python manage.py test --keepdb trên PostgreSQL riêng đạt 158/158, git diff --check đạt. Chrome cổng 18876 đo khoảng cách 12px, cảnh báo desktop 36px, thử danh mục dài bằng cách nhân dòng trong trình duyệt và xác nhận nhóm nút giữ vị trí khi cuộn.
- [x] Đối chiếu đủ 390 ảnh mỗi phiên bản, gồm modal và vùng cuộn, trên 1440, 768, 390 px. Đã thử bộ lọc và mở ảnh cuộn song song, python -m zipfile -t đạt.
- [ ] Khánh xem thư viện so sánh V4/V5 và thử cảm ứng thật. Chưa commit hoặc tích hợp vào main.

### 14/12/2026 · Codex · P7 · Khoảng cách quản trị và đối soát sau V5

- [x] static/workspace.css thu khoảng cách hướng dẫn đến nút ở 4-13, 4-17, 4-19, 4-23 và tăng độ đậm đường kẻ giữa các dòng Kết quả đối soát. Chrome 1440 và 390 px trên cổng 18876 đo 10px, riêng sửa nhân viên 19px gồm đường kẻ. git diff --check đạt.
- [ ] Chờ Khánh duyệt màu đường kẻ cho các bảng khác. Chưa áp dụng toàn hệ thống.

### 14/12/2026 · Codex · P7 · UI V6 trên codex/ui-ux-refinement

- [x] Khánh đã duyệt quy chuẩn sau V5. Sửa static/service.css, static/workspace.css, static/screens/{admin,mh11,mh21,mh30,mh31,mh33,mh34,mh42}.css và templates/{bill_detail,billing_desk,shift}.html. Dòng dữ liệu #CFD8E3, nhóm và tiêu đề #B8C5D3, tổng #A9B9CC, dày 1px. Bỏ kẻ kép trước Tiền món. Không đổi bản in K80.
- [x] Trên PostgreSQL riêng, python manage.py test --keepdb đạt 158/158, check và makemigrations --check --dry-run đạt. Git diff --check đạt. Chrome xác nhận màu tại cổng 18876 sau khởi động lại dịch vụ web riêng.
- [x] Đã đối chiếu 390 cặp ảnh V5/V6 và thêm hai ảnh cuộn 0-08, 0-09 ở 1440 px cho V6. Kiểm tra ZIP bằng python -m zipfile -t và bộ lọc thư viện trên Chrome.
- [ ] Khánh duyệt thư viện so sánh và thử thiết bị thật trước khi tích hợp. Chưa commit.

### 14/12/2026 · Codex · P7 · Tinh chỉnh trực tiếp V6

- [x] static/workspace.css giữ khung ngoài và kẻ giữa các dòng đã xử lý, thu gọn khoảng cách nhóm nút trong modal xác nhận, đề nghị, quản trị và phiếu đặt bàn.
- [x] Chrome 1440 và 390 px đo khoảng cách tới nút 8–12px, viền giữa dòng 1px. Cập nhật đủ 392 ảnh V6 ở ba kích thước từ demo riêng, trang so sánh trước/sau và ZIP. git diff --check và python -m zipfile -t đạt.
- [ ] Khánh thử trên thiết bị thật. Chưa commit hoặc tích hợp main.

### 14/12/2026 · Codex · P7 · Chốt UI V6

- [x] Khánh duyệt giao diện và yêu cầu commit, push nhánh codex/ui-ux-refinement. Phạm vi gồm static, templates, apps/billing/{forms,views}.py, apps/kitchen/views.py, apps/accounts/tests.py và PLAN.md.
- [x] Tách giao diện khỏi các thay đổi nghiệp vụ, migration và tài liệu rà soát chưa commit trên main. Bản tách dựa trên 93e7bcf. Các kết quả kiểm thử trước đó trên bản thử có thêm FIX-01–04 chỉ áp dụng cho bản thử đó.
- [x] Trên bản tách, python manage.py test --keepdb đạt 112/112 với PostgreSQL, check và makemigrations --check --dry-run đạt. Chrome chạy 350 lượt kiểm tra ở 1440, 768 và 390 px gồm modal, cuộn và thanh toán tiền mặt, VietQR, kết hợp. git diff --cached --check đạt.
- [ ] Tích hợp vào main khi được giao. Đối chiếu các thay đổi đang làm dở ở worktree chính trước khi gộp.

### 14/12/2026 · Codex · P7 · Tích hợp FIX-01–04 và UI V6

- [x] Trên codex/integrate-fixes-ui-v6 từ 93e7bcf, lưu đúng bản FIX-01–04 thành ded8017 rồi gộp 273e273. Giữ hai nhật ký PLAN.md, xử lý static/menu.js, static/screens/admin.js, templates/board_rows.html, templates/floor.html, templates/service_lines.html. Giữ cỡ 32/36/40 px trên desktop, 44 px trên cảm ứng. Không thay đổi service, migration và cấu hình của FIX trong bước gộp.
- [x] Podman Compose biav6integration, PostgreSQL riêng. migrate, check, makemigrations --check --dry-run, git diff --cached --check đạt. python manage.py test --noinput đạt 158/158. Chrome kiểm tra 317 lượt trên cổng 18883 và 33 lượt trên bản sao dùng cùng image ở 1440, 768, 390 px. Đã kiểm tra thu tiền mặt, VietQR và kết hợp trên bản sao.
- [x] Khánh đã duyệt bản tích hợp trên cổng 18883 và yêu cầu cập nhật main sau khi kiểm tra các thay đổi cục bộ.

### 14/12/2026 · Codex · P7 · Đưa bản tích hợp đã duyệt vào main

- [x] Đối chiếu 44 tệp đã sửa và 77 tệp mới trên main với ded8017. Cả 121 tệp khớp từng byte, cây Git sau khi chọn tệp cũng trùng khớp. Giữ nhánh dự phòng cục bộ codex/backup-main-before-v6 tại ded8017.
- [x] Dùng git merge --ff-only đưa main từ 93e7bcf qua ded8017 tới e068840. Xác minh lịch sử chứa cả FIX-01–04 và UI V6 (273e273). Các service, migration và config vẫn khớp ded8017.
- [x] Mã nguồn khớp bản tích hợp đã đạt 158/158 test. Kiểm tra lại git diff --check và python manage.py check trên dịch vụ tích hợp đều đạt. Chỉ cập nhật PLAN.md sau khi tích hợp.

### 14/12/2026 · Codex · Ultra Review FIX-05 trên main tại 49c1dd2

- [x] Đối chiếu hai PDF, nguồn hiện tại và FIX-01–04. A xử lý B07 và rà B08, B xử lý B10, C08–10, C kiểm D04 và rà chéo. Điều phối viên xử lý B09, kiểm quyền C09, tích hợp và kiểm Chrome. Xem [bảng tám mã](docs/ultrareview/fixes/FIX-05.md), [sổ phát hiện](docs/ultrareview/findings.md), [truy vết](docs/traceability.md) và README.
- [x] Sửa apps/menu, billing, reports, template MH03/06/30/32 và CSS MH06/30. Thêm test cả apps/accounts. Không đổi schema. Chrome so 40 lượt trước và 40 lượt sau ở năm khổ, thêm kiểm modal, bàn phím, nhập voucher, chọn chương trình và gọi in bản sao.
- [x] Đã tổng hợp năm câu hỏi cho Khánh. Kết quả chốt và kiểm tra tiếp theo ghi bên dưới.
- [x] Stack riêng biafix05kh, PostgreSQL và Redis. Chạy `python manage.py test --noinput` trước sửa đạt 158/158, vòng đầu đạt 174/174 trong 100,567 giây. `python manage.py check`, `python manage.py makemigrations --check --dry-run`, `git diff --check` đạt. Dừng ba dịch vụ thử, giữ volume. Bốn dịch vụ demo vẫn chạy. Chưa stage, commit hay push.

### 14/12/2026 · Codex · FIX-05 sau khi Khánh chốt năm lựa chọn

- [x] Ghi [quyết định](docs/decisions.md), [mô hình](docs/data-model.md), [truy vết](docs/traceability.md), README và [kết quả FIX-05](docs/ultrareview/fixes/FIX-05.md). B08 thêm tables.0004, sửa tables, reservations, orders, kitchen và MH04/10. B09 hoàn thiện MH06 theo số phần. C09 giữ thu ngân lập, chặn tự quyết định sau đổi vai trò trong billing và MH33. D04 giữ phiên còn hạn, bổ sung test accounts. B10 chấp nhận XML minh họa.
- [x] Trên biafix05kh, `python manage.py migrate --plan` và `migrate` chỉ thêm cờ khu. Khớp nội dung cũ 23 bảng. `python manage.py check`, `makemigrations --check --dry-run`, `test --noinput` đạt 186/186, `git diff --check` đạt. Chrome kiểm năm khổ, hai phiên ngừng khu và giữ cảnh báo nháp, kiểm MH33 bằng người lập đã đổi vai trò và quản lý khác.
- [x] Dừng web đối chiếu V6, web thử, Redis và PostgreSQL thử. Bốn dịch vụ demo vẫn chạy, không áp dụng migration vào DB demo. Giữ main tại 49c1dd2, chưa stage, commit hay push.
- [ ] C10 thử K80 thật theo biên bản FIX-05. Khi được giao triển khai bản mới, áp dụng tables.0004 trên DB đích và nạp lại dịch vụ theo README. Chưa chuyển FIX-06.

### 14/12/2026 · Codex · Nghiệm thu trực tiếp FIX-05 cùng Khánh

- [x] Kiểm tra `git status --short --branch`, HEAD `49c1dd2` và `podman exec biafix05kh_web_1 python manage.py showmigrations tables`. Cổng thử 18951 hoạt động, migration `tables.0004` đã áp dụng, dùng năm phiên Chrome độc lập. Không thay đổi stack demo cổng 8000.
- [x] Chạy tám mã và đo 55 lượt màn hình trên năm khổ. Đối chiếu chỉ đọc bằng `podman exec biafix05kh_web_1 python manage.py shell` cho BR14, số lần thu và trạng thái yêu cầu. HĐ #1 của D02 đã hủy, đề nghị D14 #10 vẫn chờ. Đã phục hồi vai trò thu ngân, danh mục, Rau xào, khu Sân và A01. Phiên bếp cũ vẫn hoạt động trong khi khóa tạm 15 phút. Chi tiết ở [biên bản FIX-05](docs/ultrareview/fixes/FIX-05.md#nghiệm-thu-trực-tiếp-trên-chrome-ngày-14122026).
- [ ] Sửa ca B07.2 theo yêu cầu tiếp theo của Khánh, ghi nhận góp ý câu chữ D04, thử K80 vật lý và xác nhận kết quả từng ca trước khi chốt commit. Chỉ cập nhật PLAN.md và biên bản FIX-05, không đổi source, không chạy lại bộ Django test trong phiên nghiệm thu này. Giữ stack thử và Chrome mở. Chưa stage, commit, push hay chuyển FIX-06.

### 14/12/2026 · Codex · Sửa bộ đếm B07.2 trên MH11

- [x] Viết ca `test_b07_2_mh11_counts_only_batches_that_sent_dish_lines` trong `apps/menu/tests.py`, xác nhận thất bại trước sửa trên PostgreSQL của `biafix05kh`. Sửa bộ đếm **Đã gọi** trong `apps/orders/views.py` dựa vào dòng món được gửi thành công.
- [x] Trên `biafix05kh`, `python manage.py test --noinput apps.menu.tests.MenuAdmin.test_b07_2_mh11_counts_only_batches_that_sent_dish_lines` đạt 1/1 sau sửa, `python manage.py test --noinput` đạt 187/187 trong 109,845 giây. `python manage.py check`, `makemigrations --check --dry-run` và `git diff --check` đạt.
- [x] Nạp lại riêng web thử trên cổng `18951`. D01 có sẵn một lượt hợp lệ, một lượt 0 dòng và ba dòng món. Chrome hiển thị **Đã gọi · 1 lượt**, tổng 470.000 đ, nháp trống. MH03 mở sẵn danh mục Món ăn ở cửa sổ quản lý. Chưa stage hoặc commit.
- [ ] Khánh nghiệm thu lại B07.2 trên Chrome. Dùng D01 để kiểm bộ đếm sau khi tải lại, hoặc thử chuẩn bị nháp trước khi ẩn danh mục và khôi phục danh mục sau khi thử. Xem [hồi quy B07.2](docs/ultrareview/fixes/FIX-05.md#hồi-quy-bộ-đếm-lượt-b072).

### 14/12/2026 · Codex · Thử lại B07.2 trên Chrome

- [x] Trên `biafix05kh` cổng `18951`, thêm một phần Rau xào vào nháp D01, ẩn Món ăn từ MH03 rồi gửi trên cùng tab MH11. Màn hình báo 0 dòng, giữ 1 lượt, các dòng #1–3 và tổng 470.000 đ. Đã hiện lại danh mục, xác minh Rau xào chọn được và nháp trống. Chrome để MH11 của D01 ở phía trước. Xem [hồi quy B07.2](docs/ultrareview/fixes/FIX-05.md#hồi-quy-bộ-đếm-lượt-b072).
- [x] Khánh (TV5) xác nhận đạt B07.2. Đã ghi xác nhận vào biên bản và tổng hợp điều kiện kỹ thuật cho commit demo. Các ca còn lại chờ xác nhận. Chỉ cập nhật tài liệu trong bước chốt này. Chưa stage hoặc commit.

### 14/12/2026 · Codex · Gói FIX-05 trên main theo yêu cầu của Khánh

- [x] Đối chiếu `git ls-remote --exit-code origin refs/heads/main` với HEAD trước commit. Cả hai ở `49c1dd2`. So từng tệp mã nguồn FIX-05 với stack thử đã đạt 187/187, cả 34 tệp khớp. Gói commit gồm tám mã FIX-05, bản sửa B07.2 Khánh đã nghiệm thu, migration `tables.0004`, hồi quy và biên bản.
- [ ] Khi triển khai demo, áp dụng `tables.0004` trên DB đích theo README. C10 còn chờ thử K80 thật, các ca khác chờ xác nhận nghiệm thu. Không đổi stack demo trong phiên đưa mã nguồn lên Git.

### 14/12/2026 · Codex · FIX-06 trên main từ 1780127

- [x] Đo trước sửa, tái hiện bằng test rồi sửa E03 trong apps/billing/views.py và E05 trong apps/reservations/services.py. Thêm test_fix06.py ở hai app. Cập nhật [findings](docs/ultrareview/findings.md) và [biên bản](docs/ultrareview/fixes/FIX-06.md).
- [x] Trên biafix06kh, chạy python manage.py check, makemigrations --check --dry-run, showmigrations tables, test apps.billing.test_fix06 apps.reservations.test_fix06 (9/9), test --pattern='test_fix0[1-5]*.py' (62/62), test (196/196). Chrome năm vai trò và tải 20 phiên cùng máy. git diff --check đạt.
- [x] Khánh đã xem các ca trên Chrome cổng 18961. Lượt nghiệm thu dùng A02 cho thao tác đặt, hủy và check-in.

### 14/12/2026 · Codex · Nghiệm thu FIX-06

- [x] Khánh (TV5) xác nhận FIX-06 đạt sau khi xem F06.1–F06.6. Cập nhật PLAN.md và [biên bản FIX-06](docs/ultrareview/fixes/FIX-06.md). Kiểm tra liên kết và git diff --check đạt. Chỉ sửa tài liệu, không chạy lại Django test.
- [ ] Trước Final Verification, rà các ca còn mở, giới hạn K80 và LAN, xác định bản tích hợp và chờ Khánh giao bước tiếp theo. Chưa commit hoặc push.

### 14/12/2026 · Codex · Gói FIX-06 trên main theo yêu cầu của Khánh

- [x] Đối chiếu bằng git ls-remote --exit-code origin refs/heads/main và git rev-parse HEAD trước commit, cùng ở 1780127. Dùng cmp xác nhận cả bốn tệp Python khớp bản đã đạt 196/196 trên biafix06kh. Gói gồm E03, E05, chín test mới và tài liệu nghiệm thu.
- [ ] Chờ Khánh giao Final Verification. Khi triển khai, nạp lại web và dựng lại reservations-clock theo README.

### 14/12/2026 · Codex · Final Verification trên main 3d7dec4

- [x] Kiểm tra cây làm việc sạch, đọc hồ sơ FIX-01–06. Dựng biafv71–74 bằng Podman Compose với web, reservations-clock, PostgreSQL và Redis riêng. Chạy build, migrate, seed_demo lặp, --scenario riêng, smoke.py, check, makemigrations --check --dry-run, showmigrations tables và test -v2. Đạt 196/196, chạy riêng apps.billing.test_fix01 đạt 8/8. Kiểm nâng cấp tables.0003 → 0004 và restart.
- [x] Chrome năm vai trò 18971, đối chiếu UR10, tranh chấp, ngắt kết nối, tải và phục hồi logic cùng PITR cục bộ. DB thử 18971 tự recovery sau thử WAL, worker tự chạy lại, dữ liệu UR10 khớp. Giữ bốn stack, bàn giao năm profile Chrome 18974. Không thay đổi stack 8000.
- [x] Bổ sung [báo cáo](docs/ultrareview/verification-report.md), ma trận, demo-readiness, manual-acceptance và evidence/final trong docs/ultrareview, cập nhật README của thư mục, findings, docs/traceability.md và PLAN.md. Chỉ thay tài liệu, không commit hoặc push.
- [ ] Chờ Khánh xác nhận theo checklist 18974. Đối chiếu với TV4 về tên món lúc in lại và tổng chuyển khoản vượt 12 chữ số. Kiểm E01 phiếu bếp, K80, tablet, LAN, kỳ quan sát, lưu kiểm toán và WAL độc lập trước kết luận rộng hơn.

### 14/12/2026 · Codex · Sửa hai S2 sau Final Verification và E01 bổ sung

- [x] Chỉnh apps/billing (models, services, views, tests), apps/reports (models, services), hai migration 0003, templates/bill.html, bill_detail.html, bill_rows.html và slip.html. Cập nhật README, docs/data-model.md, traceability, findings và trạng thái hồ sơ. Giữ hồ sơ nghiệm thu trước đó.
- [x] Dựng biafv75 từ 3d7dec4, seed_demo --scenario trước nâng cấp. Build lại web và reservations-clock với bản làm việc, migrate, showmigrations billing reports, check, makemigrations --check --dry-run, smoke.py đạt. Hai ca mới đạt, python manage.py test -v2 đạt 198/198 trong 116,062 giây. Kiểm Chrome và DB theo [kết quả sau sửa](docs/ultrareview/findings.md#kiem-tra-sau-sua). git diff --check đạt.
- [x] Khánh xác nhận hóa đơn #10, biên bản #2 và phiếu D01 trên Chrome 18975. Còn kiểm thiết bị thật, các NFR dài hạn và xác nhận của nhóm. Chưa migrate DB chính.

### 14/12/2026 · Codex · Chốt ba ca sau Final Verification

- [x] Ghi nhận Khánh duyệt hai S2 và nút In phiếu. Kiểm git status, git diff --check, git ls-remote origin refs/heads/main và git rev-parse HEAD. Trước khi tách hai gói, local và remote cùng 3d7dec4. Gói đầu là bằng chứng trước sửa, gói sau gồm code, hai migration, test và xác nhận phạm vi trên.
- [ ] Đối chiếu bản PDF Khánh cung cấp với bản tích hợp. Chưa đổi nguồn báo cáo chính, chưa nghiệm thu thiết bị vật lý.

### 14/12/2026 · Claude Code · MH21 chọn số lượng hủy hoặc đổi, chưa commit

- [x] Theo UC06 nhánh 2a và yêu cầu của Khánh, MH21 cho chọn số phần hủy hoặc đổi khi dòng có từ 2 phần. Thay lựa chọn chỉ hủy cả dòng ngày 11/12. Sửa templates/menu.html, static/screens/mh21.js, mh21.css, apps/orders/views.py và bốn test trong apps/kitchen/tests.py. Service, MH20, MH22 và đề nghị miễn phí giữ nguyên.
- [x] Stack riêng biamh21 cổng 18980: python manage.py test --noinput đạt 202/202 trong 120,283 giây. check và makemigrations --check --dry-run đạt. Trang MH11 dựng từ test client, mở trên trình duyệt 1024×768 và 375×812 cảm ứng: tóm tắt tiền, chặn 0, 4, 1.5 và ô trống, form gửi quantity 1 trên original 3, nút 44×44 px.
- [ ] Chưa thao tác qua phiên đăng nhập thật từ phục vụ tới quản lý duyệt và bếp. Khánh xem lại giao diện rồi quyết định commit.
- [x] Sau đó Khánh yêu cầu thu ô số lượng còn 44 px trong mh21.css. Đã đo 44×44 px khi cảm ứng, 36×36 px khi dùng chuột, số ba chữ số không bị cắt. Không chạy lại cả bộ test sau chỉnh CSS.
- [x] Báo cáo LaTeX đã sửa trên bản copy BaoCao-sua-14-12 ngoài repo: Chương 4, thiết kế CSDL, đặc tả theo decisions.md, ERD Chen và 15 ảnh mới. PDF 211 trang biên dịch không lỗi. Bản gốc giữ nguyên, TV1–TV4 chưa xác nhận.

### 14/12/2026 · Codex · Hồi quy MH21 trên biamh21

- [x] Trước sửa đã thử D01 qua ba phiên Chrome. Hủy 1/3 trà đá Chờ, đổi 1/2 trà đá Đang làm sau khi quản lý duyệt và xác nhận gửi 1 nước suối. Sau tải lại tổng 485.000 đ. Tái hiện nhập 0 rồi bấm + chọn nhầm cả dòng.
- [x] Sửa static/screens/mh21.js để cả hai nút đưa giá trị sai về 1, đổi nút đóng thành Quay lại trong templates/menu.html. Đồng bộ hai file lên stack 18980. Khởi động lại riêng web vì phản hồi JS thiếu 28 byte, kiểm tra bằng cmp khớp source.
- [x] Chrome 390×844 cảm ứng và 1024×768, cả Hủy món và Đổi món. Với dòng 2 phần, nhập 0, trống, 1.5 hoặc 3 rồi bấm + được 1, tăng lên 2 và giảm về 1, khóa đúng hai biên. Quay lại không gửi thao tác món.
- [x] python manage.py check và makemigrations --check --dry-run đạt. python manage.py test --noinput đạt 202/202 trong 131,623 giây. Chạy thêm Khanh/kiem_tra_demo.py của báo cáo qua stdin đạt 8/8 trong 10,163 giây. node --check static/screens/mh21.js và git diff --check đạt.
- [x] Khánh yêu cầu commit và push MH21 lên main, thay Hình 4.11.

### 14/12/2026 · Codex · Bàn giao MH21 và Hình 4.11

- [x] Tách data-mh21-reason trong templates/menu.html và static/screens/mh21.js để hai nút gợi ý không kích hoạt nhầm hộp thoại của workspace.js. Sau sửa, Chrome kiểm tra hai lý do, chế độ hủy và đổi trên 390×844 và 1024×768 đạt. python manage.py test apps.kitchen.tests.ChangeDialogQuantity --noinput đạt 4/4. Bộ 202 và 8 ca bổ sung ở trên chạy trước lần tách thuộc tính.
- [x] Thay Khanh/hinh/15-huy-mot-phan.png trong bản BaoCao-sua-14-12 ngoài repo. latexmk -xelatex biên dịch 211 trang, pdftotext -layout cho văn bản giữ nguyên. Đã xem trang in 179 và kiểm tra nút Quay lại. Không gửi yêu cầu hủy khi chụp ảnh.
- [ ] Nhóm xác nhận bản báo cáo dùng để nộp.
