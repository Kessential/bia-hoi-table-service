// Duyệt ngoại lệ thanh toán (quản lý): chọn nguồn lý do cho giảm giá, bắt buộc lý do khi
// hủy hóa đơn hoặc từ chối. Máy chủ vẫn kiểm tra quyền, trạng thái và lý do (services.decide).
(() => {
    for (const form of document.querySelectorAll("[data-mh33]")) {
        const kind = form.dataset.mh33;
        const text = form.elements.reason;
        const own = form.querySelector("[data-own]");
        const error = form.querySelector(".field-error");
        const message = error.querySelector("[data-error-text]");
        form.noValidate = true;  // tự báo lỗi bằng lời thay cho bong bóng của trình duyệt

        const useRequest = () => form.querySelector("[data-source]:checked")?.value === "request";

        function sync() {
            if (!own) return;
            own.hidden = useRequest();
            text.disabled = useRequest();
            text.required = !useRequest();
        }

        function fail(note) {
            message.textContent = note;
            error.hidden = false;
            text.setAttribute("aria-invalid", "true");
            text.focus();
        }

        function clear() {
            error.hidden = true;
            text.removeAttribute("aria-invalid");
        }

        for (const radio of form.querySelectorAll("[data-source]")) {
            radio.addEventListener("change", () => {
                clear();
                sync();
                if (!useRequest()) text.focus();
            });
        }
        text.addEventListener("input", () => { if (text.value.trim()) clear(); });

        form.addEventListener("submit", event => {
            const deny = event.submitter?.hasAttribute("data-deny");
            if (own && deny && useRequest()) {
                // Lý do của người gửi chỉ dùng để duyệt; từ chối cần lý do riêng.
                event.preventDefault();
                form.querySelector("[data-source][value=own]").checked = true;
                sync();
                fail("Nhập lý do từ chối.");
                return;
            }
            if ((!own || !useRequest()) && !text.value.trim()) {
                event.preventDefault();
                fail(kind === "HUY_HOA_DON" && !deny
                    ? "Nhập lý do trước khi xác nhận hủy hóa đơn."
                    : deny ? "Nhập lý do từ chối." : "Nhập lý do quyết định.");
                return;
            }
            // Chặn bấm lặp; máy chủ vẫn bỏ qua yêu cầu đã có quyết định.
            setTimeout(() => { for (const b of form.querySelectorAll("button")) b.disabled = true; }, 0);
        });
        sync();
    }
})();
