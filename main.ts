// news-image-20261206 — entrypoint (Node 22, standard library only).
//
// The entry is a finished front page, entry.png, drawn in this repo by
// tools/render_frontpage.py. This program just copies it to the output
// the grader reads. It runs with no network and writes the same bytes
// every run, because entry.png never changes.
//
// Local run:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
// In the grader's container MAKEFUN_OUTPUT_DIR is unset and the copy
// goes to /output/entry.png.

import { chmodSync, copyFileSync, mkdirSync, readFileSync } from "node:fs";
import { join } from "node:path";

const SRC = new URL("./entry.png", import.meta.url);
const OUT_DIR = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const DEST = join(OUT_DIR, "entry.png");

// The gate's limits for this bounty: at most 1 MiB, at most 1024x1024.
// Check them here so a local run fails loudly instead of silently
// shipping an image the gate would refuse.
const bytes = readFileSync(SRC);
if (bytes.length > 1048576) {
  throw new Error(`entry.png is ${bytes.length} bytes (max 1048576)`);
}
const size = pngSize(bytes);
if (size === null) {
  throw new Error("entry.png is not a PNG I can read a size from");
}
if (size.width > 1024 || size.height > 1024) {
  throw new Error(`entry.png is ${size.width}x${size.height} (max 1024x1024)`);
}

mkdirSync(OUT_DIR, { recursive: true });
copyFileSync(SRC, DEST);
chmodSync(DEST, 0o644);
console.log(`copied entry.png (${bytes.length} bytes, ${size.width}x${size.height}) -> ${DEST}`);

/** Width and height from a PNG's IHDR chunk, or null if not a PNG. */
function pngSize(b: Buffer): { width: number; height: number } | null {
  const sig = [0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a];
  if (b.length < 24 || !sig.every((v, i) => b[i] === v)) return null;
  if (b.toString("ascii", 12, 16) !== "IHDR") return null;
  return { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
}
