#!/usr/bin/env python3
"""Compile and exercise scoring against generated, isolated CSV fixtures."""
import csv
import os
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
HEADER = "team,map_type,cell_total,cell_visited,dirt_total,dirt_cleaned,bat_total,bat_mean,forward,turn,bumps,clean,load\n"
GOOD = "100,100,100,100,100,1000,1,0,0,0,0\n"
BAD = "100,0,100,0,100,0,0,0,0,0,0\n"


class ScoreLimits(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.path = Path(cls.temp.name)
        cls.flags = shlex.split(os.environ.get("SCORE_TEST_CFLAGS", "-O2"))
        for name, sources in (
            ("score", ["competition/score.c", "tools/libscore.c"]),
            ("myscore", ["tools/myscore.c", "tools/libscore.c"]),
            ("unit", ["tests/test_libscore_limits.c", "tools/libscore.c"]),
        ):
            subprocess.run([os.environ.get("CC", "cc"), "-std=c11", "-Wall",
                            "-Wextra", "-Werror", *cls.flags, "-I", str(ROOT / "tools"),
                            *[str(ROOT / s) for s in sources], "-lm", "-o",
                            str(cls.path / name)], check=True)

    @classmethod
    def tearDownClass(cls):
        cls.temp.cleanup()

    def test_library_and_legacy_buffer(self):
        competition = self.path / "single.csv"
        participant = self.path / "participant.csv"
        competition.write_text(HEADER + "".join("alpha,0," + (GOOD if i < 100 else BAD)
                                                 for i in range(160)))
        participant.write_text(HEADER.split(",", 2)[2] + GOOD * 160)
        subprocess.run([str(self.path / "unit"), str(competition), str(participant)], check=True)
        legacy = subprocess.run([str(self.path / "myscore"), str(participant)],
                                capture_output=True, text=True, cwd=self.path)
        self.assertNotEqual(legacy.returncode, 0)
        self.assertIn("capacity 100 exceeded", legacy.stderr)

        (self.path / "results").mkdir(exist_ok=True)
        proc = subprocess.run([str(self.path / "score"), "--stats", str(competition)],
                              capture_output=True, text=True, cwd=self.path)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        with (self.path / "results/scores.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 1)
        self.assertEqual((rows[0]["team"], rows[0]["maps"], rows[0]["crashes"]),
                         ("alpha", "160", "60"))
        for field in ("coverage", "dirt_efficiency", "battery_conservation", "movement_quality"):
            self.assertEqual(float(rows[0][field]), 62.5)
        self.assertEqual(float(rows[0]["total_score"]), 0.0)

    def test_competition_over_global_and_team_limits(self):
        stats = self.path / "many.csv"
        # Interleaved records: 101 teams x 101 executions > old 10,000 limit.
        with stats.open("w") as f:
            f.write(HEADER)
            for run in range(101):
                for team in range(101):
                    f.write(f"team{team:03},0," + (BAD if run == 100 else GOOD))
        (self.path / "results").mkdir(exist_ok=True)
        proc = subprocess.run([str(self.path / "score"), "--stats", str(stats)],
                              capture_output=True, text=True, cwd=self.path)
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertIn("Loaded 10201 results", proc.stdout)
        self.assertIn("Processed 101 teams", proc.stdout)
        with (self.path / "results/scores.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 101)
        self.assertEqual({row["team"] for row in rows},
                         {f"team{team:03}" for team in range(101)})
        for row in rows:
            self.assertEqual((row["maps"], row["crashes"]), ("101", "1"))
            self.assertAlmostEqual(float(row["coverage"]), 10000 / 101, places=2)
            self.assertAlmostEqual(float(row["consistency"]), 100 - 5000 / 101, places=2)
            self.assertAlmostEqual(float(row["total_score"]), 10000 / 101 - 10 + 3 + 5, places=2)

    def test_empty_and_overlong_input(self):
        stats = self.path / "bad.csv"
        stats.write_text(HEADER)
        score = [str(self.path / "score"), "--stats", str(stats)]
        proc = subprocess.run(score, capture_output=True, text=True, cwd=self.path)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("No results", proc.stderr)
        stats.write_text(HEADER + "x" * 2000 + "\n")
        proc = subprocess.run(score, capture_output=True, text=True, cwd=self.path)
        self.assertNotEqual(proc.returncode, 0)
        self.assertIn("line too long", proc.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)