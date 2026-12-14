// Hủy hoặc đổi món: mở hộp thoại tại chỗ, gợi ý lý do, tóm tắt và gửi qua bảng trực tiếp.
(() => {
  const dialog = document.querySelector("[data-mh21]");
  if (!dialog) return;
  const scrim = document.querySelector("[data-mh21-scrim]");
  const money = value => BigInt(value).toLocaleString("vi");
  let opener = null;

  function show() {
    scrim.hidden = true;
    if (dialog.open) dialog.close();
    if (dialog.showModal) dialog.showModal();
    else { dialog.setAttribute("open", ""); scrim.hidden = false; }
    dialog.querySelector("textarea, [data-mh21-close]")?.focus();
  }
  function hide() {
    if (dialog.open) dialog.close();
    dialog.removeAttribute("open");
    scrim.hidden = true;
    const url = new URL(location.href);
    if (url.searchParams.has("line")) {
      url.searchParams.delete("line");
      url.hash = "";
      history.replaceState(null, "", url);
    }
    opener?.focus();
  }

  function setup() {
    const form = dialog.querySelector("[data-mh21-form]");
    if (!form) return;
    const fields = form.elements;
    const send = form.querySelector(".mh21-send");
    const quick = form.querySelector("[data-quick]");
    const sum1 = form.querySelector("[data-sum1]");
    const sum2 = form.querySelector("[data-sum2]");
    const {name, qty, amount, approval} = form.dataset;
    const stepper = form.querySelector("#mh21-qty");
    const qtyError = form.querySelector("#mh21-qty-error");
    const steps = form.querySelectorAll("[data-step]");
    const swapQty = form.querySelector("[data-swap-qty]");
    const unit = BigInt(amount.replaceAll(".", "")) / BigInt(qty);
    // Số lượng đang chọn; null khi trống, không nguyên hoặc ngoài khoảng 1 đến số của dòng.
    const picked = () => {
      if (!stepper) return BigInt(qty);
      if (stepper.validity.badInput || !/^\d+$/.test(stepper.value)) return null;
      const value = BigInt(stepper.value);
      return value >= 1n && value <= BigInt(qty) ? value : null;
    };
    const qtyMessage = () => `Nhập số nguyên từ 1 đến ${qty}.`;
    function showError(invalid) {
      if (!stepper) return;
      stepper.setAttribute("aria-invalid", String(invalid));
      qtyError.textContent = invalid ? qtyMessage() : "";
      qtyError.hidden = !invalid;
    }
    for (const button of steps) button.hidden = false;
    const later = approval === "1" ? " sau khi được duyệt" : "";
    if (quick) quick.hidden = false;

    function update() {
      if (!sum1) return;
      const swap = fields.action.value === "exchange";
      const option = fields.dish.selectedOptions[0];
      fields.dish.required = swap;
      for (const button of quick.querySelectorAll("[data-mh21-reason]")) {
        button.setAttribute("aria-pressed", String(fields.reason.value === button.dataset.mh21Reason));
      }
      const count = picked();
      showError(count === null);
      for (const button of steps) {
        button.disabled = count !== null && (button.dataset.step === "1" ? count >= BigInt(qty) : count <= 1n);
      }
      swapQty.textContent = count ?? "?";
      if (count === null) {
        sum1.textContent = "Chưa có số lượng hợp lệ.";
        sum2.textContent = "";
        return;
      }
      const part = stepper ? `${count} trong ${qty} ${name}` : `${qty} ${name}`;
      const rest = BigInt(qty) - count;
      const keep = rest ? `, còn ${rest} phần tiếp tục phục vụ` : "";
      const value = money(unit * count);
      if (swap && option?.value) {
        const total = BigInt(option.dataset.price) * count;
        sum1.textContent = `Hủy ${part}, thay bằng ${count} ${option.dataset.name}${keep}.`;
        sum2.textContent = `Tạm tính đổi từ ${value} đ sang ${money(total)} đ${later}.`;
      } else {
        sum1.textContent = swap ? `Hủy ${part}${keep}, chưa chọn món thay thế.` : `Hủy ${part}${keep}.`;
        sum2.textContent = `Tiền món giảm ${value} đ${later}.`;
      }
    }
    for (const button of steps) {
      button.addEventListener("click", () => {
        const count = picked();
        let next = count === null ? 1n : count + BigInt(button.dataset.step);
        if (next < 1n) next = 1n;
        if (next > BigInt(qty)) next = BigInt(qty);
        stepper.value = String(next);
        update();
      });
    }
    // Thay bong bóng kiểm tra của trình duyệt bằng thông báo ngay tại trường.
    stepper?.addEventListener("invalid", e => { e.preventDefault(); showError(true); stepper.focus(); });
    quick?.addEventListener("click", e => {
      const button = e.target.closest("[data-mh21-reason]");
      if (!button) return;
      fields.reason.value = button.dataset.mh21Reason;
      update();
    });
    form.addEventListener("input", update);
    form.addEventListener("change", update);
    form.addEventListener("submit", e => {
      if (!send) return;
      const count = picked();
      if (count === null) { e.preventDefault(); showError(true); stepper.focus(); return; }
      // Gửi qua form của bảng trực tiếp để board.js giữ mã thao tác và tự gửi lại khi mất mạng.
      const live = [...document.querySelectorAll("#board-rows form[data-operation]")].find(f =>
        f.getAttribute("action") === form.dataset.actionUrl
        && f.elements.expected?.value === fields.expected.value
        && f.elements.original?.value === fields.original.value);
      const button = live?.querySelector(`button[name=action][value="${fields.action.value}"]`);
      if (!button) return; // Không còn dòng tương ứng: gửi thẳng, máy chủ kiểm tra lại.
      e.preventDefault();
      live.elements.quantity.value = String(count);
      live.elements.reason.value = fields.reason.value;
      live.elements.dish.value = fields.action.value === "exchange" ? fields.dish.value : "";
      live.requestSubmit(button);
      hide();
      document.querySelector("#notice").textContent =
        approval === "1" ? "Đang gửi yêu cầu cho quản lý duyệt." : "Đang gửi yêu cầu hủy món.";
    });
    update();
  }

  async function open(line, trigger) {
    opener = trigger;
    const url = new URL(location.pathname, location.origin);
    url.searchParams.set("line", line);
    try {
      const response = await fetch(url, {cache: "no-store"});
      if (!response.ok || response.redirected) throw Error();
      const fresh = new DOMParser().parseFromString(await response.text(), "text/html").querySelector("[data-mh21]");
      if (!fresh?.querySelector("form")) throw Error();
      dialog.replaceChildren(...fresh.childNodes);
      setup();
      show();
    } catch {
      location.href = url + "#mh21"; // Mạng chập chờn: mở bản dựng sẵn của máy chủ.
    }
  }

  // Nút mở hộp thoại trên bảng trực tiếp, vẽ lại sau mỗi lần board.js làm mới.
  function addOpeners() {
    for (const article of document.querySelectorAll("#board-rows article[data-line]")) {
      const changeable = ["CHO", "DANG_LAM"].includes(article.dataset.state) && article.querySelector("form[data-operation]");
      if (!changeable || article.querySelector(".mh21-open")) continue;
      const trigger = article.querySelector("button:has(+ dialog.popup)");
      if (!trigger) continue;
      trigger.removeAttribute("onclick");
      trigger.classList.add("mh21-open");
      trigger.dataset.change = article.dataset.line;
    }
  }

  document.addEventListener("click", e => {
    const trigger = e.target.closest("[data-change]");
    if (trigger) { e.preventDefault(); open(trigger.dataset.change, trigger); return; }
    if (e.target.closest("[data-mh21-close]")) { e.preventDefault(); hide(); }
  });
  dialog.addEventListener("cancel", e => { e.preventDefault(); hide(); });
  document.addEventListener("stock-changed", addOpeners);
  addOpeners();
  setup();
  if (dialog.hasAttribute("open")) show();
})();
