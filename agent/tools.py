"""Tool layer for the research agent.

- disk cache (every network/LLM result is cached; reruns are free)
- web search via Composio's COMPOSIO_SEARCH toolkit, DuckDuckGo fallback
- page fetcher with HTML -> text stripping
- Gemini REST client with rate limiting, retries and model fallback
"""
from __future__ import annotations

import hashlib
import html as html_mod
import json
import re
import threading
import time
import urllib.parse

import httpx

from . import config

_print_lock = threading.Lock()


def log(msg: str) -> None:
    with _print_lock:
        print(msg, flush=True)


# ---------------------------------------------------------------- cache

def _cache_path(kind: str, key: str):
    h = hashlib.sha1(f"{kind}:{key}".encode()).hexdigest()
    return config.CACHE / f"{kind}_{h}.json"


def cache_get(kind: str, key: str):
    p = _cache_path(kind, key)
    if p.exists():
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            return None
    return None


def cache_put(kind: str, key: str, value) -> None:
    _cache_path(kind, key).write_text(
        json.dumps(value, ensure_ascii=False), encoding="utf-8"
    )


# ---------------------------------------------------------------- fetch

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")

_TAG_STRIP = re.compile(
    r"<(script|style|noscript|svg|nav|footer|header)[^>]*>.*?</\1>",
    re.DOTALL | re.IGNORECASE,
)
_TAGS = re.compile(r"<[^>]+>")
_WS = re.compile(r"[ \t]{2,}")
_NL = re.compile(r"\n{3,}")


def html_to_text(raw: str) -> str:
    txt = _TAG_STRIP.sub(" ", raw)
    txt = re.sub(r"<(br|/p|/div|/li|/h[1-6]|/tr)[^>]*>", "\n", txt, flags=re.I)
    txt = _TAGS.sub(" ", txt)
    txt = html_mod.unescape(txt)
    txt = _WS.sub(" ", txt)
    txt = _NL.sub("\n\n", txt)
    return txt.strip()


def fetch_page(url: str) -> dict:
    """Return {url, status, text} (text stripped, capped). Cached."""
    cached = cache_get("fetch", url)
    if cached is not None:
        return cached
    result = {"url": url, "status": 0, "text": ""}
    try:
        with httpx.Client(follow_redirects=True, timeout=config.FETCH_TIMEOUT,
                          headers={"User-Agent": UA, "Accept-Language": "en"}) as c:
            r = c.get(url)
            result["status"] = r.status_code
            if r.status_code == 200:
                ctype = r.headers.get("content-type", "")
                if "html" in ctype or "text" in ctype or "json" in ctype:
                    body = r.text
                    text = html_to_text(body) if "html" in ctype else body
                    result["text"] = text[: config.MAX_DOC_CHARS]
    except Exception as e:  # noqa: BLE001 - we record and move on
        result["status"] = -1
        result["error"] = str(e)[:200]
    cache_put("fetch", url, result)
    return result


# ---------------------------------------------------------------- search

def composio_search(query: str, num: int = 8) -> list[dict]:
    """Search via Composio COMPOSIO_SEARCH toolkit. Returns [{title,url,snippet}].
    Falls back to DuckDuckGo HTML if Composio is unavailable."""
    cached = cache_get("search", query)
    if cached is not None:
        return cached

    results: list[dict] = []
    if config.COMPOSIO_API_KEY:
        try:
            with httpx.Client(timeout=30) as c:
                r = c.post(
                    f"{config.COMPOSIO_BASE}/tools/execute/COMPOSIO_SEARCH_SEARCH",
                    headers={"x-api-key": config.COMPOSIO_API_KEY,
                             "Content-Type": "application/json"},
                    json={"user_id": "me", "arguments": {"query": query}},
                )
                if r.status_code == 200:
                    data = r.json().get("data", {})
                    # response shape: data.results.organic_results (SerpAPI-like)
                    organic = (
                        data.get("results", {}).get("organic_results")
                        or data.get("organic_results")
                        or data.get("results")
                        or []
                    )
                    if isinstance(organic, list):
                        for item in organic[:num]:
                            if isinstance(item, dict) and item.get("link"):
                                results.append({
                                    "title": item.get("title", ""),
                                    "url": item["link"],
                                    "snippet": item.get("snippet", ""),
                                    "source": "composio",
                                })
                else:
                    log(f"  [search] composio HTTP {r.status_code}: {r.text[:150]}")
        except Exception as e:  # noqa: BLE001
            log(f"  [search] composio error: {e}")

    if not results:
        results = _ddg_search(query, num)
    if not results:
        results = _bing_search(query, num)

    if results:                              # never cache empty result sets
        cache_put("search", query, results)
    return results


