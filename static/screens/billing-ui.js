// Dùng chung cho thanh toán (MH30) và đối soát ca (MH34): ô tiền có dấu chấm
// ngăn cách. Đồng hồ và trạng thái mạng nằm trong static/topbar.js. Ô [data-money] hiển thị
// 1.033.182 nhưng gửi lên máy chủ 1033182 để IntegerField của form nhận đúng.
(() => {
    const actions = document.getElementById("table-actions");
    const loss = actions?.querySelector(".loss-step");
    if (loss) {
        const menu = actions.querySelector(".actions-step");
        const open = menu.querySelector("[data-loss-open]");
        const showStep = showLoss => {
            menu.hidden = showLoss;
            loss.hidden = !showLoss;
            actions.setAttribute("aria-labelledby", showLoss ? "loss-heading" : "actions-heading");
            if (actions.open) (showLoss ? loss.querySelector("input[name=reason]") : open).focus();
        };
        open.addEventListener("click", () => showStep(true));
        loss.querySelector(".back-list").addEventListener("click", () => showStep(false));
        actions.addEventListener("close", () => {
            loss.querySelector("form").reset();
            showStep(false);
        });
    }

    const digits = value => String(value).replace(/\D/g, "").replace(/^0+(?=\d)/, "").slice(0, 12);
    const group = value => value.replace(/\B(?=(\d{3})+(?!\d))/g, ".");
    window.moneyValue = input => Number(digits(input.value) || 0);
    window.formatVnd = amount => {
        const sign = amount < 0 ? "−" : "";
        return sign + group(String(Math.abs(Math.trunc(amount))));
    };

    function format(input) {
        const before = input.value;
        const caret = input.selectionStart ?? before.length;
        const kept = digits(before.slice(0, caret)).length;
        const raw = digits(before);
        const next = raw ? group(raw) : "";
        if (next === before) return;
        input.value = next;
        if (document.activeElement !== input) return;
        let pos = 0;
        for (let seen = 0; pos < next.length && seen < kept; pos += 1) {
            if (/\d/.test(next[pos])) seen += 1;
        }
        input.setSelectionRange(pos, pos);
    }

    for (const input of document.querySelectorAll("[data-money]")) {
        format(input);
        input.addEventListener("input", () => format(input));
    }
    // Pha nổi bọt trên document chạy sau các kiểm tra của form; bỏ qua nếu form đã chặn gửi.
    document.addEventListener("submit", event => {
        if (event.defaultPrevented) return;
        for (const input of event.target.querySelectorAll("[data-money]")) input.value = digits(input.value);
    });
})();
