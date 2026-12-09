const batch = document.querySelector("#batch");
const key = batch.dataset.key;
const notice = document.querySelector("#notice");
const cards = [...document.querySelectorAll("[data-dish]")];
let pending = JSON.parse(localStorage.getItem(key));
let cart = pending?.items || JSON.parse(localStorage.getItem(key + ".draft") || "[]");
let sending = false;
function draw() {
  localStorage.setItem(key + ".draft", JSON.stringify(cart));
  const list = document.querySelector("#cart");
  list.replaceChildren();
  let total = 0n;
  for (const row of cart) {
    const item = document.createElement("li");
    item.textContent = row.name + " · " + (row.note || "Không ghi chú") + " ";
    const quantity = document.createElement("input");
    quantity.type = "number";
    quantity.min = "1";
    quantity.max = "2147483647";
    quantity.style.width = "6rem";
    quantity.setAttribute("aria-label", "Số lượng " + row.name);
    quantity.value = row.quantity;
    quantity.disabled = Boolean(pending);
    quantity.onchange = () => {
      if (quantity.value && quantity.reportValidity()) row.quantity = Number(quantity.value);
      draw();
    };
    item.append(quantity);
    total += BigInt(row.quantity) * BigInt(row.price);
    const remove = document.createElement("button");
    remove.textContent = "Xóa";
    remove.disabled = Boolean(pending);
    remove.onclick = () => { cart = cart.filter(r => r !== row); draw(); };
    item.append(remove);
    list.append(item);
  }
  document.querySelector("#total").textContent = "Tạm tính " + total.toLocaleString("vi") + " đ";
  batch.querySelector("button").textContent = pending ? "Gửi lại lượt đã xác nhận" : "Xác nhận và gửi bếp";
}
for (const card of cards) {
  card.querySelector(".add").onclick = () => {
    if (pending) return;
    const input = card.querySelector(".qty");
    if (!input.reportValidity() || !input.value) return;
    const dish = Number(card.dataset.dish);
    const note = card.querySelector(".note").value.trim();
    const same = cart.find(r => r.dish === dish && r.note === note);
    if (same) same.quantity += Number(input.value);
    else cart.push({dish, note, quantity:Number(input.value), name:card.dataset.name, price:card.dataset.price});
    draw();
  };
}
function updateStock() {
  for (const card of cards) {
    const mark = document.querySelector('#stock-state [data-id="' + card.dataset.dish + '"]');
    const out = !mark || mark.dataset.out === "1";
    card.querySelector(".add").disabled = out || Boolean(document.querySelector("#closed-order"));
    card.querySelector(".add").textContent = out ? "Hết món" : "Thêm vào lượt";
  }
  for (const card of cards) {
    let hint = card.querySelector(".alternatives");
    if (!hint) { hint = document.createElement("p"); hint.className = "alternatives"; card.append(hint); }
    const choices = cards.filter(c => c.dataset.category === card.dataset.category && !c.querySelector(".add").disabled);
    hint.textContent = !card.querySelector(".add").disabled ? "" : choices.length
      ? "Cùng danh mục còn " + choices.map(c => c.dataset.name).join(", ") : "Danh mục này đã hết món.";
  }
}
document.addEventListener("stock-changed", updateStock);
updateStock();
function filterMenu() {
  const query = document.querySelector("#search").value.trim().toLocaleLowerCase("vi");
  const category = document.querySelector("#category").value;
  for (const card of cards) {
    const matches = card.dataset.name.toLocaleLowerCase("vi").includes(query) || card.dataset.dish.includes(query);
    card.hidden = !matches || (category && category !== card.dataset.category);
  }
}
document.querySelector("#search").oninput = filterMenu;
document.querySelector("#category").onchange = filterMenu;
async function send() {
  if (sending || pending?.conflict || !cart.length) return;
  if (!pending) {
    pending = {token:crypto.randomUUID(), items:cart};
    localStorage.setItem(key, JSON.stringify(pending));
    draw();
  }
  sending = true;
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
    sessionStorage.setItem(key, ["Đã ghi " + result.lines.length + " dòng Chờ.", ...result.warnings].join(" "));
    localStorage.removeItem(key);
    localStorage.removeItem(key + ".draft");
    location.reload();
  } catch { notice.textContent = "Chưa nhận được phản hồi. Đang giữ lượt để gửi lại."; }
  finally { sending = false; }
}
batch.onsubmit = e => { e.preventDefault(); send(); };
notice.textContent = pending?.conflict || sessionStorage.getItem(key) || "";
sessionStorage.removeItem(key);
draw();
if (pending) send();
window.addEventListener("online", () => { if (pending) send(); });
setInterval(() => { if (pending && navigator.onLine) send(); }, 4000);
