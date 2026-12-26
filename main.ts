// Emberfall Vale — build/check script (Node 22+, no dependencies).
// Validates the static game and copies game/ to out/ for submission.
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const root = dirname(fileURLToPath(import.meta.url));
const gameDir = join(root, "game");
const outDir = join(root, "out");
const indexPath = join(gameDir, "index.html");

if (!existsSync(indexPath)) {
  console.error("FAIL: game/index.html is missing");
  process.exit(1);
}
const html = readFileSync(indexPath, "utf8");

// The game must be fully offline: no external resources of any kind.
const external = html.match(/https?:\/\/|<script[^>]+src=|<link[^>]+href=|@import|url\(/gi);
if (external) {
  console.error("FAIL: external resource references found:", external);
  process.exit(1);
}
// Inline script must parse.
const script = html.match(/<script>([\s\S]*)<\/script>/)?.[1];
if (!script) {
  console.error("FAIL: no inline script found");
  process.exit(1);
}
new Function(script.replace('"use strict";', "")); // syntax check only, not executed

const shots = existsSync(join(root, "screenshots"))
  ? readdirSync(join(root, "screenshots")).filter((f) => /\.(png|jpe?g)$/i.test(f))
  : [];
if (shots.length < 3) {
  console.error(`FAIL: need 3-4 screenshots, found ${shots.length}`);
  process.exit(1);
}

mkdirSync(outDir, { recursive: true });
cpSync(gameDir, outDir, { recursive: true });
const bytes = statSync(indexPath).size;
console.log(`OK: Emberfall Vale — game/index.html ${bytes} bytes, fully offline`);
console.log(`OK: ${shots.length} screenshots (${shots.join(", ")})`);
console.log(`OK: copied game/ -> out/ (open out/index.html in a desktop browser to play)`);
