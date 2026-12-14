(() => {
  const board = document.querySelector("#board");
  const rows = board.querySelector("#board-rows");
  let selectedLog = "served";
  function showLog(name) {
    selectedLog = name;
    rows.querySelectorAll("[data-track]").forEach(tab => {
      tab.setAttribute("aria-pressed", String(tab.dataset.track === name));
    });
    rows.querySelectorAll("[data-log]").forEach(panel => {
      panel.hidden = panel.dataset.log !== name;
    });
  }
  rows.addEventListener("click", event => {
    const tab = event.target.closest("[data-track]");
    if (tab) showLog(tab.dataset.track);
  });
  const feedback = board.querySelector("#feedback");
  const status = document.getElementById("connection");
  const {user, role, order, url} = board.dataset;
  const key = ["p4", user, order || role, "action"].join(".");
  const endpoint = new URL(url, location.origin);
  endpoint.search = location.search;
  endpoint.searchParams.set("fragment", "1");
  let socket, lastUpdate, refreshing, changed, busy, ready = false;
  let revision = "";
  function offline() {
    ready = false;
    status.textContent = "Mất kết nối" + (lastUpdate ? " · Cập nhật cuối " + lastUpdate : "");
    if (role === "BEP") rows.inert = true;
  }
  async function refresh() {
    if (rows.querySelector("dialog[open]")) return;
    changed = true;
    if (refreshing) return;
    refreshing = true;
    try {
      while (changed) {
        changed = false;
        const res = await fetch(endpoint, {cache:"no-store"});
        if (res.redirected || !res.ok) throw Error();
        const html = await res.text();
        const signature = html.replace(/name="csrfmiddlewaretoken" value="[^"]+"/g, "");
        if (rows.querySelector("dialog[open]")) return;
        if (revision !== signature) {
          // Giữ các trường đang nhập nếu dữ liệu gốc của chính form đó vẫn còn hiệu lực.
          const oldForms = new Map([...rows.querySelectorAll("form")].map(f => [formKey(f), f]));
          const scroll = [...rows.querySelectorAll(".mh20-lane, .mh20-more, .service-lane")].map(el => el.scrollTop);
          rows.innerHTML = html;
          showLog(selectedLog);
          rows.querySelectorAll(".mh20-lane, .mh20-more, .service-lane").forEach((el, i) => {
            el.scrollTop = scroll[i] || 0;
          });
          for (const form of rows.querySelectorAll("form")) {
            const old = oldForms.get(formKey(form));
            if (!old) continue;
            for (const input of form.querySelectorAll("input:not([type=hidden]), select")) {
              const oldInput = old.elements[input.name];
              if (oldInput?.dataset?.touched) input.dataset.touched = "1";
              const value = oldInput?.value;
              if (value === undefined) continue;
              if (!input.options || [...input.options].some(o => o.value === value && !o.disabled)) input.value = value;
            }
          }
          const deliveries = rows.querySelector("[data-deliveries]");
          if (deliveries) {
            document.querySelector("[data-ready-count]").textContent = deliveries.dataset.deliveries;
            document.querySelector("[data-ready-badge]").hidden = deliveries.dataset.deliveries === "0";
          }
          revision = signature;
          document.dispatchEvent(new Event("stock-changed"));
        }
        ready = true;
        rows.inert = false;
        lastUpdate = new Date().toLocaleTimeString("vi");
        status.textContent = "Cập nhật lúc " + lastUpdate;
      }
    } catch { offline(); }
    finally { refreshing = false; }
  }
  function formKey(form) {
    return [form.getAttribute("action"), ...["expected","original","operation"].map(n => form.elements[n]?.value)].join("|");
  }
  async function retry() {
    const saved = localStorage.getItem(key);
    if (!saved || busy || !navigator.onLine) return;
    busy = true;
    const command = JSON.parse(saved);
    const stockChange = ["out", "open"].includes(command.fields.choice);
    try {
      if (command.conflict) { feedback.textContent = command.conflict; return; }
      const body = new URLSearchParams(command.fields);
      body.set("csrfmiddlewaretoken", document.querySelector("[name=csrfmiddlewaretoken]").value);
      // UC14 đổi cờ bán chung. Gửi lại lệnh cũ có thể đảo một quyết định mới của bếp.
      if (stockChange) localStorage.removeItem(key);
      const res = await fetch(command.url, {method:"POST", body});
      if (res.redirected || res.status === 403) {
        feedback.textContent = "Phiên đã hết hiệu lực. Đăng nhập lại để tra kết quả.";
        return;
      }
      const result = await res.json();
      feedback.dataset.error = result.error ? "1" : "0";
      feedback.textContent = result.error || result.message || [...result.warnings,
        ...result.rows.map(r => r.line || r.existing).filter(Boolean).map(id => "Đã gửi dòng #" + id)].join(" ");
      if (result.code === "closed") {
        localStorage.setItem(key, JSON.stringify({...command, conflict:result.error}));
      } else if (res.ok || [400,409].includes(res.status)) localStorage.removeItem(key);
      await refresh();
    } catch {
      feedback.textContent = stockChange
        ? "Chưa nhận được kết quả. Kiểm tra trạng thái bán hiện tại trước khi xác nhận lại."
        : "Chưa nhận được kết quả. Đang giữ mã và nội dung để gửi lại.";
      if (stockChange) await refresh();
    }
    finally { busy = false; }
  }
  rows.addEventListener("submit", e => {
    e.preventDefault();
    if (busy || (role === "BEP" && !ready)) return;
    if (localStorage.getItem(key)) { retry(); return; }
    const form = e.target;
    form.closest("dialog")?.close();
    const fields = Object.fromEntries(new FormData(form));
    delete fields.csrfmiddlewaretoken;
    if (e.submitter?.name) fields[e.submitter.name] = e.submitter.value;
    if (form.hasAttribute("data-operation") || form.hasAttribute("data-replacement")) fields.token = crypto.randomUUID();
    if (form.hasAttribute("data-replacement")) {
      fields.items = JSON.stringify([{dish:fields.dish, quantity:fields.quantity, note:""}]);
    }
    localStorage.setItem(key, JSON.stringify({url:form.getAttribute("action"), fields}));
    retry();
  });
  function connect() {
    const path = order ? "/ws/service/" + order + "/" : "/ws/board/" + role + "/";
    socket = new WebSocket((location.protocol === "https:" ? "wss://" : "ws://") + location.host + path);
    socket.onopen = async () => { await refresh(); retry(); };
    socket.onmessage = e => { if (JSON.parse(e.data).type === "refresh") refresh(); };
    socket.onclose = e => {
      offline();
      if (e.code !== 4403) setTimeout(connect, 1000);
      else status.textContent = "Phiên đã hết hiệu lực. Vui lòng đăng nhập lại.";
    };
  }
  window.addEventListener("offline", offline);
  window.addEventListener("online", async () => { await refresh(); retry(); });
  setInterval(() => {
    if (socket.readyState === WebSocket.OPEN) socket.send(JSON.stringify({type:"heartbeat"}));
    if (navigator.onLine) { refresh(); retry(); }
  }, 4000);
  connect();
})();
