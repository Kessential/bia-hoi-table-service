// Phần dùng chung của top bar: đồng hồ [data-clock] và trạng thái mạng [data-net].
// Nạp trong <head> của service.html, trước các script của từng màn, nên
// window.topbar luôn có sẵn khi màn gọi tới.
// - Mặc định theo dõi sự kiện online/offline của trình duyệt.
// - Màn nào tự biết trạng thái kết nối (WebSocket, tải lại định kỳ) gọi
//   topbar.setNet(online, nhãn) để ghi đè nhãn hiển thị.
(() => {
  const two = n => String(n).padStart(2, "0");

  function setNet(online, label) {
    if (online) delete document.body.dataset.offline;
    else document.body.dataset.offline = "1";
    const net = document.querySelector("[data-net]");
    if (net) net.textContent = label || (online ? "Trực tuyến" : "Mất kết nối");
  }

  function tick() {
    const clock = document.querySelector("[data-clock]");
    if (!clock) return;
    const now = new Date();
    clock.textContent = two(now.getHours()) + ":" + two(now.getMinutes());
  }

  window.topbar = { setNet, tick };

  addEventListener("online", () => setNet(true));
  addEventListener("offline", () => setNet(false));
  document.addEventListener("DOMContentLoaded", () => {
    if (!navigator.onLine) setNet(false);
    tick();
    setInterval(tick, 15000);
  });
})();
