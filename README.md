# 100 Apps → Agent Toolkits: an agent-built buildability study

Take-home for the **AI Product Ops Intern** role at Composio.

> **Live case study:** _link added at deploy_
> **Machine-readable dataset:** `/research_final.json` on the live site
> **Time budget:** built in under 8 hours, as required by the brief.

---

## 1. What is this?

Composio turns SaaS apps into tools AI agents can call. Before building a toolkit for an app
they research it: what auth it uses, whether a developer can get credentials self-serve, what
the API surface looks like, whether an MCP server exists. The assignment: do that research for
**100 given apps** — *with an agent, not by hand* — find the patterns, verify accuracy, and
present everything on a single self-explanatory page.

This repo contains:

| Piece | What it is |
|---|---|
| `agent/` | The research agent — a Python pipeline (one dependency: `httpx`) |
| `data/` | Its outputs: the 100-app dataset, verification logs, accuracy reports |
| `web/` | A Next.js case-study page that presents findings + a live "run the agent" demo |

### Headline results (all generated from measured artifacts, never typed in)

- **70 green / 21 yellow / 9 red** buildability verdicts
- **80/100** apps offer self-serve credentials (free or trial) — the modal blocker is a
  **gated / sales-mediated credential path, not a missing API**
- Auth: **Bearer 70 · OAuth2 59 · API key 53 · Basic 17 · JWT 7** (multi-label)
- **54/100** already have a Composio toolkit (verified against the live Composio API);
  **24 green-verdict apps are not yet covered — the easy-win build list**
- Accuracy story: pass-1 agent was **86.6%** right at field level (700 fields checked, 94
  corrected by an independent second-model pass); human + browser spot-check on a stratified
  sample measured **90.6% strict / 92.2% lenient** post-verification

---

## 2. How the agent works

```
data/apps.json  (100 apps parsed from the brief)
      │
      ▼
┌─ STAGE 1: RESEARCH ──────────────────────────────────────────────┐
│ For each app:                                                    │
│  1. Search: Composio COMPOSIO_SEARCH tool (their own SDK/API)    │
│     → DuckDuckGo HTML fallback → hint-domain URL synthesis       │
│  2. Rank URLs by heuristics (official docs domains score high,   │
│     youtube/reddit/blogspam score negative)                      │
│  3. Fetch top pages (httpx, HTML→text), feed ~16k chars/page     │
│  4. Gemini (flash-lite tier) extracts a strict JSON record:      │
│     auth_methods, access_model, api_type/breadth, MCP, webhooks, │
│     verdict + main_blocker, confidence, and AN EVIDENCE URL      │
│     PER CLAIM with a supporting quote                            │
│  5. Schema validation; failures set needs_human=true             │
└──────────────────────────────────────────────────────────────────┘
      │  data/research_pass1.json
      ▼
┌─ STAGE 2: VERIFY (the accuracy loop) ────────────────────────────┐
│ A DIFFERENT Gemini model re-fetches every evidence URL           │
│ independently and judges each claim:                             │
│   supported / contradicted (+corrected value) / not_found        │
│ Corrections are applied AND logged field-by-field —              │
│ that log is the measured "accuracy moved" evidence.              │
└──────────────────────────────────────────────────────────────────┘
      │  data/research_final.json + data/verification_log.json
      ▼
┌─ STAGE 3: CATALOG CROSS-CHECK ───────────────────────────────────┐
│ Every app is checked against Composio's live /toolkits API       │
│ (+ the two Toolkit Parity docs shipped with the assignment,      │
│ + 2 hand-verified name-mismatch overrides: zoho, whatsapp)       │
└──────────────────────────────────────────────────────────────────┘
      ▼
┌─ STAGE 4: HUMAN SPOT-CHECK ──────────────────────────────────────┐
│ Stratified sample (≥1 per category + low-confidence rows).       │
│ Interactive CLI: shows each claim + evidence quote + URL,        │
│ human answers y/n/p. Two verdicts were corrected here and one    │
│ documented consistency rule applied (contact-sales ⇒ red).       │
└──────────────────────────────────────────────────────────────────┘
      │  data/human_check.json
      ▼
┌─ STAGE 5: REPORT ────────────────────────────────────────────────┐
│ Aggregates patterns (auth × category, access × category,         │
│ verdicts, blocker taxonomy) + all accuracy metrics               │
└──────────────────────────────────────────────────────────────────┘
      │  data/report.json
      ▼
web/  (Next.js)  — the single case-study page, charts, filterable
                   matrix, verification section, live demo endpoint
```

