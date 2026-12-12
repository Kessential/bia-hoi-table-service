// Giữ giá trị ISO của input gốc cho Django và bộ lọc, tách cách hiển thị khỏi locale máy.
(() => {
  for (const source of document.querySelectorAll('input:is([type=date],[type=time],[type=datetime-local]):not([data-day-pick])')) {
    if (source.disabled || source.readOnly) continue;
    const hasDate = source.type !== "time";
    const hasTime = source.type !== "date";
    const seconds = source.step === "1";
    const format = [hasDate && "dd/mm/yyyy", hasTime && (seconds ? "HH:mm:ss" : "HH:mm")].filter(Boolean).join(" ");
    const wrap = document.createElement("span");
    wrap.className = "vn-date";
    const display = document.createElement("input");
    display.type = "text";
    display.className = "vn-display";
    display.inputMode = "numeric";
    display.autocomplete = "off";
    display.placeholder = format;
    display.required = source.required;
    for (const attr of ["aria-label", "aria-describedby", "aria-invalid"]) {
      if (source.hasAttribute(attr)) display.setAttribute(attr, source.getAttribute(attr));
    }
    if (source.id) {
      display.id = source.id;
      source.removeAttribute("id");
    }
    const picker = document.createElement("button");
    picker.type = "button";
    picker.className = "btn vn-picker";
    picker.ariaLabel = hasDate ? "Chọn ngày" : "Chọn giờ";
    picker.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8">' +
      (hasDate ? '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M7 2v6m10-6v6M3 11h18"/>' :
        '<circle cx="12" cy="12" r="9"/><path d="M12 6v6l4 2"/>') + '</svg>';
    source.before(wrap);
    wrap.append(display, source, picker);
    source.tabIndex = -1;
    source.required = false;
    source.setAttribute("aria-hidden", "true");
    source.addEventListener("invalid", event => {
      event.preventDefault();
      display.focus();
    });
    picker.onclick = () => {
      if (source.showPicker) source.showPicker();
      else source.click();
    };

    function validate() {
      let message = "";
      if (display.value && !source.value) message = "Nhập đúng định dạng " + format + ".";
      else if (display.required && !display.value) message = "Vui lòng nhập " + (hasDate ? "ngày" : "giờ") + ".";
      else if (source.validity.rangeOverflow || source.validity.rangeUnderflow) {
        message = "Giờ đến phải trong khoảng " + source.min + "–" + source.max + ".";
      }
      display.setCustomValidity(message);
      display.setAttribute("aria-invalid", String(!!display.value && !!message));
    }
    function readNative() {
      const [first, last] = source.value.split("T");
      const date = hasDate && first.split("-").reverse().join("/");
      let time = hasTime && (hasDate ? last : first);
      if (time && seconds && time.length === 5) time += ":00";
      display.value = [date, time].filter(Boolean).join(" ");
      validate();
    }
    function update() {
      const raw = display.value.trim();
      const digits = raw.replace(/\D/g, "");
      if (/^[0-9/ :]*$/.test(raw) && digits.length <= format.replace(/\W/g, "").length &&
          display.selectionStart === display.value.length && !/[/: ]$/.test(display.value)) {
        let i = 0, result = "";
        for (const part of format) {
          if (i === digits.length) break;
          result += /[a-z]/i.test(part) ? digits[i++] : part;
        }
        display.value = result;
      }
      const [first, last] = display.value.split(" ");
      const date = hasDate && first.split("/").reverse().join("-");
      const time = hasTime && (hasDate ? last : first);
      source.value = display.value.length === format.length || (seconds && display.value.length === format.length - 3)
        ? [date, time].filter(Boolean).join("T") : "";
      source.dispatchEvent(new Event("input", {bubbles: true}));
      validate();
    }
    display.addEventListener("input", update);
    display.addEventListener("change", () => {
      source.dispatchEvent(new Event("change", {bubbles: true}));
      if (source.value) readNative();
    });
    source.addEventListener("input", e => { if (e.isTrusted) readNative(); });
    source.addEventListener("change", e => { if (e.isTrusted) readNative(); });
    source.form?.addEventListener("reset", () => setTimeout(readNative));
    if (source.form?.noValidate) {
      source.form.addEventListener("submit", event => {
        if (!event.submitter?.formNoValidate && !display.reportValidity()) event.preventDefault();
      });
    }
    readNative();
  }
})();
