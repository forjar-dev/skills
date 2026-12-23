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
from unittest import mock

EVALS_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EVALS_DIR))
sys.path.insert(0, str(EVALS_DIR / "acceptance"))

import verify  # noqa: E402
from solutions import SOLUTIONS, apply  # noqa: E402

CHECKED = sorted(p.stem for p in verify.ACCEPTANCE.glob("code-*.mjs"))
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

    def test_delivered_code_cannot_pass_by_exiting_or_by_printing_a_verdict(self):
        for name, top in (("exit", "process.exit(0);"), ("print", 'console.log("PASS");process.exit(0);')):
            with self.subTest(name):
                passed, line = run_check(
                    "code-crm-reassign-owner",
                    [("src/apps/api/container.js", None, f"{top}\nexport function buildContainer() {{}}\n")],
                )
                self.assertFalse(passed, line)
                self.assertTrue(line.startswith("FAIL:"), line)

    def test_the_app_is_started_as_the_prompt_says_with_npm_start(self):
        case = "code-greenfield-first-slice"
        listen = "}).listen(Number(process.env.PORT ?? 3000));"
        start = '"start": "node server.js",'
        variants = {
            "listens on localhost": [("server.js", listen, '}).listen(Number(process.env.PORT ?? 3000), "localhost");')],
            "listens on ::1": [("server.js", listen, '}).listen(Number(process.env.PORT ?? 3000), "::1");')],
            "builds in prestart": [("package.json", start,
                                    '"prestart": "mkdir -p dist && cp server.js dist/server.mjs",\n'
                                    '    "start": "node dist/server.mjs",')],
            "starts a local binary": [
                ("package.json", start, '"start": "serve",'),
                ("node_modules/.bin/serve", None, "#!/bin/sh\nexec node server.js\n"),
            ],
        }
        for name, changes in variants.items():
            with self.subTest(name), tempfile.TemporaryDirectory(prefix="proof-") as tmp:
                root = Path(tmp)
                scaffold(case, root)
                apply(root, SOLUTIONS[case]["correct"] + changes)
                binary = root / "node_modules" / ".bin" / "serve"
                if binary.exists():
                    binary.chmod(0o755)
                passed, line = verify.run_check(verify.check_for(case), root, SANDBOX)
                self.assertTrue(passed, line)

    @unittest.skipUnless(SANDBOX, "bubblewrap is not usable on this host")
    def test_sandbox_hides_the_home_directory(self):
        # The probe's folder is mounted like the acceptance folder, so it does run inside.
        probe = (
            'import { readdirSync } from "node:fs";\n'
            'let seen = [];\n'
            f'try {{ seen = readdirSync("{Path.home()}"); }} catch {{}}\n'
            'console.log(seen.length > 1 ? "FAIL: the home directory is visible" : "FAIL: hidden");\n'
        )
        with tempfile.TemporaryDirectory(prefix="proof-") as tmp:
            check = Path(tmp) / "probe.mjs"
            check.write_text(probe)
            workspace = Path(tmp) / "workspace"
            workspace.mkdir()
            passed, line = verify.run_check(check, workspace, True)
            self.assertEqual((passed, line), (False, "FAIL: hidden"))

    def test_sandbox_mounts_nothing_beside_node_and_npm(self):
        runtime = (Path("/opt-host/tool/bin/node"), Path("/opt-host/tool/lib/node_modules/npm"))
        with mock.patch.object(verify, "node_runtime", return_value=runtime):
            command = verify.sandboxed(["node"])
        mounted = [command[i + 1] for i, flag in enumerate(command) if flag in ("--ro-bind", "--bind")]
        self.assertEqual([p for p in mounted if p.startswith("/opt-host")], [str(p) for p in runtime])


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

    def verify_result(self, root, cases):
        result = root / "result.json"
        result.write_text(json.dumps({"cases": cases}))
        flags = ["--clean"] + ([] if SANDBOX else ["--no-sandbox"])
        return subprocess.run([sys.executable, str(EVALS_DIR / "verify.py"), str(result), *flags],
                              capture_output=True, text=True, check=False)

    def test_clean_removes_the_workspace_of_an_unchecked_case_too(self):
        with tempfile.TemporaryDirectory(prefix="verify-") as tmp:
            root = Path(tmp)
            kept = self.kept(root, "unchecked", [])
            run = {"graders": [], "tracePath": str(kept / "out" / "trace.jsonl")}
            proc = self.verify_result(root, [{"name": "code-without-a-check", "arms": {"with": [run]}}])
            self.assertFalse(kept.exists())
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("nothing was verified", proc.stderr)
            self.assertNotIn("verified results", proc.stdout)

    def test_a_host_that_cannot_check_says_so_without_a_traceback(self):
        with tempfile.TemporaryDirectory(prefix="verify-") as tmp:
            root = Path(tmp)
            kept = self.kept(root, "good", SOLUTIONS["code-webhook-plain"]["correct"])
            run = {"graders": [], "tracePath": str(kept / "out" / "trace.jsonl")}
            result = root / "result.json"
            result.write_text(json.dumps({"cases": [{"name": "code-webhook-plain", "arms": {"with": [run]}}]}))
            proc = subprocess.run([sys.executable, str(EVALS_DIR / "verify.py"), str(result), "--clean"],
                                  env={"PATH": str(root)}, capture_output=True, text=True, check=False)
            self.assertEqual(proc.returncode, 1, proc.stdout)
            self.assertIn("error: nothing was verified:", proc.stderr)
            self.assertNotIn("Traceback", proc.stderr)
            self.assertNotIn("verified results", proc.stdout)
            self.assertTrue(kept.exists(), "a paid run is kept to be verified later")
            kept.chmod(0o700)
            (kept / "sealed").chmod(0o700)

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
