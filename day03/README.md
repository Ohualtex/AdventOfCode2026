# Day 03: Foggy Forest

- **Language:** C# (.NET 10)
- **Twist:** Release build (`dotnet build -c Release`) + zero-allocation rotation vector enumeration
- **Runtime:** ~91 ms (excluding build)

## Approach

- Model every grid square uniquely by its top/top-left corner $A = (r, c)$ and first edge vector $(dr, dc)$ restricted to the first quadrant ($dr \ge 0,\; dc > 0$), giving corners:
  - $A = (r, c)$
  - $B = (r + dr,\; c + dc)$
  - $C = (r + dr + dc,\; c + dc - dr)$
  - $D = (r + dc,\; c - dr)$
- Restricting to $(dr \ge 0,\; dc > 0)$ visits each square's 4 edges exactly once, avoiding duplicate counting or `HashSet` overhead.
- **Part 1:** Calls `CountSquares(grid, allowRotation: false)` ($dr = 0$).
- **Part 2:** Calls `CountSquares(grid, allowRotation: true)` ($0 \le dr \le \min(c, R - 2 - r)$).

## Complexity

- **Time:** $O(R \cdot C \cdot \min(R, C))$ for Part 1; $O(R \cdot C \cdot \min(R, C)^2)$ worst-case for Part 2 (with early skips whenever $A$ is not `#`).
- **Space:** $O(R \cdot C)$ for the input grid, $O(1)$ auxiliary memory.

## Notes

- Tested on a $141 \times 141$ input grid.
- `bin/`, `obj/`, and `day03/input.txt` are ignored via `.gitignore`.
