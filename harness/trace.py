"""Visualize the learner's own code (SPEC §7.4) and find the first step where it parts ways with the reference (§7.2.6).

`sys.settrace` records the line and the local variables at every step. The variables are drawn with the same
primitives as the authored visualizations, chosen by runtime type (list → array, list of lists → grid, dict → map,
set → set, ListNode → linked list, TreeNode → tree) and by reading the code: an int used as `nums[i]` becomes a
pointer on `nums`, a list used with `.append` and `.pop()` a stack, a list passed to heapq a heap. The narration is
generic ("`r` moved to 4; `seen` gained 5"); only the reference visualizations have problem-specific narration.
"""
from __future__ import annotations

import ast
import collections
import io
import json
import sys
from contextlib import redirect_stdout
from typing import Any, Dict, List, Optional, Tuple

from .errors import USER_FILENAME, describe
from .runner import load_entry, serialize
from .structures import ListNode, Node, TreeNode, build_args
from .viz import MAX_FRAMES, Viz, _jsonable

REF_FILENAME = "<reference>"
SCALARS = (bool, int, float, str, type(None))
DP_NAMES = {"dp", "memo", "table", "cache", "ways", "best", "fewest"}


class _Shape(ast.NodeVisitor):
    """What the code's structure says about its variables."""

    def __init__(self) -> None:
        self.pointers: Dict[str, List[str]] = collections.defaultdict(list)  # index var -> lists it indexes
        self.cells: List[Tuple[str, str, str]] = []  # grid[r][c] with plain names
        self.appended: set = set()
        self.popped: set = set()
        self.heaps: set = set()

    def visit_Subscript(self, node: ast.Subscript) -> None:
        v, s = node.value, node.slice
        if isinstance(v, ast.Subscript) and isinstance(v.value, ast.Name) and isinstance(v.slice, ast.Name) \
                and isinstance(s, ast.Name):
            self.cells.append((v.value.id, v.slice.id, s.id))
        elif isinstance(v, ast.Name) and isinstance(s, ast.Name) and v.id not in self.pointers[s.id]:
            self.pointers[s.id].append(v.id)
        self.generic_visit(node)

    def visit_For(self, node: ast.For) -> None:
        # for i, x in enumerate(arr) / for i in range(len(arr)): i walks over arr
        it, tgt = node.iter, node.target
        if isinstance(it, ast.Call) and isinstance(it.func, ast.Name) and it.args:
            idx = tgt.elts[0] if isinstance(tgt, ast.Tuple) and tgt.elts else tgt
            a = it.args[0]
            if it.func.id == "enumerate" and isinstance(a, ast.Name) and isinstance(idx, ast.Name):
                self.pointers[idx.id].append(a.id)
            elif it.func.id == "range" and isinstance(idx, ast.Name):
                for arg in it.args:
                    if isinstance(arg, ast.Call) and isinstance(arg.func, ast.Name) and arg.func.id == "len" \
                            and arg.args and isinstance(arg.args[0], ast.Name):
                        self.pointers[idx.id].append(arg.args[0].id)
        self.generic_visit(node)

    def visit_Call(self, node: ast.Call) -> None:
        f = node.func
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
            if f.attr == "append":
                self.appended.add(f.value.id)
            elif f.attr == "pop" and not node.args:
                self.popped.add(f.value.id)
        name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ""
        if name in ("heappush", "heappop", "heapify", "heappushpop", "heapreplace") and node.args \
                and isinstance(node.args[0], ast.Name):
            self.heaps.add(node.args[0].id)
        self.generic_visit(node)


def _shape(code: str) -> _Shape:
    s = _Shape()
    try:
        s.visit(ast.parse(code))
    except SyntaxError:
        pass
    return s


def _copy(value: Any) -> Any:
    """A snapshot good enough to diff containers between steps."""
    if isinstance(value, (list, collections.deque)):
        return [_copy(x) if isinstance(x, list) else x for x in value]
    if isinstance(value, dict):
        return dict(value)
    if isinstance(value, (set, frozenset)):
        return set(value)
    return value


