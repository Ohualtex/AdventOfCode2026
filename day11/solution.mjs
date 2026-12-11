import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const LINE_RE = /^acc = (?:acc \+ (-?\d+)|(-?\d+) - acc)(?: if acc ([<>]) (-?\d+))?$/;

export function parseProgram(raw) {
  const instructions = [];
  for (const rawLine of raw.trim().split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line) continue;
    const match = LINE_RE.exec(line);
    if (!match) {
      throw new Error(`Unrecognized instruction: ${line}`);
    }
    const op = match[1] !== undefined ? "add" : "sub";
    const value = BigInt(match[1] ?? match[2]);
    const condOp = match[3] ?? null;
    const condVal = match[4] !== undefined ? BigInt(match[4]) : null;
    instructions.push({ op, value, condOp, condVal });
  }
  return instructions;
}

export function runProgram(instructions, initialAcc) {
  let acc = initialAcc;
  for (const { op, value, condOp, condVal } of instructions) {
    if (condOp === "<" && !(acc < condVal)) continue;
    if (condOp === ">" && !(acc > condVal)) continue;
    acc = op === "add" ? acc + value : value - acc;
  }
  return acc;
}

function invertSorted(intervals, op, value) {
  const out = new Array(intervals.length);
  if (op === "add") {
    for (let i = 0; i < intervals.length; i += 1) {
      const [l, r] = intervals[i];
      out[i] = [l - value, r - value];
    }
  } else {
    for (let i = 0; i < intervals.length; i += 1) {
      const [l, r] = intervals[intervals.length - 1 - i];
      out[i] = [value - r, value - l];
    }
  }
  return out;
}

function clipUpper(sorted, maxVal) {
  const out = [];
  for (const [l, r] of sorted) {
    if (l > maxVal) break;
    out.push([l, r < maxVal ? r : maxVal]);
  }
  return out;
}

function clipLower(sorted, minVal) {
  const out = [];
  for (const [l, r] of sorted) {
    if (r < minVal) continue;
    out.push([l > minVal ? l : minVal, r]);
  }
  return out;
}

function mergeTwoSorted(a, b) {
  const merged = [];
  let i = 0;
  let j = 0;

  const pushInterval = (iv) => {
    if (merged.length === 0) {
      merged.push(iv);
      return;
    }
    const last = merged[merged.length - 1];
    if (iv[0] <= last[1] + 1n) {
      if (iv[1] > last[1]) last[1] = iv[1];
    } else {
      merged.push(iv);
    }
  };

  while (i < a.length && j < b.length) {
    if (a[i][0] <= b[j][0]) {
      pushInterval(a[i++]);
    } else {
      pushInterval(b[j++]);
    }
  }
  while (i < a.length) pushInterval(a[i++]);
  while (j < b.length) pushInterval(b[j++]);
  return merged;
}

export function part1(instructions) {
  return runProgram(instructions, 2026n);
}

export function part2(instructions, target = 2026n) {
  let intervals = [[target, target]];

  for (let i = instructions.length - 1; i >= 0; i -= 1) {
    const { op, value, condOp, condVal } = instructions[i];
    const inverted = invertSorted(intervals, op, value);

    if (condOp === null) {
      intervals = inverted;
    } else if (condOp === "<") {
      const taken = clipUpper(inverted, condVal - 1n);
      const skipped = clipLower(intervals, condVal);
      intervals = mergeTwoSorted(taken, skipped);
    } else {
      const taken = clipLower(inverted, condVal + 1n);
      const skipped = clipUpper(intervals, condVal);
      intervals = mergeTwoSorted(taken, skipped);
    }
  }

  let count = 0n;
  for (const [l, r] of intervals) {
    count += r - l + 1n;
  }
  return count;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === path.resolve(fileURLToPath(import.meta.url));
if (isMain) {
  const __dirname = path.dirname(fileURLToPath(import.meta.url));
  let inputPath = process.argv[2];
  if (!inputPath) {
    const inTxt = path.join(__dirname, "in.txt");
    inputPath = fs.existsSync(inTxt) ? inTxt : path.join(__dirname, "input.txt");
  }
  const instructions = parseProgram(fs.readFileSync(inputPath, "utf8"));
  console.log(`Part 1: ${part1(instructions)}`);
  console.log(`Part 2: ${part2(instructions)}`);
}
