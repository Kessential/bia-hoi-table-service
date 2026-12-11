// Món cần làm: cụm tab chọn cột trên điện thoại và tự lọc khi đổi ô chọn.
(() => {
  const board = document.querySelector("#board");
  const filters = document.querySelector("[data-filters]");
  board.classList.add("has-lane-tabs");
  if (!board.dataset.lane) board.dataset.lane = "CHO";

  // Cột đang chọn lưu trên #board (nằm ngoài phần board.js thay thế) nên không mất khi làm mới.
  function paint() {
    const tabs = [...board.querySelectorAll("[data-lane-tab]")];
    for (const tab of tabs) {
      const on = tab.dataset.laneTab === board.dataset.lane;
      tab.setAttribute("aria-selected", String(on));
      tab.tabIndex = on ? 0 : -1;
    }
  }
  function pick(key, focus) {
    board.dataset.lane = key;
    paint();
    if (focus) board.querySelector(`[data-lane-tab="${key}"]`)?.focus();
  }
  board.addEventListener("click", e => {
    const tab = e.target.closest("[data-lane-tab]");
    if (tab) pick(tab.dataset.laneTab, false);
  });
  board.addEventListener("keydown", e => {
    const tab = e.target.closest("[data-lane-tab]");
    if (!tab) return;
    const tabs = [...board.querySelectorAll("[data-lane-tab]")];
    const step = {ArrowRight: 1, ArrowLeft: -1}[e.key];
    let next;
    if (step) next = tabs[(tabs.indexOf(tab) + step + tabs.length) % tabs.length];
    else if (e.key === "Home") next = tabs[0];
    else if (e.key === "End") next = tabs.at(-1);
    else return;
    e.preventDefault();
    pick(next.dataset.laneTab, true);
  });
  document.addEventListener("stock-changed", paint);
  paint();

  // Đổi khu vực, bàn hoặc thứ tự thì tải lại ngay; nút lọc chỉ cần khi không có JavaScript.
  filters.querySelector("[data-filter-submit]").hidden = true;
  filters.addEventListener("change", () => filters.requestSubmit());
})();
