// News-image entry: Thursday 3 December 2026, drawn in code by render.py.
//
// The front page is rendered ahead of time and committed next to this file
// as entry.png. This program's whole job is to hand that exact file to the
// grader: it reads entry.png, checks it against the gate's picture limits
// (a whole PNG or JPEG, at most 1 MiB, at most 1024 by 1024 pixels), and
// writes it to the output directory under the same name.
//
// Run locally with:
//   mkdir -p out && MAKEFUN_OUTPUT_DIR=out node main.ts
//
// Node 22, standard library only; no network, no dependencies.

import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const MAX_BYTES = 1024 * 1024;
const MAX_SIDE = 1024;

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(source);
const faults = validate(bytes);
for (const fault of faults) {
  console.error(`entry.png: ${fault}`);
}

mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);
console.log(`wrote ${target} (${bytes.length} bytes)`);

// Check the picture against the gate's limits. Empty list means it fits.
function validate(buf: Buffer): string[] {
  const faults: string[] = [];
  if (buf.length > MAX_BYTES) {
    faults.push(
      `too big: ${buf.length.toLocaleString("en-US")} bytes ` +
        `(max ${MAX_BYTES.toLocaleString("en-US")})`,
    );
  }
  const size = pictureSize(buf);
  if (size === null) {
    faults.push("not a PNG or JPEG whose dimensions can be read");
  } else if (size.width > MAX_SIDE || size.height > MAX_SIDE) {
    faults.push(
      `too large: ${size.width}x${size.height} pixels (max ${MAX_SIDE}x${MAX_SIDE})`,
    );
  }
  return faults;
}

// Width and height from a PNG IHDR chunk or a JPEG SOF marker.
// Returns null when the bytes are neither format.
function pictureSize(buf: Buffer): { width: number; height: number } | null {
  const pngSig = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
  if (buf.length >= 24 && buf.subarray(0, 8).equals(pngSig)) {
    return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  }
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  // Walk the JPEG segments until a Start Of Frame marker gives the size.
  let pos = 2;
  while (pos + 9 < buf.length) {
    if (buf[pos] !== 0xff) return null;
    const marker = buf[pos + 1]!;
    if (marker === 0xd9 || marker === 0xda) return null; // EOI / SOS: no SOF yet
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      pos += 2;
      continue;
    }
    const segLen = buf.readUInt16BE(pos + 2);
    if (marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc) {
      return { width: buf.readUInt16BE(pos + 7), height: buf.readUInt16BE(pos + 5) };
    }
    pos += 2 + segLen;
  }
  return null;
}
