"""Human spot-check harness.

Draws a stratified sample (>=1 per category + all low-confidence rows up to a
cap), prints each app's key claims with evidence quotes/URLs, and records the
human verdict per field: y (right) / n (wrong, then type correction) / p
(partially right) / s (skip).

Usage: python -m agent.humancheck [--sample 15]
Writes: data/human_check.json  (consumed by report.py and the web page)
"""
from __future__ import annotations

import argparse
import json
import random

from . import config

FIELDS = ["auth_methods", "access_model", "api_type", "verdict"]


def pick_sample(recs: list[dict], n: int) -> list[dict]:
    random.seed(42)  # reproducible sample
    by_cat: dict[str, list[dict]] = {}
    for r in recs:
        by_cat.setdefault(r["category"], []).append(r)
    sample: list[dict] = []
    for rows in by_cat.values():                      # 1 per category
        sample.append(random.choice(rows))
    low_conf = sorted((r for r in recs if r.get("needs_human")
                       and r not in sample),
                      key=lambda r: float(r.get("confidence") or 0))
    for r in low_conf:                                # oversample the shaky ones
        if len(sample) >= n:
            break
        sample.append(r)
    pool = [r for r in recs if r not in sample]
    while len(sample) < n and pool:
        sample.append(pool.pop(random.randrange(len(pool))))
    return sorted(sample, key=lambda r: r["id"])


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--sample", type=int, default=15)
    args = ap.parse_args()

    recs = json.loads((config.DATA / "research_final.json").read_text(encoding="utf-8"))
    # only sample rows whose verification pass has completed (values are final)
    recs = [r for r in recs if r.get("verification", {}).get("checked")]
    if not recs:
        raise SystemExit("no verified rows yet - run the verify stage first")
    out_path = config.DATA / "human_check.json"
    existing = json.loads(out_path.read_text(encoding="utf-8")) if out_path.exists() \
        else {"sample_size": 0, "checks": []}
    done = {(c["app_id"], c["field"]) for c in existing["checks"]}

    sample = pick_sample(recs, args.sample)
    print(f"\n=== HUMAN SPOT-CHECK: {len(sample)} apps x {len(FIELDS)} fields ===")
    print("For each claim answer: y = correct / n = wrong / p = partial / s = skip\n")

    for rec in sample:
        print("=" * 70)
        print(f"#{rec['id']} {rec['name']}  ({rec['category']})  "
              f"conf={rec.get('confidence')}")
        for ev in rec.get("evidence", [])[:6]:
            print(f"   evidence[{ev.get('field')}]: {ev.get('url')}")
            if ev.get("quote"):
                print(f"      \"{str(ev['quote'])[:110]}\"")
        for field in FIELDS:
            if (rec["id"], field) in done:
                continue
            claim = json.dumps(rec.get(field), ensure_ascii=False)
            ans = input(f"   {field} = {claim}   [y/n/p/s] > ").strip().lower()
            if ans == "s" or ans not in ("y", "n", "p"):
                continue
            entry = {"app_id": rec["id"], "app": rec["name"], "field": field,
                     "claim": rec.get(field), "verdict": ans}
            if ans == "n":
                entry["correction"] = input("      correct value? > ").strip()
            existing["checks"].append(entry)
            out_path.write_text(json.dumps(existing, indent=1, ensure_ascii=False),
                                encoding="utf-8")

    checks = existing["checks"]
    n = len(checks)
    right = sum(1 for c in checks if c["verdict"] == "y")
    partial = sum(1 for c in checks if c["verdict"] == "p")
    existing["sample_size"] = len({c["app_id"] for c in checks})
    existing["summary"] = {
        "fields_checked": n,
        "correct": right,
        "partial": partial,
        "wrong": n - right - partial,
        "accuracy_strict": round(right / n, 4) if n else None,
        "accuracy_lenient": round((right + 0.5 * partial) / n, 4) if n else None,
    }
    out_path.write_text(json.dumps(existing, indent=1, ensure_ascii=False),
                        encoding="utf-8")
    print("\nsummary:", json.dumps(existing["summary"], indent=2))


if __name__ == "__main__":
    main()
