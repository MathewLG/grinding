"""Run a solution against a problem's tests and report detailed, JSON-friendly results.

The spec is a plain dict (see `build_spec` in scripts/build_content.py):
  fn, params[{name,type}], returns, compare, mutates?, tests[{id,input?,generated?,expected?,tags,visible}],
  reference (code), generator (code, optional), checker (code, optional), perf {ratio, floor_ms}
"""
from __future__ import annotations

import collections
import copy
import heapq
import io
import itertools
import json
import math
import gc
import bisect
import functools
import random
import string
import sys
import time
import typing
from contextlib import redirect_stdout
from typing import Any, Callable, Dict, List, Optional

from . import compare as cmp
from .errors import USER_FILENAME, describe
from . import probe as probes
from .structures import ListNode, Node, TreeNode, build_args, deserialize, serialize

STDOUT_LIMIT = 4_000


def base_namespace() -> Dict[str, Any]:
    """What LeetCode-style solutions expect to be importable without importing."""
    ns: Dict[str, Any] = {"__name__": "solution"}
    for name in ("List", "Optional", "Dict", "Set", "Tuple", "Deque", "DefaultDict"):
        ns[name] = getattr(typing, name)
    ns.update({
        "collections": collections, "heapq": heapq, "math": math, "itertools": itertools,
        "bisect": bisect, "functools": functools, "string": string, "random": random,
        "deque": collections.deque, "defaultdict": collections.defaultdict,
        "Counter": collections.Counter, "OrderedDict": collections.OrderedDict,
        "heappush": heapq.heappush, "heappop": heapq.heappop, "heapify": heapq.heapify,
        "inf": math.inf, "cache": functools.cache, "lru_cache": functools.lru_cache,
        "ListNode": ListNode, "TreeNode": TreeNode, "Node": Node,
    })
    return ns


def load_solution(code: str, fn: str, filename: str = USER_FILENAME, design: Optional[Dict] = None) -> Callable:
    ns = base_namespace()
    exec(compile(code, filename, "exec"), ns)
    if design:
        cls = ns.get(design["class"])
        if not isinstance(cls, type):
            raise NameError(f"Define `class {design['class']}`")
        return _design_driver(cls, design)
    if "Solution" in ns:
        method = getattr(ns["Solution"](), fn, None)
        if method is None:
            raise NameError(f"class Solution has no method `{fn}`")
        return method
    if fn in ns:
        return ns[fn]
    raise NameError(f"Define `class Solution` with a method `{fn}`")


def load_entry(spec: Dict, code: str, filename: str = USER_FILENAME) -> Callable:
    """The callable a test drives: a Solution method, or a driver for a class-design problem."""
    return load_solution(code, spec["fn"], filename, spec.get("design"))


def _design_driver(cls: type, design: Dict) -> Callable:
    """Class-design problems.

    Default: inputs are `ops` (["MinStack", "push", "getMin", ...]) and `args` ([[], [3], [], ...]); the first op
    constructs the object and the result is the list of return values (None for the constructor and void methods).
    With `pipeline` ([{method, returns?}, ...]) one object is built and each method's output feeds the next
    (e.g. encode then decode); `returns: str` checks the intermediate type.
    """
    pipeline = design.get("pipeline")
    if pipeline:
        def run_pipeline(*args: Any) -> Any:
            obj = cls()
            out: Any = args
            for k, step in enumerate(pipeline):
                out = getattr(obj, step["method"])(*(out if k == 0 else (out,)))
                want = step.get("returns")
                if want == "str" and not isinstance(out, str):
                    raise TypeError(f"{step['method']}() must return a str, got {type(out).__name__}")
            return out
        return run_pipeline

    def run_ops(ops: List[str], args: List[List[Any]]) -> List[Any]:
        if len(ops) != len(args):
            raise ValueError("ops and args must have the same length")
        if not ops or ops[0] != cls.__name__:
            raise ValueError(f"the first operation must be {cls.__name__!r} (the constructor)")
        init_types = design.get("init_types") or []
        obj = cls(*[deserialize(copy.deepcopy(a), init_types[k]) if k < len(init_types) else a
                    for k, a in enumerate(args[0])])
        out: List[Any] = [None]
        for op, a in zip(ops[1:], args[1:]):
            if op.startswith("_"):
                raise ValueError(f"unknown operation {op!r}")
            out.append(getattr(obj, op)(*a))
        return out
    return run_ops


