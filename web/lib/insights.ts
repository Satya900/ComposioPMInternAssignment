import type { AppRecord } from "./types";

export const ACCESS_BUCKETS = [
  { key: "self_serve_free", label: "Self-serve free", models: ["self_serve_free"] },
  { key: "free_trial", label: "Free trial", models: ["free_trial"] },
  { key: "paid_approval", label: "Paid / approval", models: ["paid_only", "admin_approval"] },
  { key: "gated", label: "Gated / no API", models: ["partner_gated", "contact_sales", "no_public_api"] },
] as const;

export function accessBucket(model: string): string {
  for (const b of ACCESS_BUCKETS) {
    if ((b.models as readonly string[]).includes(model)) return b.key;
  }
  return "gated";
}

export function countBy<T>(items: T[], key: (t: T) => string): Record<string, number> {
  const out: Record<string, number> = {};
  for (const it of items) out[key(it)] = (out[key(it)] ?? 0) + 1;
  return out;
}

export function authDistribution(apps: AppRecord[]): [string, number][] {
  const counts: Record<string, number> = {};
  for (const a of apps) for (const m of a.auth_methods) counts[m] = (counts[m] ?? 0) + 1;
  return Object.entries(counts).sort((x, y) => y[1] - x[1]);
}

export function byCategory(apps: AppRecord[]): Map<string, AppRecord[]> {
  const m = new Map<string, AppRecord[]>();
  for (const a of apps) {
    if (!m.has(a.category)) m.set(a.category, []);
    m.get(a.category)!.push(a);
  }
  return m;
}

export interface Headline {
  stat: string;
  text: string;
}

/** Data-driven headline patterns; every number comes from the records. */
export function headlines(apps: AppRecord[]): Headline[] {
  const n = apps.length;
  const out: Headline[] = [];
  const pct = (x: number) => `${Math.round((100 * x) / Math.max(n, 1))}%`;

  const oauth = apps.filter((a) => a.auth_methods.includes("OAuth2")).length;
  const apiKey = apps.filter((a) => a.auth_methods.includes("API key")).length;
  out.push({
    stat: pct(Math.max(oauth, apiKey)),
    text:
      oauth >= apiKey
        ? `${oauth}/${n} apps support OAuth2, but API keys (${apiKey}) remain the fastest agent path where offered.`
        : `${apiKey}/${n} apps hand out plain API keys — simpler for agents than the ${oauth} OAuth2 apps.`,
  });

  const selfServe = apps.filter((a) =>
    ["self_serve_free", "free_trial"].includes(a.access_model)
  ).length;
  out.push({
    stat: pct(selfServe),
    text: `${selfServe}/${n} apps let a developer obtain working credentials self-serve (free or trial) — the raw material for toolkits that can ship this week.`,
  });

  const green = apps.filter((a) => a.verdict === "green").length;
  const red = apps.filter((a) => a.verdict === "red").length;
  out.push({
    stat: `${green} / ${apps.filter((a) => a.verdict === "yellow").length} / ${red}`,
    text: `Buildability today: ${green} green (build now), ${apps.filter((a) => a.verdict === "yellow").length} yellow (friction), ${red} red (blocked). The modal blocker is a gated or partner-reviewed credential path, not a missing API.`,
  });

  const mcp = apps.filter((a) => a.has_official_mcp === true).length;
  out.push({
    stat: pct(mcp),
    text: `${mcp}/${n} apps already ship an official MCP server — MCP is arriving fastest in dev-tools and AI-native categories.`,
  });

  const inCatalog = apps.filter((a) => a.composio_status?.in_catalog).length;
  if (inCatalog > 0) {
    const greenfield = apps.filter(
      (a) => a.verdict === "green" && !a.composio_status?.in_catalog
    ).length;
    out.push({
      stat: `${greenfield}`,
      text: `${inCatalog}/${n} are already in Composio's catalog; ${greenfield} green-verdict apps are NOT yet covered — the easy-win build list.`,
    });
  }
  return out;
}

export function easyWins(apps: AppRecord[]): AppRecord[] {
  return apps
    .filter(
      (a) =>
        a.verdict === "green" &&
        ["self_serve_free", "free_trial"].includes(a.access_model) &&
        !a.composio_status?.in_catalog
    )
    .sort((a, b) => b.confidence - a.confidence);
}

export function needsOutreach(apps: AppRecord[]): AppRecord[] {
  return apps
    .filter((a) => a.verdict === "red" || accessBucket(a.access_model) === "gated")
    .sort((a, b) => a.confidence - b.confidence);
}
