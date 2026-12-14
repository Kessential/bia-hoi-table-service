// MH30 Thanh toán: tab hình thức, ô tiền mặt, VietQR cho phần chuyển khoản,
// dòng trạng thái và nút Thu. Máy chủ vẫn kiểm tra lại số tiền, phương thức,
// yêu cầu chờ duyệt và chống thu hai lần (services.pay); phần này chỉ giúp nhập đúng.
(() => {
    const payment = document.getElementById("payment");
    if (!payment) return;
    const total = Number(payment.dataset.total);
    const blocked = Boolean(payment.dataset.blocked);
    const cash = payment.elements.cash;
    const transfer = payment.elements.transfer;
    const button = payment.querySelector("[data-pay]");
    const cashRow = payment.querySelector("[data-cash-row]");
    const cashLabel = payment.querySelector("[data-cash-label]");
    const qrRow = payment.querySelector("[data-qr-row]");
    const qr = document.getElementById("qr");
    const qrAmount = payment.querySelector("[data-qr-amount]");
    const status = document.getElementById("payment-info");
    const statusText = status.querySelector("[data-status-text]");
    const statusAmount = status.querySelector("[data-status-amount]");
    const vnd = amount => window.formatVnd(amount) + " đ";
    let lastQr = qr.getAttribute("src") || "";  // ảnh ban đầu đã là QR cho toàn bộ tổng tiền

    const method = () => payment.querySelector("input[name=method]:checked")?.value || "TIEN_MAT";

    function show(state, text, amount) {
        status.dataset.state = state;
        statusText.textContent = text;
        statusAmount.textContent = amount === undefined ? "" : vnd(amount);
    }

    function update() {
        const kind = method();
        const given = window.moneyValue(cash);
        let bank = 0;
        let valid = false;
        cashRow.hidden = kind === "CHUYEN_KHOAN";
        cash.required = !cashRow.hidden;
        if (cashRow.hidden) cash.value = "0";
        cashLabel.textContent = kind === "KET_HOP" ? "Phần tiền mặt khách đưa" : "Tiền mặt khách đưa";
        if (kind === "TIEN_MAT") {
            valid = given >= total;
            if (!cash.value) show("short", "Nhập số tiền khách đưa.");
            else if (!valid) show("short", "Còn thiếu", total - given);
            else if (given > total) show("ok", "Đủ tiền · trả lại khách", given - total);
            else show("ok", "Đã đủ số tiền", total);
        } else if (kind === "CHUYEN_KHOAN") {
            bank = total;
            valid = total > 0;
            show("ok", "Đã đủ số tiền", total);
        } else {
            bank = total - given;
            valid = given > 0 && bank > 0;
            if (!cash.value || given === 0) show("short", "Nhập phần tiền mặt, phần còn lại chuyển khoản.");
            else if (bank <= 0) show("short", "Tiền mặt phải nhỏ hơn tổng để chuyển phần còn lại.");
            else show("ok", "Đã đủ số tiền", total);
        }
        transfer.value = String(Math.max(bank, 0));
        qrRow.hidden = !(bank > 0 && bank <= total);
        if (!qrRow.hidden) {
            qrAmount.textContent = vnd(bank);
            const src = payment.dataset.qr + "?amount=" + bank;
            if (src !== lastQr) {
                qr.src = src;
                qr.alt = qr.alt.replace(/chuyển khoản [\d.]+ đồng/, "chuyển khoản " + window.formatVnd(bank) + " đồng");
                lastQr = src;
            }
        }
        button.disabled = !valid || blocked;
    }

    for (const radio of payment.querySelectorAll("input[name=method]")) {
        radio.addEventListener("change", () => {
            if (cashRow.hidden) cash.value = "";
            update();
            if (method() !== "CHUYEN_KHOAN") cash.focus();
        });
    }
    cash.addEventListener("input", update);
    payment.addEventListener("submit", event => {
        update();
        if (button.disabled) { event.preventDefault(); return; }
        // Khóa nút sau khi trình duyệt đã lấy action=pay; máy chủ vẫn chống thu hai lần.
        setTimeout(() => { button.disabled = true; }, 0);
    });
    update();

    // Chia hóa đơn nằm trong hộp thoại riêng (screens/mh31.js).

    // Hóa đơn điện tử: bỏ chọn thì ẩn và không gửi các ô doanh nghiệp.
    const einvoice = document.querySelector("[data-einvoice]");
    const company = document.querySelector("[data-company]");
    if (einvoice && company) {
        const sync = () => {
            company.hidden = !einvoice.checked;
            for (const input of company.querySelectorAll("input")) input.disabled = !einvoice.checked;
        };
        einvoice.addEventListener("change", () => {
            sync();
            if (einvoice.checked) company.querySelector("input")?.focus();
        });
        sync();
    }
})();
