// Phiếu đặt bàn: ghép ngày và giờ vào ngay_gio_den, làm mới panel "Bàn được gán"
// bằng chính HTML máy chủ dựng (cùng quy tắc 2 giờ và số chỗ), cập nhật khối tóm tắt.
(() => {
  const ticket = document.querySelector("#ticket");
  if (!ticket) return;
  const fields = ticket.elements;
  const when = ticket.querySelector("[data-when]");
  const sum1 = ticket.querySelector("[data-sum1]");
  const sum2 = ticket.querySelector("[data-sum2]");
  let version = 0;
  document.querySelector(".mh02")?.classList.add("mh02-live");

  const panel = () => document.querySelector("#tables-panel");
  const combined = () => fields.ngay_den.value && fields.gio_den.value
    ? fields.ngay_den.value + "T" + fields.gio_den.value : "";
  function sync() { when.value = combined(); }

  function summary() {
    const picked = panel().querySelector("input[name=ma_ban]:checked");
    const [y, m, d] = fields.ngay_den.value.split("-");
    const hour = fields.gio_den.value;
    const guests = fields.so_nguoi.value;
    sum1.textContent = picked && d && hour && guests
      ? `Giữ ${picked.value} lúc ${hour} ngày ${d}/${m}/${y} cho ${guests} người.`
      : "Chưa chọn bàn.";
    sum2.textContent = d
      ? `Lưu xong, phiếu hiện trên lịch đặt bàn ngày ${d}/${m}.`
      : "Nhập ngày, giờ và số người rồi chọn một bàn trống.";
  }

  const hour = fields.gio_den;
  const hint = ticket.querySelector("#hour-hint");
  const guidance = hint.textContent;
  function checkSchedule() {
    sync();
    const outside = hour.validity.rangeUnderflow || hour.validity.rangeOverflow;
    hint.classList.toggle("field-error", outside);
    hint.classList.toggle("mh02-hint", !outside);
    hint.textContent = outside ? "Giờ đến phải trong khoảng 10:00–22:30." : guidance;
    if (outside) hour.setAttribute("aria-invalid", "true");
    else hour.removeAttribute("aria-invalid");
    if (when.value && !outside && fields.so_nguoi.validity.valid) return true;

    ++version;
    const current = panel();
    current.removeAttribute("aria-busy");
    current.querySelectorAll(":scope > :not(.mh02-tables-head, #availability)").forEach(el => el.remove());
    current.querySelector(".mh02-hint").textContent = "Chọn ngày, giờ và số người hợp lệ để xem bàn trống.";
    current.querySelector("#availability").textContent = "";
    sum1.textContent = "Chưa chọn bàn.";
    sum2.textContent = outside ? hint.textContent : "Nhập ngày, giờ và số người rồi chọn một bàn trống.";
    return false;
  }

  async function refresh() {
    if (!checkSchedule()) return;
    const revision = ++version;
    const url = new URL(location.pathname, location.origin);
    url.searchParams.set("ngay_gio_den", when.value);
    url.searchParams.set("so_nguoi", fields.so_nguoi.value);
    url.searchParams.set("khu_vuc_mong_muon", fields.khu_vuc_mong_muon.value);
    const current = panel();
    const picked = current.querySelector("input[name=ma_ban]:checked")?.value;
    current.setAttribute("aria-busy", "true");
    try {
      const response = await fetch(url, {cache: "no-store"});
      if (!response.ok || response.redirected) throw Error();
      const page = new DOMParser().parseFromString(await response.text(), "text/html");
      const fresh = page.querySelector("#tables-panel");
      if (revision !== version || !fresh) return;
      current.replaceChildren(...fresh.childNodes);
      const status = current.querySelector("#availability");
      if (picked) {
        const again = current.querySelector(`input[name=ma_ban][value="${CSS.escape(picked)}"]`);
        if (again) again.checked = true;
        else status.textContent = `Bàn ${picked} không còn gán được với giờ và số người mới. Hãy chọn bàn khác.`;
      }
      summary();
    } catch {
      if (revision === version) {
        current.querySelector("#availability").textContent =
          "Chưa tải được danh sách bàn. Máy chủ sẽ kiểm tra lại khi lưu.";
      }
    } finally {
      if (revision === version) current.removeAttribute("aria-busy");
    }
  }

  for (const name of ["ngay_den", "gio_den", "so_nguoi", "khu_vuc_mong_muon"]) {
    fields[name].addEventListener("input", checkSchedule);
    fields[name].addEventListener("change", refresh);
  }
  document.addEventListener("change", e => {
    if (e.target.name === "ma_ban") summary();
  });
  ticket.addEventListener("submit", sync);
  sync();
  if (hour.value && !hour.validity.valid) checkSchedule();
})();
