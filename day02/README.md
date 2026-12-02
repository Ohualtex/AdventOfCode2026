# Day 02: Fulminating Farmland

- **Language:** TypeScript (Node 24 native type-stripping)
- **Twist:** Zero-build TypeScript (`node solution.ts`)
- **Runtime:** ~112 ms

## Approach

- **Shared `stepDistance(from, to)`:** Models the 6-color cycle (`r, o, y, g, b, v`) using modular arithmetic `((to - from + 5) % 6) + 1`, keeping the dividend non-negative for JavaScript's `%` operator and returning distances in `1..6`.
- **Part 1:** Walks the instructions sequentially from `r` (`0`) and sums `stepDistance`.
- **Part 2:** Counts frequencies of each color into a 6-element array, then repeatedly picks the remaining color at the largest step distance (`6` down to `1`) and consumes all copies of that color at once (`step + 6 * (count - 1)`).

## Complexity

- **Time:** $O(n)$ for both parts, where $n$ is the number of instructions (Part 2 runs at most 6 outer transitions after counting).
- **Space:** $O(n)$ to store the parsed program (or $O(1)$ auxiliary state for Part 2's 6-element histogram).

## Notes

- Executed directly via Node.js v24 without `tsc` or external packages.
- `day02/input.txt` is ignored via `.gitignore`.
