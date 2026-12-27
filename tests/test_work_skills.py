"""Offline checks. Run python3 -B -m unittest discover -s tests from the repository root."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills"
ASSISTANT = "business-decision-assistant"
MATH = ROOT / "business-thinking" / ASSISTANT / "scripts/project_math.py"


def run(script, *args, data=None):
    return subprocess.run([sys.executable, "-B", str(script), *args],
                          input=data, text=True, capture_output=True, check=True)


class Installation(unittest.TestCase):
    def test_categories_preview_without_writes(self):
        catalog = json.loads((ROOT / "work-skills.json").read_text(encoding="utf-8"))
        items = catalog["skills"]
        self.assertEqual(len({x["name"] for x in items}), 21)
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "skills"
            for category in {x["category"] for x in items}:
                expected = {x["name"] for x in items if x["category"] == category}
                preview = run(ROOT / category / "install.py", "--dry-run", "--dest", dest)
                names = {line.split()[1] for line in preview.stdout.splitlines()[1:]}
                self.assertEqual(names, expected)
            self.assertFalse(dest.exists())

    def test_offline_install_preserves_existing_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            args = (ROOT / "install_work.py", "--only", ASSISTANT, "--dest", temp)
            run(*args)
            skill = Path(temp) / ASSISTANT
            self.assertTrue((skill / "scripts/project_math.py").is_file())
            entry = skill / "SKILL.md"
            entry.write_text("local edits", encoding="utf-8")
            run(*args)
            self.assertEqual(entry.read_text(encoding="utf-8"), "local edits")
            self.assertEqual(list(Path(temp).iterdir()), [skill])


class ProjectMath(unittest.TestCase):
    def test_price_and_cash_are_separate(self):
        for quote, advance, margin, gap, meets in [
            (800000, 160000, "30.00", "370000.00", True),
            (736000, 147200, "23.91", "382800.00", False),
            (736000, 220800, "23.91", "309200.00", False),
        ]:
            case = {"quote": quote, "target_pct": 25,
                    "costs": {"材料": 410000, "安装": 120000, "售后": 30000},
                    "cash": [["预付", advance, 0], ["采购", 0, 410000], ["安装", 0, 120000],
                             ["验收", quote * 9 // 10 - advance, 0], ["售后", 0, 30000],
                             ["尾款", quote // 10, 0]]}
            result = json.loads(run(MATH, data=json.dumps(case)).stdout)
            self.assertEqual(result["minimum_quote"], "746666.67")
            self.assertEqual(result["target_met"], meets)
            self.assertEqual(result["margin_pct"], margin)
            self.assertEqual(result["cash"]["peak_gap"], gap)
            self.assertEqual(result["cash"]["end_balance"], result["contribution"])

    def test_unknown_timing_and_invalid_data(self):
        result = json.loads(run(MATH, data='{"quote": 8, "costs": {"parts": 9}}').stdout)
        self.assertIsNone(result["cash"])
        self.assertEqual(result["contribution"], "-1.00")
        for case in ['{"quote": 8, "costs": {"parts": 3, "parts": 4}}',
                     '{"quote": 0, "costs": {"parts": 4}}',
                     '{"quote": 8, "costs": {"parts": 4}, "target_pct": 100}']:
            with self.assertRaises(subprocess.CalledProcessError):
                run(MATH, data=case)


if __name__ == "__main__":
    unittest.main()
