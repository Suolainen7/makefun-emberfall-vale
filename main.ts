// Emberfall Vale — entry check and build step (Node 22+, stdlib only).
// Verifies the static game is complete and offline, then copies game/
// into out/ so the submitted snapshot can be served as-is.
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
import { buildDossier, type DossierCaps } from "./vendor/makefun-game.ts";

const root = dirname(fileURLToPath(import.meta.url));
const gameDir = join(root, "game");
const pagePath = join(gameDir, "index.html");
const vendorPath = join(root, "vendor", "makefun-game.ts");

function fail(reason: string): never {
  console.error("FAIL:", reason);
  process.exit(1);
}

if (!existsSync(pagePath)) fail("game/index.html is missing");
if (!existsSync(vendorPath)) fail("vendor/makefun-game.ts is missing");

const page = readFileSync(pagePath, "utf8");

// Offline guarantee: nothing in the page may reach the network.
const networkPatterns: Array<[RegExp, string]> = [
  [/https?:\/\//i, "absolute URL"],
  [/<script[^>]+src=/i, "external script"],
  [/<link[^>]+href=/i, "external stylesheet"],
  [/@import/i, "CSS import"],
  [/url\(/i, "CSS url()"],
  [/\bfetch\s*\(/, "fetch() call"],
  [/XMLHttpRequest/, "XMLHttpRequest"],
  [/WebSocket/, "WebSocket"],
];
for (const [pattern, label] of networkPatterns) {
  if (pattern.test(page)) fail(`game/index.html contains a ${label}; the game must be offline`);
}

// The inline script must at least parse.
const scriptMatch = page.match(/<script>([\s\S]*)<\/script>/);
if (!scriptMatch) fail("game/index.html has no inline script");
try {
  new Function(scriptMatch[1].replace('"use strict";', ""));
} catch (error) {
  fail(`inline script does not parse: ${(error as Error).message}`);
}

// Screenshots: 3 or 4 images under screenshots/.
const shotDir = join(root, "screenshots");
const shots = existsSync(shotDir)
  ? readdirSync(shotDir).filter((name) => /\.(png|jpe?g)$/i.test(name)).sort()
  : [];
if (shots.length < 3 || shots.length > 4) {
  fail(`expected 3-4 screenshots, found ${shots.length}`);
}
for (const shot of shots) {
  if (statSync(join(shotDir, shot)).size === 0) fail(`screenshots/${shot} is empty`);
}

// Hand the entry in the way the kit expects: game/ and screenshots/ go to
// the output directory (/output in the grader, MAKEFUN_OUTPUT_DIR locally)
// and the vendored library writes dossier.json, the summary the judge reads.
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
mkdirSync(join(outDir, "game"), { recursive: true });
cpSync(gameDir, join(outDir, "game"), { recursive: true });
mkdirSync(join(outDir, "screenshots"), { recursive: true });
cpSync(shotDir, join(outDir, "screenshots"), { recursive: true });

const caps: DossierCaps = {
  text_max_bytes: 163840,
  screenshots: { max: 4, max_bytes: 262144 },
  game_max_files: 993,
  game_max_bytes: 50331648,
  game_path_max_bytes: 1000,
};
writeFileSync(join(outDir, "dossier.json"), buildDossier(outDir, caps));

console.log(`OK: Emberfall Vale — game/index.html is ${statSync(pagePath).size} bytes, fully offline`);
console.log(`OK: ${shots.length} screenshots (${shots.join(", ")})`);
console.log(`OK: wrote game/, screenshots/ and dossier.json to ${outDir}`);
