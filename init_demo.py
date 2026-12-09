"""Tạo thông tin đăng nhập cục bộ một lần, không in ra terminal."""

import json
import os
import secrets

if __name__ == "__main__":
    names = ("le_tan", "phuc_vu", "bep", "thu_ngan", "quan_ly")
    with os.fdopen(
        os.open(".env.demo", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w"
    ) as f:
        json.dump({name: secrets.token_urlsafe(18) for name in names}, f, indent=2)
