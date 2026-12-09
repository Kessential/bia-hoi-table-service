import os
import secrets
from pathlib import Path

sample = Path(".env.example").read_text()
for key in ("SECRET_KEY", "POSTGRES_PASSWORD"):
    sample = sample.replace(key + "=\n", key + "=" + secrets.token_hex(32) + "\n")
with os.fdopen(os.open(".env", os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
    f.write(sample)
