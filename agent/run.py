"""Orchestrator.

Usage:
  python -m agent.run --stage research [--only 1,5,58] [--limit 5]
  python -m agent.run --stage verify
  python -m agent.run --stage report
"""
from __future__ import annotations

import argparse
import json
import time

from . import config, research


def load_apps() -> list[dict]:
    return json.loads((config.DATA / "apps.json").read_text(encoding="utf-8"))["apps"]


def load_results(path) -> dict[int, dict]:
    if path.exists():
        return {r["id"]: r for r in json.loads(path.read_text(encoding="utf-8"))}
    return {}


def save_results(path, results: dict[int, dict]) -> None:
    ordered = [results[k] for k in sorted(results)]
    path.write_text(json.dumps(ordered, indent=1, ensure_ascii=False), encoding="utf-8")


def stage_research(only: set[int] | None, limit: int | None, force: bool) -> None:
    apps = load_apps()
    out_path = config.DATA / "research_pass1.json"
    results = load_results(out_path)
    todo = [a for a in apps if (only is None or a["id"] in only)]
    if not force:
        todo = [a for a in todo if a["id"] not in results or results[a["id"]].get("errors")]
    if limit:
        todo = todo[:limit]
    print(f"researching {len(todo)} apps "
          f"({len(results)} already done, force={force})")
    t0 = time.time()
    for i, app in enumerate(todo, 1):
        print(f"[{i}/{len(todo)}] #{app['id']} {app['name']} ...")
        rec = research.research_app(app)
        results[app["id"]] = rec
        save_results(out_path, results)  # crash-safe incremental write
        status = "OK" if not rec["errors"] else f"ISSUES: {rec['errors']}"
        print(f"    -> {rec.get('verdict') or '?'} | {rec.get('access_model') or '?'} "
              f"| conf {rec.get('confidence')} | {status}")
    print(f"done in {time.time() - t0:.0f}s -> {out_path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", default="research",
                    choices=["research", "verify", "report"])
    ap.add_argument("--only", help="comma-separated app ids")
    ap.add_argument("--limit", type=int)
    ap.add_argument("--force", action="store_true",
                    help="re-run apps even if already done")
    args = ap.parse_args()

    only = {int(x) for x in args.only.split(",")} if args.only else None

    if not config.GEMINI_API_KEY:
        raise SystemExit("GEMINI_API_KEY missing - put it in .env")

    if args.stage == "research":
        stage_research(only, args.limit, args.force)
    elif args.stage == "verify":
        from . import verify
        verify.run(only=only, limit=args.limit)
    elif args.stage == "report":
        from . import report
        report.run()


if __name__ == "__main__":
    main()
