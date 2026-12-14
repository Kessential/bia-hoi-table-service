# FIX-06 · MH34 và đồng bộ đặt bàn · 14/12/2026

**E03 và E05 · FIXED AND VERIFIED** trên PostgreSQL 17. Khánh (TV5) đã nghiệm thu đạt FIX-06 trên Chrome ngày 14/12/2026. Mốc trước sửa là main `1780127` sạch. Stack Podman Compose `biafix06kh` trên 127.0.0.1:18961 dùng bản sao, volume PostgreSQL, Redis và dữ liệu giả riêng. Đã áp dụng `tables.0004`. Đo cùng máy, loại thời gian tạo DB, migration, seed và đăng nhập. P95 dùng hạng làm tròn lên. Thời gian tính bằng ms, kích thước bằng byte trước nén. Mũi tên chỉ trước → sau.

## E03 · FR20, UC29, TC09-5

[MH34](../../../templates/shift.html) đọc tên người thu từng dòng. [shifts](../../../apps/billing/views.py) dùng `select_related("thu_ngan")` cho FK đơn, giữ thứ tự và điều kiện lọc trước khi tra chi tiết. Không đổi số tiền, lịch sử, mẫu V6 hay cách chốt. [Hai test](../../../apps/billing/test_fix06.py) kiểm số SQL khi tăng 1 lên 11 (trước sửa thất bại cả hai vai trò) và quyền sau đổi vai trò. Quản lý thấy biên bản cũ, thu ngân mới chỉ thấy của mình, tra chéo trả 404, người đã chuyển sang phục vụ nhận 403.

Django Client, mỗi ô bỏ 3 lượt đầu, đo 30 GET với CaptureQueriesContext. Mỗi phía 240/240 trả 200, đủ liên kết và tên, cùng kích thước. Không có timeout mạng trong phép đo nội tiến trình. CPU là trung vị thời gian CPU của tiến trình Python, RSS đỉnh 119520 → 119644 KiB.

| Vai trò · số dòng | SQL | Byte | Trung vị | P95 | Max | CPU |
|---|---:|---:|---:|---:|---:|---:|
| Quản lý 1 | 10→9 | 8864 | 8.78→10.75 | 12.38→11.75 | 12.39→11.88 | 7.47→9.06 |
| Thu ngân 1 | 9→8 | 8295 | 10.42→8.85 | 11.15→11.23 | 11.93→11.36 | 8.73→7.40 |
| Quản lý 11 | 20→9 | 10408 | 15.36→11.20 | 23.67→13.54 | 27.91→13.82 | 12.80→9.47 |
| Thu ngân 11 | 19→8 | 9839 | 12.28→12.60 | 17.04→13.37 | 19.42→13.69 | 10.51→10.86 |
| Quản lý 50 | 59→9 | 16492 | 42.02→17.84 | 53.98→20.66 | 57.18→23.61 | 34.84→15.47 |
| Thu ngân 50 | 58→8 | 15923 | 44.39→13.28 | 56.87→16.67 | 57.48→17.13 | 36.74→11.41 |
| Quản lý 100 | 109→9 | 24294 | 66.73→19.24 | 120.57→25.77 | 134.92→97.62 | 55.61→16.99 |
| Thu ngân 100 | 108→8 | 23725 | 67.55→16.43 | 80.69→36.95 | 107.28→38.70 | 55.42→14.67 |

Ở 100 dòng giảm 100 SQL mỗi vai trò, trung vị giảm 71,2% và 75,7%. Danh sách vẫn tăng HTML theo số dòng. Mẫu nhỏ có ô chậm hơn.

## E05 · BR03, BR12, TC03, TC12

[sweep](../../../apps/reservations/services.py) từng khóa và đối chiếu từng bàn. Nay chọn mọi bàn DA_DAT kể cả khu ngừng, cộng bàn có phiếu xác nhận hoặc check-in chưa dùng đến mốc giữ 30 phút. Không đặt cận dưới nên bắt được phiếu quá hạn sau gián đoạn. Giữ thứ tự PK, giao dịch từng bàn, đọc lại dưới khóa và gọi reconcile với giờ mới. Giữ nguyên ưu tiên check-in, khách đã trình diện, mốc quá 15 phút và khoảng cách 2 giờ. Bàn vừa vào ngưỡng sau truy vấn đầu có thể đợi vòng kế tiếp. Worker chờ 5 giây sau mỗi vòng. Cần build và nạp lại image reservations-clock khi triển khai theo README.

[7 test](../../../apps/reservations/test_fix06.py) gồm 8 bàn ngoài mốc giữ (49 lệnh với savepoint trước sửa, nay 1), rollback khi lưu bàn lỗi rồi chạy lại sync_reservations sau gián đoạn giả lập, phục hồi check-in và giải phóng DA_DAT mồ côi ở khu ngừng. Bốn cặp luồng PostgreSQL xuất phát cùng barrier cho sweep với đặt, mở, chuyển, gộp. Phiếu cũ KHONG_DEN, bàn lần lượt DA_DAT, CO_KHACH, CO_KHACH, DA_GOP. Không bảo đảm đã duyệt mọi thứ tự tranh chấp.

