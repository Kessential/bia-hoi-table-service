# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Người đánh giá quan trọng nhất là hội đồng chấm bài tập lớn. Họ xem giao diện qua buổi demo trực tiếp và qua ảnh chụp trong báo cáo nhóm ([main-1.pdf](main-1.pdf)), nên cần nhìn là hiểu quy trình và quy tắc nghiệp vụ. Người dùng trong kịch bản là năm vai trò của nhà hàng: lễ tân, phục vụ, bếp, thu ngân và quản lý (xác nhận 10/12/2026).

## Product Purpose

Hệ thống quản lý phục vụ bàn cho một nhà hàng: đặt bàn, mở bàn, gọi món theo lượt, bếp chế biến, hủy hoặc đổi món có duyệt, chuyển và gộp bàn, thanh toán (chia hóa đơn, VietQR, hóa đơn điện tử) và đối soát ca. Thành công nghĩa là diễn lại trọn kịch bản mục 9 của kế hoạch nhóm, mỗi quy tắc BR được kiểm tra phía máy chủ và thấy rõ trên giao diện.

## Operating Context

- Nhà hàng “Sen Việt” là tên hư cấu trong báo cáo. Chưa xác định kiểu quán hay không gian, nên giao diện không gắn với một loại hình quán cụ thể.
- Thiết bị ưu tiên là tablet ngang 8–11 inch (NFR08), có kiểm tra thêm điện thoại và máy tính. Demo chạy trên máy cá nhân của TV5 bằng Podman Compose.
- Trạng thái đồng bộ thời gian thực giữa các vai trò qua WebSocket. Khi mất kết nối, màn hình đọc lại trạng thái từ máy chủ.

## Capabilities and Constraints

- Django Templates, Bootstrap cục bộ, CSS dùng chung trong `static/service.css`, JavaScript thuần. Không thêm framework frontend.
- Bố cục từng màn hình giữ theo khung mockup chương 3 của báo cáo (Hình 3.19–3.35): MH10 lưới bàn kèm panel chi tiết, MH11 thực đơn kèm order, MH20 ba cột Chờ / Đang làm / Xong, MH30 ba cột, MH41/MH42 là hộp thoại.
- Màu trạng thái bàn theo Bảng 3.26: Trống xanh lá, Đã đặt vàng, Có khách xanh dương, Chờ thanh toán cam, Đã gộp tím, Đang dọn xám.
- Không hiển thị mã MH, UC, BR trên giao diện. Lý do khóa thao tác viết bằng lời (xác nhận 10/12/2026).
- Nhãn giao diện bằng tiếng Việt có dấu. Tiền là số nguyên VND, hiển thị có dấu chấm ngăn cách hàng nghìn.
- Tên trường form, URL và thuộc tính `data-*` mà `static/board.js`, `static/menu.js` đang dùng phải giữ nguyên để không làm hỏng 71 ca kiểm thử.

## Brand Commitments

- Hướng thị giác là chuẩn phần mềm POS nhà hàng, làm chỉn chu, không mang thế giới riêng (Khánh chọn ngày 10/12/2026). Thước đo độ hoàn thiện: Toast POS, Square for Restaurants, Sapo FnB / KiotViet, Lightspeed Restaurant. Dùng làm chuẩn chất lượng, không sao chép giao diện hay nhận diện của các sản phẩm này.

## Evidence on Hand

- Dữ liệu demo giả theo kịch bản báo cáo: bàn B01–B12, order ORD-1024, nhân viên phục vụ Nguyễn Minh Anh, thực đơn MN01–MN14.
- Chưa có logo, ảnh món ăn hay nhận diện thương hiệu thật. Không bịa thêm.

## Product Principles

1. Trạng thái bàn và món phải đọc được trong một cái liếc.
2. Thao tác bị khóa luôn nói rõ lý do bằng lời, không chỉ làm mờ.
3. Màn hình trình diễn được trước hội đồng mà không cần giải thích thêm.
4. Giữ đúng khung giao diện đã nộp trong báo cáo; cải thiện nằm ở độ chính xác và cảm giác, không đổi cấu trúc.

## Accessibility & Inclusion

Nút, ô nhập và tab cao 36 px; nút chính lớn cao 40 px (Khánh chốt ngày 11/12/2026 theo canvas, chấp nhận thấp hơn mức 44 px khuyến nghị cho màn cảm ứng). Màu trạng thái luôn đi kèm nhãn chữ. Độ tương phản chữ đạt WCAG AA.
