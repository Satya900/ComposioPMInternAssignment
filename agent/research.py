"""Pass 1: research one app -> structured record with evidence URLs."""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor

from . import config, schema, tools

# Domains that are usually noise for API research
_BLOCKED_DOMAINS = (
    "youtube.com", "reddit.com", "medium.com", "quora.com", "facebook.com",
    "x.com", "twitter.com", "linkedin.com/pulse", "g2.com", "capterra.com",
    "wikipedia.org", "zapier.com/blog", "pipedream.com/apps",
)
_OFFICIAL_HINTS = ("docs.", "developer.", "developers.", "api.", "/docs",
                   "/developer", "/api", "help.", "support.", ".dev", "open.")


def _score_url(url: str, app: dict) -> int:
    u = url.lower()
    if any(b in u for b in _BLOCKED_DOMAINS):
        return -10
    score = 0
    # domain from the assignment hint is the strongest signal
    hint_domain = re.split(r"[/ ]", app["hint"].replace("http://", "").replace("https://", ""))[0]
    root = ".".join(hint_domain.split(".")[-2:]) if "." in hint_domain else hint_domain
    if root and root in u:
        score += 5
    name_slug = re.sub(r"[^a-z0-9]", "", app["name"].lower())[:8]
    if name_slug and name_slug in re.sub(r"[^a-z0-9]", "", u):
        score += 2
    if any(h in u for h in _OFFICIAL_HINTS):
        score += 3
    if "auth" in u or "oauth" in u or "getting-started" in u or "quickstart" in u:
        score += 2
    if "mcp" in u:
        score += 1
    return score


def _hint_candidates(app: dict) -> list[str]:
    """Candidate doc URLs derived from the assignment's website hint, so the
    agent still has somewhere to look even if search fails entirely."""
    hint = app["hint"].replace("http://", "").replace("https://", "")
    domain = re.split(r"[/ ]", hint)[0].strip().lower()
    if "." not in domain:
        return []
    path = hint[len(domain):].split(" ")[0]
    root = ".".join(domain.split(".")[-2:])
    urls = [f"https://{domain}{path}"]
    if not domain.startswith(("docs.", "developer.", "developers.", "api.", "open.", "help.")):
        urls += [f"https://docs.{root}", f"https://developers.{root}",
                 f"https://developer.{root}"]
    return urls


def gather_sources(app: dict) -> tuple[list[dict], list[dict]]:
    """Run searches, pick best URLs, fetch them. Returns (search_results, pages)."""
    queries = [
        f'{app["name"]} API documentation authentication',
        f'{app["name"]} MCP server',
    ]
    seen_urls: set[str] = set()
    all_results: list[dict] = []
    for q in queries:
        for r in tools.composio_search(q):
            if r["url"] not in seen_urls:
                seen_urls.add(r["url"])
                all_results.append(r)

    ranked = sorted(all_results, key=lambda r: _score_url(r["url"], app), reverse=True)
    candidates = [r["url"] for r in ranked if _score_url(r["url"], app) > 0]
    candidates = candidates[: config.MAX_PAGES_PER_APP]
    # always include hint-derived URLs that search did not already surface
    for u in _hint_candidates(app):
        if u not in seen_urls and len(candidates) < config.MAX_PAGES_PER_APP + 2:
            candidates.append(u)

    with ThreadPoolExecutor(max_workers=4) as ex:
        pages = list(ex.map(tools.fetch_page, candidates))
    pages = [p for p in pages if p.get("text")]
    return all_results, pages


