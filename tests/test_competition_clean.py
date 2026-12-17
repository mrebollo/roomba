#!/usr/bin/env python3
"""Exercise the competition from a copy of the versioned source files."""
import csv
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CleanCompetition(unittest.TestCase):
    def test_build_and_evaluate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "roomba"
            root.mkdir()
            files = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT)
            for name in files.decode().split("\0"):
                if name:
                    source = ROOT / name
                    if source.is_file():
                        target = root / name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(source, target)
            def run(*args, cwd=root):
                return subprocess.run(args, cwd=cwd, check=True, text=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)

            run("make", "-j4", "arena")
            arena = root / "competition"
            maps = arena / "maps"
            self.assertEqual(len(list(maps.glob("*.pgm"))), 8)
            original = (maps / "noobs.pgm").read_bytes()
            run("make", cwd=arena)
            self.assertEqual((maps / "noobs.pgm").read_bytes(), original)

            team = arena / "teams" / "demo"
            team.mkdir(parents=True)
            (team / "main.c").write_text('''#include "simula.h"
static void start(void) { int x,y; rmb_awake(&x,&y); }
static void act(void) { rmb_turn(0); }
int main(void) { configure(start, act, 0, 3); run(); return 0; }
''')
            conf = arena / "runner.conf"
            conf.write_text("maps_count = 8\nreps_per_map = 20\n"
                            "max_ticks = 40\ntimeout_seconds = 5\n")
            run("./runner", cwd=arena)
            with (arena / "stats.csv").open() as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 160)
            self.assertEqual([int(row["map_type"]) for row in rows],
                             [i for i in range(8) for _ in range(20)])
            # rmb_awake consumes the first tick.
            self.assertTrue(all(int(row["turn"]) == 39 for row in rows))
            self.assertEqual(len((team / "log.csv").read_text().splitlines()), 41)
            ranking = (arena / "ranking.txt").read_text()
            self.assertIn("MEAN PER RECORDED RUN", ranking)
            self.assertIn("demo", ranking)
            self.assertIn("160", ranking)
            run("./score", cwd=arena)
            with (arena / "results" / "scores.csv").open() as f:
                self.assertEqual(next(csv.DictReader(f))["maps"], "160")

            # A failed run must leave a zero row so later map indices and the run count stay exact.
            (team / "main.c").write_text('''#include "simula.h"
#include <stdio.h>
#include <stdlib.h>
static void start(void) { int x,y; rmb_awake(&x,&y); }
static void act(void) { rmb_turn(0); }
int main(void) {
  int n = 0; FILE *f = fopen("count", "r");
  if (f) { fscanf(f, "%d", &n); fclose(f); }
  f = fopen("count", "w"); fprintf(f, "%d", n + 1); fclose(f);
  if (n == 1) return 1;
    configure(start, act, 0, 1); run(); return 0;
}
''')
            conf.write_text("maps_count = 2\nreps_per_map = 2\n"
                            "max_ticks = 5\ntimeout_seconds = 5\n")
            run("./runner", cwd=arena)
            with (arena / "stats.csv").open() as f:
                failed_rows = list(csv.DictReader(f))
            self.assertEqual([int(row["map_type"]) for row in failed_rows],
                             [0, 0, 1, 1])
            self.assertEqual([int(row["cell_total"]) > 0 for row in failed_rows],
                             [True, False, True, True])
            run("./score", cwd=arena)
            with (arena / "results" / "scores.csv").open() as f:
                score_row = next(csv.DictReader(f))
            self.assertEqual(score_row["maps"], "4")
            self.assertEqual(score_row["failed"], "1")

            (team / "main.c").write_text("int main(void) { for (;;) {} }\n")
            conf.write_text("maps_count = 1\nreps_per_map = 1\n"
                            "max_ticks = 5\ntimeout_seconds = 1\n")
            result = subprocess.run(["./runner"], cwd=arena, text=True,
                                    capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertIn("1 TIMEOUT", result.stdout)

    def test_summary_uses_means_for_unequal_run_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)
            source = path / "summary_test.c"
            source.write_text(f'''#define main runner_main
#include "{ROOT / "competition/runner.c"}"
#undef main
int main(void) {{ display_ranking("stats.csv"); return 0; }}
''')
            subprocess.run(["cc", "-Wall", "-Wextra", str(source), "-o",
                            str(path / "summary_test")], check=True,
                           capture_output=True, text=True)
            (path / "stats.csv").write_text(
                "team,map_type,cell_total,cell_visited,dirt_total,dirt_cleaned,"
                "bat_total,bat_mean,forward,turn,bumps,clean,load\n"
                "many,0,100,30,20,6,40,90,4,0,2,6,0\n"
                "many,0,100,50,20,8,60,90,4,0,4,8,0\n"
                "few,0,100,60,20,4,80,90,4,0,6,4,0\n"
                "malformed,row\n")
            result = subprocess.run([str(path / "summary_test")], cwd=path,
                                    capture_output=True, text=True, check=True)
            lines = (path / "ranking.txt").read_text().splitlines()
            rows = [line.split() for line in lines if line.startswith(("1 ", "2 "))]
            self.assertEqual(rows, [["1", "few", "1", "60.0", "4.0", "80.0", "6.0"],
                                    ["2", "many", "2", "40.0", "7.0", "50.0", "3.0"]])
            self.assertIn("skipping malformed", result.stderr)
            self.assertIn("Failed runs are recorded as zero rows", result.stdout)


if __name__ == "__main__":
    unittest.main(verbosity=2)