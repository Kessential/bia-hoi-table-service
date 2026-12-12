// BR14: chỉ báo lỗi sau khi rời trường hoặc thử gửi.
(() => {
  const rows = document.querySelector("#board-rows");

  function check(form) {
    const input = form.elements.reason;
    const empty = !input.value.trim();
    const invalid = empty && !!input.dataset.touched;
    input.setAttribute("aria-invalid", String(invalid));
    form.querySelector(".mh22-error").hidden = !invalid;
    for (const button of form.querySelectorAll("button[name=choice]")) {
      button.setAttribute("aria-disabled", String(empty));
    }
  }
  function checkAll() {
    for (const form of rows.querySelectorAll("form[data-decision]")) check(form);
  }

  rows.addEventListener("focusout", e => {
    if (!e.target.matches("form[data-decision] input[name=reason]")) return;
    e.target.dataset.touched = "1";
    check(e.target.form);
  });
  rows.addEventListener("input", e => {
    const form = e.target.closest("form[data-decision]");
    if (form) check(form);
  });
  // Nút khóa vẫn nhận tiêu điểm để đọc được lý do; chặn gửi trước board.js.
  rows.addEventListener("click", e => {
    const button = e.target.closest("form[data-decision] button[aria-disabled=true]");
    if (!button) return;
    e.preventDefault();
    button.form.elements.reason.dataset.touched = "1";
    check(button.form);
    button.form.elements.reason.focus();
  }, true);
  rows.addEventListener("submit", e => {
    const form = e.target.closest("form[data-decision]");
    if (form && !form.elements.reason.value.trim()) {
      e.preventDefault();
      e.stopImmediatePropagation();
      form.elements.reason.dataset.touched = "1";
      check(form);
      form.elements.reason.focus();
    }
  }, true);
  document.addEventListener("stock-changed", checkAll);
  checkAll();
})();