Seed 30 bàn còn 3 bàn cần đối chiếu, mở rộng thêm 90 bàn trống. Ca 1 đặt lại A01 giữ phiếu quá hạn mỗi lượt. Hai lượt đầu làm nóng và đếm SQL gồm giao dịch, 20 lượt đo riêng. Khóa là số SELECT FOR UPDATE. RSS đỉnh 118044 → 117844 KiB.

| Bàn · cập nhật | SQL | Khóa | Trung vị | P95 | Max | CPU | Giảm trung vị |
|---|---:|---:|---:|---:|---:|---:|---:|
| 30 · 0 | 180→18 | 30→3 | 177.556→17.359 | 199.404→20.433 | 203.046→20.720 | 105.070→10.515 | 90,2% |
| 30 · 1 | 181→25 | 30→4 | 147.405→24.964 | 188.443→28.480 | 190.619→31.697 | 82.982→14.787 | 83,1% |
| 120 · 0 | 720→18 | 120→3 | 644.762→16.171 | 1165.879→19.709 | 1384.906→23.449 | 354.444→9.505 | 97,5% |
| 120 · 1 | 721→25 | 120→4 | 640.706→23.110 | 810.781→31.493 | 847.255→32.581 | 358.943→13.654 | 96,4% |

Luồng khác giữ A01 200 ms. Khi rảnh, tổng vòng 382.354→20.056, câu khóa lâu nhất 201→0 ms theo độ phân giải log. Khi có việc, tổng 365.934→222.808, câu khóa 210→200 ms. Vẫn chờ đúng bàn cần cập nhật. Chưa đo 120 bàn đồng loạt có phiếu.

## Tải và realtime · PARTIAL

Bảng 4.5 báo cáo nhóm, TC-NFR01/02/03/05/06. 20 phiên độc lập cùng tài khoản phục vụ, 30 order với tổng so_khach kiểm trực tiếp. Daphne riêng trên loopback, DB tải không chạy worker. Mỗi hàng bỏ 20 lượt khởi động, đo 5 đợt × 20 đồng thời, timeout 10 giây. Đọc fragment MH10, ghi mỗi phiên một món ở bàn riêng, kiểm 120 dòng mới kể cả khởi động. Chạy liên tiếp, giữ dữ liệu giữa các hàng. CPU toàn máy trung bình từ /proc/stat, RSS Daphne lớn nhất trong 6 mẫu tính bằng MiB.

| Khách · tải | Trung vị | P95 | Max | Byte trung vị | CPU % | RSS |
|---|---:|---:|---:|---:|---:|---:|
| 160 đọc | 637.33→587.85 | 800.67→807.25 | 806.94→818.12 | 97674 | 28.6→22.0 | 132.46→137.66 |
| 160 ghi | 233.90→233.90 | 283.64→277.09 | 306.62→281.90 | 147 | 46.6→46.8 | 132.89→139.63 |
| 178 đọc | 731.17→695.93 | 958.64→906.37 | 968.34→907.65 | 82436 | 44.1→32.5 | 139.13→145.72 |
| 178 ghi | 227.18→270.96 | 268.81→369.66 | 277.49→402.12 | 147 | 44.1→65.4 | 139.29→146.06 |

800/800 lượt chính thành công. P95 ghi 178 tăng 37,5% cùng lúc CPU tăng. Hai đường tải không gọi MH34 hay sweep. Không kết luận nguyên nhân từ một cặp đo.

Đo lại bằng hai image cùng stack theo thứ tự bản mới trước, bản gốc sau. 800/800 lượt chính tiếp theo không lỗi hoặc timeout. Bảng vẫn viết theo chiều gốc → mới. P95 ghi 178 giảm 10,7% trong lần này, ngược chiều lần đầu. Chưa chứng minh hồi quy hoặc cải thiện tải chung.

| Khách · tải | Trung vị | P95 | Max | Byte trung vị | CPU % | RSS |
|---|---:|---:|---:|---:|---:|---:|
| 160 đọc | 770.87→592.87 | 875.35→991.53 | 883.83→997.57 | 97674 | 25.1→26.8 | 132.37→133.57 |
| 160 ghi | 221.72→231.45 | 263.36→277.85 | 270.94→294.39 | 147 | 43.0→47.7 | 133.81→135.18 |
| 178 đọc | 721.89→706.24 | 939.81→911.07 | 947.11→922.30 | 82436 | 38.8→41.2 | 142.39→144.24 |
| 178 ghi | 242.72→228.22 | 304.11→271.55 | 327.95→277.17 | 147 | 47.3→43.1 | 142.77→144.60 |

ASGI communicator qua Redis nhận refresh của bếp sau POST lần đầu 39.42→45.77 ms và sau đóng/mở lại 30.61→39.97 ms. Đây là thời gian tới sự kiện. Chưa đo tới DOM cho 20 lượt trên LAN, mất Wi-Fi thật hay CPU đỉnh trên máy chủ riêng. board.js gửi heartbeat và refresh mỗi 4 giây khi trực tuyến, thử kết nối lại sau 1 giây. billing-live.js lấy HTML khi mở socket, có sự kiện hoặc tab hiện lại, đối chiếu trạng thái và bảo vệ form đã sửa, kết nối lại sau 5 giây. Cả hai dừng thử lại với 4403.

