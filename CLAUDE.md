# Working on Grinding

Single-user study app. Read SPEC.md (product) and PLAN.md (status) first. **No AI at runtime**: content is authored here, verified by CI and shipped static.

## Checks to run before committing
```bash
python -m pytest -q tests
python scripts/verify_content.py            # or: verify_content.py <problem-id>
python scripts/build_content.py             # regenerate app/src/generated/content.json and COMMIT it
cd app && npx tsc -b && npm run build && npx playwright test
```

## Adding a problem (`content/problems/<id>/`, where `<id>` matches `content/seed-list.yaml`)
Copy the structure of `content/problems/two-sum/`. Required files:
- `problem.yaml`: statement **in our own words** (never copy LeetCode text), examples (outputs are checked), constraints, `signature`,
  `recognition`, `pattern_quiz` (exactly one correct, every option has a `why`), `approach_quiz`, `lesson` (all 8 sections; use
  `{{solution}}` / `{{brute}}` placeholders instead of pasting code), `hints` (3), `pseudocode`, `scaffold` + `scaffold_answers`,
  `walkthrough` (the last step's code must equal solution.py exactly), `complexity`, `faq`, `follow_ups`, `key_points`, `tests`
  (tagged by edge case; ≥3 `visible`; one `generated` perf test), `perf`, `viz_inputs`, `common_mistakes`.
- `solution.py`: the reference, written as `class Solution` with the signature's method. Lines quoted by `viz.py` must be unique.
- `brute.py`: correct but slow. CI requires it to **fail** the perf budget (pick the perf `n` accordingly).
- `gen.py`: `generate(rng, n=..., **opts) -> dict` of inputs. It's used for perf tests and for random checks of the viz.
- `viz.py`: `visualize(v, *params)` returning the answer. Register structures with `v.array / v.map / v.set / v.stack`; call
  `v.step(at="<unique snippet of solution.py>", say=f"...", pointers=..., marks=..., ranges=..., vars=...)`.
  Narration explains **why**, using the actual values. Marks: match, mismatch, hit, miss, insert, push, skip, active, done.
- `mutants/*.py`: one buggy solution per common mistake. CI requires each to fail at least one test carrying its tags.

## Writing style for content
Short paragraphs, concrete numbers from the example, define terms, justify every complexity claim, and use consistent variable names
(`l`, `r`, `seen`, `count`, `stack`, `dummy`). The lesson is a derivation: how you'd *discover* the solution.

## Conventions
- The harness (`harness/`) must run on both CPython 3.13 and Pyodide. Use the standard library only.
- The app is static and offline: no network calls except loading the app itself (the CSP enforces `connect-src 'self'`).