_DDG_RE = re.compile(
    r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>', re.DOTALL)
_ddg_lock = threading.Lock()
_ddg_last = [0.0]
DDG_MIN_INTERVAL = 5.0


def _ddg_search(query: str, num: int) -> list[dict]:
    with _ddg_lock:                          # throttle: DDG blocks rapid fire
        wait = DDG_MIN_INTERVAL - (time.monotonic() - _ddg_last[0])
        if wait > 0:
            time.sleep(wait)
        _ddg_last[0] = time.monotonic()
    try:
        with httpx.Client(timeout=20, headers={"User-Agent": UA}) as c:
            r = c.post("https://html.duckduckgo.com/html/", data={"q": query})
            out = []
            for href, title in _DDG_RE.findall(r.text)[:num]:
                # DDG wraps targets in a redirect: extract uddg param
                if "uddg=" in href:
                    href = urllib.parse.unquote(
                        href.split("uddg=")[1].split("&")[0])
                out.append({"title": html_to_text(title), "url": href,
                            "snippet": "", "source": "duckduckgo"})
            if not out and ("anomaly" in r.text or "challenge" in r.text
                            or r.status_code != 200):
                log(f"  [search] ddg rate-limited (HTTP {r.status_code})")
            return out
    except Exception as e:  # noqa: BLE001
        log(f"  [search] ddg error: {e}")
        return []


_BING_RE = re.compile(r'<li class="b_algo".*?<h2><a href="([^"]+)"[^>]*>(.*?)</a>',
                      re.DOTALL)


def _bing_search(query: str, num: int) -> list[dict]:
    """Last-resort fallback when Composio and DDG are both unavailable."""
    try:
        with httpx.Client(timeout=20, follow_redirects=True,
                          headers={"User-Agent": UA, "Accept-Language": "en"}) as c:
            r = c.get("https://www.bing.com/search",
                      params={"q": query, "count": num})
            out = []
            for href, title in _BING_RE.findall(r.text)[:num]:
                if href.startswith("http") and "bing.com" not in href:
                    out.append({"title": html_to_text(title), "url": href,
                                "snippet": "", "source": "bing"})
            if not out:
                log(f"  [search] bing empty (HTTP {r.status_code})")
            return out
    except Exception as e:  # noqa: BLE001
        log(f"  [search] bing error: {e}")
        return []


# ---------------------------------------------------------------- gemini

_gemini_lock = threading.Lock()
_last_call = [0.0]
_key_idx = [0]


def _rate_limit() -> None:
    with _gemini_lock:
        wait = config.GEMINI_MIN_SECONDS_BETWEEN_CALLS - (time.monotonic() - _last_call[0])
        if wait > 0:
            time.sleep(wait)
        _last_call[0] = time.monotonic()


def gemini_json(prompt: str, model: str | None = None, retries: int = 4) -> dict | None:
    """Call Gemini, force JSON output, parse it. Cached by (model, prompt)."""
    model = model or config.GEMINI_BULK_MODEL
    key = f"{model}||{prompt}"
    cached = cache_get("llm", key)
    if cached is not None:
        return cached

    models_to_try = [model] + [m for m in config.GEMINI_FALLBACKS if m != model]
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "temperature": 0.1,
        },
    }
    keys = config.GEMINI_API_KEYS or [config.GEMINI_API_KEY]
    for m in models_to_try:
        for attempt in range(retries):
            _rate_limit()
            with _gemini_lock:
                _key_idx[0] = (_key_idx[0] + 1) % len(keys)
                api_key = keys[_key_idx[0]]
            url = (f"https://generativelanguage.googleapis.com/v1beta/models/"
                   f"{m}:generateContent?key={api_key}")
            try:
                with httpx.Client(timeout=120) as c:
                    r = c.post(url, json=body)
            except Exception as e:  # noqa: BLE001
                log(f"  [llm] network error ({e}); retry {attempt + 1}")
                time.sleep(5 * (attempt + 1))
                continue
            if r.status_code == 200:
                try:
                    text = r.json()["candidates"][0]["content"]["parts"][0]["text"]
                    parsed = json.loads(text)
                except (KeyError, IndexError, json.JSONDecodeError) as e:
                    log(f"  [llm] parse error on {m}: {e}")
                    return None
                cache_put("llm", key, parsed)
                return parsed
            if r.status_code == 429:
                if len(keys) > 1:      # another key may have quota: brief pause
                    log(f"  [llm] 429 on {m} (key {_key_idx[0] + 1}); rotating key")
                    time.sleep(3)
                    continue
                delay = 30 * (attempt + 1)
                m2 = re.search(r'"retryDelay":\s*"(\d+)s"', r.text)
                if m2:
                    delay = int(m2.group(1)) + 2
                log(f"  [llm] 429 on {m}; sleeping {delay}s")
                time.sleep(delay)
                continue
            if r.status_code in (404, 400):
                log(f"  [llm] {r.status_code} on {m}; trying next model")
                break  # next model in fallback chain
            log(f"  [llm] HTTP {r.status_code}: {r.text[:150]}; retry")
            time.sleep(10 * (attempt + 1))
    return None
