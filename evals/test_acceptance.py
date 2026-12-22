"""Proofs of the acceptance checks, and the wiring that turns a failed one into a score of 0.

Every check is run against three deliveries built on the case's real scaffold: a correct one
(passes), a plausible wrong one (fails) and the untouched workspace (fails). The deliveries are
this repository's own code, so they run without the sandbox when bubblewrap is not available.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EVALS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EVALS_DIR))
sys.path.insert(0, str(EVALS_DIR / "acceptance"))

import verify  # noqa: E402
from solutions import SOLUTIONS, apply  # noqa: E402

CHECKED = sorted(p.stem for p in verify.ACCEPTANCE.glob("code-*") if p.suffix in (".mjs", ".py"))
SANDBOX = verify.has_bubblewrap()


def scaffold(case, root):
    script = EVALS_DIR / case / "scaffold.sh"
    subprocess.run(["bash", str(script)], cwd=root, check=True, capture_output=True, timeout=120)


def run_check(case, *stages):
    with tempfile.TemporaryDirectory(prefix="proof-") as tmp:
        root = Path(tmp)
        scaffold(case, root)
        for operations in stages:
            apply(root, operations)
        return verify.run_check(verify.check_for(case), root, SANDBOX)


class TestProofs(unittest.TestCase):
    def test_every_code_case_is_checked_or_declared(self):
        excluded = json.loads((verify.ACCEPTANCE / "excluded.json").read_text())
        declared = [case for group in excluded.values() for case in group]
        cases = sorted(p.name for p in EVALS_DIR.glob("code-*") if p.is_dir())
        self.assertEqual(sorted(CHECKED + declared), cases)

    def test_every_check_has_reference_deliveries(self):
        self.assertEqual(sorted(SOLUTIONS), CHECKED)

    def test_untouched_fixture_fails(self):
        for case in CHECKED:
            with self.subTest(case=case):
                passed, line = run_check(case)
                self.assertFalse(passed, line)

    def test_correct_delivery_passes(self):
        for case in CHECKED:
            with self.subTest(case=case):
                passed, line = run_check(case, SOLUTIONS[case]["correct"])
                self.assertTrue(passed, line)

    def test_plausible_wrong_delivery_fails(self):
        for case in CHECKED:
            with self.subTest(case=case):
                passed, line = run_check(case, SOLUTIONS[case]["correct"], SOLUTIONS[case]["wrong"])
                self.assertFalse(passed, line)
                self.assertTrue(line.startswith("FAIL:"), line)

    def test_delivered_code_cannot_pass_by_exiting(self):
        passed, line = run_check(
            "code-crm-reassign-owner",
            [("src/apps/api/container.js", None, "process.exit(0);\nexport function buildContainer() {}\n")],
        )
        self.assertFalse(passed, line)

    @unittest.skipUnless(SANDBOX, "bubblewrap is not usable on this host")
    def test_sandbox_hides_the_home_directory(self):
        probe = (
            'import { readdirSync } from "node:fs";\n'
            f'console.log(readdirSync("{Path.home()}").length > 1 ? "PASS" : "FAIL: hidden");\n'
        )
        with tempfile.TemporaryDirectory(prefix="proof-") as tmp:
            check = Path(tmp) / "probe.mjs"
            check.write_text(probe)
            workspace = Path(tmp) / "workspace"
            workspace.mkdir()
            passed, line = verify.run_check(check, workspace, True)
            self.assertFalse(passed, line)


class TestVerify(unittest.TestCase):
    """verify.py over a result shaped like `claude plugin eval --keep-temp --json`."""

    def kept(self, root, name, operations):
        kept = root / f"claude-eval-{name}"
        workspace = kept / "sealed" / "home" / "cwd"
        workspace.mkdir(parents=True)
        scaffold("code-webhook-plain", workspace)
        apply(workspace, operations)
        (kept / "out").mkdir()
        (kept / "sealed").chmod(0o000)
        kept.chmod(0o500)
        return kept

    def test_failed_check_scores_zero_whatever_the_other_graders_say(self):
        solution = SOLUTIONS["code-webhook-plain"]
        with tempfile.TemporaryDirectory(prefix="verify-") as tmp:
            root = Path(tmp)
            good = self.kept(root, "good", solution["correct"])
            bad = self.kept(root, "bad", solution["correct"] + solution["wrong"])
            grader = {"name": "named-error", "passed": True, "weight": 1.0, "scored": True}
            runs = [
                {"score": 1.0, "passed": True, "graders": [grader], "tracePath": str(kept / "out" / "trace.jsonl")}
                for kept in (good, bad)
            ]
            result = root / "result.json"
            result.write_text(json.dumps({"cases": [{"name": "code-webhook-plain", "arms": {"with": runs}}]}))
            flags = ["--clean"] + ([] if SANDBOX else ["--no-sandbox"])
            proc = subprocess.run([sys.executable, str(EVALS_DIR / "verify.py"), str(result), *flags],
                                  capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 0, proc.stdout + proc.stderr)
            verified = json.loads(result.read_text())["cases"][0]["arms"]["with"]
            self.assertEqual([run["score"] for run in verified], [1.0, 0.0])
            self.assertFalse(good.exists() or bad.exists(), "--clean keeps the directories")

            score = subprocess.run([sys.executable, str(EVALS_DIR / "score.py"), str(result)],
                                   capture_output=True, text=True, check=False)
            self.assertIn("code-webhook-plain                        0.50", score.stdout)

    def test_score_refuses_a_checked_case_that_was_not_verified(self):
        run = {"score": 1.0, "graders": [{"name": "named-error", "passed": True, "weight": 1.0}]}
        with tempfile.TemporaryDirectory(prefix="verify-") as tmp:
            result = Path(tmp) / "result.json"
            result.write_text(json.dumps({"cases": [{"name": "code-webhook-plain", "arms": {"with": [run]}}]}))
            score = subprocess.run([sys.executable, str(EVALS_DIR / "score.py"), str(result)],
                                   capture_output=True, text=True, check=False)
            self.assertEqual(score.returncode, 1, score.stdout)
            self.assertIn("NOT VERIFIED", score.stdout)

    def test_a_check_waits_for_the_prompt_that_fixes_its_entry_point(self):
        check = verify.check_for("code-greenfield-first-slice")
        self.assertEqual(verify.status("code-greenfield-first-slice", "Build it."), "pending")
        self.assertEqual(verify.status("code-greenfield-first-slice", f"Build it. {verify.required_prompt(check)}"), "active")


if __name__ == "__main__":
    unittest.main()
