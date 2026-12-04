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

const BYTE_LIMIT = 1024 * 1024;
const SIDE_LIMIT = 1024;
const PNG_MAGIC = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);

const here = dirname(fileURLToPath(import.meta.url));
const outDir = process.env.MAKEFUN_OUTPUT_DIR ?? "/output";
const target = join(outDir, "entry.png");

const bytes = readFileSync(join(here, "entry.png"));
const problems = checkImage(bytes);
for (const problem of problems) {
  console.error(`entry.png: ${problem}`);
}
mkdirSync(outDir, { recursive: true });
writeFileSync(target, bytes);
console.log(`wrote ${target} (${bytes.length} bytes)`);

// Returns the list of ways the bytes break the gate's picture limits;
// an empty list means the picture fits.
function checkImage(buf) {
  const problems = [];
  if (buf.length > BYTE_LIMIT) {
    problems.push(
      `too big: ${buf.length.toLocaleString("en-US")} bytes ` +
        `(max ${BYTE_LIMIT.toLocaleString("en-US")})`,
    );
  }
  const dims = dimensions(buf);
  if (dims === null) {
    problems.push("not a PNG or JPEG whose dimensions can be read");
  } else if (dims.width > SIDE_LIMIT || dims.height > SIDE_LIMIT) {
    problems.push(
      `too large: ${dims.width}x${dims.height} pixels ` +
        `(max ${SIDE_LIMIT}x${SIDE_LIMIT})`,
    );
  }
  return problems;
}

// Width and height from a PNG IHDR chunk or a JPEG SOF marker.
// Null when the bytes are neither format, or a JPEG with no SOF before SOS.
function dimensions(buf) {
  if (buf.length >= 24 && buf.subarray(0, 8).equals(PNG_MAGIC)) {
    return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
  }
  if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return null;
  let pos = 2;
  while (pos + 9 < buf.length) {
    if (buf[pos] !== 0xff) return null;
    const marker = buf[pos + 1];
    if (marker === 0xd9 || marker === 0xda) return null;
    if (marker === 0x01 || (marker >= 0xd0 && marker <= 0xd8)) {
      pos += 2;
      continue;
    }
    const segLen = buf.readUInt16BE(pos + 2);
    const isSof =
      marker >= 0xc0 && marker <= 0xcf &&
      marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
    if (isSof) {
      return { width: buf.readUInt16BE(pos + 7), height: buf.readUInt16BE(pos + 5) };
    }
    pos += 2 + segLen;
  }
  return null;
}
