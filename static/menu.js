const batch = document.querySelector("#batch");
const key = batch.dataset.key;
const notice = document.querySelector("#notice");
const submit = batch.querySelector("button");
const list = document.querySelector("#cart");
const count = document.querySelector("#cart-count");
const jump = document.querySelector(".mh11-jump");
const jumpTotal = document.querySelector("#jump-total");
const emptyCart = document.querySelector("#cart-empty");
const cartState = document.querySelector("#cart-state");
const units = document.querySelector("#cart-units");
const totalValue = document.querySelector("#total");
const bill = document.querySelector("#bill");
const billWhy = document.querySelector("#why-bill");
const tabs = [...document.querySelectorAll("#category [role=tab]")];
const cards = [...document.querySelectorAll("[data-dish]")];
const MAX = 2147483647;
const ICONS = {
  minus: '<path d="M5 12h14"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  trash: '<path d="M4 7h16M10 11v6M14 11v6M6 7l1 13h10l1-13M9 7V4h6v3"/>',
};
let pending = JSON.parse(localStorage.getItem(key));
let cart = pending?.items || JSON.parse(localStorage.getItem(key + ".draft") || "[]");
let sending = false;
let editing = null;
let category = "";
const money = value => BigInt(value).toLocaleString("vi");
function icon(name) {
  return '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true">' + ICONS[name] + "</svg>";
}
function save() {
  localStorage.setItem(key + ".draft", JSON.stringify(cart));
}
function updateSubmit() {
  submit.disabled = sending || !cart.length || Boolean(pending?.conflict);
  submit.textContent = sending ? "Đang gửi…" : pending ? "Gửi lại lượt" : "Gửi bếp";
  cartState.textContent = pending ? "Đang chờ bếp nhận" : "Chưa gửi bếp";
  updateBill();
}
function updateBill() {
  const reason = cart.length ? "Gửi hoặc bỏ lượt mới trước khi yêu cầu thanh toán." : bill.dataset.lock;
  bill.setAttribute("aria-disabled", String(Boolean(reason)));
  billWhy.textContent = reason || "";
}
bill.form.onsubmit = e => { if (bill.getAttribute("aria-disabled") === "true") e.preventDefault(); };
function updateTotal() {
  const total = cart.reduce((sum, row) => sum + BigInt(row.quantity) * BigInt(row.price), 0n);
  const portions = cart.reduce((sum, row) => sum + BigInt(row.quantity), 0n);
  totalValue.textContent = jumpTotal.textContent = total.toLocaleString("vi") + " đ";
  units.textContent = portions ? "Tạm tính " + portions.toLocaleString("vi") + " phần" : "Tạm tính";
  count.textContent = portions.toLocaleString("vi");
  jump.hidden = !cart.length;
  for (const card of cards) {
    const picked = cart.filter(row => row.dish === Number(card.dataset.dish))
      .reduce((sum, row) => sum + BigInt(row.quantity), 0n);
    card.classList.toggle("is-picked", picked > 0n);
    const badge = card.querySelector(".dish-count");
    badge.hidden = !picked;
    badge.querySelector("[data-count]").textContent = picked.toLocaleString("vi");
  }
}
function setQuantity(row, value) {
  row.quantity = Math.min(MAX, Math.max(1, value));
  draw();
}
function control(name, label, handler) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "st icon-btn";
  button.innerHTML = icon(name);
  button.setAttribute("aria-label", label);
  button.disabled = Boolean(pending);
  button.onclick = handler;
  return button;
}
function remove(row) {
  cart = cart.filter(r => r !== row);
  if (editing === row) editing = null;
  draw();
  notice.textContent = "Đã bỏ " + row.name + " khỏi lượt.";
}
function draw() {
  save();
  const focused = document.activeElement?.dataset.focus;
  list.replaceChildren();
  cart.forEach((row, index) => {
    const label = row.name + (row.note ? ", " + row.note : "");
    const item = document.createElement("li");
    const head = document.createElement("div");
    head.className = "ln-head";
    const name = document.createElement("strong");
    name.textContent = row.name;
    const price = document.createElement("span");
    price.textContent = money(BigInt(row.quantity) * BigInt(row.price));
    head.append(name, price);
    item.append(head);
    if (row.note) {
      const note = document.createElement("p");
      note.className = "ln-note";
      note.textContent = row.note;
      item.append(note);
    }
    const controls = document.createElement("div");
    controls.className = "ln-ctl";
    const less = row.quantity > 1
      ? control("minus", "Giảm " + label, () => setQuantity(row, row.quantity - 1))
      : control("trash", "Xóa " + label, () => remove(row));
    less.dataset.focus = index + ".less";
    const quantity = document.createElement("input");
    quantity.className = "ln-qty";
    quantity.type = "number";
    quantity.inputMode = "numeric";
    quantity.min = "1";
    quantity.max = String(MAX);
    quantity.setAttribute("aria-label", "Số lượng " + label);
    quantity.value = row.quantity;
    quantity.disabled = Boolean(pending);
    quantity.onchange = () => {
      if (!quantity.value || !quantity.reportValidity()) {
        quantity.value = row.quantity;
        return;
      }
      setQuantity(row, Number(quantity.value));
    };
    const more = control("plus", "Tăng " + label, () => setQuantity(row, row.quantity + 1));
    more.disabled ||= row.quantity >= MAX;
    more.dataset.focus = index + ".more";
    const options = control("minus", "Ghi chú hoặc xóa " + label, () => {
      editing = editing === row ? null : row;
      draw();
    });
    options.innerHTML = '<svg class="icon" viewBox="0 0 24 24" aria-hidden="true" fill="currentColor" stroke="none"><circle cx="5" cy="12" r="1.8"/><circle cx="12" cy="12" r="1.8"/><circle cx="19" cy="12" r="1.8"/></svg>';
    options.classList.add("st-more");
    options.setAttribute("aria-expanded", String(editing === row));
    options.dataset.focus = index + ".options";
    controls.append(less, quantity, more, options);
    item.append(controls);
    if (editing === row && !pending) {
      const edit = document.createElement("div");
      edit.className = "ln-edit";
      const field = document.createElement("label");
      field.textContent = "Ghi chú";
      const input = document.createElement("input");
      input.maxLength = 255;
      input.value = row.note;
      input.placeholder = "Ví dụ: ít cay, thái bản to";
      input.dataset.focus = index + ".note";
      input.onchange = () => {
        const note = input.value.trim();
        const same = cart.find(r => r !== row && r.dish === row.dish && r.note === note);
        if (same) {
          same.quantity = Math.min(MAX, same.quantity + row.quantity);
          cart = cart.filter(r => r !== row);
          editing = null;
        } else row.note = note;
        draw();
      };
      field.append(input);
      const drop = document.createElement("button");
      drop.type = "button";
      drop.className = "linkish";
      drop.textContent = "Xóa món khỏi lượt";
      drop.onclick = () => remove(row);
      edit.append(field, drop);
      item.append(edit);
    }
    list.append(item);
  });
  if (focused) list.querySelector(`[data-focus="${focused}"]`)?.focus();
  emptyCart.hidden = cart.length > 0;
  updateTotal();
  updateSubmit();
}
for (const card of cards) {
  card.onclick = () => {
    if (card.getAttribute("aria-disabled") === "true") return;
    if (pending) {
      notice.textContent = "Lượt trước đang chờ bếp nhận. Thêm món sau khi gửi xong.";
      return;
    }
    const dish = Number(card.dataset.dish);
    const same = cart.find(r => r.dish === dish && r.note === "");
    if (same) same.quantity = Math.min(MAX, same.quantity + 1);
    else cart.push({dish, note:"", quantity:1, name:card.dataset.name, price:card.dataset.price});
    draw();
    notice.textContent = "Đã thêm " + card.dataset.name + " vào lượt.";
  };
}
function updateStock() {
  const closed = Boolean(document.querySelector("#closed-order"));
  document.querySelector(".mh11")?.classList.toggle("mh11-closed", closed);
  for (const card of cards) {
    const mark = document.querySelector('#stock-state [data-id="' + card.dataset.dish + '"]');
    const out = !mark || mark.dataset.out === "1";
    card.classList.toggle("is-out", out);
    card.setAttribute("aria-disabled", String(closed || out));
  }
  for (const card of cards) {
    const hint = card.querySelector(".alternatives");
    if (!card.classList.contains("is-out")) {
      hint.textContent = "";
      continue;
    }
    const choice = cards.find(c => c.dataset.category === card.dataset.category && !c.classList.contains("is-out"));
    hint.textContent = choice ? "Gợi ý: " + choice.dataset.name : "Danh mục này đã hết món.";
  }
  if (closed && !pending?.conflict) notice.textContent = "Order đã đóng. Không thể gọi thêm món.";
  updateOrdered();
}
// Cập nhật mục "Đã gọi" theo bảng trực tiếp do board.js làm mới.
const CHIPS = {CHO:"Chờ", DANG_LAM:"Đang làm", XONG:"Xong chờ giao", DA_PHUC_VU:"Đã giao",
               DA_HUY:"Đã hủy", HET_MON:"Hết món", MIEN_PHI:"Miễn phí"};
