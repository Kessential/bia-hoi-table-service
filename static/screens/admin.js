// Quản trị: hỏi lại trước thao tác khó hoàn tác, kéo thả bàn trên sơ đồ (MH04).
// Không có JS: form vẫn gửi thẳng; đổi vị trí bằng ô Hàng/Cột trong Sửa bàn.
(() => {
  document.addEventListener("click", (event) => {
    const button = event.target.closest("[data-confirm]");
    if (!button) return;
    event.preventDefault();
    const dialog = document.createElement("dialog");
    dialog.className = "popup confirm-dialog";
    dialog.innerHTML = '<button class="btn dismiss" aria-label="Đóng">×</button><h2>Xác nhận thao tác</h2><p></p><div class="dialog-actions"><button class="btn btn-outline-dark">Hủy</button><button class="btn btn-danger">Xác nhận</button></div>';
    dialog.querySelector("p").textContent = button.dataset.confirm;
    for (const close of dialog.querySelectorAll("button:not(.btn-danger)")) {
      close.onclick = () => dialog.close();
    }
    const confirm = dialog.querySelector(".btn-danger");
    const action = button.textContent.trim();
    confirm.textContent = action;
    const heading = dialog.querySelector("h2");
    heading.textContent = action;
    dialog.setAttribute("aria-label", action);
    if (button.value === "staff-unlock") confirm.className = "btn btn-dark";
    confirm.onclick = () => {
      dialog.close();
      button.form.requestSubmit(button);
    };
    document.body.append(dialog);
    dialog.onclose = () => dialog.remove();
    dialog.showModal();
  });

  const start = () => {
    const hint = document.getElementById("scroll-hint");
    if (hint) {
      const region = document.querySelector(".adm-scroll");
      const syncHint = () => {
        const overflow = region.scrollWidth > region.clientWidth;
        hint.hidden = !overflow;
        if (overflow) {
          region.setAttribute("tabindex", "0");
          region.setAttribute("aria-describedby", hint.id);
        } else {
          region.removeAttribute("tabindex");
          region.removeAttribute("aria-describedby");
        }
      };
      const observer = new ResizeObserver(syncHint);
      observer.observe(region);
      observer.observe(region.querySelector("table"));
      syncHint();
    }
    const editor = document.querySelector("#dish-form, #cat-form, #staff-form, #area-form, #table-form");
    if (editor) {
      const popup = document.createElement("dialog");
      popup.className = "popup adm";
      const error = document.querySelector(".adm-full[role=alert]");
      if (error) popup.append(error);
      const close = document.createElement("button");
      close.className = "btn dismiss";
      close.textContent = "×";
      close.ariaLabel = "Đóng";
      close.onclick = () => popup.close();
      popup.prepend(close);
      popup.append(editor);
      document.body.append(popup);
      popup.onclose = () => location.assign(editor.querySelector('a.btn[href^="?"]')?.href || location.pathname);
      popup.showModal();
    }
    const grid = document.querySelector("[data-grid]");
    const form = document.querySelector("[data-move-form]");
    if (!grid || !form) return;
    grid.classList.add("has-drag");
    const pages = document.createElement("nav");
    pages.className = "page-steps";
    pages.ariaLabel = "Trang quản trị bàn";
    grid.after(pages);
    const count = Math.ceil(Number(grid.style.getPropertyValue("--rows")) / 3);
    const showPage = index => {
      grid.style.setProperty("--rows", 3);
      for (const item of grid.querySelectorAll("[data-y]")) {
        const row = Number(item.dataset.y) - 1;
        item.hidden = Math.floor(row / 3) !== index;
        item.style.gridRow = row % 3 + 1;
      }
      renderPages(pages, count, index, showPage);
    };
    if (count > 1) {
      const chosen = grid.querySelector('[aria-current="true"], .is-picked');
      showPage(Math.floor(((chosen?.dataset.y || 1) - 1) / 3));
    }
    const tip = document.querySelector("[data-drag-tip]");
    if (tip) tip.hidden = false;
    let drag = null;

    const slotAt = (x, y) => {
      for (const el of document.elementsFromPoint(x, y)) {
        if (el !== drag.tile && el.matches(".mh04-slot, .mh04-tb")) return el;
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
      form.elements.swap.value = slot.dataset.table || "";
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
