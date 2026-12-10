# Day 10: Icy Expanse

- **Language:** Go 1.27
- **Twist:** Component splitting + A* with pairwise pattern-database (PDB) heuristic
- **Runtime:** ~151 ms (compiled binary, excluding build)

## Approach

- Split each maze region into `#`-separated connected components (`splitComponents`), building both adjacency lists and 4-direction movement transition tables (`next[u][dir]`).
- **Part 1:** Independent robot moves per component: single-robot components run plain BFS (`bfsSingle`), while multi-robot components run A* over sorted indistinguishable robot positions with an exact Hungarian min-matching lower bound (`minMatching`). Multiply region totals using `math/big`.
- **Part 2 (Broadcast Mode):** Model each isolated robot chamber as a finite-state machine (`buildMachine`). For regions with $k \ge 3$ small chambers ($N \le 200$), precompute exact reverse-BFS broadcast distances for every robot pair `(i, j)` (`computePairTable`) and take $\max_{i < j} \text{pairDist}[i][j][p_i][p_j]$ as an admissible A* heuristic over fixed `[16]uint16` value-type keys (`bKey`), collapsing huge product spaces like $17^{12}$ down to a few hundred expanded states.

## Complexity

- **Time:** $O(V)$ per 1-robot component in Part 1; in Part 2, $O\left(\binom{k}{2} N^2\right)$ for pairwise tables plus A* search (~151 ms total across all 5 regions).
- **Space:** $O\left(\binom{k}{2} N^2\right)$ for pairwise distance tables and `bestG` map entries.

## Notes

- Compiled with `go build -o solution.exe main.go`; `*.exe` and `day10/input.txt` are ignored via `.gitignore`.
