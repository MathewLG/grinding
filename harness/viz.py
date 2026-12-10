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
import json
from typing import Any, Dict, List, Optional

MAX_FRAMES = 400



def _mark_order(entry: Any) -> Any:
    k = entry[0]
    if isinstance(k, (int, float)) and not isinstance(k, bool):
        return (0, k, "")
    return (1, 0, json.dumps(k, sort_keys=True, default=str))


def _sorted_marks(entries: Any) -> List[Any]:
    """Marks in a stable order: viz scripts often build them from sets, whose order changes between runs."""
    return sorted(entries, key=_mark_order)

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

    def linked(self, name: str, nodes: Any, rows: Any = None, **opts: Any) -> Any:
        """Linked-list nodes (any objects with .val and .next), drawn as boxes with arrows for `next`. `nodes` is a
        list you may append to (e.g. a dummy node); every node a `next` can reach must be in it. Optional `rows`
        (a list or dict node -> row) lays several lists out on separate rows. Pointers and marks may name nodes
        directly: pointers={"list": {"curr": node, "prev": None}}."""
        return self._register("linked", name, nodes, rows=rows, **opts)

    def tree(self, name: str, root: Any, **opts: Any) -> Any:
        """A binary tree (nodes with .val, .left, .right). Pass the root, or a function returning the current root
        when it changes (e.g. while building a tree). Pointers and marks name nodes directly:
        pointers={"tree": {"node": node}}, marks={"tree": {node: "hit"}}."""
        getter = root if callable(root) else (lambda r=root: r)
        return self._register("tree", name, getter, ids={}, **opts)

    def graph(self, name: str, nodes: Any, edges: Any, directed: bool = False, **opts: Any) -> Any:
        """A graph drawn with its nodes on a circle. `nodes` is a list of labels and `edges` a list of [a, b] pairs, or
        [a, b, weight] to label the edge (both lists may change between steps). Pointers and marks name node labels;
        a mark keyed by an (a, b) tuple colours that edge."""
        return self._register("graph", name, (nodes, edges), directed=directed, **opts)

    def dp(self, name: str, obj: Any, rows: Any = None, cols: Any = None, **opts: Any) -> Any:
        """A DP table: a list (1-D) or a list of lists (2-D), drawn as cells. `rows` / `cols` label the axes (e.g.
        "" then the letters of each string). step(deps={name: {cell: [cells]}}) draws arrows into a cell from the cells
        its value comes from; 1-D cells are indices, 2-D cells are (row, col). Marks and pointers work as on arrays."""
        return self._register("dp", name, obj, rows=rows, cols=cols, **opts)

    def intervals(self, name: str, obj: Any, **opts: Any) -> Any:
        """A list of [start, end] pairs drawn as bars on a number line, one per row. Marks name list indices;
        pointers={name: {"t": x}} draw a labelled sweep line at position x."""
        return self._register("intervals", name, obj, **opts)

    def union_find(self, name: str, parent: Any, labels: Any = None, hide: Any = (), **opts: Any) -> Any:
        """A parent list (or dict) drawn as a forest: node i hangs under parent[i]; a node that is its own parent is a
        root. `labels` names list nodes; `hide` drops unused indices (e.g. 0 when nodes are 1..n). Marks and
        pointers name nodes (list indices or dict keys)."""
        return self._register("unionfind", name, parent, labels=labels, hide=list(hide), **opts)

    def bits(self, name: str, obj: Any, labels: Any = None, width: int = 0, **opts: Any) -> Any:
        """Integers drawn as rows of binary digits, most significant bit on the left. Pass a list, or a function
        returning one (for values held in plain variables). `labels` names the rows. Marks key a row index or
        (row, bit) with bit 0 the rightmost; pointers={name: {"i": k}} highlight bit column k. Negative numbers show
        their two's complement in `width` bits."""
        getter = obj if callable(obj) else (lambda o=obj: o)
        return self._register("bits", name, getter, labels=labels, width=width, **opts)

    def heap(self, name: str, obj: Any, show: Any = None, **opts: Any) -> Any:
        """A list kept as a binary heap (heapq), drawn as the tree it encodes: index i has children 2i+1 and 2i+2.
        Pointers and marks name list indices. `show` maps an item to what is drawn (e.g. lambda x: -x for a
        max-heap stored as negatives)."""
        return self._register("heap", name, obj, show=show, **opts)

    def _heap_snapshot(self, s: Dict[str, Any], pointers: Optional[Dict[str, Any]],
                       marks: Optional[Dict[Any, str]]) -> Dict[str, Any]:
        items = list(s["obj"])
        show = s["opts"].get("show") or (lambda x: x)
        n = len(items)
        nodes = [[i, _jsonable(show(x)), 2 * i + 1 if 2 * i + 1 < n else None, 2 * i + 2 if 2 * i + 2 < n else None]
                 for i, x in enumerate(items)]
        entry: Dict[str, Any] = {"value": {"root": 0 if n else None, "nodes": nodes}}
        if pointers:
            entry["pointers"] = {k: (-1 if i is None else i) for k, i in pointers.items()}
        if marks:
            entry["marks"] = _sorted_marks([k, m] for k, m in marks.items())
        return entry

    def calls(self, name: str, root: Any, label: str = "label", kids: str = "kids", ok: str = "ok", **opts: Any) -> Any:
        """A recursion tree: call nodes with a text `label`, a list of child calls `kids`, and an `ok` flag (e.g. the
        call reached a solution). Build it as the recursion runs. Pointers and marks name nodes directly."""
        getter = root if callable(root) else (lambda r=root: r)
        return self._register("calltree", name, getter, ids={}, label=label, kids=kids, ok=ok, **opts)

    def trie(self, name: str, root: Any, children: str = "children", end: str = "end", **opts: Any) -> Any:
        """A trie: nodes with a dict of children (char -> node) and an end-of-word flag (attribute names are
        configurable). Drawn top-down with the character on each node. Pointers and marks name nodes directly."""
        getter = root if callable(root) else (lambda r=root: r)
        return self._register("trie", name, getter, ids={}, children=children, end=end, **opts)

    def _trie_snapshot(self, s: Dict[str, Any], pointers: Optional[Dict[str, Any]],
                       marks: Optional[Dict[Any, str]]) -> Dict[str, Any]:
        ids: Dict[int, int] = s["opts"]["ids"]
        keep: List[Any] = []
        calltree = s["kind"] == "calltree"
        kid_attr = s["opts"]["kids"] if calltree else s["opts"]["children"]
        end_attr = s["opts"]["ok"] if calltree else s["opts"]["end"]

        def nid(n: Any) -> int:
            if id(n) not in ids:
                ids[id(n)] = len(ids)
            keep.append(n)
            return ids[id(n)]
        root = s["obj"]()
        nodes: List[Any] = []
        stack = [(str(getattr(root, s["opts"]["label"], "")) if calltree else "", root)] if root is not None else []
        seen = set()
        while stack:
            label, n = stack.pop()
            if id(n) in seen:
                raise VizError(f"{s['name']}: the trie has a cycle")
            seen.add(id(n))
            if calltree:
                kids = [(str(getattr(c, s["opts"]["label"], "")), c) for c in getattr(n, kid_attr, [])]
            else:
                kids = sorted(getattr(n, kid_attr, {}).items())
            nodes.append([nid(n), label, bool(getattr(n, end_attr, False)), [nid(c) for _, c in kids]])
            for ch, c in reversed(kids):
                stack.append((str(ch), c))
        s["opts"].setdefault("_alive", []).extend(keep)
        entry: Dict[str, Any] = {"value": {"root": None if root is None else nid(root), "nodes": nodes}}

        def at(x: Any) -> int:
            return -1 if x is None else nid(x)
        if pointers:
            entry["pointers"] = {k: at(x) for k, x in pointers.items()}
        if marks:
            entry["marks"] = _sorted_marks([at(k), m] for k, m in marks.items())
        return entry

    def _tree_snapshot(self, s: Dict[str, Any], pointers: Optional[Dict[str, Any]],
                       marks: Optional[Dict[Any, str]]) -> Dict[str, Any]:
        ids: Dict[int, int] = s["opts"]["ids"]  # stable ids per node object, so drawings stay put between frames
        keep: List[Any] = []  # hold references so id() values aren't reused while the viz runs

        def nid(n: Any) -> int:
            if id(n) not in ids:
                ids[id(n)] = len(ids)
            keep.append(n)
            return ids[id(n)]
        root = s["obj"]()
        nodes, seen, stack = [], set(), [root] if root is not None else []
        while stack:
            n = stack.pop()
            if id(n) in seen:
                raise VizError(f"{s['name']}: the tree has a cycle")
            seen.add(id(n))
            left, right = getattr(n, "left", None), getattr(n, "right", None)
            nodes.append([nid(n), _jsonable(n.val), None if left is None else nid(left), None if right is None else nid(right)])
            for child in (right, left):
                if child is not None:
                    stack.append(child)
        s["opts"].setdefault("_alive", []).extend(keep)
        entry: Dict[str, Any] = {"value": {"root": None if root is None else nid(root), "nodes": nodes}}

        def at(x: Any) -> int:
            return -1 if x is None else nid(x)
        if pointers:
            entry["pointers"] = {k: at(x) for k, x in pointers.items()}
        if marks:
            entry["marks"] = _sorted_marks([at(k), m] for k, m in marks.items())
        return entry

    def _linked_snapshot(self, s: Dict[str, Any], pointers: Optional[Dict[str, Any]],
                         marks: Optional[Dict[Any, str]]) -> Dict[str, Any]:
        nodes = list(s["obj"])
        index = {id(n): i for i, n in enumerate(nodes)}
        value = []
        for n in nodes:
            nxt = getattr(n, "next", None)
            if nxt is not None and id(nxt) not in index:
                raise VizError(f"{s['name']}: a node's next points to a node that isn't registered")
            item = [_jsonable(n.val), None if nxt is None else index[id(nxt)]]
            if hasattr(n, "random"):  # a second pointer, drawn dashed (Copy List with Random Pointer)
                rnd = n.random
                item.append(None if rnd is None else index.get(id(rnd), None))
            value.append(item)
        entry: Dict[str, Any] = {"value": value}
        rows = s["opts"].get("rows")
        if rows is not None:
            entry["rows"] = [rows.get(id(n), 0) if isinstance(rows, dict) else rows[i] for i, n in enumerate(nodes)]

        def at(x: Any) -> int:
            if x is None:
                return -1
            if isinstance(x, int):
                return x
            if id(x) not in index:
                raise VizError(f"{s['name']}: pointer to an unregistered node")
            return index[id(x)]
        if pointers:
            entry["pointers"] = {k: at(x) for k, x in pointers.items()}
        if marks:
            entry["marks"] = _sorted_marks([at(k), m] for k, m in marks.items())
        return entry

    # -- frames -------------------------------------------------------------------------------
    def _unionfind_snapshot(self, s: Dict[str, Any]) -> Dict[str, Any]:
        parent, labels, hide = s["obj"], s["opts"].get("labels"), set(s["opts"].get("hide") or [])
        if isinstance(parent, dict):
            keys = list(parent.keys())
            pos = {k: i for i, k in enumerate(keys)}
            return {"value": {"ids": _jsonable(keys), "nodes": _jsonable(keys),
                              "parent": [pos.get(parent[k], i) for i, k in enumerate(keys)]}}
        keep = [i for i in range(len(parent)) if i not in hide]
        pos = {i: j for j, i in enumerate(keep)}
        return {"value": {"ids": keep, "nodes": [_jsonable(labels[i]) if labels else i for i in keep],
                          "parent": [pos.get(parent[i], j) for j, i in enumerate(keep)]}}

    def _bits_snapshot(self, s: Dict[str, Any]) -> Dict[str, Any]:
        rows = [int(x) for x in s["obj"]()]
        w = max([s["opts"].get("width") or 0, s["opts"].get("_w", 0)] +
                [x.bit_length() + (1 if x < 0 else 0) for x in rows] + [4])
        if any(x < 0 for x in rows) and s["opts"].get("width"):
            w = s["opts"]["width"]
        s["opts"]["_w"] = w  # columns never shrink between frames
        mask = (1 << w) - 1
        return {"value": {"rows": [x & mask for x in rows], "ints": rows, "width": w,
                          "labels": _jsonable(list(s["opts"]["labels"])) if s["opts"].get("labels") else None}}

    def step(self, at: str, say: str, pointers: Optional[Dict[str, Dict[str, int]]] = None,
             marks: Optional[Dict[str, Dict[Any, str]]] = None,
             ranges: Optional[Dict[str, List[int]]] = None,
             vars: Optional[Dict[str, Any]] = None,
             deps: Optional[Dict[str, Dict[Any, List[Any]]]] = None) -> None:
        if len(self.frames) >= MAX_FRAMES:
            raise VizError(f"Visualization exceeded {MAX_FRAMES} frames; use a smaller input.")
        structs = []
        for s in self.structs:
            name = s["name"]
            value = s["obj"]
            if s["kind"] == "tree":
                structs.append({"name": name, "kind": "tree",
                                **self._tree_snapshot(s, (pointers or {}).get(name), (marks or {}).get(name))})
                continue
            if s["kind"] == "graph":
                nodes, edges = value
                entry_g: Dict[str, Any] = {"name": name, "kind": "graph", "value": {
                    "nodes": _jsonable(list(nodes)), "edges": _jsonable([list(e) for e in edges]),
                    "directed": bool(s["opts"].get("directed"))}}
                if pointers and name in pointers:
                    entry_g["pointers"] = {k: _jsonable(x) for k, x in pointers[name].items()}
                if marks and name in marks:
                    entry_g["marks"] = _sorted_marks([_jsonable(list(k) if isinstance(k, tuple) else k), m]
                                                     for k, m in marks[name].items())
                structs.append(entry_g)
                continue
            if s["kind"] == "heap":
                structs.append({"name": name, "kind": "heap",
                                **self._heap_snapshot(s, (pointers or {}).get(name), (marks or {}).get(name))})
                continue
            if s["kind"] in ("trie", "calltree"):
                structs.append({"name": name, "kind": s["kind"],
                                **self._trie_snapshot(s, (pointers or {}).get(name), (marks or {}).get(name))})
                continue
            if s["kind"] in ("unionfind", "bits"):
                snap = self._unionfind_snapshot(s) if s["kind"] == "unionfind" else self._bits_snapshot(s)
                if pointers and name in pointers:
                    snap["pointers"] = {k: _jsonable(x) for k, x in pointers[name].items()}
                if marks and name in marks:
                    snap["marks"] = _sorted_marks([_jsonable(k), m] for k, m in marks[name].items())
                structs.append({"name": name, "kind": s["kind"], **snap})
                continue
            if s["kind"] == "linked":
                structs.append({"name": name, "kind": "linked",
                                **self._linked_snapshot(s, (pointers or {}).get(name), (marks or {}).get(name))})
                continue
            entry: Dict[str, Any] = {"name": name, "kind": s["kind"], "value": _jsonable(
                list(value) if isinstance(value, str) else copy.copy(value))}
            if s["kind"] == "dp":
                entry["value"] = [_jsonable(list(r)) if isinstance(r, (list, tuple)) else _jsonable(r) for r in value]
                for axis in ("rows", "cols"):
                    if s["opts"].get(axis) is not None:
                        entry[axis[:-1] + "_labels"] = _jsonable(list(s["opts"][axis]))
                if deps and name in deps:
                    entry["deps"] = [[_jsonable(to), _jsonable(list(src))] for to, src in deps[name].items()]
            if s["kind"] == "grid":
                entry["value"] = [list(row) if isinstance(row, str) else _jsonable(copy.copy(row)) for row in value]
                if s["opts"].get("blocks"):
                    entry["blocks"] = s["opts"]["blocks"]
            if pointers and name in pointers:
                entry["pointers"] = dict(pointers[name])
            if marks and name in marks:
                entry["marks"] = _sorted_marks([_jsonable(k), v] for k, v in marks[name].items())
            if ranges and name in ranges:
                entry["range"] = list(ranges[name])
            structs.append(entry)
        unknown = set((pointers or {}).keys()) | set((marks or {}).keys()) | set((ranges or {}).keys()) | \
            set((deps or {}).keys())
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


def run_viz(viz_code: str, solution_code: str, params: List[Dict[str, str]], raw_input: Dict[str, Any],
            returns: Optional[str] = None) -> Dict:
    from .structures import build_args, serialize

    from .runner import base_namespace

    ns: Dict[str, Any] = {**base_namespace(), "__name__": "viz"}
    exec(compile(viz_code, "<viz>", "exec"), ns)
    v = Viz()
    args = build_args(params, raw_input)
    result = ns["visualize"](v, *args)
    return {"frames": resolve_lines(v.frames, solution_code), "result": serialize(result, returns)}


def run_viz_json(viz_code: str, solution_code: str, params_json: str, input_json: str, returns: str = "") -> str:
    import json
    try:
        return json.dumps(run_viz(viz_code, solution_code, json.loads(params_json), json.loads(input_json), returns or None))
    except BaseException as exc:  # noqa: BLE001
        return json.dumps({"error": f"{type(exc).__name__}: {exc}"})