def generate_input(generator_code: str, params: Dict[str, Any]) -> Dict[str, Any]:
    ns: Dict[str, Any] = {"__name__": "generator"}
    exec(compile(generator_code, "<generator>", "exec"), ns)
    p = dict(params)
    rng = random.Random(p.pop("seed", 0))
    return ns["generate"](rng, **p)


def call(func: Callable, spec: Dict, raw_input: Dict[str, Any], clock: Optional[List[float]] = None,
         counter: Optional[probes.Counter_] = None):
    """Run func on a fresh copy of the input. If `clock` is given, the time spent inside func alone
    (not copying or converting the input and output) is appended to it, in milliseconds. If `counter` is given,
    the inputs named in spec["probe"]["params"] are wrapped so element reads are counted."""
    args = build_args(spec["params"], raw_input)
    if counter is not None and spec.get("probe"):
        names = [p["name"] for p in spec["params"] if not p.get("input_only")]
        for name in spec["probe"]["params"]:
            i = names.index(name)
            args[i] = probes.wrap(args[i], counter)
    # Like timeit, pause the cyclic garbage collector while timing: a collection over the reference's large output
    # (still alive as `expected`) can land inside the user's run and blow the budget on a slow machine.
    paused = clock is not None and gc.isenabled()
    if paused:
        gc.disable()
    t0 = time.perf_counter()
    try:
        out = func(*args)
    finally:
        if clock is not None:
            clock.append((time.perf_counter() - t0) * 1000)
        if paused:
            gc.enable()
    mutated = spec.get("mutates")
    if mutated:
        idx = [p["name"] for p in spec["params"] if not p.get("input_only")].index(mutated)
        out = args[idx]
    return serialize(out, spec.get("returns"))


def outputs_equal(spec: Dict, raw_input: Dict, expected: Any, actual: Any) -> bool:
    if spec.get("checker"):
        ns: Dict[str, Any] = {}
        exec(compile(spec["checker"], "<checker>", "exec"), ns)
        return bool(ns["check"](copy.deepcopy(raw_input), expected, actual))
    return cmp.equal(expected, actual, spec.get("compare", "exact"))


def summarize_input(raw: Dict[str, Any], limit: int = 300) -> str:
    text = ", ".join(f"{k} = {json.dumps(v)}" for k, v in raw.items())
    return text if len(text) <= limit else text[:limit] + " …"


def run_suite(spec: Dict, code: str, mode: str = "run", custom_inputs: Optional[List[Dict]] = None,
              progress: Optional[Callable[[Dict], None]] = None) -> Dict:
    """mode: 'run' (visible + custom tests) or 'submit' (all tests, perf last)."""
    result: Dict[str, Any] = {"status": "accepted", "tests": [], "mode": mode}
    try:
        user_fn = load_entry(spec, code)
    except BaseException as exc:  # noqa: BLE001 - we report everything to the learner
        result["status"] = "compile_error"
        result["error"] = describe(exc, code)
        return result
    reference = load_entry(spec, spec["reference"], "<reference>")

    tests = list(spec["tests"])
    if mode == "run":
        tests = [t for t in tests if t.get("visible")]
    for i, raw in enumerate(custom_inputs or []):
        tests.append({"id": f"custom-{i + 1}", "input": raw, "tags": ["custom"], "visible": True, "custom": True})
    correctness = [t for t in tests if "perf" not in t.get("tags", [])]
    perf = [t for t in tests if "perf" in t.get("tags", [])]

    for test in correctness:
        result["tests"].append(_run_one(spec, test, user_fn, reference, code, progress))
    if all(t["passed"] for t in result["tests"]):
        for test in perf:
            r = _run_one(spec, test, user_fn, reference, code, progress, timed=True)
            result["tests"].append(r)
            if not r["passed"]:
                break

    failed = [t for t in result["tests"] if not t["passed"]]
    if failed:
        first = failed[0]
        result["status"] = "tle" if first.get("tle") else ("runtime_error" if first.get("error") else "wrong_answer")
    result["failed_tags"] = sorted({tag for t in failed for tag in t["tags"]})
    result["passed"] = len(result["tests"]) - len(failed)
    result["total"] = len(result["tests"])
    return result


