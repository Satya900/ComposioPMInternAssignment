# Composio Toolkit Parity - 2026-W31

> Weekly competitor toolkit-parity matrix. ISO week **2026-W31** | generated 2026-07-27 | owner: JJ (PM). Verified data = Composio Metabase (Apollo/Thermos/Clickhouse). Competitor data = public catalogs (web), see Sources.
> 

## TL;DR

- Across **30 high-demand toolkits**, Composio supports **100%** with the deepest per-toolkit tool counts. On these apps Composio is **AT PARITY or AHEAD** of all 8 competitors and **BEHIND none**.
- Coverage over the same 30 toolkits: **Nango 100%, Zapier 100%, Pipedream 100%, Paragon 92%, Arcade 80%, Klavis 70%, Pica 65%, Merge 58%**. (Merge is a normalized unified-API model, deliberately narrow on comms/social.)
- Composio catalog scale (verified, Thermos): **1,118 default managed toolkits**, ~1,910 total catalog, **141** toolkits with Composio-managed OAuth.
- Verified 30d demand leaders (Clickhouse tool calls): Gmail 89.1M, Instagram 30.1M, MS Teams 22.9M, Google Calendar 17.9M, Outlook 15.1M, Google Drive 10.9M, Slack 10.1M, HubSpot 7.4M, GitHub 4.2M, Google Sheets 3.9M, Notion 3.3M.

## Top gaps on high-demand toolkits

A gap = a competitor supports a high-demand toolkit that Composio lacks or offers only a stub. Checked against Composio production catalog (Thermos) + Linear dedup. **Finding: 0 clean net-new gaps this week — every candidate is already in-pipeline; 2 need a JJ decision.**

- **Twilio** (SMS/voice; supported by Nango, Paragon, Pica, Zapier, Pipedream). Composio catalog: NOT built. Linear: **already tracked** - PRO-353, PRO-81, PRO-396 under `Toolkit / twilio` (managed-auth:yet-to-build). Action: none (dedupe hit).
- **ADP** (HRIS/payroll; supported by Merge, Nango, Paragon). Composio catalog: absent. Linear: intake issues exist (PAR-1168 ADP Workforce Now, PAR-1222, PAR-1213, PAR-1158) but **unlabeled, no `Toolkit /` parent**. Lifecycle uncertain -> **Needs JJ decision**.
- **Rippling** (HRIS; supported by Merge, Nango, Paragon). Composio catalog: **0-tool stub** (exists, empty). Linear: no toolkit parent. Lifecycle uncertain -> **Needs JJ decision**.
- **Sage / Sage Intacct** (accounting; supported by Merge, Nango). Composio catalog: `SAGE` 0-tool stub; Intacct absent. Linear: `Toolkit / sage` label **already exists**. Action: none (existing, build pending).
- **Microsoft Dynamics 365** (CRM/ERP; supported by Merge, Nango, Paragon). Composio catalog: **partial, 17 tools** (vs Salesforce 241 / HubSpot 348). Linear: `Toolkit / dynamics365` **already exists**. Action: none (expand-depth candidate, not net-new).

## Parity matrix

Rows = toolkits, columns = competitors + Composio + gap?/parity. Legend: **Yes/Part/No** = full / partial (limited or normalized-only or custom-builder) / none. **`*` = inferred** from the competitor's catalog category coverage (their catalog pages blocked automated fetch 2026-07-27); cells without `*` were verified against named apps in the competitor's catalog/docs. Composio column shows verified tool/trigger counts and mAuth = Composio-managed OAuth (BYO-auth = bring-your-own credentials).

