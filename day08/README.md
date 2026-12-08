# Day 08: Word Pass

- **Language:** Rust 1.99 (`rustc -O`)
- **Twist:** $O(\log \log N)$ backward triangular-number index tracing (`u128::isqrt`)
- **Runtime:** ~15 ms (native binary, excluding build)

## Approach

- Materializing a $10^{14}$-character string is impossible, and stepping backward one extension step at a time would take $\approx 1.41 \times 10^7$ iterations.
- Instead, `char_at(seed, idx)` traces a single 0-based index backward directly to the step $n$ that generated it using triangular numbers:
  $$\frac{n(n - 1)}{2} \le \text{idx} - L_0 < \frac{n(n + 1)}{2}$$
- Since step $n$ appends the slice `[n - 1 .. 2n - 2]` in reverse after `prev_len = L0 + n(n - 1)/2`, an index at offset `off = idx - prev_len` maps backward to `(2n - 2) - off`.
- Because $n \approx \sqrt{2 \cdot \text{idx}}$, each jump shrinks `idx` to at most $\approx 2\sqrt{2 \cdot \text{idx}}$, resolving positions near $10^{14}$ in roughly 6 jumps.
- Both Part 1 and Part 2 share `password_at(seed, start, length)`.

## Complexity

- **Time:** $O(K \log \log S)$ where $K$ is the password length (`16`) and $S$ is the 1-based start offset ($10^{14}$).
- **Space:** $O(L_0 + K)$ for the seed and output buffer ($O(1)$ auxiliary memory per jump).

## Notes

- Compiled with `rustc -O main.rs -o solution.exe`; `*.exe` and `day08/input.txt` are ignored via `.gitignore`.
