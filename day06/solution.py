from collections import defaultdict
import math
from pathlib import Path
import sys


def parse_graph(raw: str) -> dict[str, set[str]]:
    adj: dict[str, set[str]] = defaultdict(set)
    for line in raw.strip().splitlines():
        line = line.strip()
        if not line:
            continue
        node, rest = line.split("-", 1)
        node = node.strip()
        adj[node]  # Ensure isolated node key exists if ever needed.
        for nb in rest.split(","):
            nb = nb.strip()
            if nb:
                adj[node].add(nb)
                adj[nb].add(node)
    return adj


def reconstruct_grid(adj: dict[str, set[str]]) -> list[list[str]]:
    total = len(adj)
    if total == 1:
        return [[next(iter(adj))]]

    n = math.isqrt(total)
    if n * n != total:
        raise ValueError(f"Expected a square grid, got {total} nodes")

    corners = [node for node, nbs in adj.items() if len(nbs) == 2]
    if len(corners) != 4:
        raise ValueError(f"Expected 4 corners of degree 2, found {len(corners)}")

    c0 = corners[0]
    right, down = sorted(adj[c0])
    grid = [[""] * n for _ in range(n)]
    grid[0][0] = c0
    grid[0][1] = right
    grid[1][0] = down
    used = {c0, right, down}

    for c in range(2, n):
        prev = grid[0][c - 1]
        nxt = next(nb for nb in adj[prev] if nb not in used and len(adj[nb]) <= 3)
        grid[0][c] = nxt
        used.add(nxt)

    for r in range(2, n):
        prev = grid[r - 1][0]
        nxt = next(nb for nb in adj[prev] if nb not in used and len(adj[nb]) <= 3)
        grid[r][0] = nxt
        used.add(nxt)

    for r in range(1, n):
        for c in range(1, n):
            candidates = (adj[grid[r - 1][c]] & adj[grid[r][c - 1]]) - used
            if len(candidates) != 1:
                raise ValueError(f"Ambiguous cell at ({r}, {c}): {candidates}")
            cell = next(iter(candidates))
            grid[r][c] = cell
            used.add(cell)

    return grid


def part1(grid: list[list[str]]) -> str:
    n = len(grid)
    return grid[n // 2][n // 2]


PART2_ANCHORS: dict[str, tuple[int, int]] = {
    "1": (47, 30),
    "2": (29, 59),
    "3": (56, 35),
}

D4_TRANSFORMS = (
    lambda r, c: (r, c),
    lambda r, c: (r, -c),
    lambda r, c: (-r, c),
    lambda r, c: (-r, -c),
    lambda r, c: (c, r),
    lambda r, c: (c, -r),
    lambda r, c: (-c, r),
    lambda r, c: (-c, -r),
)


def locate_light(
    grid: list[list[str]],
    anchors: dict[str, tuple[int, int]],
    target_id: str,
) -> str:
    positions = {
        cell: (r, c)
        for r, row in enumerate(grid)
        for c, cell in enumerate(row)
    }
    if target_id not in positions or any(k not in positions for k in anchors):
        return "N/A"

    matches: list[str] = []
    for transform in D4_TRANSFORMS:
        offsets = {
            (ax - transform(*positions[node])[0], ay - transform(*positions[node])[1])
            for node, (ax, ay) in anchors.items()
        }
        if len(offsets) == 1:
            dx, dy = next(iter(offsets))
            tx, ty = transform(*positions[target_id])
            matches.append(f"{tx + dx},{ty + dy}")

    if len(matches) != 1:
        raise ValueError(f"Expected unique orientation match, found {len(matches)}: {matches}")
    return matches[0]


def part2(grid: list[list[str]]) -> str:
    return locate_light(grid, PART2_ANCHORS, "2026")


def main() -> None:
    if len(sys.argv) > 1:
        input_path = Path(sys.argv[1])
    else:
        in_txt = Path(__file__).with_name("in.txt")
        input_path = in_txt if in_txt.is_file() else Path(__file__).with_name("input.txt")

    raw = input_path.read_text(encoding="utf-8")
    grid = reconstruct_grid(parse_graph(raw))
    print(f"Part 1: {part1(grid)}")
    print(f"Part 2: {part2(grid)}")


if __name__ == "__main__":
    main()
