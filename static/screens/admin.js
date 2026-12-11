// Quản trị: hỏi lại trước thao tác khó hoàn tác, kéo thả bàn trên sơ đồ (MH04).
// Không có JS: form vẫn gửi thẳng; đổi vị trí bằng ô Hàng/Cột trong Sửa bàn.
(() => {
  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-confirm]");
    if (button && !window.confirm(button.dataset.confirm)) event.preventDefault();
  });

  const start = () => {
    const grid = document.querySelector("[data-grid]");
    const form = document.querySelector("[data-move-form]");
    if (!grid || !form) return;
    grid.classList.add("has-drag");
    const tip = document.querySelector("[data-drag-tip]");
    if (tip) tip.hidden = false;
    let drag = null;

    const slotAt = (x, y) => {
      for (const el of document.elementsFromPoint(x, y)) {
        if (el.matches && el.matches(".mh04-slot")) return el;
      }
      return null;
    };
    const mark = (slot) => {
      if (drag.over === slot) return;
      if (drag.over) drag.over.classList.remove("over");
      drag.over = slot;
      if (slot) slot.classList.add("over");
    };
    const finish = () => {
      if (!drag) return;
      drag.tile.classList.remove("lifted");
      drag.tile.style.transform = "";
      grid.classList.remove("dragging");
      if (drag.over) drag.over.classList.remove("over");
      drag = null;
    };

    grid.addEventListener("pointerdown", (event) => {
      const tile = event.target.closest(".mh04-tb");
      if (!tile || event.button !== 0) return;
      drag = { tile, x: event.clientX, y: event.clientY, moved: false, over: null, id: event.pointerId };
    });
    grid.addEventListener("pointermove", (event) => {
      if (!drag || event.pointerId !== drag.id) return;
      const dx = event.clientX - drag.x;
      const dy = event.clientY - drag.y;
      if (!drag.moved && Math.hypot(dx, dy) < 6) return;
      if (!drag.moved) {
        drag.moved = true;
        drag.tile.setPointerCapture(event.pointerId);
        drag.tile.classList.add("lifted");
        grid.classList.add("dragging");
      }
      event.preventDefault();
      drag.tile.style.transform = `translate(${dx}px, ${dy}px)`;
      mark(slotAt(event.clientX, event.clientY));
    });
    grid.addEventListener("pointerup", (event) => {
      if (!drag || event.pointerId !== drag.id) return;
      if (!drag.moved) { drag = null; return; }
      const slot = drag.over;
      const key = drag.tile.dataset.table;
      // Chặn cú bấm sinh ra sau khi thả để không mở liên kết của bàn.
      drag.tile.addEventListener("click", (e) => e.preventDefault(), { once: true });
      finish();
      if (!slot) return;
      form.elements.ma_ban.value = key;
      form.elements.vi_tri_x.value = slot.dataset.x;
      form.elements.vi_tri_y.value = slot.dataset.y;
      form.submit();
    });
    grid.addEventListener("pointercancel", finish);
    grid.addEventListener("dragstart", (event) => event.preventDefault());
  };
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", start);
  else start();
})();
