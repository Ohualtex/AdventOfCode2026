# Day 05: Rhythmic Factory

- **Language:** Ruby (`2.6`)
- **Twist:** First-class `Proc` transitions + 4-digit bounded BFS (`ruby solution.rb`)
- **Runtime:** ~48 ms

## Approach

- Parses each `[...]` button token into a callable lambda (`->(x) { ... }`) covering digit append (`[A]`), multiplication (`[*A]`), floor division (`[/A]`), decimal substring replacement (`[A->B]`), octal reinterpretation (`[oct]`), and backspace (`[bksp]`).
- **Part 1:** Runs a 3-layer BFS starting from `0` using a hash set (`seen`) to collect and sum all distinct numbers reachable in at most 3 presses.
- **Part 2:** Runs an unbounded BFS over `[0, 9999]` using a boolean array (`visited`) of size `10000`, ignoring any transition whose result exceeds `9999` (safety cap leaves the screen unchanged), and sums all reachable values.

## Complexity

- **Time:** $O(B^3)$ for Part 1 (up to depth 3 across $B$ buttons) and $O(M \cdot B)$ for Part 2, where $M = 10000$ is the 4-digit display state space and $B$ is the number of buttons.
- **Space:** $O(\min(B^3, \text{states}))$ for Part 1 and $O(M)$ for Part 2's boolean array and BFS queue.

## Notes

- Executed directly with macOS system `ruby` (no external gems).
- `day05/input.txt` is ignored via `.gitignore`.
