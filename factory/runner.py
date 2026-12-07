"""Workspace creation, patching and test execution."""
import json, os, shutil, subprocess, sys, tempfile
from pathlib import Path

COLLECT = str(Path(__file__).with_name("_collect.py"))


def make_workspace(base_files, tests_files):
    """base_files: {'todo/x.py': text}; tests_files: {'test_x.py': text} -> temp dir path."""
    ws = Path(tempfile.mkdtemp(prefix="tf_ws_"))
    for rel, text in base_files.items():
        p = ws / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(text.encode())
    (ws / "tests").mkdir(exist_ok=True)
    (ws / "tests" / "__init__.py").write_bytes(b"")
    for name, text in tests_files.items():
        (ws / "tests" / name).write_bytes(text.encode())
    return ws


def apply_patch(ws, patch_text):
    r = subprocess.run(["patch", "-p1", "--silent", "--no-backup-if-mismatch"],
                       input=patch_text.encode(), cwd=ws, capture_output=True)
    if r.returncode != 0:
        raise RuntimeError(f"patch failed: {r.stdout.decode(errors="replace")}{r.stderr.decode(errors="replace")}")


def run_tests(ws, timeout=120):
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONDONTWRITEBYTECODE="1")
    r = subprocess.run([sys.executable, COLLECT], cwd=ws, env=env,
                       capture_output=True, text=True, timeout=timeout)
    if r.returncode != 0 or not r.stdout.strip():
        raise RuntimeError(f"test run crashed: {r.stderr[-500:]}")
    return {k: tuple(v) for k, v in json.loads(r.stdout.strip().splitlines()[-1]).items()}


def cleanup(ws):
    shutil.rmtree(ws, ignore_errors=True)


def statuses(result):
    return {k: v[0] for k, v in result.items()}
