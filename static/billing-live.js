(() => {
    const state = document.getElementById("live-state");
    let edited = false;
    document.addEventListener("input", () => { edited = true; });
    async function refresh() {
        if (document.hidden) return;
        try {
            const response = await fetch(location.pathname, {cache:"no-store"});
            if (response.redirected) { location.assign(response.url); return; }
            if (!response.ok) return;
            const doc = new DOMParser().parseFromString(await response.text(), "text/html");
            if (doc.getElementById("live-state")?.textContent === state.textContent) return;
            if (!edited) { location.replace(location.pathname); return; }
            if (document.getElementById("reload-bill")) return;
            const link = document.createElement("a");
            link.id = "reload-bill";
            link.href = location.pathname;
            link.textContent = "Dữ liệu đã thay đổi. Tải lại để đối chiếu.";
            link.className = "alert alert-warning d-block";
            state.after(link);
        } catch { /* Khi nối lại, đọc toàn bộ trạng thái từ server. */ }
    }
    function watch() {
        const url = new URL("/ws/billing/" + state.dataset.role + "/", location.href);
        url.protocol = location.protocol === "https:" ? "wss:" : "ws:";
        const socket = new WebSocket(url);
        socket.onopen = refresh;
        socket.onmessage = refresh;
        socket.onclose = e => { if (e.code !== 4403) setTimeout(watch, 5000); };
    }
    document.addEventListener("visibilitychange", refresh);
    watch();
})();
