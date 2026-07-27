"use client";

import { useState } from "react";
import type { AppRecord } from "@/lib/types";
import { ACCESS_BUCKETS, accessBucket, byCategory, authDistribution } from "@/lib/insights";

const SERIES = ["var(--series-1)", "var(--series-2)", "var(--series-3)", "var(--series-4)"];
const VERDICT_COLOR: Record<string, string> = {
  green: "var(--status-good)",
  yellow: "var(--status-warning)",
  red: "var(--status-critical)",
};
const VERDICT_ICON: Record<string, string> = { green: "●", yellow: "▲", red: "■" };

function Tip({ tip }: { tip: string | null }) {
  if (!tip) return <div className="h-5" />;
  return <div className="h-5 text-xs text-secondary truncate tabular">{tip}</div>;
}

/** Horizontal bar chart: how many apps support each auth method (single series). */
export function AuthChart({ apps }: { apps: AppRecord[] }) {
  const [tip, setTip] = useState<string | null>(null);
  const rows = authDistribution(apps);
  const max = Math.max(...rows.map(([, v]) => v), 1);
  return (
    <div>
      <Tip tip={tip} />
      <div className="flex flex-col gap-[6px]">
        {rows.map(([method, count]) => (
          <div
            key={method}
            className="flex items-center gap-2 cursor-default"
            onMouseEnter={() => setTip(`${method}: ${count} of ${apps.length} apps`)}
            onMouseLeave={() => setTip(null)}
          >
            <div className="w-28 shrink-0 text-xs text-secondary text-right">{method}</div>
            <div className="flex-1 h-4 relative">
              <div
                className="h-4 rounded-r-[4px] absolute left-0 top-0"
                style={{ width: `${(100 * count) / max}%`, background: "var(--series-1)" }}
              />
            </div>
            <div className="w-8 text-xs tabular text-secondary">{count}</div>
          </div>
        ))}
      </div>
    </div>
  );
}

/** Stacked horizontal bars: access model mix per category. */
export function AccessByCategory({ apps }: { apps: AppRecord[] }) {
  const [tip, setTip] = useState<string | null>(null);
  const cats = [...byCategory(apps).entries()];
  return (
    <div>
      <Tip tip={tip} />
      <div className="flex flex-col gap-[6px]">
        {cats.map(([cat, rows]) => {
          const counts = ACCESS_BUCKETS.map(
            (b) => rows.filter((r) => accessBucket(r.access_model) === b.key).length
          );
          const total = rows.length || 1;
          return (
            <div key={cat} className="flex items-center gap-2">
              <div className="w-44 shrink-0 text-xs text-secondary text-right truncate">
                {cat.replace(" and ", " & ")}
              </div>
              <div className="flex-1 flex h-4 gap-[2px]">
                {counts.map((c, i) =>
                  c === 0 ? null : (
                    <div
                      key={i}
                      className="h-4 first:rounded-l-[4px] last:rounded-r-[4px] cursor-default"
                      style={{ width: `${(100 * c) / total}%`, background: SERIES[i] }}
                      onMouseEnter={() =>
                        setTip(`${cat} — ${ACCESS_BUCKETS[i].label}: ${c}/${rows.length}`)
                      }
                      onMouseLeave={() => setTip(null)}
                    />
                  )
                )}
              </div>
            </div>
          );
        })}
      </div>
      <div className="flex flex-wrap gap-x-4 gap-y-1 mt-3">
        {ACCESS_BUCKETS.map((b, i) => (
          <span key={b.key} className="flex items-center gap-1.5 text-xs text-secondary">
            <span className="w-3 h-3 rounded-[3px]" style={{ background: SERIES[i] }} />
            {b.label}
          </span>
        ))}
      </div>
    </div>
  );
}

/** One row per category: verdict counts as a proportional strip. */
export function VerdictByCategory({ apps }: { apps: AppRecord[] }) {
  const [tip, setTip] = useState<string | null>(null);
  const cats = [...byCategory(apps).entries()];
  const verdicts = ["green", "yellow", "red"] as const;
  return (
    <div>
      <Tip tip={tip} />
      <div className="flex flex-col gap-[6px]">
        {cats.map(([cat, rows]) => {
          const total = rows.length || 1;
          return (
            <div key={cat} className="flex items-center gap-2">
              <div className="w-44 shrink-0 text-xs text-secondary text-right truncate">
                {cat.replace(" and ", " & ")}
              </div>
              <div className="flex-1 flex h-4 gap-[2px]">
                {verdicts.map((v) => {
                  const c = rows.filter((r) => r.verdict === v).length;
                  return c === 0 ? null : (
                    <div
                      key={v}
                      className="h-4 first:rounded-l-[4px] last:rounded-r-[4px] cursor-default"
                      style={{ width: `${(100 * c) / total}%`, background: VERDICT_COLOR[v] }}
                      onMouseEnter={() => setTip(`${cat} — ${v}: ${c}/${rows.length}`)}
                      onMouseLeave={() => setTip(null)}
                    />
                  );
                })}
              </div>
            </div>
          );
        })}
      </div>
      <div className="flex gap-4 mt-3">
        {verdicts.map((v) => (
          <span key={v} className="flex items-center gap-1.5 text-xs text-secondary">
            <span style={{ color: VERDICT_COLOR[v] }}>{VERDICT_ICON[v]}</span>
            {v === "green" ? "green — build now" : v === "yellow" ? "yellow — friction" : "red — blocked"}
          </span>
        ))}
      </div>
    </div>
  );
}
