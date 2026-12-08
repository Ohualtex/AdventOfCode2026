#!/usr/bin/env python3
"""Lightweight CLI helper for Advent of Code 2026 (polyglot-friendly, stdlib only)."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

YEAR = 2026
REPO_ROOT = Path(__file__).resolve().parent.parent
USER_AGENT = "github.com/Ohualtex/AdventOfCode2026 via scripts/aoc.py"

TEMPLATES: dict[str, dict[str, Any]] = {
    "python": {
        "filename": "solution.py",
        "command": ["python", "solution.py"],
        "build": None,
        "content": '''from pathlib import Path
import sys


def parse(raw: str) -> list[str]:
    return raw.strip().splitlines()


def part1(data: list[str]) -> int | str:
    return 0


def part2(data: list[str]) -> int | str:
    return 0


def main() -> None:
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).with_name("in.txt")
    raw = input_path.read_text(encoding="utf-8")
    data = parse(raw)
    print(f"Part 1: {part1(data)}")
    print(f"Part 2: {part2(data)}")


if __name__ == "__main__":
    main()
''',
    },
    "js": {
        "filename": "solution.mjs",
        "command": ["node", "solution.mjs"],
        "build": None,
        "content": '''import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const inputPath = process.argv[2] ?? path.join(__dirname, "in.txt");
const lines = fs.readFileSync(inputPath, "utf8").trimEnd().split(/\\r?\\n/);

function part1(data) {
  return 0;
}

function part2(data) {
  return 0;
}

console.log(`Part 1: ${part1(lines)}`);
console.log(`Part 2: ${part2(lines)}`);
''',
    },
    "ts": {
        "filename": "solution.ts",
        "command": ["node", "solution.ts"],
        "build": None,
        "content": '''import fs from "node:fs";
import path from "node:path";

const inputPath = process.argv[2] ?? path.join(import.meta.dirname, "in.txt");
const lines = fs.readFileSync(inputPath, "utf8").trimEnd().split(/\\r?\\n/);

function part1(data: string[]): number | string {
  return 0;
}

function part2(data: string[]): number | string {
  return 0;
}

console.log(`Part 1: ${part1(lines)}`);
console.log(`Part 2: ${part2(lines)}`);
''',
    },
    "rust": {
        "filename": "main.rs",
        "build": ["rustc", "-O", "main.rs", "-o", "solution.exe" if os.name == "nt" else "solution"],
        "command": [".\\solution.exe" if os.name == "nt" else "./solution"],
        "content": '''use std::env;
use std::fs;

fn part1(_lines: &[&str]) -> i64 {
    0
}

fn part2(_lines: &[&str]) -> i64 {
    0
}

fn main() {
    let path = env::args().nth(1).unwrap_or_else(|| "in.txt".to_string());
    let raw = fs::read_to_string(path).expect("failed to read input");
    let lines: Vec<&str> = raw.lines().collect();
    println!("Part 1: {}", part1(&lines));
    println!("Part 2: {}", part2(&lines));
}
''',
    },
    "go": {
        "filename": "main.go",
        "build": None,
        "command": ["go", "run", "main.go"],
        "content": '''package main

import (
\t"fmt"
\t"os"
\t"strings"
)

func part1(lines []string) int {
\treturn 0
}

func part2(lines []string) int {
\treturn 0
}

func main() {
\tpath := "in.txt"
\tif len(os.Args) > 1 {
\t\tpath = os.Args[1]
\t}
\traw, err := os.ReadFile(path)
\tif err != nil {
\t\tpanic(err)
\t}
\tlines := strings.Split(strings.TrimSpace(string(raw)), "\\n")
\tfmt.Printf("Part 1: %d\\n", part1(lines))
\tfmt.Printf("Part 2: %d\\n", part2(lines))
}
''',
    },
    "powershell": {
        "filename": "solution.ps1",
        "build": None,
        "command": ["powershell", "-ExecutionPolicy", "Bypass", "-File", "solution.ps1"],
        "content": '''param(
    [string]$InputPath = (Join-Path $PSScriptRoot "in.txt")
)

$lines = Get-Content -Path $InputPath

Write-Output "Part 1: 0"
Write-Output "Part 2: 0"
''',
    },
}

LANG_ALIASES = {
    "py": "python",
    "node": "js",
    "javascript": "js",
    "typescript": "ts",
    "rs": "rust",
    "ps1": "powershell",
    "pwsh": "powershell",
}


def day_dir(day: int, root: Path = REPO_ROOT) -> Path:
    if not 1 <= day <= 25:
        raise ValueError(f"Day must be between 1 and 25, got {day}")
    return root / f"day{day:02d}"


def resolve_lang(lang: str) -> str:
    key = lang.strip().lower()
    return LANG_ALIASES.get(key, key)


def render_day_readme(day: int, lang: str, twist: str) -> str:
    twist_line = f"- **Twist:** {twist}\n" if twist else ""
    return (
        f"# Day {day:02d}\n\n"
        f"- **Language:** {lang}\n"
        f"{twist_line}"
        f"- **Runtime:** —\n\n"
        f"## Approach\n\n"
        f"Describe the idea, data structures, and complexity here.\n\n"
        f"## Notes\n\n"
        f"- \n"
    )


def scaffold_day(
    day: int,
    lang: str = "python",
    twist: str = "",
    force: bool = False,
    root: Path = REPO_ROOT,
) -> Path:
    """Create dayXX/ directory with template files and day.json manifest."""
    target = day_dir(day, root)
    target.mkdir(parents=True, exist_ok=True)

    canonical_lang = resolve_lang(lang)
    tmpl = TEMPLATES.get(canonical_lang)

    if tmpl is not None:
        sol_name = tmpl["filename"]
        sol_content = tmpl["content"]
        command = tmpl["command"]
        build = tmpl["build"]
    else:
        sol_name = f"solution.{canonical_lang}"
        sol_content = f"# Day {day:02d} ({lang}) - print 'Part 1: <ans>' and 'Part 2: <ans>'\n"
        command = [canonical_lang, sol_name]
        build = None

    manifest = {
        "day": day,
        "title": "",
        "language": canonical_lang,
        "twist": twist,
        "build": build,
        "command": command,
        "expected_example": {
            "part1": None,
            "part2": None,
        },
    }

    files_to_create: dict[Path, str] = {
        target / sol_name: sol_content,
        target / "ex.txt": "",
        target / "README.md": render_day_readme(day, canonical_lang, twist),
        target / "day.json": json.dumps(manifest, indent=2) + "\n",
    }

    for file_path, content in files_to_create.items():
        if file_path.exists() and not force:
            continue
        file_path.write_text(content, encoding="utf-8")

    return target


def read_session_token(root: Path = REPO_ROOT) -> str:
    env_token = os.environ.get("AOC_SESSION", "").strip()
    if env_token:
        return env_token

    for candidate in (root / ".aoc_session", root / "session.txt"):
        if candidate.is_file():
            token = candidate.read_text(encoding="utf-8").strip()
            if token:
                return token

    dotenv_path = root / ".env"
    if dotenv_path.is_file():
        for line in dotenv_path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if line.startswith("AOC_SESSION="):
                token = line.split("=", 1)[1].strip().strip('"').strip("'")
                if token:
                    return token

    raise RuntimeError(
        "No Advent of Code session token found. Set AOC_SESSION or create .aoc_session in the repo root."
    )


def fetch_input(day: int, force: bool = False, root: Path = REPO_ROOT) -> Path:
    """Download and cache dayXX/in.txt from adventofcode.com."""
    target = day_dir(day, root)
    target.mkdir(parents=True, exist_ok=True)
    out_file = target / "in.txt"

    if out_file.exists() and out_file.stat().st_size > 0 and not force:
        print(f"Using cached {out_file.relative_to(root)} (pass --force to re-download).")
        return out_file

    token = read_session_token(root)
    url = f"https://adventofcode.com/{YEAR}/day/{day}/input"
    req = urllib.request.Request(
        url,
        headers={
            "Cookie": f"session={token}",
            "User-Agent": USER_AGENT,
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            data = resp.read().decode("utf-8")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"HTTP {exc.code} while fetching {url}: {exc.reason}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Network error while fetching {url}: {exc.reason}") from exc

    out_file.write_text(data, encoding="utf-8", newline="\n")
    print(f"Saved {out_file.relative_to(root)} ({len(data.splitlines())} lines).")
    return out_file


def parse_parts(stdout: str) -> dict[str, str]:
    parts: dict[str, str] = {}
    for line in stdout.splitlines():
        match = re.match(r"^\s*part\s*([12])\s*:\s*(.+?)\s*$", line, re.IGNORECASE)
        if match:
            parts[f"part{match.group(1)}"] = match.group(2)
    return parts


def format_duration(seconds: float) -> str:
    if seconds < 1e-3:
        return f"{seconds * 1e6:.1f} us"
    if seconds < 1.0:
        return f"{seconds * 1e3:.2f} ms"
    return f"{seconds:.3f} s"


def run_once(
    folder: Path,
    command: list[str],
    input_file: Path,
) -> tuple[int, str, str, float]:
    cmd0 = str((folder / command[0]).resolve()) if command[0].startswith(("./", ".\\")) else command[0]
    start = time.perf_counter()
    proc = subprocess.run(
        [cmd0, *command[1:], str(input_file)],
        cwd=folder,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )
    elapsed = time.perf_counter() - start
    return proc.returncode, proc.stdout, proc.stderr, elapsed


def resolve_input_file(folder: Path) -> Path:
    """Return the first existing personal input file (in.txt or input.txt)."""
    for name in ("in.txt", "input.txt"):
        candidate = folder / name
        if candidate.is_file():
            return candidate
    return folder / "in.txt"


def run_day(
    day: int,
    mode: str = "all",
    root: Path = REPO_ROOT,
) -> bool:
    """Build (if configured), run example/input, check expected answers, and time execution."""
    folder = day_dir(day, root)
    manifest_path = folder / "day.json"
    if not manifest_path.is_file():
        raise FileNotFoundError(f"Missing {manifest_path}. Run `new {day}` first.")

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    build_cmd: list[str] | None = manifest.get("build")
    run_cmd: list[str] = manifest["command"]
    expected: dict[str, Any] = manifest.get("expected_example", {})

    if build_cmd:
        print(f"[Day {day:02d}] Building: {' '.join(build_cmd)}")
        b_start = time.perf_counter()
        build_proc = subprocess.run(build_cmd, cwd=folder, capture_output=True, text=True, encoding="utf-8")
        if build_proc.returncode != 0:
            print(build_proc.stdout, end="")
            print(build_proc.stderr, file=sys.stderr, end="")
            return False
        print(f"[Day {day:02d}] Built in {format_duration(time.perf_counter() - b_start)}")

    targets: list[tuple[str, Path, bool]] = []
    if mode in ("all", "example"):
        targets.append(("example", folder / "ex.txt", True))
    if mode in ("all", "input"):
        targets.append(("input", resolve_input_file(folder), False))

    all_ok = True
    for label, input_path, is_example in targets:
        if not input_path.is_file():
            print(f"[Day {day:02d} | {label}] Skipped ({input_path.name} not found).")
            if mode != "all":
                all_ok = False
            continue
        if input_path.stat().st_size == 0:
            print(f"[Day {day:02d} | {label}] Skipped ({input_path.name} is empty).")
            continue

        code, stdout, stderr, elapsed = run_once(folder, run_cmd, input_path)
        print(f"\n=== Day {day:02d} ({manifest.get('language', '?')}) | {label} [{format_duration(elapsed)}] ===")
        if stdout:
            print(stdout.rstrip())
        if stderr:
            print(stderr.rstrip(), file=sys.stderr)

        if code != 0:
            print(f"FAILED (exit code {code})")
            all_ok = False
            continue

        if is_example:
            actual = parse_parts(stdout)
            for key in ("part1", "part2"):
                exp_val = expected.get(key)
                if exp_val is None:
                    continue
                act_val = actual.get(key)
                if str(act_val) == str(exp_val):
                    print(f"  [OK] {key} == {exp_val}")
                else:
                    print(f"  [MISMATCH] {key}: expected {exp_val!r}, got {act_val!r}")
                    all_ok = False

    return all_ok


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Advent of Code 2026 polyglot helper")
    sub = parser.add_subparsers(dest="subcommand", required=True)

    p_new = sub.add_parser("new", help="Scaffold a new day folder")
    p_new.add_argument("day", type=int, help="Day number (1-25)")
    p_new.add_argument("--lang", default="python", help="Language template (python, js, ts, rust, go, powershell, or custom)")
    p_new.add_argument("--twist", default="", help="Optional daily challenge/twist note")
    p_new.add_argument("--force", action="store_true", help="Overwrite existing files")

    p_fetch = sub.add_parser("fetch", help="Download and cache personal puzzle input (in.txt)")
    p_fetch.add_argument("day", type=int, help="Day number (1-25)")
    p_fetch.add_argument("--force", action="store_true", help="Re-download even if in.txt exists")

    p_run = sub.add_parser("run", help="Run and benchmark a day's solution")
    p_run.add_argument("day", type=int, help="Day number (1-25)")
    group = p_run.add_mutually_exclusive_group()
    group.add_argument("--example", action="store_true", help="Run only ex.txt")
    group.add_argument("--input", action="store_true", help="Run only in.txt")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        if args.subcommand == "new":
            created = scaffold_day(args.day, lang=args.lang, twist=args.twist, force=args.force)
            print(f"Created {created.relative_to(REPO_ROOT)} ({resolve_lang(args.lang)})")
            return 0
        if args.subcommand == "fetch":
            fetch_input(args.day, force=args.force)
            return 0
        if args.subcommand == "run":
            mode = "example" if args.example else ("input" if args.input else "all")
            return 0 if run_day(args.day, mode=mode) else 1
    except Exception as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