const VOID = ["DA_HUY", "HET_MON", "MIEN_PHI"];
function updateOrdered() {
  const lines = [...document.querySelectorAll("#board-rows [data-line]")];
  if (!lines.length && !document.querySelector("#board-rows .empty-state")) return;
  const box = document.querySelector("#ordered-lines");
  const old = new Map([...box.children].map(row => [row.dataset.ordered, row]));
  const prices = new Map(cards.map(c => [c.dataset.name, c.dataset.price]));
  let total = 0n, dishes = 0;
  const rows = lines.sort((a, b) => a.dataset.line - b.dataset.line).map(line => {
    const [, name, qty] = line.querySelector("strong").textContent.match(/^(.*) × (\d+)$/) || [];
    let row = old.get(line.dataset.line);
    if (!row) {
      row = document.createElement("div");
      row.className = "ord-line";
      row.dataset.ordered = line.dataset.line;
      row.dataset.unit = prices.get(name) || "0";
      row.innerHTML = '<span class="ord-name"></span><span class="chip chip-sm ord-chip"></span>';
    }
    const state = line.dataset.state;
    const chip = row.querySelector(".ord-chip");
    if (!chip.classList.contains("mon-" + state)) {
      chip.className = "chip chip-sm ord-chip mon-" + state;
      chip.textContent = CHIPS[state] || state;
    }
    if (name) row.querySelector(".ord-name").textContent = name + " ×" + qty;
    row.classList.toggle("is-void", ["DA_HUY", "HET_MON"].includes(state));
    // Liên kết mở hộp thoại hủy hoặc đổi món (mh21.js) chỉ cho món Chờ hoặc Đang làm.
    let act = row.querySelector(".ord-act");
    const changeable = ["CHO", "DANG_LAM"].includes(state) && Boolean(line.querySelector("form[data-operation]"));
    if (changeable && !act) {
      act = document.createElement("a");
      act.className = "ord-act";
      act.href = "?line=" + line.dataset.line + "#mh21";
      act.dataset.change = line.dataset.line;
      act.textContent = "Hủy/đổi";
      if (name) act.setAttribute("aria-label", "Hủy hoặc đổi " + name);
      row.append(act);
    } else if (!changeable) act?.remove();
    if (!VOID.includes(state) && qty) {
      total += BigInt(qty) * BigInt(row.dataset.unit);
      dishes += 1;
    }
    return row;
  });
  box.replaceChildren(...rows);
  document.querySelector("#ordered-empty").hidden = rows.length > 0;
  document.querySelector("#ordered-sum").textContent = dishes + " món · " + total.toLocaleString("vi") + " đ";
  if (bill.dataset.lock === "Chưa có món nào gửi bếp." && rows.length) bill.dataset.lock = "";
  updateBill();
}
document.addEventListener("stock-changed", updateStock);
updateStock();
function filterMenu() {
  const query = document.querySelector("#search").value.trim().toLocaleLowerCase("vi");
  for (const card of cards) {
    const matches = card.dataset.name.toLocaleLowerCase("vi").includes(query) || card.dataset.dish.includes(query);
    card.hidden = !matches || (category && category !== card.dataset.category);
  }
  document.querySelector("#menu-empty").hidden = cards.some(card => !card.hidden);
}
function selectTab(tab, focus) {
  category = tab.dataset.tab;
  for (const t of tabs) {
    t.setAttribute("aria-selected", String(t === tab));
    t.tabIndex = t === tab ? 0 : -1;
  }
  if (focus) tab.focus();
  filterMenu();
}
for (const tab of tabs) {
  tab.onclick = () => selectTab(tab, false);
  tab.onkeydown = e => {
    const step = {ArrowRight:1, ArrowLeft:-1}[e.key];
    if (step) selectTab(tabs[(tabs.indexOf(tab) + step + tabs.length) % tabs.length], true);
    else if (e.key === "Home") selectTab(tabs[0], true);
    else if (e.key === "End") selectTab(tabs.at(-1), true);
    else return;
    e.preventDefault();
  };
}
filterMenu();
document.querySelector("#search").oninput = filterMenu;
async function send() {
  if (sending || pending?.conflict || !cart.length) return;
  if (!pending) {
    pending = {token:crypto.randomUUID(), items:cart};
    editing = null;
    localStorage.setItem(key, JSON.stringify(pending));
    draw();
  }
  sending = true;
  updateSubmit();
  try {
    const data = new FormData(batch);
    data.set("token", pending.token);
    data.set("items", JSON.stringify(pending.items));
    const response = await fetch(batch.action, {method:"POST", body:data});
    if (response.redirected || response.status === 403) {
      notice.textContent = "Kiểm tra phiên đăng nhập trước khi gửi lại.";
      return;
    }
    const result = await response.json();
    if (!response.ok) {
      notice.textContent = result.error || "Chưa nhận được kết quả.";
      if (result.code === "closed") {
        pending.conflict = result.error;
        localStorage.setItem(key, JSON.stringify(pending));
      } else if ([400,409].includes(response.status)) {
        localStorage.removeItem(key); pending = null; draw();
      }
      return;
    }
    sessionStorage.setItem(key, ["Đã gửi bếp " + result.lines.length + " dòng.", ...result.warnings].join(" "));
    localStorage.removeItem(key);
    localStorage.removeItem(key + ".draft");
    location.reload();
  } catch { notice.textContent = "Chưa nhận được phản hồi. Đang giữ lượt để gửi lại."; }
  finally { sending = false; updateSubmit(); }
}
batch.onsubmit = e => { e.preventDefault(); send(); };
notice.textContent = pending?.conflict || sessionStorage.getItem(key) || notice.textContent;
sessionStorage.removeItem(key);
draw();
if (pending) send();
function setOnline(online) {
  topbar.setNet(online, online ? "Trực tuyến" : "Đang kết nối lại…");
}
setOnline(navigator.onLine);
window.addEventListener("online", () => { setOnline(true); if (pending) send(); });
window.addEventListener("offline", () => setOnline(false));
setInterval(() => { if (pending && navigator.onLine) send(); }, 4000);
