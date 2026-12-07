"""Cross-platform replacement for run_all.sh (no bash needed).   python run_all.py [--seed 0]"""
import argparse, os, shutil, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--seed", type=int, default=0)
seed = str(ap.parse_args().seed)

os.chdir(Path(__file__).resolve().parent)
if not shutil.which("patch"):                      # Git for Windows ships patch in usr\bin
    for d in (r"C:\Program Files\Git\usr\bin", r"C:\Program Files (x86)\Git\usr\bin"):
        if Path(d, "patch.exe").exists():
            os.environ["PATH"] += os.pathsep + d
            break
    else:
        sys.exit("`patch` not found. Install Git for Windows (includes patch) and retry.")


def step(*args):
    subprocess.run([sys.executable, "-m", *args], check=True)


step("factory.build", "--seed", seed, "--out", "tasks")
step("factory.validate", "tasks", "--reps", "3", "--json", "results/validation.json")
step("factory.build", "--seed", seed, "--out", "tasks_run2")
step("factory.report", "tasks", "results/validation.json", "tasks_run2")
