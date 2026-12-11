// Chia hóa đơn trên màn Thanh toán (D2 trong docs/decisions.md): chỉ chia phần hiển thị,
// không lưu hóa đơn con, vẫn thu một lần. Phần này tính trước để thu ngân xem; máy chủ tính
// lại bằng Decimal ROUND_HALF_UP (services.split_items, services.divide) khi bấm Áp dụng.
// Tiền tính bằng BigInt (số nguyên đồng), không dùng số thực.
(() => {
    const dialog = document.querySelector("[data-split]");
    if (!dialog) return;
    const form = dialog.querySelector("form");
    const big = name => BigInt(dialog.dataset[name] || "0");
    const total = big("total");
    const columns = { base: big("base"), fee: big("fee"), discount: big("discount"), vat: big("vat") };
    const vnd = value => window.formatVnd(Number(value));
    const apply = form.querySelector("[data-split-apply]");
    const sumText = form.querySelector("[data-split-sum]");
    const ok = form.querySelector("[data-split-ok]");
    const why = form.querySelector("[data-split-why]");
    const whyText = form.querySelector("[data-split-why-text]");
    const tabs = [...form.querySelectorAll("[data-split-tab]")];
    const count = form.elements.count;
    const countOut = form.querySelector("[data-count] output");
    const shares = form.querySelector("[data-shares]");
    const lines = [...form.querySelectorAll("[data-split-line]")].map(row => ({
        row,
        qty: Number(row.dataset.qty),
        amount: BigInt(row.dataset.amount),
        field: row.querySelector("input[type=hidden]"),
        left: row.querySelector("[data-left]"),
        steps: [...row.querySelectorAll("[data-part]")],
        parts: [0, 0],
    }));
    let mode = "items";

    // Làm tròn nửa lên cho số không âm: round(a × w / m).
    const share = (a, w, m) => (m === 0n ? 0n : (2n * a * w + m) / (2n * m));
    // Phân bổ cộng dồn như services.allocate: tổng các phần bằng đúng value.
    function allocate(value, weights) {
        const whole = weights.reduce((s, w) => s + w, 0n);
        let running = 0n, previous = 0n;
        return weights.map(w => {
            running += w;
            const current = share(value, running, whole);
            const part = current - previous;
            previous = current;
            return part;
        });
    }

    function setLocked(locked, reason) {
        apply.setAttribute("aria-disabled", String(locked));
        if (locked) apply.setAttribute("aria-describedby", "split-why");
        else apply.removeAttribute("aria-describedby");
        why.hidden = !locked;
        whyText.textContent = reason || "";
        ok.hidden = locked;
    }

    function renderItems() {
        let leftTotal = 0;
        for (const line of lines) {
            const left = line.qty - line.parts[0] - line.parts[1];
            leftTotal += left;
            line.left.hidden = left <= 0;
            line.left.textContent = "Còn " + left;
            line.steps.forEach((step, i) => {
                step.querySelector("output").textContent = line.parts[i];
                step.querySelector("[data-step='-1']").setAttribute("aria-disabled", String(line.parts[i] <= 0));
                step.querySelector("[data-step='1']").setAttribute("aria-disabled", String(left <= 0));
            });
            line.field.value = line.parts
                .map((q, i) => (q > 0 ? `${i + 1}:${q}` : ""))
                .filter(Boolean)
                .join(",");
        }
        const units = [0, 1].map(i => lines.reduce((s, l) => s + l.parts[i], 0));
        // Tỷ trọng phần i = Σ thành tiền × số phần / số lượng (như máy chủ); nhân cả hai vế
        // với bội chung nhỏ nhất của các số lượng để giữ số nguyên.
        const lcm = lines.reduce((m, l) => { const g = gcd(m, BigInt(l.qty)); return (m / g) * BigInt(l.qty); }, 1n);
        const scaled = [0, 1].map(i => lines.reduce((s, l) => s + (l.amount * BigInt(l.parts[i]) * lcm) / BigInt(l.qty), 0n));
        const whole = columns.base * lcm;
        const done = leftTotal === 0;
        const result = [0, 1].map(() => ({}));
        for (const [name, value] of Object.entries(columns)) {
            const values = done
                ? allocate(value, scaled)
                : scaled.map(w => share(value, w, whole));
            values.forEach((v, i) => { result[i][name] = v; });
        }
        result.forEach((r, i) => {
            r.units = units[i];
            r.total = r.base + r.fee - r.discount + r.vat;
            const box = form.querySelector(`[data-split-part="${i + 1}"]`);
            for (const el of box.querySelectorAll("[data-v]")) {
                const key = el.dataset.v;
                const v = r[key];
                el.textContent = key === "units" ? String(v) : key === "discount" ? (v > 0n ? "−" + vnd(v) : "0") : vnd(v);
            }
        });
        const [a, b] = result.map(r => vnd(r.total) + " đ");
        if (!done) {
            sumText.textContent = `Phần 1: ${a} · Phần 2: ${b}`;
            setLocked(true, `Còn ${leftTotal} phần món chưa được phân bổ`);
        } else if (units[0] === 0 || units[1] === 0) {
            sumText.textContent = `Phần 1: ${a} · Phần 2: ${b}`;
            setLocked(true, `Phần ${units[0] === 0 ? 1 : 2} chưa có món`);
        } else {
            sumText.textContent = `Chia 2 phần: ${a} và ${b}`;
            setLocked(false);
        }
    }

    function gcd(x, y) {
        while (y) [x, y] = [y, x % y];
        return x;
    }

    function renderEqual() {
        const n = Number(count.value);
        countOut.textContent = n;
        const box = form.querySelector("[data-count]");
        box.querySelector("[data-step='-1']").setAttribute("aria-disabled", String(n <= 2));
        box.querySelector("[data-step='1']").setAttribute("aria-disabled", String(n >= 10));
        const each = total / BigInt(n);
        const last = total - each * BigInt(n - 1);
        shares.replaceChildren(...Array.from({ length: n }, (_, i) => {
            const li = document.createElement("li");
            const name = document.createElement("span");
            name.textContent = `Người ${i + 1}`;
            const isLast = i === n - 1;
            if (isLast && last !== each) {
                const extra = document.createElement("span");
                extra.className = "mh31-hint";
                extra.textContent = ` · gồm ${vnd(last - each)} đ phần lẻ`;
                name.append(extra);
            }
            const amount = document.createElement("strong");
            amount.textContent = vnd(isLast ? last : each) + " đ";
            li.append(name, amount);
            return li;
        }));
        sumText.textContent = last === each
            ? `Chia ${n} người, mỗi người ${vnd(each)} đ`
            : `Chia ${n} người: ${n - 1} phần ${vnd(each)} đ và 1 phần ${vnd(last)} đ`;
        setLocked(false);
    }

    function render() {
        apply.value = mode;
        if (mode === "items") renderItems();
        else renderEqual();
    }

    function select(next, focus) {
        mode = next;
        for (const tab of tabs) {
            const on = tab.dataset.splitTab === mode;
            tab.setAttribute("aria-selected", String(on));
            tab.tabIndex = on ? 0 : -1;
            form.querySelector(`[data-split-panel="${tab.dataset.splitTab}"]`).hidden = !on;
            if (on && focus) tab.focus();
        }
        render();
    }

    for (const tab of tabs) {
        tab.addEventListener("click", () => select(tab.dataset.splitTab));
        tab.addEventListener("keydown", event => {
            if (event.key !== "ArrowLeft" && event.key !== "ArrowRight") return;
            event.preventDefault();
            select(tab === tabs[0] ? tabs[1].dataset.splitTab : tabs[0].dataset.splitTab, true);
        });
    }

    form.addEventListener("click", event => {
        const button = event.target.closest("[data-step]");
        if (!button || button.getAttribute("aria-disabled") === "true") return;
        const delta = Number(button.dataset.step);
        const step = button.closest("[data-part]");
        if (step) {
            const line = lines.find(l => l.row.contains(step));
            line.parts[Number(step.dataset.part) - 1] += delta;
        } else {
            count.value = String(Math.min(10, Math.max(2, Number(count.value) + delta)));
        }
        render();
    });

    form.addEventListener("submit", event => {
        // Nút khóa bằng aria-disabled vẫn nhận tiêu điểm để đọc lý do, nhưng không gửi được.
        if (apply.getAttribute("aria-disabled") === "true") event.preventDefault();
    });

    function open(next) {
        select(next);
        if (dialog.showModal) dialog.showModal();
        else dialog.setAttribute("open", "");
        tabs.find(t => t.dataset.splitTab === mode)?.focus();
    }
    function close() {
        if (dialog.close) dialog.close();
        else dialog.removeAttribute("open");
    }

    for (const button of document.querySelectorAll("[data-split-open]")) {
        button.addEventListener("click", () => open(button.dataset.splitOpen === "equal" ? "equal" : "items"));
    }
    for (const button of form.querySelectorAll("[data-split-close]")) button.addEventListener("click", close);
    dialog.addEventListener("click", event => { if (event.target === dialog) close(); });

    select("items");
    if (dialog.dataset.open) open(dialog.dataset.open);
})();
