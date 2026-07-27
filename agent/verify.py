"""Pass 2: verification loop.

For every app record from pass 1:
  1. Re-fetch each evidence URL independently.
  2. Ask the verifier model (a DIFFERENT model than pass 1) to judge each
     claimed field against the actual page text: supported / contradicted /
     not_found, with a corrected value when contradicted.
  3. Apply corrections, log every field-level change (this diff is the
     measured "accuracy moved from pass 1 to pass 2" evidence).

Output: data/research_final.json + data/verification_log.json
"""
from __future__ import annotations

import json
from concurrent.futures import ThreadPoolExecutor

from . import config, schema, tools

VERIFY_PROMPT = """You are a strict fact-checker for API-integration research.

APP: {name}

CLAIMS MADE BY A RESEARCH AGENT:
{claims_block}

EVIDENCE PAGES (re-fetched independently):
{pages_block}

For EACH claim, judge it against the evidence pages (plus well-established knowledge
of this product if pages are thin). Return ONLY JSON:
{{
  "checks": [
    {{
      "field": "<claim field>",
      "status": "supported | contradicted | not_found",
      "corrected_value": <null, or the corrected value with the SAME type/format as the claim>,
      "reason": "one line",
      "best_url": "the evidence URL that decides it, or ''"
    }}
  ],
  "overall_confidence": 0.0-1.0
}}

Rules:
- 'contradicted' requires the evidence to actually say otherwise; prefer 'not_found' when pages are just silent.
- For auth_methods, corrected_value must be a JSON array from: OAuth2, API key, Basic, Bearer token, JWT, mTLS, Session/cookie, None (public), Other.
- For access_model: self_serve_free | free_trial | paid_only | admin_approval | partner_gated | contact_sales | no_public_api.
- For verdict: green | yellow | red. For api_type: REST | GraphQL | REST+GraphQL | SDK/CLI only | MCP only | none. For api_breadth: large | medium | small | none.
- has_official_mcp / has_webhooks corrected_value must be true or false."""

CHECK_FIELDS = ["auth_methods", "access_model", "api_type", "api_breadth",
                "has_official_mcp", "has_webhooks", "verdict"]


def verify_app(rec: dict) -> tuple[dict, list[dict]]:
    """Returns (corrected_record, change_log_entries)."""
    changes: list[dict] = []
    urls = list({e["url"] for e in rec.get("evidence", []) if e.get("url")})
    urls = urls[:3] or rec.get("sources_fetched", [])[:2]
    with ThreadPoolExecutor(max_workers=4) as ex:
        pages = [p for p in ex.map(tools.fetch_page, urls) if p.get("text")]

    claims_block = "\n".join(
        f"- {f}: {json.dumps(rec.get(f), ensure_ascii=False)}" for f in CHECK_FIELDS)
    pages_block = "\n\n".join(
        f"=== SOURCE: {p['url']} ===\n{p['text'][:8000]}" for p in pages) \
        or "(no evidence pages could be fetched; judge from established knowledge, be conservative)"

    out = tools.gemini_json(
        VERIFY_PROMPT.format(name=rec["name"], claims_block=claims_block,
                             pages_block=pages_block),
        model=config.GEMINI_VERIFY_MODEL)

    new = dict(rec)
    new["verification"] = {"checked": bool(out), "pages_refetched": len(pages),
                           "checks": []}
    if not out or "checks" not in out:
        new["errors"] = rec.get("errors", []) + ["verifier returned nothing"]
        new["needs_human"] = True
        return new, changes

    for chk in out["checks"]:
        field = chk.get("field")
        if field not in CHECK_FIELDS:
            continue
        new["verification"]["checks"].append(chk)
        if chk.get("status") == "contradicted" and chk.get("corrected_value") is not None:
            old_val = new.get(field)
            corrected = chk["corrected_value"]
            if corrected != old_val:
                new[field] = corrected
                changes.append({
                    "app_id": rec["id"], "app": rec["name"], "field": field,
                    "pass1_value": old_val, "corrected_value": corrected,
                    "reason": chk.get("reason", ""), "url": chk.get("best_url", ""),
                })
        elif chk.get("status") == "not_found":
            new["needs_human"] = True

    try:
        oc = float(out.get("overall_confidence", rec.get("confidence", 0.5)))
        new["confidence"] = round((float(rec.get("confidence") or 0.5) + oc) / 2, 2)
    except (TypeError, ValueError):
        pass

    problems = schema.validate(new)
    if problems:
        new["errors"] = new.get("errors", []) + [f"post-verify: {p}" for p in problems]
        new["needs_human"] = True
    return new, changes


def run(only: set[int] | None = None, limit: int | None = None) -> None:
    src = config.DATA / "research_pass1.json"
    recs = json.loads(src.read_text(encoding="utf-8"))
    final_path = config.DATA / "research_final.json"
    log_path = config.DATA / "verification_log.json"

    final = {r["id"]: r for r in json.loads(final_path.read_text(encoding="utf-8"))} \
        if final_path.exists() else {}
    all_changes = json.loads(log_path.read_text(encoding="utf-8")) \
        if log_path.exists() else []
    done_ids = {c for c in final if final[c].get("verification", {}).get("checked")}

    todo = [r for r in recs
            if (only is None or r["id"] in only) and r["id"] not in done_ids]
    if limit:
        todo = todo[:limit]
    print(f"verifying {len(todo)} apps ({len(done_ids)} already verified)")

    for i, rec in enumerate(todo, 1):
        print(f"[{i}/{len(todo)}] verify #{rec['id']} {rec['name']} ...")
        new, changes = verify_app(rec)
        final[rec["id"]] = new
        all_changes = [c for c in all_changes if c["app_id"] != rec["id"]] + changes
        (config.DATA / "research_final.json").write_text(
            json.dumps([final[k] for k in sorted(final)], indent=1, ensure_ascii=False),
            encoding="utf-8")
        log_path.write_text(json.dumps(all_changes, indent=1, ensure_ascii=False),
                            encoding="utf-8")
        if changes:
            for c in changes:
                print(f"    CORRECTED {c['field']}: {c['pass1_value']} -> {c['corrected_value']}")
        else:
            print("    all claims held")
    print(f"done. {len(all_changes)} total corrections -> {log_path}")
