import { apps, report, corrections, humanCheck } from "@/lib/data";
import { headlines, easyWins, needsOutreach } from "@/lib/insights";
import { AuthChart, AccessByCategory, VerdictByCategory } from "@/components/charts";
import AppTable from "@/components/AppTable";
import LiveDemo from "@/components/LiveDemo";

function Section({
  id,
  kicker,
  title,
  children,
}: {
  id: string;
  kicker: string;
  title: string;
  children: React.ReactNode;
}) {
  return (
    <section id={id} className="mt-14">
      <p className="text-xs font-mono uppercase tracking-widest text-muted">{kicker}</p>
      <h2 className="text-xl font-semibold mt-1 mb-4">{title}</h2>
      {children}
    </section>
  );
}

function Stat({ value, label }: { value: string; label: string }) {
  return (
    <div className="card px-4 py-3 flex-1 min-w-32">
      <div className="text-2xl font-semibold tabular">{value}</div>
      <div className="text-xs text-secondary mt-0.5">{label}</div>
    </div>
  );
}

export default function Home() {
  const n = apps.length;
  const green = apps.filter((a) => a.verdict === "green").length;
  const yellow = apps.filter((a) => a.verdict === "yellow").length;
  const red = apps.filter((a) => a.verdict === "red").length;
  const selfServe = apps.filter((a) =>
    ["self_serve_free", "free_trial"].includes(a.access_model)
  ).length;
  const mcp = apps.filter((a) => a.has_official_mcp === true).length;
  const wins = easyWins(apps);
  const outreach = needsOutreach(apps);
  const hl = headlines(apps);
  const ver = report?.verification;

  return (
    <main className="max-w-5xl mx-auto px-5 py-12">
      {/* ---------------------------------------------------------- hero */}
      <header>
        <p className="text-xs font-mono uppercase tracking-widest text-muted">
          Composio · AI Product Ops take-home · toolkit buildability research
        </p>
        <h1 className="text-3xl font-bold mt-2 leading-tight">
          100 apps, researched by an agent:
          <br />
          which can become agent toolkits <em>today</em>?
        </h1>
        <p className="text-secondary mt-3 max-w-3xl">
          An automated research pipeline (search → official docs → LLM extraction → independent
          verification pass → human spot-check) profiled 100 apps for auth, credential access,
          API surface, MCP presence, and a buildability verdict — with evidence links for every
          claim and honest accuracy numbers below.
        </p>
        <div className="flex flex-wrap gap-3 mt-6">
          <Stat value={`${n}`} label="apps researched" />
          <Stat value={`${green} / ${yellow} / ${red}`} label="green / yellow / red" />
          <Stat value={`${Math.round((100 * selfServe) / n)}%`} label="self-serve credentials" />
          <Stat value={`${mcp}`} label="official MCP servers" />
          <Stat
            value={`${apps.filter((a) => a.composio_status?.in_catalog).length}`}
            label="already in Composio catalog"
          />
        </div>
      </header>

      {/* ------------------------------------------------------ patterns */}
      <Section id="patterns" kicker="the headline" title="The patterns (read this, skip the table)">
        <div className="grid gap-3 sm:grid-cols-2">
          {hl.map((h, i) => (
            <div key={i} className="card p-4">
              <div className="text-xl font-semibold tabular" style={{ color: "var(--series-1)" }}>
                {h.stat}
              </div>
              <p className="text-sm text-secondary mt-1">{h.text}</p>
            </div>
          ))}
        </div>
      </Section>

      {/* -------------------------------------------------------- charts */}
      <Section id="charts" kicker="the shape of the data" title="Auth, access and buildability by category">
        <div className="grid gap-6 lg:grid-cols-2">
          <div className="card p-4">
            <h3 className="text-sm font-medium mb-2">Auth methods (count of apps supporting each)</h3>
            <AuthChart apps={apps} />
          </div>
          <div className="card p-4">
            <h3 className="text-sm font-medium mb-2">Credential access by category</h3>
            <AccessByCategory apps={apps} />
          </div>
          <div className="card p-4 lg:col-span-2">
            <h3 className="text-sm font-medium mb-2">Buildability verdict by category</h3>
            <VerdictByCategory apps={apps} />
          </div>
        </div>
      </Section>

      {/* ------------------------------------------------- wins/outreach */}
      <Section id="wins" kicker="so what" title="Easy wins vs needs-outreach">
        <div className="grid gap-4 sm:grid-cols-2">
          <div className="card p-4">
            <h3 className="text-sm font-semibold" style={{ color: "var(--success-text)" }}>
              Easy wins — green, self-serve, not yet in Composio ({wins.length})
            </h3>
            <p className="text-xs text-muted mb-2">A toolkit could ship this week.</p>
            <p className="text-sm text-secondary leading-relaxed">
              {wins.map((a) => a.name).join(" · ") || "—"}
            </p>
          </div>
          <div className="card p-4">
            <h3 className="text-sm font-semibold" style={{ color: "var(--status-critical)" }}>
              Needs outreach or partnership ({outreach.length})
            </h3>
            <p className="text-xs text-muted mb-2">
              Gated credentials, app review, or no public API — a BD conversation, not an
              engineering task.
            </p>
            <p className="text-sm text-secondary leading-relaxed">
              {outreach.map((a) => a.name).join(" · ") || "—"}
            </p>
          </div>
        </div>
      </Section>

      {/* --------------------------------------------------------- table */}
      <Section id="matrix" kicker="the evidence" title={`All ${n} apps — filter, sort, expand for evidence`}>
        <AppTable apps={apps} />
      </Section>

      {/* --------------------------------------------------------- agent */}
      <Section id="agent" kicker="how it was made" title="The agent — and where it needed a human">
        <div className="card p-4 overflow-x-auto">
          <div className="flex items-stretch gap-2 min-w-[760px] text-xs">
            {[
              ["apps.json", "100 apps from the brief"],
              ["search", "Composio SEARCH tool → DuckDuckGo fallback"],
              ["fetch", "official docs pages, ranked by URL heuristics"],
              ["extract", "Gemini flash-lite → strict JSON + evidence URLs"],
              ["verify", "different model re-fetches every evidence URL, corrects claims"],
              ["human", "stratified spot-check of a sample, honest misses"],
              ["report", "patterns + accuracy → this page"],
            ].map(([t, d], i, arr) => (
              <div key={t} className="flex items-center gap-2 flex-1">
                <div className="card p-2.5 flex-1 bg-[var(--background)]">
                  <div className="font-mono font-semibold">{t}</div>
                  <div className="text-muted mt-1">{d}</div>
                </div>
                {i < arr.length - 1 ? <span className="text-muted">→</span> : null}
              </div>
            ))}
          </div>
        </div>
        <div className="grid gap-4 sm:grid-cols-2 mt-4 text-sm">
          <div className="card p-4">
            <h3 className="font-semibold mb-2">What the agent does alone</h3>
            <ul className="list-disc pl-5 text-secondary space-y-1">
              <li>Finds and ranks official docs (search + URL heuristics, hint-domain fallback).</li>
              <li>Extracts a 12-field structured record with an evidence URL per claim.</li>
              <li>Runs a second-model verification pass that re-fetches evidence and corrects fields.</li>
              <li>Flags its own weak rows (<span className="font-mono">needs_human</span>) instead of guessing confidently.</li>
              <li>Every network and LLM result is disk-cached — reruns are free and reproducible.</li>
            </ul>
          </div>
          <div className="card p-4">
            <h3 className="font-semibold mb-2">Where a human was needed</h3>
            <ul className="list-disc pl-5 text-secondary space-y-1">
              <li>Sites that block bots (403/JS walls) — evidence quality drops, rows get flagged.</li>
              <li>Ambiguous access models (free dev sandbox vs paid production, OAuth app review).</li>
              <li>Obscure or thin-documented apps where search finds marketing, not docs.</li>
              <li>The spot-check itself: hand-verifying a stratified sample against real docs.</li>
              <li>Rubric consistency: 10 verdicts were corrected by human review + a documented rule (contact-sales access can&apos;t be green).</li>
              <li>Known soft spot: <span className="font-mono">has_official_mcp</span> — official vs community MCP servers blur; treat that column as indicative.</li>
              <li>Judgment calls in the pattern analysis and this page&apos;s framing.</li>
            </ul>
          </div>
        </div>
      </Section>

      {/* -------------------------------------------------- verification */}
      <Section id="verification" kicker="why trust it" title="Verification: how accuracy moved">
        <div className="flex flex-wrap gap-3">
          <Stat
            value={ver?.pass1_field_accuracy != null ? `${(100 * ver.pass1_field_accuracy).toFixed(1)}%` : "…"}
            label="pass-1 claims that survived independent re-verification"
          />
          <Stat value={ver ? `${ver.fields_corrected}` : "…"} label="fields auto-corrected in pass 2" />
          <Stat
            value={
              humanCheck?.summary?.accuracy_lenient != null
                ? `${(100 * humanCheck.summary.accuracy_lenient).toFixed(1)}%`
                : "pending"
            }
            label={`human spot-check accuracy (${humanCheck?.summary?.fields_checked ?? 0} fields sampled)`}
          />
          <Stat
            value={`${apps.filter((a) => a.needs_human).length}`}
            label="rows the agent flagged as needing human review"
          />
        </div>
        {corrections.length > 0 ? (
          <div className="card p-4 mt-4 overflow-x-auto">
            <h3 className="text-sm font-medium mb-2">
              Every pass-2 correction (the honest list, not a highlight reel)
            </h3>
            <table className="w-full text-xs border-collapse min-w-[700px]">
              <thead className="text-muted border-b border-grid">
                <tr>
                  <th className="text-left py-1.5 pr-3">App</th>
                  <th className="text-left py-1.5 pr-3">Field</th>
                  <th className="text-left py-1.5 pr-3">Pass 1 said</th>
                  <th className="text-left py-1.5 pr-3">Corrected to</th>
                  <th className="text-left py-1.5">Why</th>
                </tr>
              </thead>
              <tbody>
                {corrections.map((c, i) => (
                  <tr key={i} className="border-b border-grid last:border-0">
                    <td className="py-1.5 pr-3 whitespace-nowrap">{c.app}</td>
                    <td className="py-1.5 pr-3 font-mono">{c.field}</td>
                    <td className="py-1.5 pr-3 text-secondary">{JSON.stringify(c.pass1_value)}</td>
                    <td className="py-1.5 pr-3 text-secondary">{JSON.stringify(c.corrected_value)}</td>
                    <td className="py-1.5 text-muted">{c.reason}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : null}
      </Section>

      {/* ---------------------------------------------------------- live */}
      <Section id="live" kicker="the proof" title="Run the agent live on any app">
        <LiveDemo />
      </Section>

      <footer className="mt-16 pt-6 border-t border-grid text-xs text-muted flex flex-wrap gap-x-6 gap-y-2">
        <a className="hover:text-foreground underline" href="/research_final.json">
          machine-readable dataset (JSON)
        </a>
        <a className="hover:text-foreground underline" href="https://github.com/" id="repo-link">
          source repo + how to run
        </a>
        <span>
          Built with a Python pipeline + Gemini + Composio tools + Next.js. Numbers on this page
          are generated from the measured artifacts, never typed in.
        </span>
      </footer>
    </main>
  );
}
