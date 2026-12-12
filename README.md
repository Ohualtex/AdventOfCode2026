# Advent of Code 2026

A repo for [Advent of Code 2026](https://adventofcode.com/2026) — experimenting with a different language, paradigm, or twist every day.

## Progress

| Day | Puzzle | Language / Twist | Part 1 | Part 2 | Runtime | Notes |
| :-: | :----- | :--------------- | :----: | :----: | ------: | :---- |
| [01](day01/) | [Dusty Shed](https://adventofcode.com/2026/day/1) | PowerShell (`Object pipeline`) | ★ | ★ | ~764 ms | Single-pass `Group-Object` + `Sort-Object` |
| [02](day02/) | [Fulminating Farmland](https://adventofcode.com/2026/day/2) | TypeScript (`Node 24 native`) | ★ | ★ | ~112 ms | Mod-6 cycle & greedy frequency batching |
| [03](day03/) | [Foggy Forest](https://adventofcode.com/2026/day/3) | C# (`.NET 10 Release`) | ★ | ★ | ~91 ms | First-quadrant vector square counting |
| [04](day04/) | [Perilous Pier](https://adventofcode.com/2026/day/4) | Java (`25 LTS`) | ★ | ★ | ~132 ms | Wildcard (`?`) residue-class period detection |
| [05](day05/) | [Rhythmic Factory](https://adventofcode.com/2026/day/5) | Ruby (`2.6 Proc`) | ★ | ★ | ~48 ms | `Proc` transitions & 4-digit bounded BFS |
| [06](day06/) | [Obscured Airfield](https://adventofcode.com/2026/day/6) | Python (`3.12 stdlib`) | ★ | ★ | ~104 ms | Degree-guided grid reconstruction & $D_4$ alignment |
| [07](day07/) | [Lava Flows](https://adventofcode.com/2026/day/7) | F# (`.NET 10 Release`) | ★ | ★ | ~186 ms | Exact `bigint` sparse Gaussian elimination (RREF) |
| [08](day08/) | [Word Pass](https://adventofcode.com/2026/day/8) | Rust (`1.99 -O`) | ★ | ★ | ~15 ms | $O(\log \log N)$ backward triangular jump (`u128::isqrt`) |
| [09](day09/) | [Peaceful Parlor](https://adventofcode.com/2026/day/9) | C++23 (`clang++ -O2`) | ★ | ★ | ~6 ms | 6-bit mask AC-3 & DSU premature-cycle pruning |
| [10](day10/) | [Icy Expanse](https://adventofcode.com/2026/day/10) | Go (`1.27`) | ★ | ★ | ~151 ms | Component splitting & pairwise-PDB broadcast A* |
| [11](day11/) | [Sprawling Warehouse](https://adventofcode.com/2026/day/11) | JavaScript (`Node 24 ESM`) | ★ | ★ | ~524 ms | `BigInt` backward sorted-interval inversion |
| [12](day12/) | [Unfathomable Workshop](https://adventofcode.com/2026/day/12) | Kotlin (`2.5 JVM`) | ★ | ★ | ~280 ms | Hierarchical 4×4 port contraction ($19^{10} \times 19^{10}$) |

## Structure

Each day lives in its own self-contained folder (`day01/`, `day02/`, ...):

```text
AdventOfCode2026/
├── .gitignore
├── README.md
├── scripts/
│   ├── aoc.py          # Scaffolder, input fetcher, example checker & benchmark runner
│   └── test_aoc.py     # Unit tests for the CLI helper
└── day01/
    ├── README.md       # Approach, complexity, runtime notes, and optional visuals
    ├── day.json        # Runner configuration & expected example answers
    ├── ex.txt          # Public example input
    ├── in.txt          # Personal puzzle input (gitignored)
    └── solution.*      # Day's implementation
```

## Quick Start

All repository helpers use Python 3 (standard library only, no extra packages required).

### 1. Configure your session cookie (optional, for auto-fetching inputs)

Save your Advent of Code `session` cookie in `.aoc_session` (gitignored) or set `AOC_SESSION`:

```powershell
$env:AOC_SESSION = "your_session_cookie_here"
```

### 2. Scaffold a new day

```bash
python scripts/aoc.py new 1 --lang python --twist "Pure stdlib"
```

Supported built-in templates include `python`, `js`/`node`, `ts`, `rust`, `go`, `powershell`, or any custom `--lang` name.

### 3. Fetch personal input

```bash
python scripts/aoc.py fetch 1
```

Inputs are cached locally in `day01/in.txt` and never re-downloaded unless `--force` is passed.

### 4. Run & benchmark

```bash
# Verify against ex.txt first, then run & time in.txt
python scripts/aoc.py run 1

# Run only the example or only the personal input
python scripts/aoc.py run 1 --example
python scripts/aoc.py run 1 --input
```

## Notes on Advent of Code Etiquette

Following [Advent of Code's guidelines](https://adventofcode.com/about#faq_copying), personal puzzle inputs (`in.txt`, `input.txt`) and full puzzle texts are excluded via `.gitignore`.