def _show(v: Any) -> str:
    if isinstance(v, (ListNode, TreeNode, Node)):
        return f"the node holding {_show(v.val)}"
    text = json.dumps(_jsonable(v), default=str) if not isinstance(v, str) else repr(v)
    return text if len(text) <= 40 else text[:37] + "…"


class Tracer:
    def __init__(self, code: str, filename: str, params: List[str]) -> None:
        self.code = code
        self.filename = filename
        self.params = params
        self.shape = _shape(code)
        self.frames: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []  # values the code produced, in order (for the divergence finder)
        self.prev: Dict[str, Any] = {}  # name -> snapshot at the previous step
        self.order: List[str] = []
        self.truncated = False
        self.node_row: Dict[int, int] = {}
        self.node_order: List[Any] = []
        self.tree_ids: Dict[str, Dict[int, int]] = collections.defaultdict(dict)
        self.trees: Dict[str, Any] = {}  # name -> root, fixed when first seen
        self.alive: List[Any] = []
        self.last_line = 0

    # -- sys.settrace callbacks ----------------------------------------------------------------
    def global_trace(self, frame, event, arg):
        if frame.f_code.co_filename != self.filename or self.truncated:
            return None
        return self.local_trace

    def local_trace(self, frame, event, arg):
        if self.truncated:
            return None
        if event == "line":
            self.record(frame, frame.f_lineno)
        elif event == "return":
            chain = self._chain(frame)
            if frame.f_code.co_name not in ("<listcomp>", "<genexpr>", "<dictcomp>", "<setcomp>", "<lambda>"):
                if len(chain) > 1:  # the outermost return is compared as the answer, after serializing
                    self.events.append({"value": _jsonable(arg), "frame": len(self.frames), "line": frame.f_lineno,
                                        "what": f"{frame.f_code.co_name} returned {_show(arg)}"})
                self.record(frame, frame.f_lineno, f"`{frame.f_code.co_name}` returns {_show(arg)}.")
        return self.local_trace

    # -- snapshots ------------------------------------------------------------------------------
    def _chain(self, frame) -> List[Any]:
        chain = []
        while frame is not None and frame.f_code.co_filename == self.filename:
            chain.append(frame)
            frame = frame.f_back
        return chain[::-1]  # outermost first

    def _locals(self, chain) -> Dict[str, Any]:
        merged: Dict[str, Any] = {}
        for f in chain:
            for k, v in f.f_locals.items():
                if k == "self" or k.startswith("__") or callable(v) and not isinstance(v, (list, dict, set)):
                    continue
                merged[k] = v
        for k in merged:
            if k not in self.order:
                self.order.append(k)
        return {k: merged[k] for k in sorted(merged, key=lambda k: (k not in self.params, self.order.index(k)))}

    def _walk_linked(self, head: Any) -> None:
        row = None
        n, hops = head, 0
        while n is not None and hops < 200:
            if id(n) in self.node_row:
                break
            if row is None:
                row = max(self.node_row.values(), default=-1) + 1
            self.node_row[id(n)] = row
            self.node_order.append(n)
            n, hops = getattr(n, "next", None), hops + 1
        if n is not None and id(n) not in self.node_row:
            raise RecursionError("linked list too long to draw")
        # nodes created later (or a random pointer target) may join an existing list
        r = getattr(head, "random", None)
        if r is not None and id(r) not in self.node_row:
            self._walk_linked(r)

    @staticmethod
    def _in_tree(root: Any, node: Any) -> bool:
        stack = [root]
        while stack:
            n = stack.pop()
            if n is node:
                return True
            if n is not None:
                stack.extend((n.left, n.right))
        return False

    def record(self, frame, line: int, say: Optional[str] = None) -> None:
        if len(self.frames) >= MAX_FRAMES:
            self.truncated = True
            sys.settrace(None)
            return
        chain = self._chain(frame)
        local = self._locals(chain)
        v = Viz()
        seen_ids: Dict[int, str] = {}
        scalars: Dict[str, Any] = {}
        pointers: Dict[str, Dict[str, Any]] = collections.defaultdict(dict)
        marks: Dict[str, Dict[Any, str]] = collections.defaultdict(dict)
        linked_ptrs: Dict[str, Any] = {}
        tree_ptrs: Dict[str, Any] = {}
        changes: List[str] = []

        for name, val in local.items():
            if isinstance(val, SCALARS) and not (isinstance(val, str) and name in self._indexed()):
                scalars[name] = val
                continue
            if isinstance(val, (ListNode, Node)) and not getattr(val, "neighbors", None):
                self._walk_linked(val)
                linked_ptrs[name] = val
                continue
            if val is None and name in self.prev and isinstance(self.prev[name], (ListNode, Node)):
                linked_ptrs[name] = None
                continue
            if isinstance(val, TreeNode):
                tree = next((t for t, root in self.trees.items() if self._in_tree(root, val)), None)
                if tree is None:
                    tree = name
                    self.trees[name] = val
                if self.trees[tree] is not val or tree != name:
                    tree_ptrs.setdefault(tree, {})[name] = val
                continue
            if id(val) in seen_ids:
                continue  # another name for a container already drawn
            seen_ids[id(val)] = name
            if isinstance(val, str):
                v.array(name, val)
            elif isinstance(val, (dict,)):
                v.map(name, val)
            elif isinstance(val, (set, frozenset)):
                v.set(name, sorted(val, key=lambda x: (str(type(x)), x)) if _sortable(val) else list(val))
            elif isinstance(val, collections.deque):
                v.array(name, list(val))
            elif isinstance(val, list) and (name.lower() in DP_NAMES or name.lower().startswith("dp")) and (
                    all(isinstance(x, SCALARS) for x in val) or
                    all(isinstance(r, list) and all(isinstance(x, SCALARS) for x in r) for r in val)):
                v.dp(name, val)
            elif isinstance(val, list):
                if val and all(isinstance(r, (list, str)) for r in val) and \
                        all(isinstance(x, SCALARS) for r in val for x in r):
                    v.grid(name, val)
                elif name in self.shape.heaps:
                    v.heap(name, val)
                elif name in self.shape.appended and name in self.shape.popped:
                    v.stack(name, val)
                else:
                    v.array(name, val)
            else:
                continue
        drawn = {s["name"]: s for s in v.structs}

        # pointers: an int used as arr[i] is drawn on arr; grid[r][c] marks the cell
        for var, val in scalars.items():
            if isinstance(val, bool) or not isinstance(val, int):
                continue
            for arr in self.shape.pointers.get(var, []):
                s = drawn.get(arr)
                if s and (s["kind"] in ("array", "stack") or s["kind"] == "dp" and not any(isinstance(x, list) for x in s["obj"])) \
                        and -1 <= val <= len(s["obj"]):
                    pointers[arr][var] = val
        for g, r, c in self.shape.cells:
            s = drawn.get(g)
            rv, cv = scalars.get(r), scalars.get(c)
            if s and s["kind"] in ("grid", "dp") and isinstance(rv, int) and isinstance(cv, int) \
                    and 0 <= rv < len(s["obj"]) and 0 <= cv < len(s["obj"][rv]):
                marks[g][(rv, cv)] = "active"
        shown_vars = {k: x for k, x in scalars.items() if not any(k in pointers[a] for a in pointers)}
        if len(chain) > 1:
            shown_vars["depth"] = len(chain) - 1

        if self.node_order:
            k = 0
            while k < len(self.node_order):  # nodes reached through a `next` set since the last step
                for nxt in (getattr(self.node_order[k], "next", None), getattr(self.node_order[k], "random", None)):
                    if nxt is not None and id(nxt) not in self.node_row:
                        self._walk_linked(nxt)
                k += 1
            v.linked("nodes", self.node_order, rows=self.node_row)
            # pointers by node object
            pointers["nodes"] = dict(linked_ptrs)
            drawn["nodes"] = v.structs[-1]
        for tname, root in self.trees.items():
            v._register("tree", tname, (lambda r=root: r), ids=self.tree_ids[tname])
            if tname in tree_ptrs:
                pointers[tname] = tree_ptrs[tname]

        # narration: what changed since the previous step
        snap = {k: _copy(x) for k, x in local.items()}
        for k, x in snap.items():
            before = self.prev.get(k, _MISSING)
            changes.extend(_describe_change(k, before, x, any(k in p for p in pointers.values()), self.events,
                                            len(self.frames), self.last_line or line))
        self.prev = snap

        try:
            v.step(at="", say="", pointers={k: p for k, p in pointers.items() if p and k in drawn or k in self.trees and p},
                   marks={k: m for k, m in marks.items() if m}, vars=shown_vars)
        except Exception:  # noqa: BLE001 - drawing is best effort; fall back to variables only
            v.structs = [s for s in v.structs if s["kind"] in ("array", "map", "set", "stack", "grid", "dp")]
            v.step(at="", say="", vars=shown_vars)
        f = v.frames[-1]
        f.pop("at")
        f["line"] = line
        if say is None and not self.frames:
            say = "The call starts" + (" with " + ", ".join(f"`{k}` = {_show(x)}" for k, x in local.items()
                                                         if k in self.params) if self.params else "") + "."
        elif say is None:
            say = "; ".join(changes[:4]) + ("; …" if len(changes) > 4 else "") + "." if changes else f"On to line {line}."
            say = say[0].upper() + say[1:] if say[0] != "`" else say
        f["say"] = say
        self.last_line = line
        self.alive.append(local)  # keep objects alive so ids in the drawing stay unique
        self.frames.append(f)

    def _indexed(self) -> set:
        return {a for arrs in self.shape.pointers.values() for a in arrs}


