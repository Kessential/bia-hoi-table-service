// Duyệt yêu cầu về món: ô "Lý do quyết định" bắt buộc. Khi ô trống, viền đỏ,
// hiện lỗi và khóa cả Từ chối lẫn Duyệt. Máy chủ vẫn kiểm tra lại lý do (BR14).
(() => {
  const rows = document.querySelector("#board-rows");

  function check(form) {
    const input = form.elements.reason;
    const empty = !input.value.trim();
    input.setAttribute("aria-invalid", String(empty));
    form.querySelector(".mh22-error").hidden = !empty;
    for (const button of form.querySelectorAll("button[name=choice]")) {
      button.setAttribute("aria-disabled", String(empty));
    }
  }
  function checkAll() {
    for (const form of rows.querySelectorAll("form[data-decision]")) check(form);
  }

  rows.addEventListener("input", e => {
    const form = e.target.closest("form[data-decision]");
    if (form) check(form);
  });
  // Nút khóa vẫn nhận tiêu điểm để đọc được lý do; chặn gửi trước board.js.
  rows.addEventListener("click", e => {
    const button = e.target.closest("form[data-decision] button[aria-disabled=true]");
    if (!button) return;
    e.preventDefault();
    button.form.elements.reason.focus();
  }, true);
  rows.addEventListener("submit", e => {
    const form = e.target.closest("form[data-decision]");
    if (form && !form.elements.reason.value.trim()) {
      e.preventDefault();
      e.stopImmediatePropagation();
      check(form);
      form.elements.reason.focus();
    }
  }, true);
  document.addEventListener("stock-changed", checkAll);
  checkAll();
})();
