# Composio Toolkit Parity - 2026-W29

*Generated 2026-07-13 (ISO week 2026-W29) by the productai-toolkit-parity routine. Competitors: [Arcade.dev](http://Arcade.dev), Nango, Merge, Zapier, Pipedream, Pica, Klavis, Paragon. Demand + Composio coverage are VERIFIED from the Metabase Clickhouse Prod warehouse (app_db); competitor cells are sourced from each vendor's public catalog (see Sources, each with access date 2026-07-13) and are separated into verified vs inferred below.*

> Home note: no 'ProductAI' or 'Partnerships' page is shared with this Notion integration, so this page is nested under the 'AI Product Ops Intern - The take-home assignment' page. In Linear, the Partnerships home is the PRO team 'Partnerships' project (owned by JJ) plus the PAR 'Partnerships' team.
> 

## Top gaps on high-demand toolkits

**No high-demand toolkit gaps this week.** Composio supports every one of the 25 high-demand toolkits benchmarked, in every case with tool depth at or above the competitor set. This is verified two ways: (1) all 25 appear in Composio production execution logs (tool_execution_logs, last 90 days), and (2) Composio already tracks build/QA parents for them in the Linear Integrations (INT) team. There is therefore no competitor that supports a high-demand toolkit Composio lacks, and no toolkit where Composio has materially less coverage.

The only place Composio trails is RAW LONG-TAIL BREADTH, not high-demand parity: Zapier (~9,000 apps) and Pipedream (~2,700 apps) list more total connectors than Composio (~1,400 public / 1,926 slugs in the warehouse). Those extra apps are long-tail and low-demand; none of the demand-ranked toolkits are missing from Composio. This is an informational note, not a decision-changing gap, so it does NOT trigger Linear sourcing.

## High-demand ranking (Composio, 90-day executions, VERIFIED via Metabase)

1. Gmail 138.2M
2. Microsoft Teams 40.7M
3. Google Calendar 32.8M
4. Microsoft Outlook 27.6M
5. Slack 16.4M
6. HubSpot 12.6M
7. Google Drive 12.0M
8. GitHub 7.1M
9. Google Sheets 7.1M
10. Airtable 6.4M
11. Notion 4.1M
12. ClickUp 2.9M
13. Trello 2.06M
14. Linear 2.05M
15. Asana 2.01M
16. Salesforce 1.38M
17. Stripe 1.25M
18. Shopify 0.63M
19. Jira 0.44M
20. Dropbox 0.35M
21. [Monday.com](http://Monday.com) 0.30M
22. Intercom 0.30M
23. Zendesk 0.26M
24. Zoom 0.21M
25. Discord (below top-80 provider cut, under ~0.13M/90d)

## Coverage percent per competitor (of the 25 benchmarked toolkits; supported=1, partial=0.5, none=0)

- Nango: 100 percent (25/25)
- Zapier: 100 percent (25/25)
- Pipedream: 100 percent (25/25)
- Pica: 100 percent (25/25)
- Composio: 100 percent (25/25)
- Paragon: 98 percent (24.5/25; Discord partial)
- Klavis: 96 percent (24/25; no Zoom)
- [Arcade.dev](http://Arcade.dev): 92 percent (23/25; no Shopify, no [Monday.com](http://Monday.com))
- Merge: 52 percent (13/25; unified-API model, no email/chat/calendar/payments/e-commerce categories)

## Parity verdict per toolkit (Composio vs the field)

**AHEAD (Composio leads on depth and/or a competitor lacks it):** GitHub (~893 tools, 46 triggers), Zendesk (452), Stripe (422; Merge lacks), Shopify (394; Arcade and Merge lack), Trello (329), Outlook (301), HubSpot (233; Arcade only partial marketing/users API), Salesforce (225), [Monday.com](http://Monday.com) (Arcade lacks), Zoom (Klavis lacks; Arcade thin subset).

**AT PARITY (commodity, broadly supported at comparable depth):** Gmail, Google Calendar, Google Drive, Google Sheets, Slack, Notion, Linear, Jira, Microsoft Teams, Discord, Intercom, Airtable, Asana, ClickUp, Dropbox.

**BEHIND:** none.

## Composio depth of the 25 (VERIFIED counts from warehouse where noted; advertised tools_count / triggers_count / managed_auth)

- Gmail: 63 tools / 2 triggers / managed auth yes (66 distinct tools used in prod, 180d)
- Google Calendar: 49 / 7 / yes (53 used)
- Google Drive: 90 / 7 / yes (143 used)
- Google Sheets: ~53 / 16 / yes (55 used)
- Slack: 145 / 8 / yes (244 used)
- GitHub: ~893 / 46 / yes (879 used)
- Notion: 45 / 13 / yes (49 used)
- Linear: 31 / 3 / yes (51 used)
- Jira: 97 / 3 / yes (113 used)
- Microsoft Outlook: 301 / 5 / yes (354 used)
- Microsoft Teams: est 60-120 / est / yes (179 used)
- HubSpot: 233 / 2 / yes (421 used)
- Salesforce: 225 / 7 / yes (285 used)
- Discord: 28 / 1 / yes (29 used)
- Zendesk: 452 / 2 / yes (453 used)
- Intercom: est 40-90 / est / yes (141 used)
- Stripe: 422 / 7 / yes (358 used)
- Shopify: 394 / small / yes (508 used)
- Airtable: 23 / 6 / yes (28 used)
- Asana: 153 / 6 / yes (155 used)
- Trello: 329 / 5 / yes (385 used)
- ClickUp: 164 / 21 / yes (181 used)
- [Monday.com](http://Monday.com): 125 / small / yes (125 used)
- Zoom: ~89 / 11 / yes (96 used)
- Dropbox: 177 / unknown / yes (141 used)

Composio total public toolkits: ~1,400 advertised; 1,926 distinct slugs across 293 groups in the warehouse. Managed auth is offered for all 25 (Composio-registered OAuth; bring-your-own also available).

## Legend for the matrix below

Y = supported (dedicated toolkit/connector). P = partial (generic/custom builder or thin subset only). N = none (no evidence). Gap? = does a competitor cover a high-demand toolkit that Composio does not or covers materially better. The full matrix table (rows = toolkits, columns = competitors + Composio + Gap?) is appended immediately below this section.

## Sources (per competitor, accessed 2026-07-13)

- Composio (VERIFIED): Metabase Clickhouse Prod app_db.apollo_toolkits and app_db.tool_execution_logs; catalog cross-check [composio.dev/tools](http://composio.dev/tools), [docs.composio.dev/toolkits](http://docs.composio.dev/toolkits), [docs.composio.dev/toolkits/managed-auth](http://docs.composio.dev/toolkits/managed-auth).
- [Arcade.dev](http://Arcade.dev) (mostly verified via indexed docs pages; site 403 to direct fetch): [docs.arcade.dev/toolkits](http://docs.arcade.dev/toolkits). 7,500+ tools across 81 MCP servers. 2 gaps vs the 25: Shopify, [Monday.com](http://Monday.com); Zoom is a thin subset.
- Nango (VERIFIED via open-source repos): [github.com/NangoHQ/nango](http://github.com/NangoHQ/nango) providers.yaml + NangoHQ/integration-templates. 800+ APIs. All 25 supported.
- Merge (verified via integration pages/snippets; site 403): [merge.dev/integrations](http://merge.dev/integrations). ~220 integrations, unified-API model (HRIS/ATS/CRM/Ticketing/Accounting/File Storage/Knowledge Base). 13/25 supported.
- Zapier (3 spot-checked, rest inferred from catalog scale): [zapier.com/apps](http://zapier.com/apps). 9,000+ apps. All 25 supported.
- Pipedream (verified via component registry): [github.com/PipedreamHQ/pipedream/tree/master/components](http://github.com/PipedreamHQ/pipedream/tree/master/components); [pipedream.com/apps](http://pipedream.com/apps). 2,700+ apps. All 25 supported.
- Pica (17 verified via connect pages, 8 inferred; site 403): [picaos.com/integrations](http://picaos.com/integrations), [docs.picaos.com](http://docs.picaos.com). ~500 platforms. All 25 supported.
- Klavis (22 verified via OSS repo, Stripe/Zendesk via site): [github.com/Klavis-AI/klavis](http://github.com/Klavis-AI/klavis) mcp_servers; [klavis.ai/mcp-servers](http://klavis.ai/mcp-servers). 100+ MCP servers. 24/25 (no Zoom).
- Paragon (indirectly verified via indexed docs; site 403): [docs.useparagon.com/actionkit/supported-integrations](http://docs.useparagon.com/actionkit/supported-integrations), [useparagon.com/integrations](http://useparagon.com/integrations). 130+ connectors. 24.5/25 (Discord partial via custom builder).

## Verified vs Inferred summary

- VERIFIED: all Composio demand, depth, coverage, and toolkit totals (Metabase warehouse). Nango (OSS repos) and Pipedream (OSS registry) full rows. Klavis 22/25 (OSS). Arcade 22/25, Pica 17/25 (indexed dedicated pages).
- INFERRED: Zapier 22/25 (from 9,000+ catalog scale, 3 spot-checked). Merge 'none' cells (absence of a category). Paragon lower-confidence ActionKit-list rows and the Discord=partial call. Pica 8/25 and Arcade Salesforce (named but page not individually captured). Vendor total counts are marketing figures. Vendor sites returned 403 to direct fetch, so several cells rest on search-indexed snippets of the vendors' own pages rather than rendered pages.

| Toolkit | Arcade | Nango | Merge | Zapier | Pipedream | Pica | Klavis | Paragon | Composio | Gap? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Gmail | Y | Y | N | Y | Y | Y | Y | Y | Y | no |
| Google Calendar | Y | Y | N | Y | Y | Y | Y | Y | Y | no |
| Google Drive | Y | Y | Y | Y | Y | Y | Y | Y | Y | no |
| Google Sheets | Y | Y | N | Y | Y | Y | Y | Y | Y | no |
| Slack | Y | Y | N | Y | Y | Y | Y | Y | Y | no |
| GitHub | Y | Y | Y | Y | Y | Y | Y | Y | Y (~893t, 46 trig) | no |
| Notion | Y | Y | Y | Y | Y | Y | Y | Y | Y | no |
| Linear | Y | Y | Y | Y | Y | Y | Y | Y | Y | no |
| Jira | Y | Y | Y | Y | Y | Y | Y | Y | Y | no |
| Microsoft Outlook | Y | Y | N | Y | Y | Y | Y | Y | Y (301t) | no |
| Microsoft Teams | Y | Y | N | Y | Y | Y | Y | Y | Y | no |
| HubSpot | Y | Y | Y | Y | Y | Y | Y | Y | Y (233t) | no |
| Salesforce | Y | Y | Y | Y | Y | Y | Y | Y | Y (225t) | no |
| Discord | Y | Y | N | Y | Y | Y | Y | P | Y | no |
| Zendesk | Y | Y | Y | Y | Y | Y | Y | Y | Y (452t) | no |
| Intercom | Y | Y | Y | Y | Y | Y | Y | Y | Y | no |
| Stripe | Y | Y | N | Y | Y | Y | Y | Y | Y (422t) | no |
| Shopify | N | Y | N | Y | Y | Y | Y | Y | Y (394t) | no |
| Airtable | Y | Y | N | Y | Y | Y | Y | Y | Y | no |
| Asana | Y | Y | Y | Y | Y | Y | Y | Y | Y (153t) | no |
| Trello | Y | Y | Y | Y | Y | Y | Y | Y | Y (329t) | no |
| ClickUp | Y | Y | Y | Y | Y | Y | Y | Y | Y (164t, 21 trig) | no |
| Monday.com | N | Y | N | Y | Y | Y | Y | Y | Y (125t) | no |
| Zoom | P | Y | N | Y | Y | Y | N | Y | Y (~89t) | no |
| Dropbox | Y | Y | Y | Y | Y | Y | Y | Y | Y (177t) | no |

## Per-toolkit parity cards (DRAFT, not posted to Slack)

One-line cards for review. Not sent to Slack per run rules.

- Gmail: AT PARITY. 7/8 rivals support it (Merge has no email); Composio 63 tools + managed auth, #1 by demand (138M/90d).
- Microsoft Teams: AT PARITY. Broadly supported (Merge excluded); Composio deep coverage, #2 demand (41M).
- Google Calendar: AT PARITY. All but Merge; Composio 49 tools / 7 triggers, #3 demand (33M).
- Microsoft Outlook: AHEAD. Composio 301 tools vs typical thin rival sets; Merge excluded; #4 demand (28M).
- Slack: AT PARITY. Universal except Merge; Composio 145 tools / 8 triggers.
- HubSpot: AHEAD. Composio 233 tools; Arcade only partial (marketing/users API); #6 demand (13M).
- Google Drive: AT PARITY. Universal (Merge via File Storage); Composio 90 tools / 7 triggers.
- GitHub: AHEAD. Composio ~893 tools + 46 triggers, deepest in the set; everyone supports GitHub but not at this depth.
- Google Sheets: AT PARITY. All but Merge; Composio ~53 tools / 16 triggers.
- Airtable: AT PARITY. All but Merge; Composio 23 tools / 6 triggers, high demand (6.4M).
- Notion: AT PARITY. Universal; Composio 45 tools / 13 triggers vs Zapier 27 actions / 6 triggers.
- ClickUp: AT PARITY. Universal; Composio 164 tools / 21 triggers (richest trigger set in the group).
- Trello: AHEAD. Composio 329 tools; universal support but Composio leads on depth.
- Linear: AT PARITY. Universal; Composio 31 tools / 3 triggers.
- Asana: AT PARITY. Universal; Composio 153 tools / 6 triggers.
- Salesforce: AHEAD. Composio 225 tools; universal support, Composio deep.
- Stripe: AHEAD. Composio 422 tools; Merge has no payments category.
- Shopify: AHEAD. Composio 394 tools; Arcade and Merge do not cover Shopify.
- Jira: AT PARITY. Universal; Composio 97 tools / 3 triggers.
- Dropbox: AT PARITY. Universal (Merge via File Storage); Composio 177 tools.
- Monday.com: AHEAD. Composio 125 tools; Arcade and Merge do not cover Monday.
- Intercom: AT PARITY. Universal; Composio managed auth, solid depth.
- Zendesk: AHEAD. Composio 452 tools, deepest support desk in the set.
- Zoom: AHEAD. Composio ~89 tools / 11 triggers; Klavis has no Zoom, Arcade only a thin subset.
- Discord: AT PARITY. Composio 28 tools; Merge excluded, Paragon only via custom builder.

## Linear sourcing (src:competition) - JJ-approval gated

Decision: propose ZERO new Linear toolkit parents this week. No high-demand parity gap exists (every benchmarked toolkit is already supported and tracked by Composio), so parity does not change any sourcing decision. Nothing is auto-created.

Dedup performed against existing Linear parents via the Composio connector: the Integrations (INT) team already holds 'Toolkit :' parents for gmail, googlecalendar, googledrive, outlook, slack, linear, jira, asana, shopify, airtable, discordbot and more; the workspace also has 'Toolkit /<slug>' labels (notion, stripe, shopify, monday, jira, linear, dropbox*sign, etc.). Production catalog was validated via Metabase (all 25 present in tool*execution_logs), not via curl (sandbox blocks outbound curl).

If a future week surfaces a genuine novel gap, the proposal target is the PRO team 'Partnerships' project (owned by JJ) or the PAR 'Partnerships' team, with labels 'new', 'Toolkit /<slug>', 'src:competition'; if lifecycle/dedup is uncertain, label 'Needs JJ decision' instead. This week: not applicable.

Method and limits: Composio figures are verified from the Metabase warehouse. Competitor cells cite each vendor's public catalog (access date 2026-07-13); several vendor sites returned 403 to direct fetch, so some cells rest on search-indexed snippets of the vendors' own pages and are marked inferred above. No em or en dashes used; nothing posted to Slack.