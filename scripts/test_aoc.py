import json
import tempfile
import unittest
from pathlib import Path

import aoc


class AocCliTests(unittest.TestCase):
    def test_scaffold_and_run_python_example(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day_path = aoc.scaffold_day(1, lang="py", twist="Stdlib only", root=root)

            self.assertTrue((day_path / "solution.py").is_file())
            self.assertTrue((day_path / "ex.txt").is_file())
            self.assertTrue((day_path / "README.md").is_file())
            self.assertTrue((day_path / "day.json").is_file())

            (day_path / "ex.txt").write_text("10\n20\n", encoding="utf-8")
            manifest = json.loads((day_path / "day.json").read_text(encoding="utf-8"))
            manifest["expected_example"] = {"part1": 0, "part2": 0}
            (day_path / "day.json").write_text(json.dumps(manifest), encoding="utf-8")

            ok = aoc.run_day(1, mode="example", root=root)
            self.assertTrue(ok)

    def test_example_mismatch_returns_false(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day_path = aoc.scaffold_day(2, lang="python", root=root)
            (day_path / "ex.txt").write_text("abc\n", encoding="utf-8")
            manifest = json.loads((day_path / "day.json").read_text(encoding="utf-8"))
            manifest["expected_example"] = {"part1": 42, "part2": None}
            (day_path / "day.json").write_text(json.dumps(manifest), encoding="utf-8")

            ok = aoc.run_day(2, mode="example", root=root)
            self.assertFalse(ok)

    def test_read_session_token_from_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / ".aoc_session").write_text("secret_token_123\n", encoding="utf-8")
            old = aoc.os.environ.pop("AOC_SESSION", None)
            try:
                self.assertEqual(aoc.read_session_token(root), "secret_token_123")
            finally:
                if old is not None:
                    aoc.os.environ["AOC_SESSION"] = old

    def test_parse_parts(self) -> None:
        parsed = aoc.parse_parts("debug\nPart 1: 1234\npart 2: hello\n")
        self.assertEqual(parsed, {"part1": "1234", "part2": "hello"})

    def test_run_day_accepts_input_txt_fallback(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            day_path = aoc.scaffold_day(3, lang="python", root=root)
            (day_path / "input.txt").write_text("10\n20\n", encoding="utf-8")

            ok = aoc.run_day(3, mode="input", root=root)
            self.assertTrue(ok)


if __name__ == "__main__":
    unittest.main()
