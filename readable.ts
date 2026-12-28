// Readable source for the byte-golf entry in main.ts.
//
// main.ts is the same program compressed into a single golfed line.
// This file is the human-readable version it was written from: the
// behaviour is identical, only the presentation differs.
//
// Task: read the one ".in" file in the input directory, swap the case
// of every ASCII letter byte, and write the result as the matching
// ".out" file in the output directory. Every non-letter byte (digits,
// punctuation, whitespace, and any byte at or above 0x80) is copied
// through completely unchanged, so the transform works byte-wise on
// arbitrary binary input, not just on decoded text.

const fs = require("fs");
const path = require("path");

// The harness tells us where to read and write; fall back to the
// conventional mount points when the variables are not set.
const inputDir: string = process.env.MAKEFUN_INPUT_DIR || "/input";
const outputDir: string = process.env.MAKEFUN_OUTPUT_DIR || "/output";

// There is exactly one input file, and it is the one ending in ".in".
const inputName: string = fs
  .readdirSync(inputDir)
  .find((name: string) => name.endsWith(".in"));

// Load the whole input as a raw Buffer so no byte is reinterpreted.
const bytes: Buffer = fs.readFileSync(path.join(inputDir, inputName));

// ASCII letters differ between upper and lower case only in bit 5:
// 'A' is 65 and 'a' is 97, 'Z' is 90 and 'z' is 122. Toggling that
// one bit therefore swaps the case of a letter, and a byte outside
// both letter ranges must never be toggled, so it passes through.
const CASE_BIT: number = 32;

function isAsciiLetter(code: number): boolean {
  const isUpperCase: boolean = code > 64 && code < 91; // 'A'..'Z'
  const isLowerCase: boolean = code > 96 && code < 123; // 'a'..'z'
  return isUpperCase || isLowerCase;
}

for (let i = 0; i < bytes.length; i++) {
  if (isAsciiLetter(bytes[i])) {
    bytes[i] = bytes[i] ^ CASE_BIT;
  }
}

// The output name replaces the ".in" suffix with ".out".
const outputName: string = inputName.slice(0, -3) + ".out";
fs.writeFileSync(path.join(outputDir, outputName), bytes);
