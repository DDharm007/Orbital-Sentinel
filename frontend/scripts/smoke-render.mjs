import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import { fileURLToPath } from "node:url";

const renderedPage = fileURLToPath(new URL("../.next/server/app/index.html", import.meta.url));
const html = await readFile(renderedPage, "utf8");

for (const label of [
  "Mission overview",
  "Telemetry explorer",
  "Anomaly intelligence",
  "Model laboratory",
  "Research &amp; evaluation",
  "Historical replay",
  "Settings",
  "Telemetry operations",
  "No live spacecraft connection",
]) {
  assert.ok(html.includes(label), `Rendered page is missing ${label}`);
}
assert.ok(html.includes('aria-label="Primary navigation"'), "Primary navigation should be labeled");
process.stdout.write("Rendered mission console smoke check passed\n");
