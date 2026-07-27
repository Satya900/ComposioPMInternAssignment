"""Aggregate patterns + accuracy metrics -> data/report.json (feeds the web page)."""
from __future__ import annotations

import json
from collections import Counter, defaultdict

from . import config


def run() -> None:
    recs = json.loads((config.DATA / "research_final.json").read_text(encoding="utf-8"))
    log_path = config.DATA / "verification_log.json"
    changes = json.loads(log_path.read_text(encoding="utf-8")) if log_path.exists() else []
    human_path = config.DATA / "human_check.json"
    human = json.loads(human_path.read_text(encoding="utf-8")) if human_path.exists() else None

    by_cat = defaultdict(list)
    for r in recs:
        by_cat[r["category"]].append(r)

    auth_counter = Counter()
    for r in recs:
        for a in r.get("auth_methods", []):
            auth_counter[a] += 1

    access_by_cat = {
        cat: dict(Counter(r.get("access_model", "?") for r in rows))
        for cat, rows in by_cat.items()
    }
    verdict_by_cat = {
        cat: dict(Counter(r.get("verdict", "?") for r in rows))
        for cat, rows in by_cat.items()
    }
    blockers = Counter(
        r.get("main_blocker", "").strip().lower()[:60]
        for r in recs if r.get("verdict") in ("yellow", "red") and r.get("main_blocker"))

    # verification stats: fields checked vs corrected = measured pass-1 error rate
    n_checked_fields = sum(
        len(r.get("verification", {}).get("checks", [])) for r in recs)
    n_corrected = len(changes)
    corrected_fields = Counter(c["field"] for c in changes)

    report = {
        "totals": {
            "apps": len(recs),
            "green": sum(1 for r in recs if r.get("verdict") == "green"),
            "yellow": sum(1 for r in recs if r.get("verdict") == "yellow"),
            "red": sum(1 for r in recs if r.get("verdict") == "red"),
            "self_serve": sum(1 for r in recs if r.get("access_model") in
                              ("self_serve_free", "free_trial")),
            "gated": sum(1 for r in recs if r.get("access_model") in
                         ("admin_approval", "partner_gated", "contact_sales",
                          "paid_only", "no_public_api")),
            "official_mcp": sum(1 for r in recs if r.get("has_official_mcp") is True),
            "in_composio_catalog": sum(
                1 for r in recs if r.get("composio_status", {}).get("in_catalog")),
            "needs_human": sum(1 for r in recs if r.get("needs_human")),
        },
        "auth_distribution": dict(auth_counter.most_common()),
        "access_by_category": access_by_cat,
        "verdict_by_category": verdict_by_cat,
        "top_blockers": dict(blockers.most_common(12)),
        "verification": {
            "fields_checked": n_checked_fields,
            "fields_corrected": n_corrected,
            "pass1_field_accuracy": round(1 - n_corrected / n_checked_fields, 4)
            if n_checked_fields else None,
            "corrections_by_field": dict(corrected_fields.most_common()),
            "corrections": changes,
        },
        "human_check": human,
    }
    out = config.DATA / "report.json"
    out.write_text(json.dumps(report, indent=1, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report["totals"], indent=2))
    print(f"-> {out}")