class _Missing:
    pass


_MISSING = _Missing()


def _sortable(values: Any) -> bool:
    try:
        sorted(values)
        return True
    except TypeError:
        return False


def _describe_change(name: str, before: Any, after: Any, pointer: bool, events: List[Dict], frame_ix: int,
                     line: int) -> List[str]:
    def produced(value: Any, what: str) -> None:
        events.append({"value": _jsonable(value), "frame": frame_ix, "line": line, "what": what})

    if before is _MISSING:
        if isinstance(after, SCALARS):
            return [f"`{name}` = {_show(after)}"]
        return [f"`{name}` created"] if not isinstance(after, (ListNode, TreeNode, Node)) else []
    if isinstance(after, SCALARS) or isinstance(after, (ListNode, TreeNode, Node)):
        if before is after or (type(before) is type(after) and before == after):
            return []
        if isinstance(after, (ListNode, TreeNode, Node)) or isinstance(before, (ListNode, TreeNode, Node)):
            return [f"`{name}` moved to {'None' if after is None else _show(after.val)}"]
        return [f"`{name}` moved to {_show(after)}" if pointer else f"`{name}` became {_show(after)}"]
    if isinstance(after, list) and isinstance(before, list):
        if len(after) == len(before) + 1 and after[:-1] == before:
            produced(after[-1], f"{name}.append({_show(after[-1])})")
            return [f"`{name}` appended {_show(after[-1])}"]
        if len(after) == len(before) - 1 and after == before[:-1]:
            return [f"`{name}` popped {_show(before[-1])}"]
        if len(after) == len(before):
            diff = [i for i in range(len(after)) if after[i] != before[i]]
            for i in diff[:3]:
                produced(after[i], f"{name}[{i}] = {_show(after[i])}")
            return [f"`{name}[{i}]` became {_show(after[i])}" for i in diff[:2]] + \
                ([f"{len(diff) - 2} more cells of `{name}` changed"] if len(diff) > 2 else [])
        return [f"`{name}` now has {len(after)} items"] if after != before else []
    if isinstance(after, dict) and isinstance(before, dict):
        out = []
        for k in after:
            if k not in before or before[k] != after[k]:
                produced(after[k], f"{name}[{_show(k)}] = {_show(after[k])}")
                out.append(f"`{name}[{_show(k)}]` became {_show(after[k])}")
        out += [f"`{name}` dropped {_show(k)}" for k in before if k not in after]
        return out
    if isinstance(after, set) and isinstance(before, set):
        added = after - before
        for x in added:
            produced(x, f"{name}.add({_show(x)})")
        return [f"`{name}` gained {_show(x)}" for x in list(added)[:2]] + \
            [f"`{name}` lost {_show(x)}" for x in list(before - after)[:2]]
    return []


