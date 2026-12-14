import os
from pathlib import Path


def load_env_file() -> None:
    """Load .env from the project folder. Existing environment variables win."""
    path = Path.cwd() / ".env"
    if not path.is_file():
        return
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def require_database_url() -> str:
    url = os.environ.get("DATABASE_URL", "").strip()
    if not url:
        raise SystemExit("DATABASE_URL is required")
    return url


def port() -> int:
    raw = os.environ.get("PORT", "8080")
    try:
        value = int(raw)
    except ValueError:
        raise SystemExit(f"PORT must be a number, got {raw}") from None
    if not 0 < value < 65536:
        raise SystemExit(f"PORT must be a number, got {raw}")
    return value