### Design decisions worth probing in an interview

- **Every fact carries evidence.** Records store `{field, url, quote}` triples; pass 2
  re-fetches those URLs independently; the page links all of them.
- **The agent distrusts itself.** Low confidence, failed fetches, or schema violations set
  `needs_human` instead of guessing confidently. 21 rows are flagged, visibly (⚑).
- **Two different models.** Extraction and verification use different Gemini models so the
  verifier isn't grading its own homework.
- **Everything is disk-cached** (`data/cache/`, gitignored): reruns cost zero API calls,
  crash-safe incremental writes after every app, `--force` to deliberately redo rows.
- **No Python web framework.** The agent is a pipeline, not a service. The only live endpoint
  (`POST /api/research`) is a Next.js route handler, so the deployed site needs no Python
  hosting at all.
- **Free-tier engineering:** Gemini free tier throttles hard (RPM + tokens/min + daily,
  per project). The client does per-call **API-key rotation** across projects, model
  fallback chains, retry-with-backoff honoring `retryDelay`, and payload trimming.

---

## 3. Repo layout

```
├── agent/                    # the research agent (Python 3.12+, only needs httpx)
│   ├── config.py             #   env keys, model names, paths, rate limits
│   ├── schema.py             #   record schema, enums, validation, auth normalization
│   ├── tools.py              #   search (Composio→DDG→Bing), fetcher, cache, Gemini client
│   ├── research.py           #   stage 1: research one app → JSON record + evidence
│   ├── verify.py             #   stage 2: independent claim verification + corrections log
│   ├── composio_check.py     #   stage 3: live Composio catalog cross-check
│   ├── humancheck.py         #   stage 4: interactive human spot-check CLI
│   ├── report.py             #   stage 5: patterns + accuracy aggregation
│   └── run.py                #   orchestrator / CLI entry point
├── data/
│   ├── apps.json             # the 100 apps from the brief (input)
│   ├── research_pass1.json   # raw pass-1 output
│   ├── research_final.json   # verified + corrected dataset (the deliverable data)
│   ├── verification_log.json # every pass-2 correction: field, old → new, reason, URL
│   ├── human_check.json      # spot-check verdicts + accuracy summary
│   ├── report.json           # aggregated patterns + accuracy metrics
│   └── cache/                # (gitignored) cached fetches/LLM calls — reruns are free
├── web/                      # Next.js 16 case-study site
│   ├── app/page.tsx          #   the single self-explanatory page
│   ├── app/api/research/route.ts  # live demo: research ANY app on demand
│   ├── components/           #   charts (hand-rolled SVG/CSS), filterable table, live demo
│   ├── lib/                  #   types + data loading + insight computation
│   └── scripts/sync-data.mjs #   copies pipeline outputs into the site
├── .env.example              # which keys you need (all free tier)
└── README.md                 # this file
```

---

## 4. Running it yourself

### Prerequisites

