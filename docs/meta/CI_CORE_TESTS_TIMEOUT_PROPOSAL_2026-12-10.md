# CI core-tests timeout: measurements and one proposed fix (2026-12-10)

Status: APPROVED by the owner in chat ("Approve CI fix", 2026-12-11, relayed by the main research session). Implemented on branch `claude/repo/ci-core-tests-speed`: `check_physics_tests.py --count-only`, the runner's `physics-tests` suite uses it, `core-tests` runs with `-n auto`, `pytest-xdist==3.8.0` pinned. No CI workflow file changed. The measurements below were taken on 2026-12-10, when main had 6,578 core tests; main now has 7,446 physics-marked tests.

## What happens

- PR #115 (`claude/research/mass-ratios`), run 48434988659 (attempt 2): the research job's runner step started `core-tests` at 11:13:30. The runner got a shutdown signal at 11:42:50 (exit 143). That is 29.3 min, all inside `core-tests`. No test reported a failure.
- `core-tests` is `pytest core/05_tests`: 6,578 tests (6,548 in `physics/`, all marked `physics`; 30 in `regression/`).
- On passing runs `core-tests` took 556 s (run 48334433485) and 762 s (run 48314593786). The failing run was more than 3 times slower in the same suite. That points to a slow or overloaded runner, not to a new slow test. #115's three new test files take 8 s.

## The same tests run twice

The runner's later `physics-tests` suite calls `docs/scripts/standard/check_physics_tests.py core/05_tests/physics`. That script counts the marked tests and then runs `pytest -m physics core/05_tests/physics` again, which is 99.5% of what `core-tests` just ran.
Passing run 48334433485: `core-tests` 555.8 s + `physics-tests` 552.7 s = 1,108 s of a 20.7 min job. Every other suite together took about 1 min.
Neither script is hash-locked by any calculation contract (checked with `git grep` over tracked JSON).

## Slowest tests (local, single process, `pytest core/05_tests --durations=40`)

All 6,578 passed in 1,867 s (31 min) on this laptop. The 40 slowest tests take 1,006 s (54%). By file:

| s | file (core/05_tests/physics/) | slowest test |
|---:|---|---|
| 198 | test_noether.py | diffeomorphism identity on a general metric, 4 cases × 27–29 s |
| 89 | test_trace_in_action.py | writer friction converges to chain impedance, 88.6 s |
| 89 | test_negative_xi_early_gravity.py | strong early gravity point, 72.4 s |
| 83 | test_one_psi_cmb_forecast.py | window point loses the CMB angle, 37.8 s |
| 74 | test_card_v2_field_equations.py | dilaton/matter equations match Euler–Lagrange, 4 × 17–20 s |
| 69 | test_scale_free_burn.py | field exponents of the size laws, 52.3 s |
| 68 | test_parent_derivation.py | scalar/matter equations match Euler–Lagrange, 4 × 17 s |
| 59 | test_mach_frame_dragging.py | weak-field limit order one, 59.2 s |
| 56 | test_layer2_dissipation.py | second law and KMS equipartition, 3 × 19 s |
| 37–12 | fuel_order, one_psi_two_roles, frw_cmb, psi_matter_burn, attractor, r3_trace_decomposition, evaporation_record, portal_drag_bound, store_network | one or two tests each |

The full output is kept outside the repo, in the session notes, as `core-tests-durations-2026-12-10.txt`. These are symbolic derivation checks and convergence tests. Making them faster would mean changing tolerances or grid sizes, which touches the physics they check, so this proposal leaves them alone.

## Proposed fix: run the core tests once, on all CPUs

1. **No double run.** Give `check_physics_tests.py` a `--count-only` option that keeps its marker count and `--min-physics` check but skips the second pytest run. Have the runner's `physics-tests` suite use it. `core-tests` already fails the job if any of those tests fails. Saving: about 550 s per research PR on a normal runner.
2. **Parallel core-tests.** Add `pytest-xdist` to `.github/requirements-research.txt` and run `core-tests` with `-n auto` (GitHub's ubuntu-latest runner has 4 CPUs). Expected `core-tests`: about 3–4 min on a normal runner. Even the slow runner from #115 would need about 8–10 min. This is an estimate, not a measurement: xdist is not installed here.

Every test still runs once, with the same assertions, and a failure still fails the job. The CI change itself would be about 3 lines across the runner, the checker and the requirements file. The proof would be one PR run.

Other options, not recommended:
- Run only the tests the change touches. Every claim or Test Card PR changes `docs/standard/`, so it would still select every suite, and picking core tests by file is unsafe because they share `core/` code.
- Split the job into matrix shards. It works without a new dependency but needs more workflow YAML. Use it only if a new dependency is not wanted.

Unverified hypothesis: the shutdown happens on runs that are also about 3 times slower, which suggests the hosted runner ran out of resources (for example memory) during one 6,500-test process. Step 2 also shortens that window. Peak memory has not been measured.
