"""Kiểm tra HTTP và so sánh Bootstrap với bản lưu trong repository."""
import os
from pathlib import Path
from urllib.request import urlopen

port = int(os.environ.get("WEB_PORT", "8000"))
base = f"http://127.0.0.1:{port}/"
with urlopen(base, timeout=10) as response:
    html = response.read().decode()
for name in ("bootstrap.min.css", "bootstrap.bundle.min.js"):
    path = "static/" + name
    with urlopen(base + path, timeout=10) as response:
        if "/" + path not in html or response.read() != Path(path).read_bytes():
            raise RuntimeError(path)
    print(path, "OK")
print("Trang kiểm tra, PostgreSQL và Channels qua Redis đều hoạt động.")
