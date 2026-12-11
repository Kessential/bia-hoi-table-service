// Chuyển bàn và gộp bàn: hộp thoại modal, tóm tắt kết quả và nút xác nhận.
(() => {
  const dialog = document.querySelector("[data-mh42]");
  if (!dialog) return;
  const form = dialog.querySelector("form");
  const confirm = form.querySelector("[data-confirm]");
  const sum1 = form.querySelector("[data-sum1]");
  const sum2 = form.querySelector("[data-sum2]");
  const { action, main, close } = dialog.dataset;
  const base = Number(dialog.dataset.guests);
  const ready = form.querySelectorAll('input[name="table"]').length > 0;

  // Nâng hộp thoại có sẵn thành modal để giữ tiêu điểm bên trong.
  if (dialog.showModal) {
    dialog.close();
    dialog.showModal();
  }
  dialog.addEventListener("cancel", e => { e.preventDefault(); location.href = close; });

  function update() {
    const picked = [...form.querySelectorAll('input[name="table"]:checked')];
    const n = picked.length;
    if (action === "merge") {
      const lines = picked.reduce((a, box) => a + Number(box.dataset.lines), 0);
      const guests = picked.reduce((a, box) => a + Number(box.dataset.guests), base);
      sum1.textContent = n ? `${main} nhận thêm ${lines} món, tổng ${guests} khách.` : "Chưa chọn bàn nào.";
      sum2.textContent = n
        ? `${picked.map(box => box.value).join(", ")} chuyển sang Đã gộp cho đến khi ${main} thanh toán.`
        : "Chọn một hoặc nhiều bàn đang có khách.";
      confirm.textContent = n ? `Gộp ${n} bàn` : "Gộp bàn";
    } else {
      sum1.textContent = n ? `Chuyển order từ ${main} sang ${picked[0].value}.` : "Chưa chọn bàn đích.";
      sum2.textContent = n
        ? `${main} chuyển sang Đang dọn. Món đã gọi và yêu cầu đang chờ đi theo order.`
        : "Chọn một bàn trống đủ chỗ.";
    }
    confirm.disabled = !ready || n === 0;
  }

  form.addEventListener("change", update);
  form.addEventListener("submit", () => {
    // Mã xác nhận trong snapshot chống gửi lặp; khóa nút để tránh bấm hai lần.
    setTimeout(() => { confirm.disabled = true; });
  });
  addEventListener("pageshow", update);
  update();
})();
