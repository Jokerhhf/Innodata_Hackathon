# Task factory: results

## Summary

- Candidate tasks (excluding negative controls): **15**; accepted: **15**
- Negative controls rejected: **3/3**
- Existing-suite mutation score: **0.964** (27/28 mutants killed)

## Gate pass rates (real candidates)

| Gate | Passed |
|---|---|
| G1_baseline_fails | 15/15 |
| G2_solution_passes | 15/15 |
| G3_no_regressions | 15/15 |
| G4_deterministic | 15/15 |
| G5_spec_alignment | 15/15 |

## Negative controls (flawed on purpose; the gates must catch them)

| Task | Planted flaw (gate) | Gates that failed | Outcome |
|---|---|---|---|
| feature-883e671b | G4_deterministic | G2_solution_passes, G3_no_regressions, G4_deterministic | rejected |
| feature-9d978f26 | G1_baseline_fails | G1_baseline_fails | rejected |
| feature-c469c11c | G5_spec_alignment | G5_spec_alignment | rejected |

## Diversity of accepted tasks

| type \ module | todo/formatting.py | todo/manager.py | total |
|---|---|---|---|
| bug_fix | 2 | 8 | 10 |
| feature | 1 | 4 | 5 |

| type | easy | medium | hard |
|---|---|---|---|
| bug_fix | 8 | 0 | 2 |
| feature | 3 | 2 | 0 |

Distinct bug-injection operators used: **8** (drop_negation, drop_not, false_to_true, incr_by_two, is_not_none, minus_to_plus, round_digits, true_to_false)
Distinct functions targeted by bug-fix tasks: **10**

## Mutants the existing test suite failed to kill

- `todo/manager.py:31 drop_not in add`

## Repeatability

- Run 1 manifest hash: `bf00b39c714a53a8aac431fa90acfaa7c54c867b4dbdd6fe50788f24bc120f0f`
- Run 2 manifest hash: `bf00b39c714a53a8aac431fa90acfaa7c54c867b4dbdd6fe50788f24bc120f0f`
- Identical: **True**
