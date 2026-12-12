function renderPages(nav, count, page, select) {
  nav.replaceChildren();
  if (count <= 1) return;
  function add(index, text, label, disabled = false) {
    const button = document.createElement("button");
    button.type = "button";
    button.disabled = disabled;
    button.className = "btn " + (text === String(page + 1) ? "btn-dark" : "btn-outline-dark");
    button.textContent = text;
    button.ariaLabel = label;
    if (text === String(page + 1)) button.setAttribute("aria-current", "page");
    button.onclick = () => {
      select(index);
      nav.querySelector("[aria-current]")?.focus({preventScroll: true});
    };
    nav.append(button);
  }
  add(page - 1, "‹", "Trang trước", page === 0);
  const indexes = count <= 7 ? Array.from({length: count}, (_, i) => i)
    : [...new Set([0, page - 1, page, page + 1, count - 1])].filter(i => i >= 0 && i < count);
  let prev = -1;
  for (const i of indexes) {
    if (i - prev > 1) nav.append("…");
    add(i, String(i + 1), "Trang " + (i + 1));
    prev = i;
  }
  add(page + 1, "›", "Trang sau", page === count - 1);
}