## Khảo sát bổ sung

Django Client, bỏ 1 GET rồi đo 10, P95 trùng max. SQL và byte không đổi. MH30 chi tiết đo riêng khi kiểm chéo hai image, cùng quy trình. Tất cả trả 200.

| Trang | SQL | Byte | Trung vị | P95 = max |
|---|---:|---:|---:|---:|
| MH06 | 15 | 7705 | 13.25→13.26 | 14.89→19.07 |
| MH22 | 8 | 8668 | 11.07→17.02 | 11.54→22.41 |
| MH22 fragment | 6 | 4338 | 9.02→8.63 | 9.24→10.14 |
| MH30 hàng đợi ?order=0 | 13 | 7419 | 17.72→16.87 | 26.44→18.86 |
| MH30 D02 | 16 | 22043 | 26.94→18.05 | 34.33→22.79 |
| MH33 | 14 | 17360 | 20.37→20.07 | 22.58→21.07 |
| MH10 | 15 | 81054 | 20.85→23.81 | 22.37→27.86 |
| MH10 fragment | 13 | 68866 | 19.76→19.56 | 22.20→22.26 |
| MH11 D01 | 11 | 18771 | 13.77→14.41 | 15.28→15.44 |
| MH20 | 9 | 19762 | 15.49→17.42 | 17.92→18.98 |
| MH20 fragment | 5 | 15066 | 11.27→11.40 | 12.37→12.95 |

**MEASURED, NO CHANGE NEEDED** với quy mô mẫu cho các trang bổ sung. **OPEN** ở quy mô lịch sử dài. MH22 lọc hoạt động trong ngày bằng Python, MH33 duyệt toàn bộ ChiTietHoaDon và MH34 vẫn dựng toàn danh sách. Chưa đo tăng trưởng dài ngày để quyết định phân trang hay đổi truy vấn. Không thêm cache, index, migration hoặc thư viện.

## Hồi quy và nghiệm thu

- PostgreSQL đạt 9/9 test mới, 62/62 theo mẫu test_fix0[1-5]*.py và 196/196 toàn bộ trong 118,698 giây, gồm 187 test cũ. check sạch, makemigrations --check --dry-run không có thay đổi, git diff --check đạt. Bốn file Python đã đối chiếu với bản chạy. Kiểm chéo hai image xác nhận 1→11 dòng MH34 giữ 9/8 SQL sau sửa và sweep 30 bàn giảm 180→18. Tài liệu thay đổi gồm biên bản này, [findings](../findings.md) và [PLAN](../../../PLAN.md).
- Chrome thật, năm hồ sơ riêng trên cổng 18961. MH34 quản lý và thu ngân cùng thấy 12 biên bản trước và sau (1 mẫu và 11 biên bản giả bổ sung). MH02 lưu A01 lúc 21:20 cho 2 khách ngày 14/12, MH01 hiện phiếu và MH10 chuyển Đã đặt. Worker vẫn chạy nên trạng thái có thể đổi sau mốc chờ. MH11 D01 gửi Ngô chiên demo, tổng 515.000 đ, MH20 có dòng #32. MH30 thu D02 bằng tiền mặt, MH33 hiện HĐ #1 đã thanh toán 453.600 đ, MH06 tăng từ 703.080 lên 1.156.680 đ.
- Tiến trình mở Chrome đầu tiên kết thúc trong lúc kiểm thử. Đã mở lại năm hồ sơ bằng dịch vụ người dùng và xác minh phiên, đưa danh sách MH34 lên trước. Stack thử, DB đo riêng và cửa sổ giữ lại. Khi bấm liên kết cần dùng đúng hồ sơ theo vai trò.
- **BLOCKED** với C10 cần máy K80 thật. Cần rà các ca tồn từ FIX-01–05, thống nhất xử lý giới hạn thiết bị và LAN, xác định phiên bản tích hợp và được Khánh cho phép trước Final Verification. Chưa chuyển giai đoạn.

## Khánh xác nhận đạt F06.1–F06.6 ngày 14/12/2026

- F06.1–F06.2 · Quản lý xem 12 biên bản và tải lại chi tiết. Thu ngân xem biên bản của mình. Cả 12 bản cùng người thu nên bằng chứng từ chối xem chéo đến từ test PostgreSQL.
- F06.3–F06.4 · Đặt A02 lúc 21:50 cho hai khách, hủy rồi thấy bàn trống. Đặt lại và check-in lúc 21:38, MH01 ghi nhận khách đến và MH10 vẫn giữ bàn.
- F06.5 · D01 gửi thêm Đậu chiên, MH20 nhận dòng #33 một lần. MH11 hiện 3 lượt, 5 món, 555.000 đ.
- F06.6 · MH33 hiện D02 đã thanh toán 453.600 đ, MH06 hiện doanh thu 1.156.680 đ.
