# Day 12: Unfathomable Workshop

- **Language:** Kotlin 2.5.0 (`kotlinc` + JVM)
- **Twist:** Hierarchical 4×4 boundary-port contraction over a $19^{10} \times 19^{10}$ fractal labyrinth
- **Runtime:** ~280 ms (excluding compilation)

## Approach

- After 8 recursive expansions and mundane deployment, the example reaches $5^{10} \times 5^{10}$ and the actual input reaches $19^{10} \times 19^{10} \approx 6.13 \times 10^{12} \times 6.13 \times 10^{12}$ cells.
- In every room template, all non-center outer-wall openings lead to dead ends; only the 4 center doorways (`N`, `E`, `S`, `W`) can connect across a room.
- By induction, every room at every expansion level is completely summarized by a $4 \times 4$ shortest-path matrix between its 4 center doorways:
  1. Compute level-0 (`mundanePortMatrix`) via 4 BFS runs on each room's mundane grid.
  2. Lift 9 levels (`liftPortMatrix`) by running Dijkstra on each room's recursive grid using the previous level's $4 \times 4$ matrices as internal edge weights and $+1$ for doorway crossings.
  3. Read `W -> E` across root room `'T'` (`matrices['T'][3][1]`).
- **Part 2:** Final-day completion star unlocked by delivering all 23 previous stars.

## Complexity

- **Time:** $O(L \cdot K \cdot M^2 \log M)$ where $L = 9$ levels, $K = 36$ room types, and $M = 19$ grid side (~280 ms).
- **Space:** $O(K \cdot M^2)$ for room schemas and Dijkstra state arrays.

## Notes

- Compiled with `kotlinc.bat Main.kt -include-runtime -d solution.jar`; `*.jar` and `day12/input.txt` are ignored via `.gitignore`.
