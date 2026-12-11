// MH34 Đối soát và chốt ca: tính lại chênh lệch két ngay khi nhập quỹ đầu ca
// hoặc tiền thực đếm, ẩn ô giải trình khi két khớp và nhắc giải trình trước khi
// chốt ca có chênh lệch. Máy chủ (apps/reports/services.shift) vẫn tính lại và
// từ chối chốt ca lệch két khi thiếu giải trình.
(() => {
    for (const button of document.querySelectorAll("[data-print]")) {
        button.addEventListener("click", () => window.print());
    }
    const form = document.getElementById("shift-form");
    const panel = document.querySelector(".mh34-cash");
    if (!form || !panel) return;
    const opening = form.querySelector("[data-opening]");
    const counted = form.querySelector("[data-counted]");
    const note = form.elements.note;
    const noteRow = form.querySelector("[data-note-row]");
    const diffSlot = form.querySelector("[data-diff]");
    const expectedText = form.querySelector("[data-expected-text]");
    const readyCash = document.querySelector("[data-ready-cash]");
    const hasReport = panel.dataset.cash !== undefined;
    const vnd = amount => window.formatVnd(amount) + " đ";
    const checkIcon = '<svg class="icon icon-sm" viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12l5 5 9-10"/></svg>';
    const icon = path => `<svg class="icon" viewBox="0 0 24 24" aria-hidden="true"><path d="${path}"/></svg>`;
    const okPath = "M5 12l5 5 9-10";
    const warnPath = "M12 8v5M12 16.5h.01M10.3 3.9L2.5 18a2 2 0 0 0 1.7 3h15.6a2 2 0 0 0 1.7-3L13.7 3.9a2 2 0 0 0-3.4 0z";
    const waitPath = "M12 7v5l3 2M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18z";
    let stale = !hasReport;
    let needsNote = false;  // chỉ chặn ở trình duyệt khi đã biết chắc két lệch

    function chip(kind, html) {
        diffSlot.innerHTML = `<span class="chip mh34-chip ${kind}">${html}</span>`;
    }
    function ready(kind, path, text) {
        readyCash.innerHTML = `<span class="ck ${kind}">${icon(path)}${text}</span>`;
    }

    function update() {
        needsNote = false;
        if (stale || !opening.value || !counted.value) {
            noteRow.hidden = false;
            if (stale && hasReport) {
                expectedText.textContent = "—";
                chip("", "Giờ ca hoặc thu ngân đã đổi, bấm Tính lại đối soát");
                ready("ck-wait", waitPath, "Cần tính lại đối soát két");
            }
            return;
        }
        const expected = window.moneyValue(opening) + Number(panel.dataset.cash) - Number(panel.dataset.refund);
        const diff = window.moneyValue(counted) - expected;
        expectedText.textContent = vnd(expected);
        noteRow.hidden = diff === 0;
        needsNote = diff !== 0;
        if (diff === 0) {
            chip("mh34-ok", checkIcon + "0 đ · két khớp, không cần giải trình");
            ready("", okPath, "Két tiền mặt khớp");
        } else {
            const text = diff < 0 ? vnd(diff) + " · thiếu tiền, cần giải trình" : "+" + vnd(diff) + " · thừa tiền, cần giải trình";
            chip("mh34-bad", text);
            ready("ck-warn", warnPath, "Két lệch " + vnd(diff) + ", cần giải trình");
        }
    }

    for (const input of form.querySelectorAll("[data-stale], input[type=datetime-local]")) {
        input.addEventListener("change", () => { if (hasReport) { stale = true; update(); } });
    }
    opening.addEventListener("input", update);
    counted.addEventListener("input", update);
    form.addEventListener("submit", event => {
        if (event.submitter?.value !== "confirm") return;
        if (needsNote && !note.value.trim()) {
            event.preventDefault();
            noteRow.hidden = false;
            note.setAttribute("aria-invalid", "true");
            note.focus();
            note.setCustomValidity("Cần ghi giải trình chênh lệch két trước khi chốt ca.");
            note.reportValidity();
        }
    });
    note.addEventListener("input", () => { note.setCustomValidity(""); note.removeAttribute("aria-invalid"); });
    update();
})();