def trace(spec: Dict, code: str, raw_input: Dict[str, Any], filename: str = USER_FILENAME) -> Dict[str, Any]:
    if spec.get("design"):
        return {"error": "Visualizing your code isn't available for class-design problems yet."}
    fn = load_entry(spec, code, filename)
    args = build_args(spec["params"], raw_input)
    names = [p["name"] for p in spec["params"] if not p.get("input_only")]
    t = Tracer(code, filename, names)
    out: Dict[str, Any] = {}
    old = sys.gettrace()
    sys.settrace(t.global_trace)
    try:
        with redirect_stdout(io.StringIO()):
            result = fn(*args)
        mutated = spec.get("mutates")
        if mutated:
            result = args[names.index(mutated)]
        out["result"] = serialize(result, spec.get("returns"))
        t.events.append({"value": _jsonable(out["result"]), "frame": max(0, len(t.frames) - 1), "line": t.last_line,
                         "final": True, "what": f"returned {_show(out['result'])}"})
    except BaseException as exc:  # noqa: BLE001 - show the run up to the error
        sys.settrace(old)
        out["error_at"] = describe(exc, code) if filename == USER_FILENAME else {"message": str(exc)}
    finally:
        sys.settrace(old)
    out["frames"] = t.frames
    out["events"] = t.events
    out["truncated"] = t.truncated
    return out


