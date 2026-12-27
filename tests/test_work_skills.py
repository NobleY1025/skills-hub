"""Offline checks. Run python3 -B -m unittest discover -s tests from the repository root."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1] / "skills"
ASSISTANT = "business-decision-assistant"
PROJECT_PPT = "business-project-ppt"
STOCK_FUND = "cn-stock-fund-brief"
MATH = ROOT / "personal-custom" / ASSISTANT / "scripts/project_math.py"


def run(script, *args, data=None):
    return subprocess.run([sys.executable, "-B", str(script), *args],
                          input=data, text=True, capture_output=True, check=True)


class Installation(unittest.TestCase):
    def test_categories_preview_without_writes(self):
        catalog = json.loads((ROOT / "work-skills.json").read_text(encoding="utf-8"))
        items = catalog["skills"]
        self.assertEqual(len({x["name"] for x in items}), 23)
        self.assertEqual(len(items), 23)
        self.assertCountEqual([x["name"] for x in items if x["category"] == "personal-custom"],
                              [ASSISTANT, PROJECT_PPT, STOCK_FUND])
        with tempfile.TemporaryDirectory() as temp:
            dest = Path(temp) / "skills"
            full = run(ROOT / "install_work.py", "--dry-run", "--dest", dest)
            self.assertCountEqual([line.split()[1] for line in full.stdout.splitlines()[1:]],
                                  [x["name"] for x in items])
            for category in {x["category"] for x in items}:
                expected = {x["name"] for x in items if x["category"] == category}
                preview = run(ROOT / category / "install.py", "--dry-run", "--dest", dest)
                names = {line.split()[1] for line in preview.stdout.splitlines()[1:]}
                self.assertEqual(names, expected)
            self.assertFalse(dest.exists())

    def test_old_explicit_selection_after_move(self):
        with tempfile.TemporaryDirectory() as temp:
            preview = run(ROOT / "business-thinking/install.py", "--dry-run", "--dest", temp,
                          "--only", ASSISTANT, "business-model")
            self.assertCountEqual([line.split()[1] for line in preview.stdout.splitlines()[1:]],
                                  [ASSISTANT, "business-model"])

    def test_offline_install_preserves_existing_skill(self):
        with tempfile.TemporaryDirectory() as temp:
            run(ROOT / "personal-custom/install.py", "--dest", temp)
            skill = Path(temp) / ASSISTANT
            self.assertTrue((skill / "scripts/project_math.py").is_file())
            entry = skill / "SKILL.md"
            entry.write_text("local edits", encoding="utf-8")
            run(ROOT / "install_work.py", "--only", ASSISTANT, "--dest", temp)
            self.assertEqual(entry.read_text(encoding="utf-8"), "local edits")
            self.assertCountEqual(list(Path(temp).iterdir()), [skill, Path(temp) / PROJECT_PPT, Path(temp) / STOCK_FUND])

    def test_stock_fund_only_and_free_default(self):
        with tempfile.TemporaryDirectory() as temp:
            run(ROOT / "personal-custom/install.py", "--only", STOCK_FUND, "--dest", temp)
            skill = Path(temp) / STOCK_FUND
            self.assertEqual(list(Path(temp).iterdir()), [skill])
            files = {"SKILL.md", "agents/openai.yaml", "scripts/check.py",
                     "scripts/miaoxiang.py", "scripts/public.py", "scripts/show.swift",
                     "references/decision.md", "references/eastmoney.md",
                     "references/evidence.md", "references/review.md"}
            self.assertEqual({p.relative_to(skill).as_posix()
                              for p in skill.rglob("*") if p.is_file()}, files)
            case = {"entry": 10, "exit": 10.03, "quantity": 400, "fixed_costs": [5, 5, 2, 4]}
            result = run(skill / "scripts/check.py", data=json.dumps(case))
            self.assertEqual(json.loads(result.stdout)["net"], "-4.0000")
            with self.assertRaises(subprocess.CalledProcessError) as blocked:
                run(skill / "scripts/miaoxiang.py", "query", "fund", data="模拟基金净值")
            self.assertEqual(json.loads(blocked.exception.stdout)["reason"],
                             "points_disabled_use_public")

    def test_project_ppt_selective_install_and_local_edits(self):
        with tempfile.TemporaryDirectory() as temp:
            run(ROOT / "personal-custom/install.py", "--only", PROJECT_PPT, "--dest", temp)
            skill = Path(temp) / PROJECT_PPT
            self.assertEqual(list(Path(temp).iterdir()), [skill])
            for path in ("SKILL.md", "agents/openai.yaml", "references/layouts.md", "references/prompts.md"):
                source = ROOT / "personal-custom" / PROJECT_PPT / path
                self.assertEqual((skill / path).read_bytes(), source.read_bytes())
            prompts = skill / "references/prompts.md"
            prompts.write_text("local edits", encoding="utf-8")
            run(ROOT / "install_work.py", "--only", PROJECT_PPT, "--dest", temp)
            self.assertEqual(prompts.read_text(encoding="utf-8"), "local edits")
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
