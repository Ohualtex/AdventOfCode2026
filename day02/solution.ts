import fs from "node:fs";
import path from "node:path";

const COLOR_INDEX = {
  r: 0,
  o: 1,
  y: 2,
  g: 3,
  b: 4,
  v: 5,
} as const;

type Color = keyof typeof COLOR_INDEX;

function isColor(ch: string): ch is Color {
  return ch in COLOR_INDEX;
}

function parseProgram(raw: string): Color[] {
  const program: Color[] = [];
  for (const ch of raw.trim()) {
    if (!isColor(ch)) {
      throw new Error(`Unexpected instruction character: ${JSON.stringify(ch)}`);
    }
    program.push(ch);
  }
  return program;
}

function part1(program: Color[]): number {
  let current = COLOR_INDEX.r;
  let totalDistance = 0;

  for (const target of program) {
    const next = COLOR_INDEX[target];
    // +5 instead of -1 keeps dividend in 0..10 so JS `%` stays non-negative (1..6).
    const step = ((next - current + 5) % 6) + 1;
    totalDistance += step;
    current = next;
  }

  return totalDistance;
}

function part2(_program: Color[]): number {
  // Unlocked after solving Part 1.
  return 0;
}

const inputPath = process.argv[2] ?? path.join(import.meta.dirname, "in.txt");
const raw = fs.readFileSync(inputPath, "utf8");
const program = parseProgram(raw);

console.log(`Part 1: ${part1(program)}`);
console.log(`Part 2: ${part2(program)}`);
