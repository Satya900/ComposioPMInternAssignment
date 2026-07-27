// Live demo endpoint: runs the same research chain the Python agent uses,
// on any app name, at request time. POST {"app": "Figma"}
export const maxDuration = 60;

const UA =
  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36";

async function ddgSearch(query: string): Promise<{ title: string; url: string }[]> {
  const r = await fetch("https://html.duckduckgo.com/html/", {
    method: "POST",
    headers: { "Content-Type": "application/x-www-form-urlencoded", "User-Agent": UA },
    body: new URLSearchParams({ q: query }),
  });
  const text = await r.text();
  const out: { title: string; url: string }[] = [];
  const re = /<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>([\s\S]*?)<\/a>/g;
  let m;
  while ((m = re.exec(text)) && out.length < 8) {
    let href = m[1];
    if (href.includes("uddg=")) href = decodeURIComponent(href.split("uddg=")[1].split("&")[0]);
    out.push({ title: m[2].replace(/<[^>]+>/g, ""), url: href });
  }
  return out;
}

async function fetchText(url: string): Promise<string> {
  try {
    const r = await fetch(url, {
      headers: { "User-Agent": UA, "Accept-Language": "en" },
      signal: AbortSignal.timeout(15000),
    });
    if (!r.ok) return "";
    const html = await r.text();
    return html
      .replace(/<(script|style|noscript|svg)[^>]*>[\s\S]*?<\/\1>/gi, " ")
      .replace(/<[^>]+>/g, " ")
      .replace(/\s{2,}/g, " ")
      .slice(0, 12000);
  } catch {
    return "";
  }
}

export async function POST(req: Request) {
  const { app } = (await req.json()) as { app?: string };
  if (!app || app.length > 60) {
    return Response.json({ error: "pass {app: string}" }, { status: 400 });
  }
  const key = process.env.GEMINI_API_KEY;
  if (!key) return Response.json({ error: "GEMINI_API_KEY not configured" }, { status: 500 });

  const results = await ddgSearch(`${app} API documentation authentication`);
  const official = results
    .filter((r) =>
      /docs\.|developer|api\.|\/docs|\/api|help\./i.test(r.url) &&
      !/youtube|reddit|medium|wikipedia/i.test(r.url)
    )
    .slice(0, 2);
  const pages = await Promise.all(official.map((r) => fetchText(r.url)));

  const prompt = `You are an API-integration researcher at Composio. Research the app "${app}" from these sources and background knowledge.

SEARCH RESULTS:
${results.map((r) => `- ${r.title} | ${r.url}`).join("\n")}

PAGES:
${official.map((r, i) => `=== ${r.url} ===\n${pages[i]}`).join("\n\n")}

Return ONLY JSON: {"one_liner": str, "auth_methods": [str], "access_model": "self_serve_free|free_trial|paid_only|admin_approval|partner_gated|contact_sales|no_public_api", "api_type": "REST|GraphQL|REST+GraphQL|SDK/CLI only|MCP only|none", "verdict": "green|yellow|red", "main_blocker": str, "evidence_urls": [str], "confidence": number}`;

  const model = process.env.GEMINI_MODEL || "gemini-flash-latest";
  const r = await fetch(
    `https://generativelanguage.googleapis.com/v1beta/models/${model}:generateContent?key=${key}`,
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        contents: [{ parts: [{ text: prompt }] }],
        generationConfig: { responseMimeType: "application/json", temperature: 0.1 },
      }),
    }
  );
  if (!r.ok) {
    return Response.json({ error: `LLM error ${r.status}` }, { status: 502 });
  }
  const data = await r.json();
  try {
    const parsed = JSON.parse(data.candidates[0].content.parts[0].text);
    return Response.json({ app, ...parsed, sources_used: official.map((o) => o.url) });
  } catch {
    return Response.json({ error: "unparseable LLM output" }, { status: 502 });
  }
}
