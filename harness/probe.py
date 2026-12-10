"""Count how many elements a solution reads from an input list: a deterministic complexity check.

Timing can't tell O(log n) from O(n) on inputs small enough to test in a browser (a C-level scan of 10^5 ints takes
about a millisecond), but counting reads can. `CountingList` behaves like a list and charges one read per element
touched: indexing costs 1, a slice costs its length, iteration / `in` / index() / count() cost the elements they visit.
"""
from __future__ import annotations

import math
from typing import Any, Dict, List


class Counter_:
    __slots__ = ("reads",)

    def __init__(self) -> None:
        self.reads = 0


class CountingList(list):
    __slots__ = ("_c",)

    def __init__(self, items: Any, counter: Counter_) -> None:
        super().__init__(items)
        self._c = counter

    def __getitem__(self, i: Any) -> Any:
        v = super().__getitem__(i)
        self._c.reads += len(v) if isinstance(i, slice) else 1
        return v

    def __iter__(self):
        for v in super().__iter__():
            self._c.reads += 1
            yield v

    def __reversed__(self):
        for v in super().__reversed__():
            self._c.reads += 1
            yield v

    def __contains__(self, x: Any) -> bool:
        self._c.reads += len(self)
        return super().__contains__(x)

    def index(self, *args: Any) -> int:  # type: ignore[override]
        i = super().index(*args)
        self._c.reads += i + 1
        return i

    def count(self, x: Any) -> int:
        self._c.reads += len(self)
        return super().count(x)

    def copy(self) -> List[Any]:
        self._c.reads += len(self)
        return list(super().__iter__())

    def __add__(self, other: Any) -> List[Any]:  # type: ignore[override]
        if not isinstance(other, list):
            return NotImplemented
        self._c.reads += len(self) + len(other)
        return list.__add__(list(list.__iter__(self)), list(list.__iter__(other)))

    def __radd__(self, other: Any) -> List[Any]:
        if not isinstance(other, list):
            return NotImplemented
        self._c.reads += len(self)
        return list.__add__(list(other), list(list.__iter__(self)))

    def __eq__(self, other: Any) -> bool:
        self._c.reads += len(self)
        return list.__eq__(self, other)

    __hash__ = None  # type: ignore[assignment]


def wrap(value: Any, counter: Counter_) -> Any:
    """Wrap a list (and, one level down, a list of lists such as a matrix) so reads are counted."""
    if isinstance(value, list):
        if value and all(isinstance(row, list) for row in value):
            return CountingList([CountingList(row, counter) for row in value], counter)
        return CountingList(value, counter)
    return value


def size_of(value: Any) -> int:
    if isinstance(value, list) and value and all(isinstance(row, list) for row in value):
        return sum(len(row) for row in value)
    return len(value) if isinstance(value, list) else 0


def read_limit(spec_probe: Dict[str, Any], raw_input: Dict[str, Any]) -> int:
    """Evaluate the authored limit, e.g. "4 * log2(n) + 8", where n is the total size of the probed inputs."""
    n = sum(size_of(raw_input[p]) for p in spec_probe["params"])
    env = {"n": max(n, 1), "log2": math.log2, "sqrt": math.sqrt, "ceil": math.ceil}
    return int(eval(spec_probe["limit"], {"__builtins__": {}}, env))  # authored content, not user input
