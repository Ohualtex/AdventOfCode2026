# Day 07: Lava Flows

- **Language:** F# (.NET 10)
- **Twist:** Exact `bigint` rational arithmetic + sparse Gaussian elimination (RREF)
- **Runtime:** ~186 ms (Release build, excluding build)

## Approach

- Treat every instruction as a linear equation over 2D coordinates ($x$ and $y$ share the same coefficient matrix with separate right-hand sides):
  - `V is at a,b` $\Rightarrow V = (a, b)$
  - `Y is dx,dy from X` $\Rightarrow Y - X = (dx, dy)$
  - `Z is between X and Y` $\Rightarrow 2Z - X - Y = (0, 0)$
- Using a linear system instead of single-pass memoized lookup handles duplicate left-hand side names, right-hand-only references (`JVCWK`), and coupled simultaneous equations cleanly without losing equations.
- Forward elimination followed by a single reverse-order back-substitution pass yields Reduced Row Echelon Form (`solveLinearSystem`) over exact `Rat` (`bigint` numerator/denominator) values, keeping integer-valued variables (`SHOVEL` for Part 1, `X` for Part 2).

## Complexity

- **Time:** $O(E \cdot V)$ sparse row operations in the worst case ($811$ equations across $915$ variables, running in ~186 ms).
- **Space:** $O(V + E)$ for the sparse row dictionaries.

## Notes

- Compiled with `dotnet build -c Release`; `bin/`, `obj/`, and `day07/input.txt` are ignored via `.gitignore`.
