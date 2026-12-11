// Phần dùng chung của Món cần làm và Duyệt yêu cầu về món.
// board.js thay toàn bộ #board-rows mỗi khi dữ liệu đổi rồi phát "stock-changed";
// tệp này chỉ dựng lại phần hiển thị, không gửi lệnh nào lên máy chủ.
(() => {
  const status = document.querySelector("#connection");
  const two = n => String(n).padStart(2, "0");

  // Trạng thái kết nối lấy theo dòng #connection do board.js ghi.
  function syncNet() {
    const text = status.textContent.trim();
    const offline = text.startsWith("Mất kết nối") || text.startsWith("Phiên");
    topbar.setNet(!offline, offline ? (text.startsWith("Phiên") ? "Hết phiên" : "Mất kết nối") : "Trực tuyến");
    const net = document.querySelector("[data-net]");
    if (net) net.title = text;
    const banner = document.querySelector("[data-offline-text]");
    if (banner && text.startsWith("Phiên")) banner.textContent = text;
  }
  new MutationObserver(syncNet).observe(status, {childList: true, characterData: true, subtree: true});

  // Số phút chờ tính ở trình duyệt để HTML từ máy chủ không đổi theo từng phút.
  // Đồng hồ top bar do static/topbar.js cập nhật.
  function tick() {
    const now = new Date();
    for (const el of document.querySelectorAll("time[data-since]")) {
      const at = new Date(el.getAttribute("datetime"));
      if (Number.isNaN(at.getTime())) continue;
      const minutes = Math.max(0, Math.floor((now - at) / 60000));
      const span = minutes < 1 ? "dưới 1 phút" : minutes + " phút";
      el.textContent = el.dataset.since === "wait"
        ? "chờ " + span
        : two(at.getHours()) + ":" + two(at.getMinutes()) + " · " + span;
    }
  }

  // Giữ mục <details data-keep> đang mở và ô đang nhập khi board.js dựng lại danh sách.
  const open = new Set();
  let focusId = "";
  document.addEventListener("toggle", e => {
    const key = e.target.dataset?.keep;
    if (!key) return;
    if (e.target.open) open.add(key); else open.delete(key);
  }, true);
  document.addEventListener("focusin", e => { focusId = e.target.id || ""; });
  document.addEventListener("focusout", e => { if (e.relatedTarget) focusId = ""; });
  function restore() {
    for (const el of document.querySelectorAll("#board-rows details[data-keep]")) {
      if (open.has(el.dataset.keep)) el.open = true;
    }
    if (focusId && (document.activeElement === document.body || !document.activeElement)) {
      const el = document.getElementById(focusId);
      if (el) {
        el.focus({preventScroll: true});
        if (el.setSelectionRange && typeof el.value === "string") el.setSelectionRange(el.value.length, el.value.length);
      }
    }
    tick();
  }
  document.addEventListener("stock-changed", restore);

  syncNet();
  tick();
  setInterval(tick, 15000);
})();