def _run_one(spec, test, user_fn, reference, code, progress, timed=False) -> Dict:
    if progress:
        progress({"test": test["id"]})
    raw = test.get("input")
    if raw is None and test.get("generated"):
        raw = generate_input(spec["generator"], test["generated"])
    expected = test.get("expected")
    ref_ms = None
    if "expected" not in test or timed:
        ref_clock: List[float] = []
        try:
            expected = call(reference, spec, raw, ref_clock)
        except BaseException as exc:  # noqa: BLE001 - custom input outside the constraints
            return {
                "id": test["id"], "tags": test.get("tags", []), "visible": True, "input": raw,
                "passed": False, "stdout": "", "invalid_input": True,
                "error": {"type": "InvalidInput", "message": f"{type(exc).__name__}: {exc}", "line": None,
                          "explain": "The reference solution can't run on this input. "
                                     "Check that it matches the problem's constraints and parameter types."},
            }
        ref_ms = ref_clock[0]

    out: Dict[str, Any] = {
        "id": test["id"], "tags": test.get("tags", []), "visible": bool(test.get("visible")),
        "input": summarize_input(raw) if timed else raw, "expected": None if timed else expected,
        "passed": False, "stdout": "",
    }
    buf = io.StringIO()
    clock: List[float] = []
    counter = probes.Counter_() if timed and spec.get("probe") else None
    try:
        with redirect_stdout(buf):
            actual = call(user_fn, spec, raw, clock, counter)
    except BaseException as exc:  # noqa: BLE001
        out["error"] = describe(exc, code)
        out["ms"] = round(clock[0], 2) if clock else 0
        out["stdout"] = buf.getvalue()[:STDOUT_LIMIT]
        return out
    elapsed = clock[0]
    out["ms"] = round(elapsed, 2)
    out["stdout"] = buf.getvalue()[:STDOUT_LIMIT]
    correct = outputs_equal(spec, raw, expected, actual)
    if timed:
        perf = spec.get("perf", {})
        budget = max(perf.get("ratio", 8) * (ref_ms or 0), perf.get("floor_ms", 150))
        out["ref_ms"] = round(ref_ms or 0, 2)
        out["budget_ms"] = round(budget, 2)
        out["actual"] = "(large output hidden)" if correct else _short(actual)
        if not correct:
            out["expected"] = _short(expected)
        if correct and elapsed > budget:
            out["tle"] = True
            if test.get("generated"):
                out["growth"] = growth_curve(spec, test["generated"], user_fn, reference)
            return out
        if correct and counter is not None:
            limit = probes.read_limit(spec["probe"], raw)
            out["reads"] = counter.reads
            out["read_limit"] = limit
            out["read_target"] = spec["probe"].get("target", "")
            if counter.reads > limit:
                out["tle"] = True
                out["too_many_reads"] = True
                return out
    else:
        out["actual"] = actual
    out["passed"] = correct
    return out


GROWTH_POINTS = 4
GROWTH_CAP_MS = 4000.0


def _best_ms(fn: Callable, spec: Dict, raw: Dict[str, Any]) -> float:
    """The fastest of a few timed calls (one call if it is slow), to damp timer noise on small inputs."""
    times: List[float] = []
    while len(times) < 3:
        clock: List[float] = []
        with redirect_stdout(io.StringIO()):
            call(fn, spec, raw, clock)
        times.append(clock[0])
        if sum(times) > 30:
            break
    return min(times)


