(() => {
    const state = document.getElementById("live-state");
    let edited = false;
    document.addEventListener("input", () => { edited = true; });
    async function refresh() {
        if (document.hidden) return;
        try {
            const here = location.pathname + location.search;
            const response = await fetch(here, {cache:"no-store"});
            if (response.redirected) { location.assign(response.url); return; }
            if (!response.ok) return;
            const doc = new DOMParser().parseFromString(await response.text(), "text/html");
            if (doc.getElementById("live-state")?.textContent === state.textContent) return;
            if (!edited) { location.replace(here); return; }
            if (document.getElementById("reload-bill")) return;
            const link = document.createElement("a");
            link.id = "reload-bill";
            link.href = here;
            link.textContent = "Dữ liệu đã thay đổi. Tải lại để đối chiếu.";
            link.className = "feedback mh30-reload";
            state.after(link);
        } catch { /* Khi nối lại, đọc toàn bộ trạng thái từ server. */ }
    }
    function watch() {
        const url = new URL("/ws/billing/" + state.dataset.role + "/", location.href);
        url.protocol = location.protocol === "https:" ? "wss:" : "ws:";
        const socket = new WebSocket(url);
        socket.onopen = () => { topbar.setNet(true); refresh(); };
        socket.onmessage = refresh;
        socket.onclose = e => {
            if (e.code !== 4403) { topbar.setNet(false); setTimeout(watch, 5000); }
        };
    }
    document.addEventListener("visibilitychange", refresh);
    watch();
})();