PROMPT_TEMPLATE = """You are an API-integration researcher at Composio (a platform that turns \
SaaS apps into tools AI agents can call). Research the app below and answer STRICTLY from the \
provided sources. If the sources do not answer a field, use your background knowledge but lower \
confidence and say so in notes.

APP: {name}
CATEGORY (given): {category}
WEBSITE HINT: {hint}

SEARCH RESULTS (title | url | snippet):
{search_block}

FETCHED DOCUMENTATION PAGES:
{pages_block}

Return ONLY a JSON object with these exact fields:
{{
  "one_liner": "what the app does, one line",
  "auth_methods": ["subset of: OAuth2, API key, Basic, Bearer token, JWT, mTLS, Session/cookie, None (public), Other"],
  "access_model": "one of: self_serve_free | free_trial | paid_only | admin_approval | partner_gated | contact_sales | no_public_api",
  "api_type": "one of: REST | GraphQL | REST+GraphQL | SDK/CLI only | MCP only | none",
  "api_breadth": "one of: large (100+ endpoints) | medium | small (<20) | none  -- answer with just the word",
  "has_official_mcp": true/false,
  "has_webhooks": true/false,
  "verdict": "green | yellow | red  -- green: an agent toolkit could be built today with self-serve credentials; yellow: buildable but with real friction (approval process, paid plan, narrow API); red: blocked (no public API, partner-gated, or credentials unobtainable)",
  "main_blocker": "the single main blocker if yellow/red, empty string if green",
  "evidence": [{{"field": "auth_methods|access_model|api_type|has_official_mcp|verdict", "url": "the URL that supports this", "quote": "short verbatim-ish quote from that source"}}],
  "confidence": 0.0-1.0,
  "notes": "anything a human should double-check, or ''"
}}

Rules:
- auth_methods describes HOW requests are authenticated, only from the allowed list (GraphQL/REST are api_type, never auth methods).
- access_model is about a DEVELOPER getting working API credentials: can they sign up free and get a key/token today? A free developer sandbox counts as self_serve_free even if production use is paid.
- OAuth2 client apps that require a review/approval process before real users can auth = admin_approval or partner_gated, note it.
- Evidence: at least one entry each for auth_methods, access_model, api_type. Prefer official docs URLs from the sources above.
- Be conservative: unsupported claims lower confidence."""


def build_prompt(app: dict, search_results: list[dict], pages: list[dict]) -> str:
    search_block = "\n".join(
        f'- {r["title"][:80]} | {r["url"]} | {r.get("snippet", "")[:150]}'
        for r in search_results[:12]) or "(no search results)"
    pages_block = "\n\n".join(
        f'=== SOURCE: {p["url"]} ===\n{p["text"][:config.MAX_DOC_CHARS]}'
        for p in pages) or "(no pages fetched successfully)"
    return PROMPT_TEMPLATE.format(
        name=app["name"], category=app["category"], hint=app["hint"],
        search_block=search_block, pages_block=pages_block)


def research_app(app: dict) -> dict:
    rec = schema.blank_record(app)
    try:
        search_results, pages = gather_sources(app)
        rec["sources_fetched"] = [p["url"] for p in pages]
        if not pages:
            rec["errors"].append("no pages fetched (search empty or all fetches failed)")
            rec["needs_human"] = True
        prompt = build_prompt(app, search_results, pages)
        out = tools.gemini_json(prompt, model=config.GEMINI_BULK_MODEL)
        if out is None:
            rec["errors"].append("LLM returned nothing / unparseable")
            rec["needs_human"] = True
            return rec
        for k in schema.REQUIRED_FIELDS:
            if k in out:
                rec[k] = out[k]
        # normalize api_breadth like "large (100+ endpoints)" -> "large"
        if isinstance(rec.get("api_breadth"), str):
            rec["api_breadth"] = rec["api_breadth"].split(" ")[0].split("(")[0].strip().lower()
        # normalize auth method variants the model likes to invent
        if isinstance(rec.get("auth_methods"), list):
            rec["auth_methods"] = [schema.normalize_auth(a) for a in rec["auth_methods"]]
            rec["auth_methods"] = [a for i, a in enumerate(rec["auth_methods"])
                                   if a and a not in rec["auth_methods"][:i]]
        problems = schema.validate(rec)
        if problems:
            rec["errors"].extend(problems)
            rec["needs_human"] = True
        if float(rec.get("confidence") or 0) < 0.6:
            rec["needs_human"] = True
    except Exception as e:  # noqa: BLE001
        rec["errors"].append(f"pipeline exception: {e}")
        rec["needs_human"] = True
    return rec
