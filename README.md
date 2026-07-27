# 100 Apps → Agent Toolkits: an agent-built buildability study

Take-home for the **AI Product Ops Intern** role at Composio.

**Live case study:** _link added at deploy_ · **Machine-readable dataset:** `/research_final.json` on the live site

An automated research agent profiled the 100 apps from the brief — auth methods, credential
access (self-serve vs gated), API surface, MCP presence, and a buildability verdict — with an
evidence URL behind every claim, an independent verification pass, and a human spot-check with
honest accuracy numbers.

## Architecture

```
data/apps.json ──> agent (Python, one dependency: httpx)
                   │
                   ├─ 1. RESEARCH   search (Composio SEARCH tool → DuckDuckGo fallback)
                   │                → fetch official docs (URL-heuristic ranking + hint-domain fallback)
                   │                → Gemini flash-lite → strict JSON record + evidence URLs
                   │
                   ├─ 2. VERIFY     a *different* model re-fetches every evidence URL,
                   │                judges each claim (supported / contradicted / not_found),
                   │                applies corrections, logs every field-level change
                   │
                   ├─ 3. CATALOG    cross-check vs Composio's live toolkit API (+ the two
                   │                Toolkit Parity docs shipped with the assignment)
                   │
                   ├─ 4. HUMAN      stratified spot-check CLI (≥1 app/category + all
                   │                low-confidence rows); verdicts recorded per field
                   │
                   └─ 5. REPORT     patterns + accuracy metrics → data/report.json
                                    │
web/ (Next.js) ◄────────────────────┘   single self-explanatory case-study page
                                        + POST /api/research  (run the agent live on any app)
```

Design choices worth probing me on:

- **Every fact carries evidence.** Records store `{field, url, quote}` triples; the verification
  pass re-fetches those URLs independently and the page links them all.
- **The agent distrusts itself.** Low confidence, failed fetches, or schema violations set a
  `needs_human` flag instead of guessing confidently — those rows are visibly flagged (⚑).
- **Two different models.** Pass 1 extracts (flash-lite), pass 2 verifies (flash) — the
  corrections log *is* the measured "accuracy moved from first pass to second" evidence.
- **Everything is cached to disk** (`data/cache/`): reruns cost zero API calls, and the whole
  run is resumable/crash-safe (results written incrementally after every app).
- **No web framework on the Python side** — it's a pipeline, not a service. The live-demo
  endpoint is a Next.js route handler so the deployed page needs no Python hosting.

## Run it

```bash
pip install -r requirements.txt          # just httpx
cp .env.example .env                     # add GEMINI_API_KEY (free tier works), COMPOSIO_API_KEY

python -m agent.run --stage research     # pass 1 over all 100 (resumable; ~40 min on free tier)
python -m agent.run --stage verify       # pass 2: evidence re-fetch + corrections
python -c "from agent.composio_check import annotate_all; annotate_all()"
python -m agent.humancheck --sample 15   # interactive human spot-check
python -m agent.run --stage report       # aggregates -> data/report.json

cd web && npm install
node scripts/sync-data.mjs               # copy pipeline outputs into the site
npm run dev                              # or: npm run build
```

Useful flags: `--only 1,5,58` (specific apps), `--limit 5` (dry run), `--force` (re-research).

## Honesty notes

- Sites behind bot walls (Meta properties, some enterprise vendors) resisted fetching; those
  rows rely on search snippets + model knowledge and are flagged `needs_human` — the misses
  are listed on the page, not hidden.
- The Composio API key available during the build was playground-locked, so catalog
  cross-checks fall back to the Toolkit Parity docs where the API said no / was unavailable.
- Where an app is gated behind payment or partnership, "gated, with evidence" is the finding.
