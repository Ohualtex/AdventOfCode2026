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

export function part1(instructions) {
  return runProgram(instructions, 2026n);
}

export function part2(_instructions) {
  // Unlocked after solving Part 1.
  return 0n;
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
