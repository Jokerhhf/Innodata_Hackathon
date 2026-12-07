"""Stage 6: validation gates.   python -m factory.validate tasks --reps 3"""
import argparse, ast, json, re
from pathlib import Path

from .runner import make_workspace, apply_patch, run_tests, cleanup, statuses
from .tasks import load_task, read_package

GATES = ["G1_baseline_fails", "G2_solution_passes", "G3_no_regressions",
         "G4_deterministic", "G5_spec_alignment"]


def _defs(files):
    names = set()
    for text in files.values():
        for n in ast.walk(ast.parse(text)):
            if isinstance(n, (ast.FunctionDef, ast.ClassDef)):
                names.add(n.name)
    return names


def _used(tests):
    names = set()
    for text in tests.values():
        for n in ast.walk(ast.parse(text)):
            if isinstance(n, ast.Attribute):
                names.add(n.attr)
            elif isinstance(n, ast.Name):
                names.add(n.id)
    return names


def run_n(base, tests, patch, reps):
    runs = []
    for _ in range(reps):
        ws = make_workspace(base, tests)
        try:
            if patch:
                apply_patch(ws, patch)
            runs.append(run_tests(ws))
            pkg = read_package(ws)
        finally:
            cleanup(ws)
    return runs, pkg


def validate(task_dir, reps=3):
    meta, base, tests, patch, req = load_task(task_dir)
    base_runs, _ = run_n(base, tests, None, reps)
    sol_runs, sol_pkg = run_n(base, tests, patch, reps)
    b, s = statuses(base_runs[0]), statuses(sol_runs[0])
    f2p = sorted(t for t in s if s[t] == "passed" and b.get(t) != "passed")
    p2p = sorted(t for t in b if b[t] == "passed")

    # G5: every public symbol the solution introduces and the tests use must appear in the spec,
    # and every declared interface must be named in the spec.
    new_public = {n for n in _defs(sol_pkg) - _defs(base) if not n.startswith("_")}
    used_new = new_public & _used({k: v for k, v in tests.items() if k not in
                                   {"test_manager.py", "test_formatting.py"}})
    missing = sorted(n for n in used_new | set(meta.get("interfaces", []))
                     if not re.search(rf"\b{re.escape(n)}\b", req))

    gates = {
        "G1_baseline_fails": len(f2p) > 0,
        "G2_solution_passes": bool(s) and all(v == "passed" for v in s.values()),
        "G3_no_regressions": all(s.get(t) == "passed" for t in p2p),
        "G4_deterministic": all(statuses(r) == b for r in base_runs) and all(statuses(r) == s for r in sol_runs),
        "G5_spec_alignment": not missing,
    }
    return {"id": meta["id"], "type": meta["type"], "module": meta["module"],
            "difficulty": meta["difficulty"], "negative_control": meta["negative_control"],
            "expected_gate": meta["expected_gate"], "gates": gates,
            "accepted": all(gates.values()), "fail_to_pass": len(f2p), "pass_to_pass": len(p2p),
            "spec_missing": missing}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tasks")
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    results = [validate(d, a.reps) for d in sorted(Path(a.tasks).iterdir()) if (d / "task.json").exists()]
    for r in results:
        flags = " ".join("PASS" if r["gates"][g] else "FAIL" for g in GATES)
        print(f"{r['id']:<22} {flags}  -> {'ACCEPT' if r['accepted'] else 'REJECT'}")
    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(results, indent=2, sort_keys=True), encoding="utf-8")


if __name__ == "__main__":
    main()
