import copy
import json
from pathlib import Path
import random
import subprocess
import sys
import unittest

ROOT = Path(__file__).resolve().parent
CASES = json.loads((ROOT / "cases.json").read_text(encoding="utf-8"))

class Benchmark(unittest.TestCase):
    def test_cli_expected_outputs(self):
        run = subprocess.run([sys.executable, str(ROOT / "evidence.py"), str(ROOT / "cases.json")],
            capture_output=True, text=True, check=True)
        rows = json.loads(run.stdout)
        self.assertEqual(len(rows), 30)
        for c, actual in zip(CASES, rows, strict=True):
            with self.subTest(case=c["id"]):
                self.assertEqual(actual, {"id": c["id"], **c["expected"]})

    def test_permutations(self):
        from evidence import evaluate
        rnd = random.Random(281)
        for c in CASES:
            i = copy.deepcopy(c["input"])
            for _ in range(48):
                rnd.shuffle(i["events"])
                with self.subTest(case=c["id"]):
                    self.assertEqual(evaluate(i), c["expected"])

    def test_malformed_record(self):
        from evidence import evaluate
        row = copy.deepcopy(CASES[0]["input"])
        row["events"][0]["recorded"] = True
        with self.assertRaises(ValueError):
            evaluate(row)

    def test_baseline_comparison(self):
        from compare import run
        result = run(CASES)
        self.assertEqual(len(result["sent_only_false_confirmations"]), 17)
        self.assertEqual(result["sent_only_missed_confirmations"], [])
        self.assertEqual(result["reference_mismatches"], [])

    def test_format_version(self):
        from evidence import evaluate
        row = copy.deepcopy(CASES[0]["input"])
        row["scope"] = ["missing"]
        with self.assertRaises(ValueError):
            evaluate(row)

if __name__ == "__main__":
    unittest.main()
