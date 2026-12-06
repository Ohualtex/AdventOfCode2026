# Day 06: Obscured Airfield

- **Language:** Python 3.12 (stdlib only)
- **Twist:** Degree-guided graph-to-grid reconstruction & $D_4$ dihedral alignment
- **Runtime:** ~104 ms

## Approach

- **Grid reconstruction (`reconstruct_grid`):**
  1. Build the undirected adjacency graph (`parse_graph`) from edge lists and compute the square side length $N = \sqrt{|V|}$.
  2. Anchor an arbitrary degree-2 corner at $(0, 0)$ and its two neighbors at $(0, 1)$ and $(1, 0)$, then fill the top row and left column by following unused nodes of degree $\le 3$.
  3. Determine every interior cell $(r, c)$ uniquely as the single unused common neighbor of $(r - 1, c)$ and $(r, c - 1)$.
- **Part 1:** Return the center cell `grid[N // 2][N // 2]`.
- **Part 2:** Evaluate all 8 symmetries of the square ($D_4$: rotations and reflections) with translation to find the unique orientation matching the three reference lights (`1`, `2`, `3`), then read the Cartesian coordinates of light `2026`.

## Complexity

- **Time:** $O(V)$ for graph parsing, full $N \times N$ grid reconstruction, and $D_4$ anchor alignment ($O(V) = O(N^2)$).
- **Space:** $O(V)$ for the adjacency sets and reconstructed grid.

## Notes

- Tested on a $41 \times 41$ grid ($1{,}681$ lights).
- `day06/input.txt` is ignored via `.gitignore`.
