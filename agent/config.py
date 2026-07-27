"""Central config: keys, models, paths, rate limits."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
CACHE = DATA / "cache"
CACHE.mkdir(parents=True, exist_ok=True)


def _load_dotenv() -> None:
    """Tiny .env loader (no dependency). Existing env vars win."""
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, val = line.partition("=")
        key, val = key.strip(), val.strip().strip('"').strip("'")
        os.environ.setdefault(key, val)


_load_dotenv()

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
# Optional extra keys (GEMINI_API_KEY2, GEMINI_API_KEY3...) are rotated
# per-call to spread free-tier quota across projects.
GEMINI_API_KEYS = [k for k in [
    GEMINI_API_KEY,
    os.environ.get("GEMINI_API_KEY2", ""),
    os.environ.get("GEMINI_API_KEY3", ""),
] if k]
COMPOSIO_API_KEY = os.environ.get("COMPOSIO_API_KEY", "")

# Bulk extraction model (pass 1) and verification model (pass 2).
# Free-tier friendly; override via env if a model is unavailable on your key.
GEMINI_BULK_MODEL = os.environ.get("GEMINI_BULK_MODEL", "gemini-flash-lite-latest")
GEMINI_VERIFY_MODEL = os.environ.get("GEMINI_VERIFY_MODEL", "gemini-flash-latest")
# Fallback chain if a model 404s or is quota-exhausted for the day.
GEMINI_FALLBACKS = ["gemini-flash-lite-latest", "gemini-flash-latest",
                    "gemini-2.5-flash", "gemini-2.0-flash"]

# Gemini free tier is ~10-15 RPM depending on model; stay safely under.
GEMINI_MIN_SECONDS_BETWEEN_CALLS = float(os.environ.get("GEMINI_MIN_INTERVAL", "6.5"))

FETCH_TIMEOUT = 20.0
MAX_DOC_CHARS = 16000          # per fetched page fed to the LLM
MAX_PAGES_PER_APP = 4

COMPOSIO_BASE = "https://backend.composio.dev/api/v3"
