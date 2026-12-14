(() => {
  const logout = document.querySelector(".rail-logout");
  if (logout) {
    const {activity, draftPrefix} = logout.dataset;
    // UC02 1a. Không phát định kỳ, không phát bù khi nối lại hoặc đổi tab.
    let nextActivity = 0;
    function recordActivity(event) {
      if (!event.isTrusted || event.repeat || document.hidden || !navigator.onLine ||
          logout.contains(event.target) || performance.now() < nextActivity) return;
      nextActivity = performance.now() + 10000;
      fetch(activity, {
        method: "POST",
        headers: {"X-CSRFToken": logout.elements.csrfmiddlewaretoken.value},
        redirect: "manual",
      }).then(response => {
        if (response.type === "opaqueredirect" || response.status === 403) {
          notify("Phiên không còn hiệu lực. Đăng nhập lại trước khi tiếp tục.", true);
        }
      }).catch(() => { nextActivity = 0; });
    }
    for (const type of ["pointerdown", "keydown", "input"]) {
      document.addEventListener(type, recordActivity, true);
    }

    // UC02 1b. Kiểm cả các bàn khác và lượt đang chờ gửi lại của chính nhân viên.
    if (draftPrefix) logout.addEventListener("submit", event => {
      let question;
      try {
        const hasDraft = Object.keys(localStorage).some(key => {
          if (!key.startsWith(draftPrefix)) return false;
          const data = JSON.parse(localStorage.getItem(key));
          return key.endsWith(".draft") ? data?.length : data?.items?.length;
        });
        if (!hasDraft) return;
        question = "Còn món chưa gửi hoặc đang chờ bếp xác nhận. Nháp sẽ được giữ trên thiết bị này cho tài khoản của bạn. Đăng xuất?";
      } catch {
        question = "Không kiểm tra được món chưa gửi bếp. Bạn vẫn muốn đăng xuất?";
      }
      if (!window.confirm(question)) event.preventDefault();
    });
  }

  // Thông báo ràng buộc theo ngôn ngữ ứng dụng, kể cả form cập nhật realtime.
  document.addEventListener("invalid", e => {
    const field = e.target;
    if (!field.setCustomValidity || field.matches(".vn-display")) return;
    field.setCustomValidity("");
    const v = field.validity;
    const name = field.name === "guests" ? "Số khách" : "Giá trị";
    const message = v.rangeUnderflow ? name + " phải từ " + field.min + " trở lên." :
      v.rangeOverflow ? name + " không được vượt quá " + field.max + "." :
      v.stepMismatch && field.type === "number" ? field.step && field.step !== "1" ? name + " phải theo bước " + field.step + "." : name + " phải là số nguyên." :
      v.valueMissing ? "Vui lòng điền trường bắt buộc này." :
      v.typeMismatch && field.type === "email" ? "Địa chỉ email không hợp lệ." :
      field.type === "tel" ? "Số điện thoại không hợp lệ." : "Vui lòng kiểm tra lại giá trị đã nhập.";
    field.setCustomValidity(message);
  }, true);
  for (const type of ["input", "change"]) document.addEventListener(type, e => {
    if (e.target.validity?.customError && !e.target.matches(".vn-display")) e.target.setCustomValidity("");
  }, true);

  function popup(title) {
    const dialog = document.createElement("dialog");
    dialog.className = "popup";
    dialog.ariaLabel = title;
    dialog.innerHTML = '<button type="button" class="btn dismiss" aria-label="Đóng">×</button><h2></h2>';
    dialog.querySelector("h2").textContent = title;
    dialog.querySelector("button").onclick = () => dialog.close();
    dialog.addEventListener("close", () => dialog.remove());
    document.body.append(dialog);
    return dialog;
  }

  function notify(message, error = false) {
    if (!message) return;
    if (error && message.length > 95) {
      const dialog = popup("Chưa thực hiện được thao tác");
      const text = document.createElement("p");
      text.textContent = message;
      dialog.append(text);
      dialog.showModal();
      return;
    }
    document.querySelector(".flash")?.remove();
    const toast = document.createElement("div");
    const kind = /^(Món chặn|Còn |Chưa thể|Khách quá hạn)/.test(message) ? "warning" :
      error ? "failed" : /^(Đã |Thành công|Duyệt)/.test(message) ? "success" : "info";
    toast.className = "flash " + kind;
    toast.setAttribute("role", error ? "alert" : "status");
    const close = document.createElement("button");
    close.className = "btn";
    close.textContent = "×";
    close.ariaLabel = "Đóng thông báo";
    close.onclick = () => toast.remove();
    toast.append({warning:"⚠", failed:"!", info:"ⓘ", success:"✓"}[kind], " ", message, close);
    document.body.append(toast);
    setTimeout(() => toast.remove(), 5000);
  }

  for (const source of document.querySelectorAll(".feedback:not(.mh30-error), #feedback, .adm-full[role=alert]")) {
    if (source.closest("dialog")) continue;
    const relay = () => {
      const text = source.textContent.trim();
      if (!text) return;
      source.hidden = true;
      notify(text, source.getAttribute("role") === "alert" || source.dataset.error === "1" ||
        /^(Chưa|Không|Phiên|Lỗi|Order đã đóng|Kiểm tra)/.test(text));
    };
    relay();
    new MutationObserver(relay).observe(source, {childList: true, characterData: true, subtree: true});
  }

  document.addEventListener("click", event => {
    const open = event.target.closest("[data-reason]");
    if (open) open.nextElementSibling.showModal();
    if (event.target.closest("[data-dismiss]")) event.target.closest("dialog")?.close();
  });

  document.addEventListener("submit", async event => {
    const form = event.target;
    if (!form.matches('form[action$="/queue/"], #grid form[action^="/billing/clean/"], #grid .reason-dialog form') || event.defaultPrevented) return;
    event.preventDefault();
    if (form.dataset.sending) return;
    form.dataset.sending = "1";
    try {
      const response = await fetch(form.action, {method: "POST", body: new FormData(form)});
      if (response.redirected) {
        if (form.action.endsWith("/queue/") && new URL(response.url).pathname === "/tables/") {
          sessionStorage.setItem("payment-queued", "Đã gửi yêu cầu thanh toán.");
        }
        return location.assign(response.url);
      }
      form.closest("dialog")?.close();
      if (form.closest("#grid")) document.dispatchEvent(new Event("floor-refresh"));
      const page = new DOMParser().parseFromString(await response.text(), "text/html");
      notify(page.querySelector('[role="alert"]')?.textContent.trim() || "Chưa thực hiện được thao tác.", true);
    } catch {
      form.closest("dialog")?.close();
      notify("Mất kết nối. Kiểm tra trạng thái bàn trước khi thử lại.", true);
    } finally {
      delete form.dataset.sending;
    }
  });

  if (window.frameElement?.classList.contains("ticket-frame")) {
    document.documentElement.classList.add("embedded");
    document.addEventListener("keydown", event => {
      if (event.key === "Escape") window.frameElement.closest("dialog").close();
    });
    document.addEventListener("click", event => {
      const link = event.target.closest("a");
      if (link?.pathname === "/reservations/") {
        event.preventDefault();
        window.frameElement.closest("dialog").close();
      }
    });
  } else if (window === top && document.querySelector(".mh02") && location.pathname.startsWith("/reservations/")) {
    const calendar = new URL("/reservations/", location.origin);
    calendar.searchParams.set("open", location.pathname + location.search);
    location.replace(calendar);
  } else if (document.querySelector(".mh01-side, #grid")) {
    document.addEventListener("click", event => {
      const link = event.target.closest("a");
      if (!link || !/^\/reservations\/.+/.test(link.pathname) || event.ctrlKey || event.metaKey) return;
      event.preventDefault();
      openTicket(link.href);
    });
    function openTicket(url) {
      const dialog = popup("Phiếu đặt bàn");
      dialog.classList.add("ticket-popup");
      const frame = document.createElement("iframe");
      frame.title = "Phiếu đặt bàn";
      frame.className = "ticket-frame";
      let posted = false;
      frame.onload = () => {
        const doc = frame.contentDocument;
        if (!doc) return;
        const arrival = doc.querySelector("[data-arrival]");
        if (posted && (arrival || doc.querySelector("[data-ticket-detail], .mh01-side"))) {
          sessionStorage.setItem("reservation-result", arrival?.textContent || "Đã cập nhật lịch đặt bàn.");
          location.reload();
          return;
        }
        posted = false;
        doc.addEventListener("submit", e => { posted = e.target.method === "post"; });
        const title = doc.querySelector(".mh02-top .topbar-title");
        if (title) {
          const heading = dialog.querySelector("h2");
          heading.textContent = title.textContent;
          const chip = doc.querySelector(".mh02-chip");
          if (chip) heading.append(" ", chip.cloneNode(true));
          dialog.ariaLabel = title.textContent;
        }
        dialog.classList.toggle("large", !!doc.querySelector("#ticket"));
        dialog.classList.toggle("detail", !!doc.querySelector("[data-ticket-detail]"));
        frame.style.height = "79dvh";
        const row = doc.querySelector(".mh02-row");
        if (row) {
          frame.style.height = Math.min(innerHeight * .79, row.scrollHeight + 18) + "px";
        }
      };
      frame.src = url;
      dialog.append(frame);
      dialog.showModal();
    }
    const calendar = new URL(location.href);
    const target = calendar.searchParams.get("open");
    if (target && /^\/reservations\/[^/?]+/.test(target)) {
      const url = new URL(target, location.origin);
      calendar.searchParams.delete("open");
      history.replaceState(null, "", calendar);
      if (url.origin === location.origin && url.pathname.startsWith("/reservations/")) openTicket(url);
    }
    const saved = sessionStorage.getItem("reservation-result");
    sessionStorage.removeItem("reservation-result");
    if (saved) notify(saved, saved.includes("quá hạn"));
  }

  if (document.querySelector("#grid") && sessionStorage.getItem("payment-queued")) {
    notify(sessionStorage.getItem("payment-queued"));
    sessionStorage.removeItem("payment-queued");
  }

  const reviews = document.querySelectorAll("[data-review]");
  reviews.forEach(button => button.onclick = () => {
    for (const item of reviews) {
      item.setAttribute("aria-pressed", String(item === button));
      document.getElementById(item.dataset.review).closest("form").hidden = item !== button;
    }
  });
  const selectedReview = new URLSearchParams(location.search).get("review");
  ([...reviews].find(button => button.dataset.review === "rq-" + selectedReview) || reviews[0])?.click();

  const records = document.querySelector(".records");
  if (records) {
    const rows = [...records.querySelectorAll("[data-status]")];
    const search = records.querySelector("input[type=search]");
    const day = records.querySelector("input[type=date]");
    const status = records.querySelector("select");
    for (const label of new Set(rows.map(row => row.dataset.status))) status.add(new Option(label, label));
    const pages = records.querySelector(".page-steps");
    const preview = records.querySelector(".record-preview");
    const desktop = matchMedia("(min-width: 1100px)");
    function select(row) {
      preview.replaceChildren();
      for (const item of rows) {
        item.classList.toggle("chosen", item === row);
        item.setAttribute("aria-pressed", String(item === row));
      }
      if (!row) return;
      const content = row.querySelector("dialog").cloneNode(true);
      content.querySelector(".dismiss").remove();
      preview.append(...content.childNodes);
      preview.scrollTop = 0;
    }
    for (const row of rows) {
      row.tabIndex = 0;
      row.setAttribute("role", "button");
      row.addEventListener("keydown", event => {
        if (event.target === row && ["Enter", " "].includes(event.key)) {
          event.preventDefault();
          row.click();
        }
      });
      row.addEventListener("click", event => {
        if (event.target.closest("form, a, dialog, input")) return;
        if (!desktop.matches) row.querySelector("dialog").showModal();
        select(row);
      });
    }
    const render = (index = 0) => {
      const matches = rows.filter(row => (!status.value || row.dataset.status === status.value) &&
        (!day.value || row.dataset.date === day.value) &&
        row.textContent.toLowerCase().includes(search.value.trim().toLowerCase()));
      rows.forEach(row => row.hidden = true);
      matches.slice(index * 10, index * 10 + 10).forEach(row => row.hidden = false);
      records.querySelector(".mh30-history, .mh30-reqs").scrollTop = 0;
      select(matches[index * 10]);
      renderPages(pages, Math.ceil(matches.length / 10), index, render);
      if (!matches.length && rows.length) pages.textContent = "Không có kết quả.";
    };
    records.querySelector(".record-filters").oninput = () => render();
    render();
  }
})();
