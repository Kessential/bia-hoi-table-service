const payment = document.getElementById("payment");
const total = Number(payment.dataset.total);
const method = payment.elements.method;
const cash = payment.elements.cash;
const transfer = payment.elements.transfer;
const message = document.getElementById("payment-info");
const qr = document.getElementById("qr");

function updatePayment() {
    const received = Number(cash.value);
    const bank = Number(transfer.value);
    const valid = cash.validity.valid && transfer.validity.valid && (
        (method.value === "TIEN_MAT" && bank === 0 && received >= total) ||
        (method.value === "CHUYEN_KHOAN" && received === 0 && bank === total) ||
        (method.value === "KET_HOP" && bank > 0 && received > 0 && bank + received === total)
    );
    payment.querySelector("button").disabled = !valid || Boolean(payment.dataset.blocked);
    message.textContent = valid ? "Tiền thừa: " + (received + bank - total).toLocaleString("vi-VN") + " đ"
                                : "Kiểm tra số tiền và xác nhận khoản chuyển đã nhận.";
    qr.hidden = !(payment.dataset.qr && bank > 0 && bank <= total && method.value !== "TIEN_MAT");
    if (!qr.hidden) qr.src = payment.dataset.qr + "?amount=" + bank;
}

method.addEventListener("change", () => {
    if (method.value === "CHUYEN_KHOAN") {
        cash.value = 0;
        transfer.value = total;
    } else if (method.value === "TIEN_MAT") {
        transfer.value = 0;
    }
    updatePayment();
});
payment.addEventListener("input", updatePayment);
updatePayment();