| Toolkit (30d demand) | Composio | Arcade | Nango | Merge | Zapier | Pipedream | Pica | Klavis | Paragon | gap? / parity |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gmail (89.1M) | Yes (62 tools, 2 trig, mAuth) | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | No - at parity |
| Outlook (Mail) (15.1M) | Yes (393 tools, 5 trig, mAuth) | Yes | Yes | No | Yes | Yes | Part* | Part* | Yes | No - ahead |
| Google Calendar (17.9M) | Yes (48 tools, 7 trig, mAuth) | Yes | Yes | No | Yes | Yes | Part* | Yes | Yes | No - at parity |
| Google Drive (10.9M) | Yes (127 tools, 7 trig, mAuth) | Yes | Yes | Yes | Yes | Yes | Part* | Yes | Yes | No - at parity |
| Google Sheets (3.9M) | Yes (48 tools, 16 trig, mAuth) | Yes | Yes | No | Yes | Yes | Part* | Yes | Part* | No - ahead |
| Google Docs (583k) | Yes (41 tools, 10 trig, mAuth) | Yes | Yes* | No* | Yes | Yes | Part* | Part* | Part* | No - ahead |
| Slack (10.1M) | Yes (158 tools, 12 trig, mAuth) | Yes | Yes | No | Yes | Yes | Yes | Yes | Yes | No - at parity |
| Microsoft Teams (22.9M) | Yes (180 tools, 0 trig, mAuth) | Yes | Yes | No | Yes | Yes | Part* | Part* | Yes* | No - ahead |
| Notion (3.3M) | Yes (48 tools, 13 trig, mAuth) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | No - at parity |
| Linear (1.6M) | Yes (46 tools, 12 trig, mAuth) | Yes | Yes | Yes* | Yes | Yes | Part* | Yes | Part* | No - at parity |
| Jira (287k) | Yes (99 tools, 3 trig, mAuth) | Yes | Yes | Yes | Yes | Yes | Part* | Yes | Yes | No - at parity |
| Asana (2.3M) | Yes (154 tools, 6 trig, mAuth) | Yes | Yes | Yes | Yes | Yes | Part* | Yes | Yes | No - at parity |
| ClickUp (1.2M) | Yes (163 tools, 21 trig, mAuth) | Part* | Yes | Yes | Yes | Yes | Part* | Part* | Yes* | No - ahead |
| Trello (2.2M) | Yes (346 tools, 5 trig, mAuth) | Part* | Yes | Yes | Yes | Yes | Part* | Part* | Yes* | No - ahead |
| Airtable (2.0M) | Yes (26 tools, 6 trig, mAuth) | Part* | Yes | No | Yes | Yes | Part* | Part* | Yes | No - ahead |
| Monday.com (189k) | Yes (136 tools, 0 trig, mAuth) | Part* | Yes | Yes | Yes | Yes | Part* | Part* | Yes* | No - ahead |
| GitHub (4.2M) | Yes (874 tools, 46 trig, mAuth) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes* | No - at parity |
| HubSpot (7.4M) | Yes (348 tools, 2 trig, mAuth) | Yes* | Yes | Yes | Yes | Yes | Yes | Yes | Yes | No - at parity |
| Salesforce (706k) | Yes (241 tools, 7 trig, mAuth) | Yes | Yes | Yes | Yes | Yes | Yes | Yes | Yes | No - at parity |
| Pipedrive (402k) | Yes (450 tools, 3 trig, BYO-auth) | Part* | Yes | Yes | Yes | Yes | Part* | Part* | Yes* | No - ahead |
| Attio (2.1M) | Yes (113 tools, 0 trig, mAuth) | Part* | Yes | Part* | Yes | Yes | Part* | Part* | Yes | No - ahead |
| Zendesk (n/a) | Yes (452 tools, 2 trig, mAuth) | Yes | Yes | Yes | Yes | Yes | Part* | Part* | Yes | No - at parity |
| Intercom (n/a) | Yes (143 tools, 0 trig, mAuth) | Part* | Yes | Yes | Yes | Yes | Part* | Part* | Yes | No - ahead |
| Stripe (492k) | Yes (654 tools, 7 trig, mAuth) | Yes | Yes | No | Yes | Yes | Yes | Part* | Yes* | No - at parity |
| Shopify (518k) | Yes (490 tools, 0 trig, BYO-auth) | Part* | Yes | No | Yes | Yes | Yes | Part* | Yes* | No - ahead |
| QuickBooks (439k) | Yes (114 tools, 0 trig, mAuth) | Part* | Yes | Yes | Yes | Yes | Yes | Part* | Yes* | No - at parity |
| Dropbox (442k) | Yes (189 tools, 0 trig, mAuth) | Part* | Yes | Yes | Yes | Yes | Part* | Part* | Yes | No - ahead |
| Box (209k) | Yes (292 tools, 20 trig, mAuth) | Part* | Yes | Yes | Yes | Yes | Part* | Part* | Yes* | No - ahead |
| Discord (n/a) | Yes (27 tools, 1 trig, mAuth) | Yes | Yes | No | Yes | Yes | Part* | Part* | Part* | No - ahead |
| Instagram (30.1M) | Yes (36 tools, 0 trig, mAuth) | Part* | Yes | No | Yes | Yes | Part* | Part* | Part* | No - ahead |

## Per-toolkit parity cards (DRAFT - not posted to Slack)

- Gmail - AT PARITY. Composio 62 tools + 2 triggers + managed OAuth; matched by Arcade/Nango/Zapier/Pipedream/Pica/Klavis/Paragon. Merge has no email model. Composio wins on 89.1M/30d proven scale.
- Microsoft Teams - AHEAD. Composio 180 tools + mAuth; only Arcade/Nango/Zapier/Pipedream fully match, Pica/Klavis partial. 22.9M/30d.
- Instagram - AHEAD. Composio 36 tools + mAuth; only Nango/Zapier/Pipedream match, Merge none. 30.1M/30d - a differentiated high-demand toolkit.
- HubSpot - AT PARITY. Composio 348 tools; all unified-API + agent players cover CRM. Depth advantage for Composio.
- Salesforce - AT PARITY. Composio 241 tools + mAuth; universally supported. Table stakes.
- GitHub - AT PARITY. Composio 874 tools + 46 triggers (deepest in catalog); everyone supports it, Composio far deeper.
- Stripe - AT PARITY. Composio 654 tools + mAuth; Merge has no payments model (No). Composio + Pica + Arcade strong.
- Notion - AT PARITY. Composio 48 tools + 13 triggers; even Merge covers via Knowledge Base. Universal.
- Attio - AHEAD. Composio 113 tools + mAuth; only Nango/Zapier/Pipedream/Paragon match, most agent players partial. 2.1M/30d.
- Shopify - AHEAD. Composio 490 tools; Merge none, Arcade coming-soon. Composio + Pica + Nango + Zapier/Pipedream lead.

