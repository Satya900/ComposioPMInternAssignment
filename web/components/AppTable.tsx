"use client";

import { useMemo, useState } from "react";
import type { AppRecord } from "@/lib/types";

const VERDICT_STYLE: Record<string, { color: string; icon: string; label: string }> = {
  green: { color: "var(--status-good)", icon: "●", label: "green" },
  yellow: { color: "var(--status-warning)", icon: "▲", label: "yellow" },
  red: { color: "var(--status-critical)", icon: "■", label: "red" },
};

const ACCESS_LABEL: Record<string, string> = {
  self_serve_free: "Self-serve free",
  free_trial: "Free trial",
  paid_only: "Paid only",
  admin_approval: "Admin approval",
  partner_gated: "Partner-gated",
  contact_sales: "Contact sales",
  no_public_api: "No public API",
};

type SortKey = "id" | "name" | "verdict" | "access_model" | "confidence";

export default function AppTable({ apps }: { apps: AppRecord[] }) {
  const [q, setQ] = useState("");
  const [cat, setCat] = useState("all");
  const [verdict, setVerdict] = useState("all");
  const [sort, setSort] = useState<SortKey>("id");
  const [asc, setAsc] = useState(true);
  const [open, setOpen] = useState<number | null>(null);

  const cats = useMemo(() => [...new Set(apps.map((a) => a.category))], [apps]);

  const rows = useMemo(() => {
    const vOrder: Record<string, number> = { green: 0, yellow: 1, red: 2, "": 3 };
    let out = apps.filter(
      (a) =>
        (cat === "all" || a.category === cat) &&
        (verdict === "all" || a.verdict === verdict) &&
        (q === "" || a.name.toLowerCase().includes(q.toLowerCase()))
    );
    out = [...out].sort((a, b) => {
      let d = 0;
      if (sort === "id") d = a.id - b.id;
      else if (sort === "name") d = a.name.localeCompare(b.name);
      else if (sort === "verdict") d = vOrder[a.verdict] - vOrder[b.verdict];
      else if (sort === "access_model") d = a.access_model.localeCompare(b.access_model);
      else d = a.confidence - b.confidence;
      return asc ? d : -d;
    });
    return out;
  }, [apps, q, cat, verdict, sort, asc]);

  const th = (key: SortKey, label: string) => (
    <th
      className="text-left px-2 py-2 cursor-pointer select-none whitespace-nowrap hover:text-foreground"
      onClick={() => (sort === key ? setAsc(!asc) : (setSort(key), setAsc(true)))}
    >
      {label} {sort === key ? (asc ? "↑" : "↓") : ""}
    </th>
  );

  return (
    <div>
      <div className="flex flex-wrap gap-2 mb-3">
        <input
          value={q}
          onChange={(e) => setQ(e.target.value)}
          placeholder="Search apps…"
          className="card px-3 py-1.5 text-sm w-44 outline-none focus:border-[var(--series-1)]"
        />
        <select
          value={cat}
          onChange={(e) => setCat(e.target.value)}
          className="card px-2 py-1.5 text-sm max-w-56"
        >
          <option value="all">All categories</option>
          {cats.map((c) => (
            <option key={c}>{c}</option>
          ))}
        </select>
        <select
          value={verdict}
          onChange={(e) => setVerdict(e.target.value)}
          className="card px-2 py-1.5 text-sm"
        >
          <option value="all">All verdicts</option>
          <option value="green">green — build now</option>
          <option value="yellow">yellow — friction</option>
          <option value="red">red — blocked</option>
        </select>
        <span className="text-xs text-muted self-center ml-auto tabular">
          {rows.length} of {apps.length}
        </span>
      </div>

      <div className="card overflow-x-auto">
        <table className="w-full text-sm border-collapse min-w-[900px]">
          <thead className="text-xs text-muted border-b border-grid">
            <tr>
              {th("id", "#")}
              {th("name", "App")}
              {th("verdict", "Verdict")}
              <th className="text-left px-2 py-2">Auth</th>
              {th("access_model", "Access")}
              <th className="text-left px-2 py-2">API</th>
              <th className="text-left px-2 py-2">MCP</th>
              <th className="text-left px-2 py-2">Composio</th>
              {th("confidence", "Conf.")}
            </tr>
          </thead>
          <tbody>
            {rows.map((a) => {
              const v = VERDICT_STYLE[a.verdict] ?? { color: "var(--text-muted)", icon: "?", label: "?" };
              return (
                <FragmentRow
                  key={a.id}
                  a={a}
                  v={v}
                  open={open === a.id}
                  toggle={() => setOpen(open === a.id ? null : a.id)}
                />
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="text-xs text-muted mt-2">
        Click a row for the one-liner, blocker, evidence links and verification detail. Rows
        flagged ⚑ were marked <span className="font-mono">needs_human</span> by the agent
        (low confidence or unverifiable evidence).
      </p>
    </div>
  );
}

function FragmentRow({
  a,
  v,
  open,
  toggle,
}: {
  a: AppRecord;
  v: { color: string; icon: string; label: string };
  open: boolean;
  toggle: () => void;
}) {
  return (
    <>
      <tr
        className="border-b border-grid last:border-0 hover:bg-[var(--background)] cursor-pointer"
        onClick={toggle}
      >
        <td className="px-2 py-1.5 text-muted tabular">{a.id}</td>
        <td className="px-2 py-1.5 font-medium whitespace-nowrap">
          {a.name} {a.needs_human ? <span title="flagged for human review">⚑</span> : null}
        </td>
        <td className="px-2 py-1.5 whitespace-nowrap">
          <span style={{ color: v.color }}>{v.icon}</span>{" "}
          <span className="text-secondary">{v.label}</span>
        </td>
        <td className="px-2 py-1.5 text-secondary">{a.auth_methods.join(", ")}</td>
        <td className="px-2 py-1.5 text-secondary whitespace-nowrap">
          {ACCESS_LABEL[a.access_model] ?? a.access_model}
        </td>
        <td className="px-2 py-1.5 text-secondary whitespace-nowrap">
          {a.api_type}
          {a.api_breadth && a.api_breadth !== "none" ? ` · ${a.api_breadth}` : ""}
        </td>
        <td className="px-2 py-1.5">{a.has_official_mcp ? "✓" : "—"}</td>
        <td className="px-2 py-1.5 whitespace-nowrap">
          {a.composio_status?.in_catalog ? (
            <span className="text-xs px-1.5 py-0.5 rounded card" title={`source: ${a.composio_status.source}`}>
              in catalog{a.composio_status.n_tools ? ` · ${a.composio_status.n_tools}t` : ""}
            </span>
          ) : (
            <span className="text-muted">—</span>
          )}
        </td>
        <td className="px-2 py-1.5 tabular text-secondary">{a.confidence?.toFixed(2)}</td>
      </tr>
      {open ? (
        <tr className="border-b border-grid bg-[var(--background)]">
          <td colSpan={9} className="px-4 py-3 text-sm">
            <p className="mb-1">
              <span className="text-muted">What it is:</span> {a.one_liner || "—"}
            </p>
            {a.main_blocker ? (
              <p className="mb-1">
                <span className="text-muted">Main blocker:</span> {a.main_blocker}
              </p>
            ) : null}
            {a.notes ? (
              <p className="mb-1">
                <span className="text-muted">Notes:</span> {a.notes}
              </p>
            ) : null}
            <div className="mt-2 flex flex-col gap-1">
              {a.evidence?.map((e, i) => (
                <a
                  key={i}
                  href={e.url}
                  target="_blank"
                  rel="noreferrer"
                  className="text-xs text-[var(--series-1)] hover:underline break-all"
                >
                  {e.field}: {e.url}
                </a>
              ))}
            </div>
            {a.verification?.checked ? (
              <p className="text-xs text-muted mt-2">
                Verified in pass 2: {a.verification.checks.filter((c) => c.status === "supported").length}{" "}
                supported, {a.verification.checks.filter((c) => c.status === "contradicted").length}{" "}
                corrected, {a.verification.checks.filter((c) => c.status === "not_found").length} not
                found ({a.verification.pages_refetched} evidence pages re-fetched).
              </p>
            ) : null}
          </td>
        </tr>
      ) : null}
    </>
  );
}
