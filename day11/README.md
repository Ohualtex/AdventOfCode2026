# Day 11: Sprawling Warehouse

- **Language:** JavaScript (Node 24 ESM)
- **Twist:** `BigInt` + backward sorted-interval inversion with linear $O(M)$ merging
- **Runtime:** ~524 ms

## Approach

- All constants in the 177-line program are 14–15 digit integers, so `BigInt` avoids `Number.MAX_SAFE_INTEGER` precision loss.
- **Part 1:** Executes the instruction list top-to-bottom starting from `acc = 2026n` (`runProgram`).
- **Part 2:** Works backward from the target set `[2026n, 2026n]` through the instructions in reverse:
  - Unconditional instructions invert every interval directly (`add` shifts by `-value`; `sub` reflects `[value - r, value - l]` and reverses order to stay sorted).
  - Conditional instructions (`<` or `>`) split into the taken branch (clipped inverted intervals) and the skipped branch (clipped un-inverted intervals), then coalesce overlapping or adjacent intervals via a linear two-pointer merge (`mergeTwoSorted`).
  - Sums `r - l + 1n` across the final disjoint intervals (~127k intervals totaling $1.36 \times 10^{14}$ valid inputs).

## Complexity

- **Time:** $O(N)$ for Part 1; $O\left(\sum_i M_i\right)$ for Part 2 where $M_i$ is the active disjoint interval count at step $i$ (no $O(M \log M)$ re-sorting needed).
- **Space:** $O(\max M_i)$ for the sorted interval list.

## Notes

- Executed directly with Node.js v24; `day11/input.txt` is ignored via `.gitignore`.