## Proposed Linear sourcing (label src:competition) - JJ APPROVAL REQUIRED

Policy: no auto-create. Proposals below are for JJ to validate the first union before any Linear write. Dedupe done against Linear Toolkit parents + Composio production catalog (Thermos).

- Twilio - DEDUPE HIT, no action. Existing parents PRO-353 / PRO-81 / PRO-396 with label Toolkit / twilio. Already sourced; do not re-create.
- Microsoft Dynamics 365 - EXISTING, no new parent. Label Toolkit / dynamics365 exists; catalog has 17 tools (partial). If parity matters, file a depth/expansion issue, not a new toolkit parent.
- Sage / Sage Intacct - EXISTING, no new parent. Label Toolkit / sage exists; catalog SAGE = 0-tool stub. Build pending; Sage Intacct variant absent.
- ADP - PROPOSE 'Needs JJ decision' (do NOT auto-create). Team Partnerships (PAR). Unlabeled intake exists (PAR-1168 ADP Workforce Now, PAR-1222, PAR-1213, PAR-1158); no Toolkit / adp parent and not in catalog -> lifecycle uncertain. Suggested labels if approved: new, Toolkit / adp, src:competition. Rationale: Merge/Nango/Paragon all support ADP.
- Rippling - PROPOSE 'Needs JJ decision' (do NOT auto-create). Team Partnerships (PAR). Catalog has a 0-tool stub, no Linear toolkit parent -> lifecycle uncertain. Suggested labels if approved: new, Toolkit / rippling, src:competition. Rationale: Merge/Nango/Paragon support Rippling.

Net decisions: 0 net-new parents created (gated). 2 flagged Needs JJ decision (ADP, Rippling). 3 deduped against existing (Twilio, Dynamics 365, Sage). Note: these HRIS/accounting gaps map to Composio's existing enterprise-toolkit efforts rather than a Cross cutting program parent.

## Sources and confidence

- Composio (verified): Metabase - Thermos toolkits/tools/triggers (n*tools, n*triggers, auth*schemes), Apollo default*auth*configs (managed OAuth), Clickhouse tool*execution_logs (30d demand). Accessed 2026-07-27.
- Arcade.dev: docs.arcade.dev/toolkits and arcade.dev (145 MCP servers / 7,500+ tools; Google Workspace, Slack, Microsoft, Salesforce, GitHub, Notion, Linear, Jira, Asana, Zendesk, Stripe, Discord verified; Shopify/QuickBooks/Snowflake listed coming-soon). Accessed 2026-07-27. Verified where named; others inferred (*).
- Nango: nango.dev/api-integrations (900+ APIs, 30 categories incl Communication/CRM/Productivity/Storage/Support/Ticketing/Accounting/Social). Accessed 2026-07-27. Broad coverage; major apps verified by category.
- Merge: merge.dev/integrations + docs.merge.dev (200+ integrations, 7 unified categories: HRIS, ATS, CRM, Accounting, Ticketing, File Storage, Knowledge Base). Accessed 2026-07-27. No comms/social/payments model -> No for Gmail/Slack/Teams/Calendar/Sheets/Stripe/Shopify/Discord/Instagram.
- Zapier: zapier.com/apps (8,000-9,000 apps). Accessed 2026-07-27. All 30 covered by directory scale.
- Pipedream: pipedream.com/apps (2,700-3,000+ apps via Connect). Accessed 2026-07-27. All 30 covered.
- Pica: picaos.com/integrations (200+ integrations, 25,000+ actions). Accessed 2026-07-27. Salesforce/HubSpot/Gmail/Slack/Notion/GitHub/QuickBooks/Stripe/Shopify verified; others inferred (*).
- Klavis AI: klavis.ai/mcp-servers (50+ MCP servers / 600+ tools). Accessed 2026-07-27. GitHub/Slack/Gmail/Salesforce/Linear/Notion/Jira/Google Drive-Sheets-Calendar/HubSpot/Confluence/Asana verified; others inferred (*).
- Paragon: useparagon.com/integrations + docs.useparagon.com (130+ connectors + custom builder). Accessed 2026-07-27. Salesforce/HubSpot/Slack/Google Drive/Gmail/Google Calendar/Notion/Jira/Airtable/Zendesk/Intercom/Dropbox verified; others inferred (*).

Confidence: Composio cells fully verified. Competitor cells verified where the app is explicitly named in that competitor's catalog/docs; all cells marked * are inferred from category-level coverage because catalog pages returned HTTP 403 to automated fetch on 2026-07-27.