"""Compare mode (SPEC §6.2): time the brute force and the reference on the same generated inputs as n doubles.

Uses the problem's perf test generator at n/8, n/4, n/2 and n. The brute force stops early once it has used
BRUTE_CAP_MS in total, so an exponential brute force still finishes quickly.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

from .runner import _best_ms, fit_exponent, generate_input, load_entry

BRUTE_CAP_MS = 2500
POINTS = 4


def perf_params(spec: Dict) -> Optional[Dict[str, Any]]:
    """The generator options of the problem's perf test, if it has one with a size n."""
    for t in spec["tests"]:
        gen = t.get("generated")
        if "perf" in t.get("tags", []) and gen and isinstance(gen.get("n"), int):
            return dict(gen)
    return None


def sizes_for(n: int) -> List[int]:
    return sorted({max(1, n >> k) for k in range(POINTS)})


def scaled(params: Dict[str, Any], n: int) -> Dict[str, Any]:
    """The perf options at size n. Other ints equal to the perf n (e.g. a fixed value in 1..n) scale too."""
    full = params["n"]
    return {k: (n if k == "n" or (isinstance(v, int) and not isinstance(v, bool) and v == full) else v)
            for k, v in params.items()}


def race(spec: Dict, brute_code: str) -> Dict[str, Any]:
    params = perf_params(spec)
    if not params or not spec.get("generator"):
        return {"error": "This problem has no perf test to grow."}
    ref = load_entry(spec, spec["reference"], "<reference>")
    brute = load_entry(spec, brute_code, "<brute force>")
    sizes: List[int] = []
    ms: List[float] = []
    ref_ms: List[float] = []
    for n in sizes_for(params["n"]):
        if len(ms) >= 2 and ms[-1] * max(2.0, ms[-1] / max(ms[-2], 1e-3)) + sum(ms) > BRUTE_CAP_MS:
            break  # the next size would take the brute force too long
        try:
            raw = generate_input(spec["generator"], scaled(params, n))
            r = _best_ms(ref, spec, raw)
            b = _best_ms(brute, spec, raw)
        except Exception:  # noqa: BLE001 - some generators need a minimum size; skip that point
            continue
        sizes.append(n)
        ref_ms.append(round(r, 3))
        ms.append(round(b, 3))
        if sum(ms) > BRUTE_CAP_MS:
            break
    if len(sizes) < 2:
        return {"error": "Couldn't time enough sizes for a comparison."}
    return {"n": sizes, "ms": ms, "ref_ms": ref_ms, "exponent": fit_exponent(sizes, ms),
            "ref_exponent": fit_exponent(sizes, ref_ms)}


def race_json(spec_json: str, brute_code: str) -> str:
    try:
        return json.dumps(race(json.loads(spec_json), brute_code))
    except Exception as e:  # content is verified in CI, so this is rare; the UI shows the message
        return json.dumps({"error": f"{type(e).__name__}: {e}"})
