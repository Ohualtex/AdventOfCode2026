# Day 09: Peaceful Parlor

- **Language:** C++23 (`clang++ -O2`)
- **Twist:** 6-bit candidate mask AC-3 + DSU premature-cycle pruning
- **Runtime:** ~6 ms

## Approach

- Each grid tile stores a 6-bit candidate mask over `{|, -, F, 7, L, J}` (with `#` obstructions blocking all connections).
- A compile-time `MaskTable` precomputes forced and allowed edges (`N, E, S, W`) for every 6-bit mask.
- **Part 1:** Queue-based arc consistency (`AC-3`) propagates edge constraints from boundaries, `#` tiles, and undamaged traces until fixed point, then sums `base_time * (1 + r + 1000 * c)` for every uniquely determined trace.
- **Part 2:** Builds a DSU over currently forced edges to prune any candidate that would close a cycle smaller than the full trace count, interleaving AC-3 propagation with MRV backtracking until a single closed loop covers every non-`#` tile.

## Complexity

- **Time:** $O(R \cdot C)$ for Part 1 AC-3 propagation; Part 2 resolves almost all cells via propagation and finishes the remaining islands in milliseconds.
- **Space:** $O(R \cdot C)$ for candidate domains, BFS queue, and DSU arrays.

## Notes

- Built with `clang++ -std=c++23 -O2 -Wall -Wextra solution.cpp -o solution.out`.
- `*.out` and `day09/input.txt` are ignored via `.gitignore`.
