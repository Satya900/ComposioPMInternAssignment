"use client";

import { useState } from "react";

interface LiveResult {
  app: string;
  one_liner?: string;
  auth_methods?: string[];
  access_model?: string;
  api_type?: string;
  verdict?: string;
  main_blocker?: string;
  evidence_urls?: string[];
  confidence?: number;
  sources_used?: string[];
  error?: string;
}

export default function LiveDemo() {
  const [app, setApp] = useState("");
  const [busy, setBusy] = useState(false);
  const [res, setRes] = useState<LiveResult | null>(null);

  async function run() {
    if (!app.trim() || busy) return;
    setBusy(true);
    setRes(null);
    try {
      const r = await fetch("/api/research", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ app: app.trim() }),
      });
      setRes(await r.json());
    } catch {
      setRes({ app, error: "request failed" });
    } finally {
      setBusy(false);
    }
  }

  const vColor =
    res?.verdict === "green"
      ? "var(--status-good)"
      : res?.verdict === "yellow"
        ? "var(--status-warning)"
        : "var(--status-critical)";

  return (
    <div className="card p-4">
      <div className="flex gap-2">
        <input
          value={app}
          onChange={(e) => setApp(e.target.value)}
          onKeyDown={(e) => e.key === "Enter" && run()}
          placeholder="Any app — e.g. Figma, Calendly, Miro…"
          className="card px-3 py-2 text-sm flex-1 outline-none focus:border-[var(--series-1)]"
        />
        <button
          onClick={run}
          disabled={busy}
          className="px-4 py-2 text-sm font-medium rounded-lg text-white disabled:opacity-50"
          style={{ background: "var(--series-1)" }}
        >
          {busy ? "researching… (~20s)" : "Run the agent"}
        </button>
      </div>
      {res ? (
        res.error ? (
          <p className="text-sm mt-3" style={{ color: "var(--status-critical)" }}>
            {res.error}
          </p>
        ) : (
          <div className="mt-4 text-sm flex flex-col gap-1.5">
            <p>
              <span className="font-semibold">{res.app}</span>{" "}
              <span className="text-secondary">— {res.one_liner}</span>
            </p>
            <p>
              <span
                className="font-medium px-2 py-0.5 rounded text-xs text-white"
                style={{ background: vColor }}
              >
                {res.verdict}
              </span>{" "}
              <span className="text-secondary">
                {res.auth_methods?.join(", ")} · {res.access_model} · {res.api_type} · conf{" "}
                {res.confidence}
              </span>
            </p>
            {res.main_blocker ? (
              <p className="text-secondary">Blocker: {res.main_blocker}</p>
            ) : null}
            {res.sources_used?.length ? (
              <p className="text-xs text-muted break-all">
                Sources: {res.sources_used.join("  ·  ")}
              </p>
            ) : null}
          </div>
        )
      ) : (
        <p className="text-xs text-muted mt-2">
          Same chain as the batch agent: live search → official-docs fetch → LLM extraction with
          evidence. Runs on an app that is <em>not</em> in the 100 to prove it generalizes.
        </p>
      )}
    </div>
  );
}
