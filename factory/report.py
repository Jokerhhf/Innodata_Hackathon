"""Stage 7: evidence report.   python -m factory.report tasks results/validation.json [tasks_run2]"""
import json, sys
from collections import Counter, defaultdict
from pathlib import Path

from .tasks import manifest_hash
from .validate import GATES


def table(rows, header):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    tasks_dir, res_path = Path(sys.argv[1]), Path(sys.argv[2])
    rerun = Path(sys.argv[3]) if len(sys.argv) > 3 else None
    res = json.loads(res_path.read_text(encoding="utf-8"))
    stats = json.loads((tasks_dir / "build_stats.json").read_text(encoding="utf-8"))
    real = [r for r in res if not r["negative_control"]]
    neg = [r for r in res if r["negative_control"]]
    acc = [r for r in real if r["accepted"]]

    L = ["# Task factory: results", ""]
    L += ["## Summary", "",
          f"- Candidate tasks (excluding negative controls): **{len(real)}**; accepted: **{len(acc)}**",
          f"- Negative controls rejected: **{sum(not r['accepted'] for r in neg)}/{len(neg)}**",
          f"- Existing-suite mutation score: **{stats['mutation_score']}** "
          f"({stats['killed']}/{stats['candidates']} mutants killed)", ""]

    L += ["## Gate pass rates (real candidates)", ""]
    L.append(table([(g, f"{sum(r['gates'][g] for r in real)}/{len(real)}") for g in GATES], ["Gate", "Passed"]))
    L.append("")
    rej = [r for r in real if not r["accepted"]]
    if rej:
        L += ["Real candidates rejected: " + ", ".join(
            f"`{r['id']}` ({', '.join(g for g in GATES if not r['gates'][g])})" for r in rej), ""]

    L += ["## Negative controls (flawed on purpose; the gates must catch them)", ""]
    L.append(table([(r["id"], r["expected_gate"],
                     ", ".join(g for g in GATES if not r["gates"][g]) or "none",
                     "rejected" if not r["accepted"] else "**MISSED**") for r in neg],
                   ["Task", "Planted flaw (gate)", "Gates that failed", "Outcome"]))
    L.append("")

    L += ["## Diversity of accepted tasks", ""]
    mods = sorted({r["module"] for r in acc})
    types = sorted({r["type"] for r in acc})
    cell = Counter((r["type"], r["module"]) for r in acc)
    L.append(table([(t, *[cell[(t, m)] for m in mods], sum(cell[(t, m)] for m in mods)) for t in types],
                   ["type \\ module", *mods, "total"]))
    L.append("")
    diff = Counter((r["type"], r["difficulty"]) for r in acc)
    L.append(table([(t, *[diff[(t, d)] for d in ("easy", "medium", "hard")]) for t in types],
                   ["type", "easy", "medium", "hard"]))
    L.append("")
    ops = Counter()
    for r in acc:
        m = json.loads((tasks_dir / r["id"] / "task.json").read_text(encoding="utf-8"))
        if m.get("mutation_operator"):
            ops[m["mutation_operator"]] += 1
    L += [f"Distinct bug-injection operators used: **{len(ops)}** ({', '.join(sorted(ops))})",
          f"Distinct functions targeted by bug-fix tasks: "
          f"**{len({json.loads((tasks_dir/r['id']/'task.json').read_text(encoding="utf-8")).get('function') for r in acc if r['type']=='bug_fix'})}**", ""]

    L += ["## Mutants the existing test suite failed to kill", ""]
    L += [f"- `{s}`" for s in stats["survivors"]] or ["- none"]
    L.append("")

    L += ["## Repeatability", "", f"- Run 1 manifest hash: `{manifest_hash(tasks_dir)}`"]
    if rerun:
        h2 = manifest_hash(rerun)
        L += [f"- Run 2 manifest hash: `{h2}`",
              f"- Identical: **{manifest_hash(tasks_dir) == h2}**"]
    L.append("")
    Path("results/REPORT.md").write_text("\n".join(L), encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
