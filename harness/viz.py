"""Visualization API used by each problem's viz.py.

A viz script registers live Python objects (arrays, maps, sets, stacks) and calls `step()` at
interesting moments. Each step snapshots every registered structure plus highlights and narration.

    def visualize(v, nums, target):
        seen = v.map("seen", {})
        v.array("nums", nums)
        for i, x in enumerate(nums):
            v.step(at="for i, x in enumerate(nums)", say=f"...", pointers={"nums": {"i": i}})
            ...

`at` is a snippet of the reference solution; `resolve_lines` maps it to a unique line number.
"""
from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional

MAX_FRAMES = 400


class VizError(Exception):
    pass


def _jsonable(value: Any) -> Any:
    if isinstance(value, (list, tuple)):
        return [_jsonable(v) for v in value]
    if isinstance(value, dict):
        return [[_jsonable(k), _jsonable(v)] for k, v in value.items()]
    if isinstance(value, (set, frozenset)):
        items = [_jsonable(v) for v in value]
        try:
            return sorted(items)
        except TypeError:
            return items
    if isinstance(value, (int, float, str, bool)) or value is None:
        return value
    return repr(value)


class Viz:
    def __init__(self) -> None:
        self.structs: List[Dict[str, Any]] = []
        self.frames: List[Dict[str, Any]] = []

    # -- registration -------------------------------------------------------------------------
    def _register(self, kind: str, name: str, obj: Any, **opts: Any) -> Any:
        self.structs.append({"name": name, "kind": kind, "obj": obj, "opts": opts})
        return obj

    def array(self, name: str, obj: Any, **opts: Any) -> Any:
        """A list or a string, drawn as indexed cells."""
        return self._register("array", name, obj, **opts)

    def map(self, name: str, obj: Any, **opts: Any) -> Any:
        """A dict / Counter / defaultdict, drawn as key → value rows."""
        return self._register("map", name, obj, **opts)

    def set(self, name: str, obj: Any, **opts: Any) -> Any:
        return self._register("set", name, obj, **opts)

    def stack(self, name: str, obj: Any, **opts: Any) -> Any:
        """A list used as a stack, drawn vertically with the top highlighted."""
        return self._register("stack", name, obj, **opts)

    def grid(self, name: str, obj: Any, blocks: int = 0, **opts: Any) -> Any:
        """A list of lists (rows), drawn as a table. Mark cells with (row, col) keys. blocks=3 draws a thicker line
        every 3 rows/columns (e.g. Sudoku boxes)."""
        return self._register("grid", name, obj, blocks=blocks, **opts)

    # -- frames -------------------------------------------------------------------------------
    def step(self, at: str, say: str, pointers: Optional[Dict[str, Dict[str, int]]] = None,
             marks: Optional[Dict[str, Dict[Any, str]]] = None,
             ranges: Optional[Dict[str, List[int]]] = None,
             vars: Optional[Dict[str, Any]] = None) -> None:
        if len(self.frames) >= MAX_FRAMES:
            raise VizError(f"Visualization exceeded {MAX_FRAMES} frames; use a smaller input.")
        structs = []
        for s in self.structs:
            name = s["name"]
            value = s["obj"]
            entry: Dict[str, Any] = {"name": name, "kind": s["kind"], "value": _jsonable(
                list(value) if isinstance(value, str) else copy.copy(value))}
            if s["kind"] == "grid":
                entry["value"] = [list(row) if isinstance(row, str) else _jsonable(copy.copy(row)) for row in value]
                if s["opts"].get("blocks"):
                    entry["blocks"] = s["opts"]["blocks"]
            if pointers and name in pointers:
                entry["pointers"] = dict(pointers[name])
            if marks and name in marks:
                entry["marks"] = [[_jsonable(k), v] for k, v in marks[name].items()]
            if ranges and name in ranges:
                entry["range"] = list(ranges[name])
            structs.append(entry)
        unknown = set((pointers or {}).keys()) | set((marks or {}).keys()) | set((ranges or {}).keys())
        unknown -= {s["name"] for s in self.structs}
        if unknown:
            raise VizError(f"step() refers to unregistered structure(s): {sorted(unknown)}")
        self.frames.append({"at": at, "say": say, "structs": structs,
                            "vars": {k: _jsonable(v) for k, v in (vars or {}).items()}})


def resolve_lines(frames: List[Dict[str, Any]], solution_code: str) -> List[Dict[str, Any]]:
    """Replace each frame's `at` snippet with the 1-based line number in the reference solution."""
    lines = solution_code.splitlines()
    cache: Dict[str, int] = {}
    for f in frames:
        at = f.pop("at")
        if at not in cache:
            hits = [i + 1 for i, line in enumerate(lines) if at in line]
            if len(hits) != 1:
                raise VizError(f"Snippet {at!r} matches {len(hits)} lines of the reference solution (need exactly 1)")
            cache[at] = hits[0]
        f["line"] = cache[at]
    return frames


def run_viz(viz_code: str, solution_code: str, params: List[Dict[str, str]], raw_input: Dict[str, Any]) -> Dict:
    from .structures import deserialize, serialize

    ns: Dict[str, Any] = {"__name__": "viz"}
    exec(compile(viz_code, "<viz>", "exec"), ns)
    v = Viz()
    args = [deserialize(copy.deepcopy(raw_input[p["name"]]), p["type"]) for p in params]
    result = ns["visualize"](v, *args)
    return {"frames": resolve_lines(v.frames, solution_code), "result": serialize(result)}


def run_viz_json(viz_code: str, solution_code: str, params_json: str, input_json: str) -> str:
    import json
    try:
        return json.dumps(run_viz(viz_code, solution_code, json.loads(params_json), json.loads(input_json)))
    except BaseException as exc:  # noqa: BLE001
        return json.dumps({"error": f"{type(exc).__name__}: {exc}"})
