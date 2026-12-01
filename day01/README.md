# Day 01: Dusty Shed

- **Language:** PowerShell
- **Twist:** Object pipeline (`Group-Object` + `Sort-Object`)
- **Runtime:** ~764 ms (including PowerShell process startup via `scripts/aoc.py`; ~430 ms in-session)

## Approach

1. Read non-empty lines from the input file.
2. Group identical IDs once with `Group-Object -NoElement` and sort ascending by `Count`.
3. Reuse `Get-ExtremeProduct` to multiply `[long]` IDs for the top 3 most frequent (`Select-Object -Last 3` for Part 1) and top 3 least frequent (`Select-Object -First 3` for Part 2).

## Complexity

- **Time:** $O(n + k \log k)$, where $n$ is the number of input lines and $k$ is the number of distinct IDs.
- **Space:** $O(k)$ for the grouped frequency entries.

## Notes

- First day of Advent of Code 2026 solved with a pure PowerShell object pipeline.
- `day01/input.txt` is ignored via `.gitignore`.
