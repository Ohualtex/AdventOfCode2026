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

function stepDistance(from: number, to: number): number {
  // +5 instead of -1 keeps dividend in 0..10 so JS `%` stays non-negative (1..6).
  return ((to - from + 5) % 6) + 1;
}

export function parseProgram(raw: string): Color[] {
  const program: Color[] = [];
  for (const ch of raw.trim()) {
    if (!isColor(ch)) {
      throw new Error(`Unexpected instruction character: ${JSON.stringify(ch)}`);
    }
    program.push(ch);
  }
  return program;
}

export function part1(program: Color[]): number {
  let current = COLOR_INDEX.r;
  let totalDistance = 0;

  for (const target of program) {
    const next = COLOR_INDEX[target];
    totalDistance += stepDistance(current, next);
    current = next;
  }

  return totalDistance;
}

export function part2(program: Color[]): number {
  const counts = [0, 0, 0, 0, 0, 0];
  for (const color of program) {
    counts[COLOR_INDEX[color]] += 1;
  }

  let remaining = program.length;
  let current: number = COLOR_INDEX.r;
  let totalDistance = 0;

  while (remaining > 0) {
    for (let step = 6; step >= 1; step -= 1) {
      const candidate = (current + step) % 6;
      const count = counts[candidate];
      if (count > 0) {
        // Once at `candidate`, remaining copies of `candidate` each travel distance 6.
        totalDistance += step + 6 * (count - 1);
        remaining -= count;
        counts[candidate] = 0;
        current = candidate;
        break;
      }
    }
  }

  return totalDistance;
}

const isMain = process.argv[1] && path.resolve(process.argv[1]) === path.resolve(import.meta.filename);
if (isMain) {
  const inputPath = process.argv[2] ?? path.join(import.meta.dirname, "in.txt");
  const raw = fs.readFileSync(inputPath, "utf8");
  const program = parseProgram(raw);

  console.log(`Part 1: ${part1(program)}`);
  console.log(`Part 2: ${part2(program)}`);
}
