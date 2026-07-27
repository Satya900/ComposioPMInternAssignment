"""Cross-check each app against Composio's live toolkit catalog.

Primary source: Composio API v3 /toolkits?search=<name> (needs COMPOSIO_API_KEY).
Fallback: toolkits explicitly verified in the two 'Toolkit Parity' docs that
shipped with the assignment (marked source=parity_doc).
"""
from __future__ import annotations

import json

import httpx

from . import config, tools

# Toolkits named as supported-by-Composio (with tool counts) in the
# Composio Toolkit Parity 2026-W29 / 2026-W31 docs included in this repo.
PARITY_DOC_TOOLKITS = {
    "salesforce": 241, "hubspot": 348, "pipedrive": 450, "attio": 113,
    "zendesk": 452, "intercom": 143, "slack": 158, "discord": 27,
    "github": 874, "notion": 48, "airtable": 26, "linear": 46, "jira": 99,
    "asana": 154, "monday.com": 136, "clickup": 163, "stripe": 654,
    "quickbooks": 114, "shopify": 490,
}


# Manual matches where the catalog uses a different name than the brief
# (verified by hand against the live /toolkits API).
OVERRIDES = {
    "zoho crm": ("zoho", 57),          # Zoho toolkit covers CRM modules
    "whatsapp business": ("whatsapp", 57),
}


def _norm(name: str) -> str:
    return "".join(ch for ch in name.lower() if ch.isalnum())


def lookup_composio(app_name: str) -> dict:
    """Return {in_catalog, slug, n_tools, source} for one app."""
    cached = tools.cache_get("composio_toolkit", app_name)
    if cached is not None:
        return cached

    result = {"in_catalog": False, "slug": "", "n_tools": None, "source": "none"}
    q = app_name.split("(")[0].strip()

    ov = OVERRIDES.get(q.lower())
    if ov:
        result = {"in_catalog": True, "slug": ov[0], "n_tools": ov[1],
                  "source": "manual_override"}
        tools.cache_put("composio_toolkit", app_name, result)
        return result

    if config.COMPOSIO_API_KEY:
        try:
            with httpx.Client(timeout=30) as c:
                r = c.get(f"{config.COMPOSIO_BASE}/toolkits",
                          headers={"x-api-key": config.COMPOSIO_API_KEY},
                          params={"search": q, "limit": 10})
            if r.status_code == 200:
                items = r.json().get("items", [])
                target = _norm(q)
                for it in items:
                    slug = it.get("slug", "")
                    nm = it.get("name", "")
                    if _norm(nm) == target or _norm(slug) == target \
                            or target in _norm(nm):
                        meta = it.get("meta", {}) or {}
                        result = {
                            "in_catalog": True, "slug": slug,
                            "n_tools": meta.get("tools_count") or meta.get("toolsCount"),
                            "source": "composio_api",
                        }
                        break
                else:
                    result["source"] = "composio_api"  # searched, not found
            else:
                tools.log(f"  [composio] toolkits HTTP {r.status_code}")
        except Exception as e:  # noqa: BLE001
            tools.log(f"  [composio] toolkits error: {e}")

    if result["source"] in ("none",) or (
            result["source"] == "composio_api" and not result["in_catalog"]):
        key = _norm(q)
        for slug, n in PARITY_DOC_TOOLKITS.items():
            if _norm(slug) == key or key in _norm(slug):
                # parity doc beats a failed/absent API result
                if not result["in_catalog"]:
                    result = {"in_catalog": True, "slug": slug, "n_tools": n,
                              "source": "parity_doc"}
                break

    tools.cache_put("composio_toolkit", app_name, result)
    return result


def annotate_all() -> None:
    """Add composio_status to research_final.json records in place."""
    path = config.DATA / "research_final.json"
    recs = json.loads(path.read_text(encoding="utf-8"))
    for rec in recs:
        rec["composio_status"] = lookup_composio(rec["name"])
        print(f"#{rec['id']} {rec['name']}: "
              f"{'IN CATALOG' if rec['composio_status']['in_catalog'] else 'not found'}"
              f" ({rec['composio_status']['source']})")
    path.write_text(json.dumps(recs, indent=1, ensure_ascii=False), encoding="utf-8")
