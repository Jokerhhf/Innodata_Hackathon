# Task Factory (Easiest-tier prototype)

Generates feature and bug-fix tasks from a small Python todo app, with requirements, a
reference patch and tests, then validates every task through automated gates.

    ./run_all.sh          # build -> validate (3x reruns) -> rebuild -> report
    cat results/REPORT.md

Requires Python 3.9+ and `patch`. No third-party packages (stdlib `unittest`).

## Pipeline
| Stage | File | What it does |
|---|---|---|
| Target repo | `target_app/` | todo app (`manager.py`, `formatting.py`) + 40 tests |
| Bug-fix tasks | `factory/mutate.py`, `build.py` | 18 line-level mutation operators; mutant = broken base, original = reference solution; mutants the suite can't detect are discarded; max one bug per function |
| Feature tasks | `factory/seed_features.py` | spec + search/replace edits + tests. Stand-in for recorded LLM output; `llm.py` shows live, cached generation (untested here) |
| Validation | `factory/validate.py` | G1 baseline fails, G2 solution passes, G3 no regressions, G4 identical results over 3 reruns, G5 spec/test alignment |
| Evidence | `factory/report.py` | gate rates, negative controls, diversity tables, repeatability hash |

## Gates
- **G1** at least one test fails on the base repo
- **G2** whole suite passes with the reference patch applied
- **G3** every test that passed on base still passes
- **G4** base and solution outcomes identical across 3 independent runs (flakiness)
- **G5** every new public name the solution adds and the tests use is named in the requirements

## Known limitations (be upfront about these)
- Feature specs are hand-authored seeds, not live LLM output; the pipeline around them is real.
- Tests are `unittest`, not pytest (pytest could not be installed offline); swap `_collect.py`.
- Mutation operators are regex-based; some mutants are equivalent (e.g. error-message text).
- Single repo, single language; no independent-solver check; difficulty is a heuristic.
- G4 detects flakiness probabilistically (3 reruns), so rare flakes can slip through.