def fit_exponent(sizes: List[int], ms: List[float]) -> Optional[float]:
    """Least-squares slope of log(time) against log(n): about 1 for O(n), 1.1 for O(n log n), 2 for O(n²)."""
    pts = [(math.log(n), math.log(max(t, 1e-3))) for n, t in zip(sizes, ms)]
    if len(pts) < 2:
        return None
    mx = sum(x for x, _ in pts) / len(pts)
    my = sum(y for _, y in pts) / len(pts)
    den = sum((x - mx) ** 2 for x, _ in pts)
    return round(sum((x - mx) * (y - my) for x, y in pts) / den, 2) if den else None


def growth_curve(spec: Dict, gen_params: Dict[str, Any], user_fn: Callable, reference: Callable) -> Optional[Dict]:
    """After a too-slow perf test, time the learner's code and the reference at n/16, n/8, n/4 and n/2 of the perf
    size (n, 2n, 4n, 8n for a base n) and fit the growth exponent of each. Smaller than the perf size on purpose,
    so a slow solution still finishes; stops early after GROWTH_CAP_MS of the learner's time."""
    n = gen_params.get("n")
    if not isinstance(n, int) or n < 64 or not spec.get("generator"):
        return None
    base = max(8, n // 16)
    sizes: List[int] = []
    ms: List[float] = []
    ref_ms: List[float] = []
    try:
        for k in range(GROWTH_POINTS):
            size = base << k
            raw = generate_input(spec["generator"], {**gen_params, "n": size})
            ms.append(round(_best_ms(user_fn, spec, raw), 3))
            ref_ms.append(round(_best_ms(reference, spec, raw), 3))
            sizes.append(size)
            if sum(ms) > GROWTH_CAP_MS:
                break
    except BaseException:  # noqa: BLE001 - the curve is a bonus; the TLE verdict stands without it
        return None
    if len(sizes) < 2:
        return None
    return {"n": sizes, "ms": ms, "ref_ms": ref_ms, "exponent": fit_exponent(sizes, ms),
            "ref_exponent": fit_exponent(sizes, ref_ms)}


def _short(v: Any, limit: int = 300) -> str:
    s = json.dumps(v)
    return s if len(s) <= limit else s[:limit] + " …"


def run_json(spec_json: str, code: str, mode: str, custom_json: str = "[]", progress=None) -> str:
    """Entry point used from JavaScript (Pyodide)."""
    sys.setrecursionlimit(3_000)
    res = run_suite(json.loads(spec_json), code, mode, json.loads(custom_json), progress)
    return json.dumps(res, default=str)


def find_small_failure(spec: Dict, code: str, max_n: int = 8, seeds_per_n: int = 40,
                       time_budget_s: float = 2.0) -> Optional[Dict]:
    """Search small generated inputs (valid by construction) for the smallest one the user's code gets wrong.

    Sizes are tried in increasing order, so the first failure found is (one of) the smallest.
    """
    if not spec.get("generator"):
        return None
    try:
        user_fn = load_entry(spec, code)
    except BaseException:  # noqa: BLE001 - compile errors are reported elsewhere
        return None
    reference = load_entry(spec, spec["reference"], "<reference>")
    opts = dict(spec.get("small_inputs") or {})
    start = time.perf_counter()
    seen = set()
    for n in range(1, max_n + 1):
        for seed in range(seeds_per_n):
            if time.perf_counter() - start > time_budget_s:
                return None
            try:
                raw = generate_input(spec["generator"], {**opts, "n": n, "seed": 1000 + seed})
                key = json.dumps(raw, sort_keys=True)
                if key in seen:
                    continue
                seen.add(key)
                expected = call(reference, spec, raw)
            except BaseException:  # noqa: BLE001 - generator/reference can't handle this size
                continue
            try:
                with redirect_stdout(io.StringIO()):
                    actual = call(user_fn, spec, raw)
            except BaseException as exc:  # noqa: BLE001
                return {"input": raw, "expected": expected, "error": describe(exc, code)}
            if not outputs_equal(spec, raw, expected, actual):
                return {"input": raw, "expected": expected, "actual": actual}
    return None


def shrink_json(spec_json: str, code: str) -> str:
    sys.setrecursionlimit(3_000)
    return json.dumps(find_small_failure(json.loads(spec_json), code), default=str)
