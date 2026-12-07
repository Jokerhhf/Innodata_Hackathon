# Task Factory

Generates feature and bug-fix tasks from a small Python todo app, with requirements, a
reference patch and tests, then validates every task through automated gates.

    python run_all.py     # build -> validate (3x reruns) -> rebuild -> report
    cat results/REPORT.md

Requires Python 3.9+ and `patch` (included with Git for Windows; `run_all.py` finds it automatically). No third-party packages (stdlib `unittest`).

## How it works

```mermaid
flowchart LR
    A["Target repo<br/>todo app + 40 tests"] --> B["Bug-fix generator<br/>mutation engine"]
    A --> C["Feature generator<br/>specs, patches, tests"]
    B --> D["Task folders<br/>requirements, patch, tests"]
    C --> D
    D --> E{"Validator<br/>5 gates"}
    E -->|all pass| F["Accepted tasks"]
    E -->|any fail| G["Rejected tasks"]
    F --> H["Report<br/>gate rates, diversity,<br/>repeatability hash"]
    G --> H
```

## Validation gates

Every task must pass all five gates to be accepted.

```mermaid
flowchart LR
    S(["Candidate task"]) --> G1
    subgraph Gates["All five gates must pass"]
        direction LR
        G1["G1<br/>tests fail<br/>before the fix"] --> G2["G2<br/>suite passes<br/>after the patch"] --> G3["G3<br/>no regressions"] --> G4["G4<br/>identical over<br/>3 reruns"] --> G5["G5<br/>spec names every<br/>tested new function"]
    end
    G5 -->|all pass| A(["Accepted"])
    Gates -->|any gate fails| R(["Rejected"])
```

## How bug-fix tasks are made

The original code is the guaranteed-correct solution, so a bug-fix task needs no separately written answer.

```mermaid
flowchart LR
    O["Original code"] --> M["Inject one-line mutation<br/>18 operators, seeded"]
    M --> P{"Still valid Python?"}
    P -->|no| X1["Discard"]
    P -->|yes| T{"Do existing tests fail?"}
    T -->|no| X2["Discard: mutant survived"]
    T -->|yes| K["Keep as a task"]
    K --> Q["Starting point: mutated code<br/>Solution: revert to original<br/>Ticket: built from failing tests"]
```

## Run flow and repeatability

`run_all.py` builds the tasks twice with the same seed and compares a SHA-256 hash of every task.

```mermaid
flowchart LR
    B1["Build tasks<br/>seed 0"] --> V["Validate<br/>5 gates, 3 reruns each"]
    V --> B2["Rebuild into tasks_run2"]
    B2 --> H["Compare SHA-256<br/>manifest hashes"]
    H --> R["Write results/REPORT.md"]
```

## Code structure

```mermaid
flowchart TD
    run["run_all.py"] --> build["factory/build.py"]
    run --> validate["factory/validate.py"]
    run --> report["factory/report.py"]
    build --> mutate["mutate.py<br/>mutation operators"]
    build --> seed["seed_features.py<br/>feature specs"]
    build --> tasks["tasks.py<br/>patches, ids, packaging"]
    validate --> runner["runner.py<br/>workspace, patch, test run"]
    runner --> collect["_collect.py<br/>unittest results as JSON"]
    llm["llm.py<br/>optional live generation"] -.-> seed
```

## What a task looks like

```
tasks/bugfix-8d59567b/
  base/            starting code (with the bug)
  tests/           the test suite
  requirements.md  ticket-style description
  solution.patch   reference fix
  task.json        type, module, difficulty, metadata
```

## Pipeline files

| Stage | File | What it does |
|---|---|---|
| Target repo | `target_app/` | todo app (`manager.py`, `formatting.py`) + 40 tests |
| Bug-fix tasks | `factory/mutate.py`, `build.py` | 18 line-level mutation operators; mutant = broken base, original = reference solution; undetected mutants are discarded; max one bug per function |
| Feature tasks | `factory/seed_features.py` | spec + search/replace edits + tests. Stand-in for recorded LLM output; `llm.py` shows live, cached generation (untested here) |
| Validation | `factory/validate.py` | the five gates above |
| Evidence | `factory/report.py` | gate rates, negative controls, diversity tables, repeatability hash |

## Results

| Measure | Result |
|---|---|
| Real tasks accepted | 15 of 15 (10 bug fixes, 5 features) |
| Planted-flaw tasks rejected | 3 of 3 |
| Mutants caught by the existing tests | 27 of 28 |
| Rebuild with same seed | identical hash on Linux and Windows |

The three planted flaws are tasks whose tests already pass, whose spec never names the tested method, and whose tests use unseeded randomness. Each was rejected by the intended gate.

## Known limitations

- Feature specs are hand-authored seeds, not live LLM output; the pipeline around them is real.
- Tests are `unittest`, not pytest (pytest could not be installed offline); swap `_collect.py`.
- Mutation operators are regex-based; some mutants are equivalent (e.g. error-message text).
- Single repo, single language; no independent-solver check; difficulty is a heuristic.
- The flakiness gate uses 3 reruns, so rare flakes can slip through.
