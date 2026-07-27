// Copies the research pipeline's outputs from ../data into web/data and
// web/public so the page and the machine-readable endpoint stay in sync.
// Run from web/: node scripts/sync-data.mjs
import { copyFileSync, existsSync, mkdirSync, writeFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const repoData = join(here, "..", "..", "data");
const webData = join(here, "..", "data");
const webPublic = join(here, "..", "public");
mkdirSync(webData, { recursive: true });

const finalPath = existsSync(join(repoData, "research_final.json"))
  ? join(repoData, "research_final.json")
  : join(repoData, "research_pass1.json");

copyFileSync(finalPath, join(webData, "research_final.json"));
copyFileSync(finalPath, join(webPublic, "research_final.json")); // agent-consumable
console.log("synced records from", finalPath);

const placeholders = {
  "report.json": "null",
  "verification_log.json": "[]",
  "human_check.json": "null",
};
for (const [f, empty] of Object.entries(placeholders)) {
  const src = join(repoData, f);
  if (existsSync(src)) {
    copyFileSync(src, join(webData, f));
    console.log("synced", f);
  } else {
    writeFileSync(join(webData, f), empty);
    console.log("placeholder", f);
  }
}
