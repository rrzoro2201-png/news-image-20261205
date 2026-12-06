// Entrypoint for the news-image-20261205 entry.
//
// The rendered one-pager ships in this repository as entry.png (built by
// render.py from Saturday 5 December 2026's verified stories and 3D clay
// illustrations). The grader runs this program twice with no network;
// each run must write the same bytes to the output directory, so this
// simply copies the shipped image.
import { copyFileSync, mkdirSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

mkdirSync(outDir, { recursive: true });
copyFileSync(join(here, "entry.png"), target);
console.log(`wrote ${target}`);
