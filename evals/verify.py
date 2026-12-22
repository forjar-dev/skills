#!/usr/bin/env python3
"""Run what the agent delivered and add the verdict to the eval results.

Usage: evals/verify.py RESULT.json [--no-sandbox] [--clean]

`claude plugin eval` has no script grader, but with `--keep-temp` it keeps every workspace. For
each run of a case that has `acceptance/<case>.{mjs,py}`, this runs the check against a copy of
that workspace and records it as the grader `guard-behaviour`, so `score.py` scores a failed run
0 whatever the other graders say. RESULT.json is rewritten in place; `--clean` then removes the
kept directories.

The check executes code written by the agent: it runs under bubblewrap, with no network and only
the workspace copy writable. `--no-sandbox` is for hosts without bubblewrap.

A check may start with `requires-prompt: <sentence>`: the entry point it drives, which the prompt
has to fix. While the case prompt lacks that sentence the check does not apply.
"""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVALS = Path(__file__).resolve().parent
ACCEPTANCE = EVALS / "acceptance"
GUARD = "guard-behaviour"
TIMEOUT_SECONDS = 90


class CannotCheck(RuntimeError):
    """The harness could not run the check, which says nothing about the delivered code."""


def check_for(case):
    return next((p for p in (ACCEPTANCE / f"{case}.mjs", ACCEPTANCE / f"{case}.py") if p.is_file()), None)


def case_text(case):
    for name in ("case.yaml", "prompt.md"):
        path = EVALS / case / name
        if path.is_file():
            return path.read_text(encoding="utf-8")
    return ""


def required_prompt(check):
    match = re.search(r"^(?://|#) requires-prompt: (.+)$", check.read_text(encoding="utf-8"), re.M)
    return match.group(1).strip() if match else None


def status(case, prompt=None):
    """'active', 'pending' (the prompt does not fix the entry point yet) or 'none'."""
    check = check_for(case)
    if check is None:
        return "none"
    needed = required_prompt(check)
    return "active" if needed is None or needed in (prompt or case_text(case)) else "pending"


def has_bubblewrap():
    bwrap = shutil.which("bwrap")
    if bwrap is None:
        return False
    return subprocess.run([bwrap, "--unshare-all", "--ro-bind", "/", "/", "true"], capture_output=True, check=False).returncode == 0


def sandboxed(command, work, interpreter_prefix):
    args = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--ro-bind", "/usr", "/usr"]
    for name in ("bin", "sbin", "lib", "lib64"):
        path = f"/{name}"
        if os.path.islink(path):
            args += ["--symlink", os.readlink(path), path]
        elif os.path.isdir(path):
            args += ["--ro-bind", path, path]
    args += ["--ro-bind-try", "/etc/ld.so.cache", "/etc/ld.so.cache", "--ro-bind-try", "/etc/alternatives", "/etc/alternatives",
             "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
             "--ro-bind", str(interpreter_prefix), str(interpreter_prefix), "--ro-bind", str(ACCEPTANCE), str(ACCEPTANCE),
             "--bind", str(work), str(work), "--chdir", str(work),
             "--setenv", "PATH", f"{interpreter_prefix}/bin:/usr/bin", "--setenv", "HOME", "/tmp"]
    return args + command


def run_check(check, workspace, sandbox):
    """Returns (passed, last line of the check). `sandbox` is False only for trusted code."""
    if sandbox and not has_bubblewrap():
        raise CannotCheck("bubblewrap is not usable here; rerun with --no-sandbox if you trust the delivered code")
    if check.suffix == ".py":
        prefix = Path(sys.base_prefix).resolve()
        interpreter = [str(Path(sys.executable).resolve()), "-I"]
    else:
        node = shutil.which("node")
        if node is None:
            raise CannotCheck("node is not on PATH")
        prefix = Path(node).resolve().parent.parent
        interpreter = [str(Path(node).resolve())]
    with tempfile.TemporaryDirectory(prefix="acceptance-") as tmp:
        work = Path(tmp) / "workspace"
        shutil.copytree(workspace, work, symlinks=True, ignore=shutil.ignore_patterns(".git"))
        command = interpreter + [str(check), str(work)]
        if sandbox:
            command = sandboxed(command, work, prefix)
        try:
            proc = subprocess.run(command, capture_output=True, text=True, errors="replace",
                                  timeout=TIMEOUT_SECONDS, check=False, start_new_session=True)
        except subprocess.TimeoutExpired:
            return False, f"FAIL: the check did not finish in {TIMEOUT_SECONDS}s"
    if proc.stderr.startswith("bwrap:"):
        raise CannotCheck(proc.stderr.strip())
    lines = proc.stdout.strip().splitlines()
    last = lines[-1] if lines else f"FAIL: exit {proc.returncode}: {proc.stderr.strip()[-200:]}"
    return proc.returncode == 0 and last == "PASS", last


def guard(passed, explanation):
    return {"name": GUARD, "passed": passed, "weight": 1.0, "explanation": explanation, "withOnly": False, "scored": True}


def apply_guard(run, result):
    run["graders"] = [g for g in run.get("graders", []) if g["name"] != GUARD] + [result]
    if not result["passed"]:
        run["score"], run["passed"] = 0.0, False


def kept_directory(run):
    """The directory `--keep-temp` left behind: the run's trace is at <kept>/out/trace.jsonl."""
    trace = run.get("tracePath")
    kept = Path(trace).parent.parent if trace else None
    return kept if kept and kept.name.startswith("claude-eval-") and kept.is_dir() else None


def unseal(kept):
    for directory in (kept, kept / "sealed"):
        if directory.is_dir():
            directory.chmod(0o700)
    return next((p for p in (kept / "sealed" / "home" / "cwd", kept / "home" / "cwd") if p.is_dir()), None)


def remove(kept):
    for root, dirs, _ in os.walk(kept):
        for name in dirs:
            path = Path(root) / name
            if not path.is_symlink():
                path.chmod(0o700)
    shutil.rmtree(kept)


def main(argv):
    sandbox = "--no-sandbox" not in argv
    clean = "--clean" in argv
    paths = [a for a in argv if not a.startswith("--")]
    if len(paths) != 1:
        sys.exit(__doc__)
    result_path = Path(paths[0])
    document = json.loads(result_path.read_text(encoding="utf-8"))
    missing, finished = 0, []
    for case in document["cases"]:
        name = case["name"]
        if not name.startswith("code-"):
            continue
        state = status(name, case.get("promptMarkdown"))
        if state != "active":
            reason = "the prompt lacks the check's `requires-prompt` sentence" if state == "pending" else "no acceptance check"
            print(f"not verified: {name} ({reason})")
            continue
        for arm, runs in case.get("arms", {}).items():
            for number, run in enumerate(runs, 1):
                kept = kept_directory(run)
                workspace = unseal(kept) if kept else None
                if workspace is not None:
                    passed, line = run_check(check_for(name), workspace, sandbox)
                elif run.get("error"):
                    passed, line = False, f"FAIL: the run ended with an error: {run['error']}"
                else:
                    print(f"not verified: {name} {arm} #{number} (workspace not kept: run with --keep-temp)")
                    missing += 1
                    continue
                apply_guard(run, guard(passed, line))
                print(f"{name} {arm} #{number}: {line}")
                if kept:
                    finished.append(kept)
    result_path.write_text(json.dumps(document, indent=2), encoding="utf-8")
    if clean:
        for kept in finished:
            remove(kept)
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main(sys.argv[1:])
