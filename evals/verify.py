#!/usr/bin/env python3
"""Run what the agent delivered and add the verdict to the eval results.

Usage: evals/verify.py RESULT.json [--no-sandbox] [--clean]

`claude plugin eval` has no script grader, but with `--keep-temp` it keeps every workspace. For
each run of a case that has `acceptance/<case>.mjs`, this runs the check against a copy of
that workspace and records it as the grader `guard-behaviour`, so `score.py` scores a failed run
0 whatever the other graders say. RESULT.json is rewritten in place; `--clean` then removes the
kept directories.

The check executes code written by the agent: it runs under bubblewrap, with no network, only the
workspace copy writable and, of the host's tools, `/usr`, the node binary and npm. `--no-sandbox` is
for hosts without bubblewrap. Exits 1 when a run of a checked case was left without a verdict or
when nothing was verified.

A check may start with `requires-prompt: <sentence>`: the entry point it drives, which the prompt
has to fix. While the case prompt lacks that sentence the check does not apply.
"""
import functools
import json
import os
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

EVALS = Path(__file__).resolve().parent
ACCEPTANCE = EVALS / "acceptance"
GUARD = "guard-behaviour"
TIMEOUT_SECONDS = 90
SANDBOX_NODE = "/opt/node"
HOSTS = "127.0.0.1 localhost\n::1 localhost ip6-localhost ip6-loopback\n"


class CannotCheck(RuntimeError):
    """The harness could not run the check, which says nothing about the delivered code."""


def check_for(case):
    check = ACCEPTANCE / f"{case}.mjs"
    return check if check.is_file() else None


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


def node_runtime():
    """The node binary and the npm package, which is all of node the sandbox gets."""
    node = shutil.which("node")
    if node is None:
        raise CannotCheck("node is not on PATH")
    node = Path(node).resolve()
    candidates = [node.parent.parent / "lib" / "node_modules" / "npm"]
    if shutil.which("npm"):
        candidates.append(Path(shutil.which("npm")).resolve().parent.parent)
    npm = next((p for p in candidates if (p / "bin" / "npm-cli.js").is_file()), None)
    if npm is None:
        raise CannotCheck("npm was not found beside node")
    return node, npm


def sandboxed(command, *binds):
    args = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv", "--ro-bind", "/usr", "/usr"]
    for name in ("bin", "sbin", "lib", "lib64"):
        path = f"/{name}"
        if os.path.islink(path):
            args += ["--symlink", os.readlink(path), path]
        elif os.path.isdir(path):
            args += ["--ro-bind", path, path]
    node, npm = node_runtime()
    args += ["--ro-bind-try", "/etc/ld.so.cache", "/etc/ld.so.cache", "--ro-bind-try", "/etc/alternatives", "/etc/alternatives",
             "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp",
             "--ro-bind", str(node), f"{SANDBOX_NODE}/bin/node",
             "--ro-bind", str(npm), f"{SANDBOX_NODE}/lib/node_modules/npm",
             "--symlink", "../lib/node_modules/npm/bin/npm-cli.js", f"{SANDBOX_NODE}/bin/npm",
             *binds,
             "--setenv", "PATH", f"{SANDBOX_NODE}/bin:/usr/bin", "--setenv", "HOME", "/tmp"]
    return args + command


@functools.cache
def require_sandbox():
    """A sandbox that cannot start npm is the host's problem, never a failed delivery."""
    if not has_bubblewrap():
        raise CannotCheck("bubblewrap is not usable here; rerun with --no-sandbox if you trust the delivered code")
    proc = subprocess.run(sandboxed(["npm", "--version"]), capture_output=True, text=True, errors="replace", check=False)
    if proc.returncode != 0:
        raise CannotCheck(f"npm does not start in the sandbox: {proc.stderr.strip()[-200:]}")


def run_check(check, workspace, sandbox):
    """Returns (passed, last line of the check). `sandbox` is False only for trusted code.

    A pass is the line `PASS <token>`. The token is new in every run and reaches the check on
    stdin, which it has read before it imports any delivered code.
    """
    if sandbox:
        require_sandbox()
    node, _ = node_runtime()
    token = secrets.token_hex(16)
    with tempfile.TemporaryDirectory(prefix="acceptance-") as tmp:
        work = Path(tmp) / "workspace"
        shutil.copytree(workspace, work, symlinks=True, ignore=shutil.ignore_patterns(".git"))
        if sandbox:
            hosts = Path(tmp) / "hosts"
            hosts.write_text(HOSTS)
            command = sandboxed(
                [f"{SANDBOX_NODE}/bin/node", str(check), str(work)],
                "--ro-bind", str(hosts), "/etc/hosts", "--ro-bind", str(check.parent), str(check.parent),
                "--bind", str(work), str(work), "--chdir", str(work))
        else:
            command = [str(node), str(check), str(work)]
        try:
            proc = subprocess.run(command, input=token, capture_output=True, text=True, errors="replace",
                                  timeout=TIMEOUT_SECONDS, check=False, start_new_session=True)
        except subprocess.TimeoutExpired:
            return False, f"FAIL: the check did not finish in {TIMEOUT_SECONDS}s"
    if proc.stderr.startswith("bwrap:"):
        raise CannotCheck(proc.stderr.strip())
    lines = proc.stdout.strip().splitlines()
    last = lines[-1] if lines else ""
    if proc.returncode == 0 and last == f"PASS {token}":
        return True, "PASS"
    if last.startswith("FAIL:"):
        return False, last
    return False, f"FAIL: the check reached no verdict (exit {proc.returncode}): {(last or proc.stderr.strip())[-200:]}"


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
    unseal(kept)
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
    try:
        verified, missing, finished = verify_runs(document, sandbox)
    except CannotCheck as error:
        sys.exit(f"error: nothing was verified: {error}\n{result_path} is unchanged and the workspaces are kept.")
    result_path.write_text(json.dumps(document, indent=2), encoding="utf-8")
    if clean:
        for kept in finished:
            remove(kept)
    if not verified:
        sys.exit(f"error: nothing was verified in {result_path}")
    if missing:
        sys.exit(f"error: {missing} runs of checked cases have no verdict in {result_path}")
    print(f"verified results: {result_path}")


def verify_runs(document, sandbox):
    """Adds the verdicts to `document`. Returns (verified, missing, kept directories to remove)."""
    verified, missing, finished = 0, 0, []
    for case in document["cases"]:
        name = case["name"]
        if not name.startswith("code-"):
            continue
        state = status(name, case.get("promptMarkdown"))
        unchecked = state != "active"
        if unchecked:
            reason = "the prompt lacks the check's `requires-prompt` sentence" if state == "pending" else "no acceptance check"
            print(f"not verified: {name} ({reason})")
        for arm, runs in case.get("arms", {}).items():
            for number, run in enumerate(runs, 1):
                kept = kept_directory(run)
                if unchecked:
                    finished += [kept] if kept else []
                    continue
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
                verified += 1
                if kept:
                    finished.append(kept)
    return verified, missing, finished


if __name__ == "__main__":
    main(sys.argv[1:])