def divergence(spec: Dict, code: str, raw_input: Dict[str, Any], mine: Optional[Dict] = None) -> Dict[str, Any]:
    """Compare the order in which both versions produce values (appends, cells and dict values written, sets
    gained, helper returns) and point at the first step where the learner's code differs."""
    mine = mine or trace(spec, code, raw_input)
    ref = trace(spec, spec["reference"], raw_input, REF_FILENAME)
    a, b = mine["events"], ref["events"]
    if a and b and a[-1].get("final") and b[-1].get("final"):
        if a[-1]["value"] == b[-1]["value"]:
            return {"index": None, "same_before": len(a)}
        if len(a) == 1 or len(b) == 1:  # one side keeps everything in plain variables: only the answers line up
            a, b = a[-1:], b[-1:]
    for i in range(min(len(a), len(b))):
        if a[i]["value"] != b[i]["value"]:
            return {"index": i, "frame": a[i]["frame"], "line": a[i]["line"], "mine": a[i]["value"],
                    "reference": b[i]["value"], "same_before": i, "mine_final": bool(a[i].get("final")),
                    "mine_what": a[i].get("what"), "reference_what": b[i].get("what"),
                    "reference_final": bool(b[i].get("final"))}
    if len(a) < len(b):
        return {"index": len(a), "frame": max(0, len(mine["frames"]) - 1), "line": None, "mine": None,
                "reference": b[len(a)]["value"], "same_before": len(a), "reference_final": bool(b[len(a)].get("final")),
                "reference_what": b[len(a)].get("what")}
    if len(a) > len(b):
        return {"index": len(b), "frame": a[len(b)]["frame"], "line": a[len(b)]["line"],
                "mine": a[len(b)]["value"], "reference": None, "same_before": len(b), "mine_what": a[len(b)].get("what")}
    return {"index": None, "same_before": len(a)}


def _finite(x: Any) -> Any:
    """JSON.parse rejects Infinity and NaN, which DP code uses a lot."""
    if isinstance(x, float) and (x != x or x in (float("inf"), float("-inf"))):
        return "inf" if x > 0 else "-inf" if x < 0 else "nan"
    if isinstance(x, list):
        return [_finite(v) for v in x]
    if isinstance(x, dict):
        return {k: _finite(v) for k, v in x.items()}
    return x


def trace_json(spec_json: str, code: str, input_json: str) -> str:
    sys.setrecursionlimit(3_000)
    try:
        spec, raw = json.loads(spec_json), json.loads(input_json)
        out = trace(spec, code, raw)
        try:
            out["divergence"] = divergence(spec, code, raw, out)
        except Exception:  # noqa: BLE001 - the drawing still helps without it
            out["divergence"] = None
        out.pop("events", None)
        return json.dumps(_finite(out), default=str)
    except BaseException as e:  # noqa: BLE001
        return json.dumps({"error": f"{type(e).__name__}: {e}"})
