"""Stage 1-5: build tasks from the target repo.   python -m factory.build --seed 0 --out tasks"""
import argparse, json, shutil
from pathlib import Path

from .mutate import candidates, shuffled
from .runner import make_workspace, run_tests, cleanup, statuses
from .seed_features import FEATURES
from .tasks import (unified_patch, lines_changed, make_id, read_package, read_tests,
                    write_task)


def difficulty_from_lines(n):
    return "easy" if n <= 8 else "medium" if n <= 20 else "hard"


def build_features(out, base, tests):
    made = []
    for spec in FEATURES:
        new = dict(base)
        for e in spec["edits"]:
            assert new[e["file"]].count(e["old"]) == 1, f"edit not unique in {spec['slug']}"
            new[e["file"]] = new[e["file"]].replace(e["old"], e["new"])
        patch = unified_patch(base, new)
        n = lines_changed(patch)
        meta = {
            "id": make_id("feature", patch, spec["requirements"]), "type": "feature",
            "slug": spec["slug"], "title": spec["title"], "module": spec["module"],
            "interfaces": spec["interfaces"], "lines_changed": n,
            "difficulty": difficulty_from_lines(n),
            "negative_control": bool(spec.get("negative_control")),
            "expected_gate": spec.get("expected_gate"),
        }
        write_task(out, meta, base, {**tests, **spec["tests"]}, patch, spec["requirements"])
        made.append(meta["id"])
    return made


def bug_requirements(cand, failing):
    lines = [f"# Bug: incorrect behaviour in `{cand['function']}`", "",
             "## Report",
             f"After a recent change, `{cand['function']}` in `{cand['file']}` no longer behaves "
             f"correctly. The existing test suite now reports {len(failing)} failing test(s):", ""]
    for tid, msg in sorted(failing.items())[:6]:
        lines.append(f"- `{tid}`" + (f" ({msg})" if msg else ""))
    lines += ["", "## Task", "Find and fix the defect so the whole test suite passes. "
              "Do not modify the tests.", ""]
    return "\n".join(lines)


def build_bugs(out, base, tests, seed, max_bugs):
    stats = {"candidates": 0, "killed": 0, "survived": 0, "survivors": []}
    killed = []
    for cand in shuffled(candidates(base), seed):
        stats["candidates"] += 1
        mutant = dict(base)
        mutant[cand["file"]] = cand["text"]
        ws = make_workspace(mutant, tests)
        try:
            res = run_tests(ws)
        finally:
            cleanup(ws)
        failing = {k: v[1] for k, v in res.items() if v[0] != "passed"}
        if failing:
            stats["killed"] += 1
            killed.append((cand, mutant, failing))
        else:
            stats["survived"] += 1
            stats["survivors"].append(f"{cand['file']}:{cand['line']} {cand['op']} in {cand['function']}")
    stats["mutation_score"] = round(stats["killed"] / max(1, stats["candidates"]), 3)

    used, made = set(), []
    for cand, mutant, failing in killed:             # diversity: one bug per function
        key = (cand["file"], cand["function"])
        if key in used or len(made) >= max_bugs:
            continue
        used.add(key)
        patch = unified_patch(mutant, base)          # solution = revert to original
        req = bug_requirements(cand, failing)
        n_fail = len(failing)
        meta = {
            "id": make_id("bugfix", patch, req), "type": "bug_fix", "slug": f"{cand['function']}_{cand['op']}",
            "title": f"Fix {cand['function']}", "module": cand["file"], "function": cand["function"],
            "mutation_operator": cand["op"], "failing_tests": n_fail,
            "lines_changed": lines_changed(patch),
            # fewer failing tests => harder to localise the defect
            "difficulty": "easy" if n_fail >= 3 else "medium" if n_fail == 2 else "hard",
            "negative_control": False, "expected_gate": None, "interfaces": [cand["function"]],
        }
        write_task(out, meta, mutant, tests, patch, req)
        made.append(meta["id"])
    return made, stats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--max-bugs", type=int, default=10)
    ap.add_argument("--app", default="target_app")
    ap.add_argument("--out", default="tasks")
    a = ap.parse_args()
    out = Path(a.out)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    base, tests = read_package(a.app), read_tests(a.app)
    feats = build_features(out, base, tests)
    bugs, stats = build_bugs(out, base, tests, a.seed, a.max_bugs)
    stats["seed"] = a.seed
    (out / "build_stats.json").write_text(json.dumps(stats, indent=2, sort_keys=True), encoding="utf-8")
    print(f"built {len(feats)} feature + {len(bugs)} bug-fix tasks -> {out}  "
          f"(mutation score of existing suite: {stats['mutation_score']})")


if __name__ == "__main__":
    main()
