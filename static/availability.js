const ticket = document.querySelector("#ticket");
const statusText = document.querySelector("#availability");
let version = 0;
async function availableTables() {
  const revision = ++version;
  const when = ticket.elements.ngay_gio_den.value;
  const guests = ticket.elements.so_nguoi.value;
  if (!when || !guests) return;
  const url = new URL(location.href);
  url.searchParams.set("choices", "1");
  url.searchParams.set("ngay_gio_den", when);
  url.searchParams.set("so_nguoi", guests);
  try {
    const response = await fetch(url);
    if (!response.ok || response.redirected) return;
    const data = await response.json();
    if (revision !== version) return;
    const field = ticket.elements.ma_ban;
    const known = new Set(Array.from(field.options, option => option.value));
    for (const [id, label] of Object.entries(data.tables)) {
      if (!known.has(id)) field.add(new Option(label, id));
    }
    for (const option of field.options) {
      option.disabled = Boolean(option.value) && !Object.hasOwn(data.tables, option.value);
    }
    if (field.selectedOptions[0]?.disabled) field.value = "";
    statusText.textContent = Object.keys(data.tables).length ? "" : "Hết bàn phù hợp. Hãy đổi giờ hoặc khu vực.";
  } catch {
    statusText.textContent = "Chưa tải được danh sách. Máy chủ sẽ kiểm tra lại khi lưu.";
  }
}
ticket.elements.ngay_gio_den.addEventListener("change", availableTables);
ticket.elements.so_nguoi.addEventListener("change", availableTables);
availableTables();
