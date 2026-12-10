"""Comparators for expected vs actual outputs (both already serialized)."""
from __future__ import annotations

import json
from typing import Any


def _key(v: Any) -> str:
    return json.dumps(v, sort_keys=True)


def _sorted(v: Any) -> Any:
    if isinstance(v, list):
        return sorted(v, key=_key)
    return v


def equal(expected: Any, actual: Any, mode: str = "exact") -> bool:
    if mode == "exact":
        return expected == actual and type(expected) is type(actual) or _num_equal(expected, actual)
    if mode == "unordered":
        return _sorted(expected) == _sorted(actual)
    if mode == "unordered_deep":
        norm = lambda x: _sorted([_sorted(i) for i in x]) if isinstance(x, list) else x
        return norm(expected) == norm(actual)
    if mode.startswith("float"):
        tol = 1e-5
        if "(" in mode:
            tol = float(mode[mode.index("(") + 1:-1])
        return _float_equal(expected, actual, tol)
    raise ValueError(f"Unknown compare mode: {mode}")


def _num_equal(a: Any, b: Any) -> bool:
    # True == 1 in Python; we don't want bool/int confusion to pass silently.
    if isinstance(a, bool) or isinstance(b, bool):
        return False
    if isinstance(a, (int, float)) and isinstance(b, (int, float)):
        return a == b
    return False


def _float_equal(a: Any, b: Any, tol: float) -> bool:
    if isinstance(a, list) and isinstance(b, list):
        return len(a) == len(b) and all(_float_equal(x, y, tol) for x, y in zip(a, b))
    if isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(b, bool):
        return abs(a - b) <= tol
    return a == b
