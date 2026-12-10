#!/usr/bin/env python3
"""Verify every authored problem. Exits non-zero on the first batch of failures.

Checks, per problem:
  1. Examples: the reference output matches the stated output.
  2. The reference solution passes every test, perf included.
  3. The brute force is correct on correctness tests and FAILS the perf budget (proves perf tests detect bad complexity).
  4. Every common-mistake mutant fails at least one test carrying one of its tags.
  5. Visualization answers match the reference on viz inputs and on random small generated inputs;
     every mutant is exposed by some small generated input (so the shrinker can show a counterexample).
  6. The last walkthrough step is exactly the reference solution.
  7. The scaffold, with its blanks filled by scaffold_answers, passes every correctness test.
  8. Quizzes have exactly one correct option, each option explained.

Usage: python3 scripts/verify_content.py [problem-id ...]
"""
from __future__ import annotations

import random
import os
import sys
import traceback

import sd_lib
from content_lib import build_spec, build_viz, load_problem, mutant_signature, problem_dirs, render_lesson
from harness import runner
from harness.viz import run_viz


def pattern_ids() -> set:
    from content_lib import CONTENT, load_yaml
    return {p["id"] for p in load_yaml(CONTENT / "seed-list.yaml")["patterns"]}


def check_problem(meta) -> list[str]:
    errs: list[str] = []
    pid = meta["id"]
    spec = build_spec(meta)
    files = meta["_files"]
    ref = runner.load_entry(spec, files["solution"], "<reference>")
    render_lesson(meta)

    # 1. examples
    for i, ex in enumerate(meta["examples"]):
        got = runner.call(ref, spec, ex["input"])
        if not runner.outputs_equal(spec, ex["input"], ex["output"], got):
            errs.append(f"example {i + 1}: stated output {ex['output']} but reference returns {got}")

    # 2. reference passes everything
    res = runner.run_suite(spec, files["solution"], "submit")
    if res["status"] != "accepted":
        bad = [t for t in res["tests"] if not t["passed"]]
        errs.append(f"reference solution not accepted ({res['status']}): {bad[:1]}")
    if not any(t.get("visible") for t in spec["tests"]):
        errs.append("no visible tests")

    # 3. brute force
    if "brute" in files:
        light = dict(spec, tests=[t for t in spec["tests"] if "perf" not in t["tags"]])
        r = runner.run_suite(light, files["brute"], "submit")
        if r["status"] != "accepted":
            errs.append(f"brute force is wrong on correctness tests ({r['status']})")
        if any("perf" in t["tags"] for t in spec["tests"]):
            r = runner.run_suite(spec, files["brute"], "submit")
            perf = [t for t in r["tests"] if "perf" in t["tags"]]
            if r["status"] != "tle":
                errs.append(f"brute force should exceed the perf budget but got {r['status']}")
            elif perf and perf[0].get("too_many_reads"):
                if perf[0]["reads"] < 3 * perf[0]["read_limit"]:
                    errs.append(f"brute force reads only {perf[0]['reads']} elements against a limit of "
                                f"{perf[0]['read_limit']} (need >= 3x): increase the perf test size")
            elif perf and os.environ.get("VERIFY_MARGINS"):
                print(f"   margin {meta['id']}: {perf[0]['ms'] / perf[0]['budget_ms']:.1f}x")
            # Timing ratios differ between machines by more than 2x (CI measured 2.6x where a laptop measured 7x),
            # so demand a wide margin wherever problems are authored. CI_MARGIN relaxes it on CI runners.
            need = float(os.environ.get("CI_MARGIN") or 6)
            if perf and not perf[0].get("too_many_reads") and perf[0]["ms"] < need * perf[0]["budget_ms"]:
                errs.append(f"brute force exceeds the perf budget by only {perf[0]['ms'] / perf[0]['budget_ms']:.1f}x "
                            f"(need >= {need:g}x): increase the perf test size or lower floor_ms")

    # 4. mutants
    for m in meta.get("common_mistakes", []):
        sig = mutant_signature(spec, m["code"])
        if not sig["failed"]:
            errs.append(f"mutant {m['id']} passes every test: add a test that catches it")
        elif not set(sig["failed_tags"]) & set(m["tags"]):
            errs.append(f"mutant {m['id']} fails tags {sig['failed_tags']} but none of its declared tags {m['tags']}")

    # 5. visualization
    if "viz" in files:
        try:
            build_viz(meta, spec)
            if "gen" in files:
                rng = random.Random(42)
                for k in range(60):
                    raw = runner.generate_input(files["gen"], {**(meta.get("small_inputs") or {}),
                                                              "n": rng.randint(2, 7), "seed": k})
                    out = run_viz(files["viz"], files["solution"], spec["params"], raw, spec.get("returns"))
                    exp = runner.call(ref, spec, raw)
                    if not runner.outputs_equal(spec, raw, exp, out["result"]):
                        errs.append(f"viz disagrees with reference on {raw}: {out['result']} vs {exp}")
                        break
        except Exception as exc:  # noqa: BLE001
            errs.append(f"viz failed: {exc}")

    # 5b. the shrinker finds a small counterexample for every mutant (proves small inputs are informative)
    if "gen" in files:
        for m in meta.get("common_mistakes", []):
            if runner.find_small_failure(spec, m["code"], time_budget_s=10) is None:
                errs.append(f"no small generated input exposes mutant {m['id']}: widen gen.py's small-input variety")

    # 6. walkthrough
    steps = meta.get("walkthrough") or []
    if steps and steps[-1]["code"].strip() != files["solution"].strip():
        errs.append("last walkthrough step must equal solution.py exactly")

    # 7. scaffold
    if meta.get("scaffold"):
        code = meta["scaffold"]
        answers = meta.get("scaffold_answers") or []
        if code.count("___") != len(answers):
            errs.append(f"scaffold has {code.count('___')} blanks but {len(answers)} answers")
        else:
            for a in answers:
                code = code.replace("___", a, 1)
            light = dict(spec, tests=[t for t in spec["tests"] if "perf" not in t["tags"]])
            r = runner.run_suite(light, code, "submit")
            if r["status"] != "accepted":
                errs.append(f"filled scaffold is not accepted ({r['status']})")

    # 8. quizzes
    if meta.get("pattern_quiz"):
        if sum(1 for o in meta["pattern_quiz"] if o.get("correct")) != 1:
            errs.append("pattern_quiz needs exactly one correct option")
        if any(not o.get("why") for o in meta["pattern_quiz"]):
            errs.append("every pattern_quiz option needs a 'why'")
        known = pattern_ids()
        bad = [o["pattern"] for o in meta["pattern_quiz"] if o.get("pattern") not in known]
        if bad:
            errs.append(f"pattern_quiz names unknown pattern(s) {bad}")
        correct = [o["pattern"] for o in meta["pattern_quiz"] if o.get("correct")]
        if correct and correct[0] != meta["pattern"]:
            errs.append(f"pattern_quiz's correct option {correct[0]!r} differs from pattern {meta['pattern']!r}")
    for q in meta.get("approach_quiz") or []:
        if sum(1 for o in q["options"] if o.get("correct")) != 1:
            errs.append(f"approach_quiz '{q['question']}' needs exactly one correct option")
        if any(not o.get("why") for o in q["options"]):
            errs.append(f"approach_quiz '{q['question']}': every option needs a 'why'")
    return errs


def main() -> int:
    wanted = set(sys.argv[1:])
    failures = 0
    for d in problem_dirs():
        if wanted and d.name not in wanted:  # `verify_content.py sd` checks only the system design content
            continue
        try:
            errs = check_problem(load_problem(d))
        except Exception:  # noqa: BLE001
            errs = ["crashed:\n" + traceback.format_exc()]
        status = "ok" if not errs else "FAIL"
        print(f"[{status}] {d.name}")
        for e in errs:
            print(f"   - {e}")
        failures += bool(errs)
    if not wanted or "sd" in wanted:
        sd_errs = sd_lib.verify()
        print(f"[{'ok' if not sd_errs else 'FAIL'}] system design content")
        for e in sd_errs:
            print(f"   - {e}")
        failures += bool(sd_errs)
    print(f"\n{failures} check(s) failed" if failures else "\nAll problems verified")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
