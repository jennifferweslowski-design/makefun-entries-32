// Last-line deduper: keep each line's last occurrence, in the order of
// those last occurrences. Byte-exact: the file is handled as latin1 so
// every byte maps to one character and back, lines split only on LF.
const fs = require("node:fs");
const path = require("node:path");

const inDir = process.env.MAKEFUN_INPUT_DIR || "/input";
const outDir = process.env.MAKEFUN_OUTPUT_DIR || "/output";
const name = fs.readdirSync(inDir).find((f) => f.endsWith(".in"));
const id = name.slice(0, -3);
const text = fs.readFileSync(path.join(inDir, name), "latin1");
const lines = text.split("\n");
if (lines.length && lines[lines.length - 1] === "") lines.pop();

// One forward pass records each line's last index; a second pass emits
// exactly the lines standing at their last index, already in order.
// This replaced a reverse Set scan plus array reverse: same bytes out,
// and it measured faster on the 4 MB public practice file.
const last = new Map();
for (let i = 0; i < lines.length; i++) last.set(lines[i], i);
const kept = [];
for (let i = 0; i < lines.length; i++) {
  if (last.get(lines[i]) === i) kept.push(lines[i]);
}
const out = kept.length ? kept.join("\n") + "\n" : "";
fs.mkdirSync(outDir, { recursive: true });
fs.writeFileSync(path.join(outDir, id + ".out"), out, "latin1");
