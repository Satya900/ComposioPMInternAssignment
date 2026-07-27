"""Record schema + validation for one researched app. No pydantic: a
whitelist validator keeps the pipeline dependency-free and the failure
modes obvious."""
from __future__ import annotations

AUTH_METHODS = {
    "OAuth2", "API key", "Basic", "Bearer token", "JWT", "mTLS",
    "Session/cookie", "None (public)", "Other",
}
ACCESS_MODELS = {
    "self_serve_free",    # dev can get working credentials free, no human in loop
    "free_trial",         # self-serve but only on a time/usage-limited trial
    "paid_only",          # needs a paid plan, but still self-serve checkout
    "admin_approval",     # workspace admin / app review required
    "partner_gated",      # partnership or app-review program required
    "contact_sales",      # no self-serve path at all
    "no_public_api",      # nothing to get credentials for
}
API_TYPES = {"REST", "GraphQL", "REST+GraphQL", "SDK/CLI only", "MCP only", "none"}
BREADTH = {"large", "medium", "small", "none"}
VERDICTS = {"green", "yellow", "red"}

REQUIRED_FIELDS = [
    "one_liner", "auth_methods", "access_model", "api_type", "api_breadth",
    "has_official_mcp", "has_webhooks", "verdict", "main_blocker", "evidence",
    "confidence", "notes",
]


_AUTH_ALIASES = {
    "oauth": "OAuth2", "oauth2": "OAuth2", "oauth 2": "OAuth2",
    "oauth 2.0": "OAuth2", "oauth2.0": "OAuth2", "oauth 2.1": "OAuth2",
    "oauth2.1": "OAuth2", "api key": "API key", "apikey": "API key",
    "api token": "API key", "personal access token": "Bearer token",
    "bearer": "Bearer token", "bearer token": "Bearer token",
    "token": "Bearer token", "basic": "Basic", "basic auth": "Basic",
    "jwt": "JWT", "mtls": "mTLS", "none": "None (public)",
    "none (public)": "None (public)", "session": "Session/cookie",
    "session/cookie": "Session/cookie", "graphql": "Other",
}


def normalize_auth(value: str) -> str:
    if not isinstance(value, str):
        return ""
    v = value.strip()
    if v in AUTH_METHODS:
        return v
    return _AUTH_ALIASES.get(v.lower(), "Other" if v else "")


def blank_record(app: dict) -> dict:
    return {
        "id": app["id"],
        "name": app["name"],
        "category": app["category"],
        "hint": app["hint"],
        "one_liner": "",
        "auth_methods": [],
        "access_model": "",
        "api_type": "",
        "api_breadth": "",
        "has_official_mcp": None,
        "has_webhooks": None,
        "verdict": "",
        "main_blocker": "",
        "evidence": [],          # [{field, url, quote}]
        "confidence": 0.0,
        "notes": "",
        "needs_human": False,
        "errors": [],
    }


def validate(rec: dict) -> list[str]:
    """Return a list of problems; empty list == valid."""
    problems = []
    for f in REQUIRED_FIELDS:
        if f not in rec:
            problems.append(f"missing field: {f}")
    no_api = rec.get("access_model") == "no_public_api" or rec.get("api_type") == "none"
    if not isinstance(rec.get("auth_methods"), list) or not rec.get("auth_methods"):
        if not no_api:                       # no public API -> no auth is coherent
            problems.append("auth_methods empty")
    else:
        bad = [a for a in rec["auth_methods"] if a not in AUTH_METHODS]
        if bad:
            problems.append(f"unknown auth_methods: {bad}")
    if rec.get("access_model") not in ACCESS_MODELS:
        problems.append(f"bad access_model: {rec.get('access_model')!r}")
    if rec.get("api_type") not in API_TYPES:
        problems.append(f"bad api_type: {rec.get('api_type')!r}")
    if rec.get("api_breadth") not in BREADTH:
        problems.append(f"bad api_breadth: {rec.get('api_breadth')!r}")
    if rec.get("verdict") not in VERDICTS:
        problems.append(f"bad verdict: {rec.get('verdict')!r}")
    ev = rec.get("evidence")
    if not isinstance(ev, list) or not ev:
        problems.append("no evidence URLs")
    else:
        for e in ev:
            if not isinstance(e, dict) or not e.get("url"):
                problems.append(f"malformed evidence entry: {e!r}")
                break
    try:
        c = float(rec.get("confidence", -1))
        if not 0.0 <= c <= 1.0:
            problems.append("confidence out of range")
    except (TypeError, ValueError):
        problems.append("confidence not a number")
    return problems