- Python 3.12+ (only external package: `httpx`)
- Node 20+ (for the web app)
- Two free API keys:
  - **Gemini** — [aistudio.google.com/apikey](https://aistudio.google.com/apikey), free tier is enough
  - **Composio** — [app.composio.dev](https://app.composio.dev) → Project → Settings → API Keys
    (use a real project key, not the playground snippet key — the playground key is locked and
    will 403)

### Setup

```bash
pip install -r requirements.txt        # just httpx
cp .env.example .env                   # then paste your keys into .env
```

Optional `.env` extras:

```bash
GEMINI_API_KEY2=...        # second project's key → rotated per call, doubles free quota
GEMINI_BULK_MODEL=...      # default: gemini-flash-lite-latest (pass 1)
GEMINI_VERIFY_MODEL=...    # default: gemini-flash-latest (pass 2 — keep it different!)
GEMINI_MIN_INTERVAL=6.5    # seconds between LLM calls (raise if you hit 429s)
```

### Run the pipeline

```bash
# dry run first — 5 diverse apps, eyeball the output
python -m agent.run --stage research --only 1,5,58,90,98

# full pass 1 (resumable — rerun the same command any time, it skips finished apps)
python -m agent.run --stage research

# pass 2: independent verification + corrections log
python -m agent.run --stage verify

# cross-check against Composio's live toolkit catalog
python -c "from agent.composio_check import annotate_all; annotate_all()"

# human spot-check (interactive, ~20 min)
python -m agent.humancheck --sample 15

# aggregate patterns + accuracy
python -m agent.run --stage report
```

Useful flags: `--only 1,5,58` (specific app ids) · `--limit 5` (cap batch) · `--force`
(redo apps even if already done — e.g. after fixing a prompt).

Wall-clock on a free Gemini key: pass 1 ≈ 40 min, pass 2 ≈ 30–60 min (add a second key to
halve it). Interrupting is always safe — output files are written incrementally.

### Run the site

```bash
cd web
npm install
node scripts/sync-data.mjs    # pull the pipeline's latest outputs into the site
npm run dev                   # http://localhost:3000
```

The live-demo endpoint needs `GEMINI_API_KEY` in the environment (locally via `web/.env.local`,
on Vercel via project env vars).

---

## 5. Reading the data

One record in `research_final.json` (trimmed):

```json
{
  "id": 4,
  "name": "Attio",
  "category": "CRM and Sales",
  "one_liner": "Data-driven CRM platform with a fully featured REST API",
  "auth_methods": ["OAuth2", "API key", "Bearer token", "Basic"],
  "access_model": "self_serve_free",
  "api_type": "REST",
  "api_breadth": "medium",
  "has_official_mcp": true,
  "has_webhooks": true,
  "verdict": "green",
  "main_blocker": "",
  "confidence": 0.95,
  "needs_human": false,
  "evidence": [
    {"field": "auth_methods", "url": "https://docs.attio.com/rest-api/guides/authentication",
     "quote": "Attio implements the standard OAuth 2.0 specification..."}
  ],
  "verification": {"checked": true, "pages_refetched": 3, "checks": [...]},
  "composio_status": {"in_catalog": true, "slug": "attio", "n_tools": 99, "source": "composio_api"}
}
```

Field cheat-sheet:

- **access_model** — can a developer get working credentials today?
  `self_serve_free · free_trial · paid_only · admin_approval · partner_gated · contact_sales · no_public_api`
- **verdict** — `green` = agent toolkit buildable today with self-serve credentials;
  `yellow` = buildable with real friction (approval, paid gate, thin API);
  `red` = blocked (no public API or sales/partner-gated credentials)
- **needs_human** — the agent flagged its own answer as unreliable

---

## 6. How we know the data is trustworthy (and where it isn't)

1. **Pass-2 verification:** 700 field-claims re-checked against independently re-fetched
   evidence by a different model → **94 corrections** (13.4% of pass-1 fields were wrong;
   biggest offenders: `has_webhooks` 23, `has_official_mcp` 22, `verdict` 16). All 94 are
   listed on the page — the honest list, not a highlight reel.
2. **Human + browser spot-check:** stratified 9-app sample × 4 fields → 29 correct / 1
   partial / 2 wrong / 1 skipped (**90.6% strict**). The two misses (Salesforce Commerce
   Cloud and Ahrefs verdicts) were both *optimism* errors and led to:
3. **A documented consistency rule:** `contact_sales` / `no_public_api` access can never be a
   `green`/`yellow` verdict → 8 more verdicts normalized to `red`. Rule-based, not hand-edited.

**Known limitations (deliberately disclosed):**

- Bot-walled sites (Meta properties, PitchBook, Salesforce Commerce Cloud, iPayX) resisted
  fetching; those rows lean on search snippets + model knowledge and stay flagged `needs_human`.
- `has_official_mcp` is the least certain field — the official/community line blurs.
- The search layer degraded mid-run (DuckDuckGo rate-limited us before the Composio key was
  active); ~45 affected rows were force-re-researched with full search afterwards.
- Where an app is gated behind payment or partnership, "gated, with evidence" is the finding —
  per the brief, that's a result, not a failure.

---

## 7. Where a human was needed (honesty section)

- Judging bot-walled apps the fetcher couldn't reach
- The two spot-check corrections + the consistency rule above
- Disambiguating access models (free dev sandbox vs paid production; OAuth app-review gates)
- Choosing which patterns matter and how to present them
- Ops babysitting: free-tier 429 storms → model switches, payload trimming, key rotation

Everything else — search, fetch, extraction, evidence citation, re-verification, aggregation —
ran without a human in the loop.
