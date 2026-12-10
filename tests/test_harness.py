import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "scripts"))

from harness import compare, runner, structures  # noqa: E402
from harness.viz import Viz, VizError, resolve_lines, run_viz  # noqa: E402

SPEC = {
    "fn": "add", "params": [{"name": "a", "type": "int"}, {"name": "b", "type": "int"}], "compare": "exact",
    "reference": "class Solution:\n    def add(self, a, b):\n        return a + b\n",
    "tests": [
        {"id": "t1", "input": {"a": 1, "b": 2}, "expected": 3, "tags": ["basic"], "visible": True},
        {"id": "t2", "input": {"a": -1, "b": 1}, "expected": 0, "tags": ["negatives"]},
    ],
}


def test_linked_list_roundtrip():
    assert structures.linked_to_list(structures.list_to_linked([1, 2, 3])) == [1, 2, 3]
    assert structures.list_to_linked([]) is None


def test_tree_roundtrip():
    values = [3, 9, 20, None, None, 15, 7]
    assert structures.tree_to_list(structures.list_to_tree(values)) == values
    assert structures.tree_to_list(structures.list_to_tree([])) == []


def test_compare_modes():
    assert compare.equal([0, 1], [1, 0], "unordered")
    assert not compare.equal([0, 1], [1, 0], "exact")
    assert compare.equal(0.1 + 0.2, 0.3, "float")
    assert not compare.equal(True, 1, "exact")
    assert compare.equal([[1, 2], [3]], [[3], [2, 1]], "unordered_deep")


def test_accepted_and_run_mode_only_visible():
    res = runner.run_suite(SPEC, SPEC["reference"], "run")
    assert res["status"] == "accepted" and res["total"] == 1


def test_wrong_answer_reports_tags():
    res = runner.run_suite(SPEC, "class Solution:\n    def add(self, a, b):\n        return abs(a) + b\n", "submit")
    assert res["status"] == "wrong_answer"
    assert res["failed_tags"] == ["negatives"]


def test_runtime_error_maps_to_user_line():
    code = "class Solution:\n    def add(self, a, b):\n        x = [1]\n        return x[5]\n"
    res = runner.run_suite(SPEC, code, "run")
    err = res["tests"][0]["error"]
    assert res["status"] == "runtime_error"
    assert err["type"] == "IndexError" and err["line"] == 4
    assert "x[5]" in err["explain"]


def test_compile_error():
    res = runner.run_suite(SPEC, "class Solution:\n    def add(self, a, b)\n        return 1\n", "run")
    assert res["status"] == "compile_error"
    assert res["error"]["line"] == 2


def test_stdout_is_captured():
    code = "class Solution:\n    def add(self, a, b):\n        print('hi', a)\n        return a + b\n"
    res = runner.run_suite(SPEC, code, "run")
    assert res["tests"][0]["stdout"] == "hi 1\n"


def test_custom_input_and_invalid_custom_input():
    res = runner.run_suite(SPEC, SPEC["reference"], "run", [{"a": 5, "b": 6}, {"a": 1}])
    custom = [t for t in res["tests"] if t["id"].startswith("custom")]
    assert custom[0]["passed"] and custom[0]["expected"] == 11
    assert custom[1].get("invalid_input")


def test_viz_resolves_unique_lines_and_rejects_ambiguous():
    frames = [{"at": "return a + b", "say": "x", "structs": [], "vars": {}}]
    assert resolve_lines(frames, SPEC["reference"])[0]["line"] == 3
    with pytest.raises(VizError):
        resolve_lines([{"at": "a", "say": "", "structs": [], "vars": {}}], SPEC["reference"])


def test_viz_snapshots_are_independent():
    v = Viz()
    arr = v.array("arr", [1])
    v.step(at="x", say="one")
    arr.append(2)
    v.step(at="x", say="two")
    assert v.frames[0]["structs"][0]["value"] == [1]
    assert v.frames[1]["structs"][0]["value"] == [1, 2]
    with pytest.raises(VizError):
        v.step(at="x", say="bad", pointers={"nope": {"i": 0}})


def test_run_json_roundtrip():
    out = json.loads(runner.run_json(json.dumps(SPEC), SPEC["reference"], "submit"))
    assert out["status"] == "accepted" and out["total"] == 2


def test_verifier_catches_broken_content():
    from content_lib import CONTENT, load_problem
    from verify_content import check_problem

    meta = load_problem(CONTENT / "problems" / "two-sum")
    assert check_problem(meta) == []
    meta["examples"][0]["output"] = [2, 3]
    meta["_files"]["brute"] = meta["_files"]["solution"]  # "brute" that is fast -> must be flagged
    meta["common_mistakes"][0]["code"] = meta["_files"]["solution"]  # mutant that passes -> flagged
    errs = " | ".join(check_problem(meta))
    assert "example 1" in errs
    assert "brute force should exceed" in errs
    assert "passes every test" in errs


def test_shrinker_finds_small_counterexample():
    from content_lib import CONTENT, build_spec, load_problem

    meta = load_problem(CONTENT / "problems" / "two-sum")
    spec = build_spec(meta)
    bad = (CONTENT / "problems" / "two-sum" / "mutants" / "insert_before_check.py").read_text()
    found = runner.find_small_failure(spec, bad)
    assert found is not None
    assert len(found["input"]["nums"]) <= 4
    assert runner.find_small_failure(spec, meta["_files"]["solution"]) is None


COUNTER = '''
class Counter2:
    def __init__(self, start):
        self.n = start
    def inc(self):
        self.n += 1
    def get(self):
        return self.n
'''


def test_design_ops_driver():
    spec = {"fn": "Counter2", "design": {"class": "Counter2"}, "reference": COUNTER, "compare": "exact",
            "params": [{"name": "ops", "type": "List[str]"}, {"name": "args", "type": "List[list]"}],
            "tests": [{"id": "t1", "input": {"ops": ["Counter2", "inc", "get"], "args": [[5], [], []]},
                       "tags": ["basic"], "visible": True}]}
    assert runner.run_suite(spec, COUNTER, "run")["status"] == "accepted"
    res = runner.run_suite(spec, COUNTER.replace("self.n += 1", "self.n += 2"), "run")
    assert res["status"] == "wrong_answer" and res["tests"][0]["actual"] == [None, None, 7]
    res = runner.run_suite(spec, "class Other: pass", "run")
    assert res["status"] == "compile_error" and "Counter2" in res["error"]["message"]


def test_design_pipeline_checks_intermediate_type():
    codec = '''
class Codec:
    def encode(self, strs):
        return "".join(f"{len(s)}#{s}" for s in strs)
    def decode(self, s):
        out, i = [], 0
        while i < len(s):
            j = s.index("#", i)
            n = int(s[i:j])
            out.append(s[j + 1:j + 1 + n])
            i = j + 1 + n
        return out
'''
    cheat = "class Codec:\n    def encode(self, strs):\n        return strs\n    def decode(self, s):\n        return s\n"
    spec = {"fn": "Codec", "reference": codec, "compare": "exact",
            "design": {"class": "Codec", "pipeline": [{"method": "encode", "returns": "str"}, {"method": "decode"}]},
            "params": [{"name": "strs", "type": "List[str]"}],
            "tests": [{"id": "t1", "input": {"strs": ["a#b", "", "12"]}, "tags": ["basic"], "visible": True}]}
    assert runner.run_suite(spec, codec, "run")["status"] == "accepted"
    res = runner.run_suite(spec, cheat, "run")
    assert res["status"] == "runtime_error" and "must return a str" in res["tests"][0]["error"]["message"]


def test_read_counter_separates_log_from_linear():
    ref = '''
class Solution:
    def search(self, nums, target):
        i = bisect.bisect_left(nums, target)
        return i if i < len(nums) and nums[i] == target else -1
'''
    linear = "class Solution:\n    def search(self, nums, target):\n        return nums.index(target) if target in nums else -1\n"
    loop = ("class Solution:\n    def search(self, nums, target):\n        for i, x in enumerate(nums):\n"
            "            if x == target:\n                return i\n        return -1\n")
    nums = list(range(0, 200000, 2))
    spec = {"fn": "search", "reference": ref, "compare": "exact",
            "params": [{"name": "nums", "type": "List[int]"}, {"name": "target", "type": "int"}],
            "perf": {"ratio": 1000, "floor_ms": 10000},  # timing can't fail: only the read count decides
            "probe": {"params": ["nums"], "limit": "2 * log2(n) + 4", "target": "O(log n)"},
            "tests": [{"id": "t1", "input": {"nums": nums, "target": 199998}, "tags": ["perf"], "visible": False}]}
    assert runner.run_suite(spec, ref, "submit")["status"] == "accepted"
    for code in (linear, loop):
        res = runner.run_suite(spec, code, "submit")
        assert res["status"] == "tle" and res["tests"][0]["too_many_reads"], res
        assert res["tests"][0]["reads"] >= 100000


def test_read_counter_charges_concatenation():
    from harness.probe import CountingList, Counter_
    c = Counter_()
    a, b = CountingList([1, 2], c), CountingList([3], c)
    assert a + b == [1, 2, 3] and c.reads == 3
    c.reads = 0
    assert [0] + a == [0, 1, 2] and c.reads == 2


def test_linked_viz_snapshots_next_pointers_and_node_pointers():
    from harness.structures import ListNode, list_to_linked
    from harness.viz import Viz
    head = list_to_linked([1, 2, 3])
    nodes = [head, head.next, head.next.next]
    v = Viz()
    v.linked("list", nodes)
    head.next.next = head  # 2 -> 1 (a backward link)
    v.step(at="x", say="s", pointers={"list": {"curr": nodes[1], "prev": None}}, marks={"list": {nodes[2]: "done"}})
    st = v.frames[0]["structs"][0]
    assert st["value"] == [[1, 1], [2, 0], [3, None]]
    assert st["pointers"] == {"curr": 1, "prev": -1} and st["marks"] == [[2, "done"]]
    stray = ListNode(9)
    head.next = stray
    import pytest
    with pytest.raises(Exception):
        v.step(at="x", say="s")


def test_input_only_param_builds_a_cycle():
    from harness.structures import build_args
    params = [{"name": "head", "type": "Optional[ListNode]", "cycle_to": "pos"}, {"name": "pos", "type": "int", "input_only": True}]
    (head,) = build_args(params, {"head": [3, 2, 0, -4], "pos": 1})
    assert head.next.next.next.next is head.next
    (head,) = build_args(params, {"head": [1, 2], "pos": -1})
    assert head.next.next is None


def test_node_in_param_passes_the_tree_node_holding_a_value():
    import pytest
    from harness.structures import build_args
    params = [{"name": "root", "type": "TreeNode"}, {"name": "p", "type": "TreeNode", "node_in": "root"}]
    root, p = build_args(params, {"root": [6, 2, 8, 0, 4], "p": 4})
    assert p is root.left.right
    with pytest.raises(ValueError):
        build_args(params, {"root": [6, 2, 8], "p": 5})


def test_random_list_copy_must_use_new_nodes():
    from harness.structures import list_to_random, serialize, Node
    head = list_to_random([[7, None], [13, 0], [11, 2]])
    try:
        serialize(head)
        raise AssertionError("returning the input must be rejected")
    except ValueError as exc:
        assert "ORIGINAL" in str(exc)
    a, b = Node(1), Node(2)
    a.next, a.random, b.random = b, b, b
    assert serialize(a) == [[1, 1], [2, 1]]


def test_tree_viz_keeps_node_ids_stable_across_frames():
    from harness.structures import list_to_tree
    from harness.viz import Viz
    root = list_to_tree([2, 1, 3])
    v = Viz()
    v.tree("t", root)
    v.step(at="x", say="s", pointers={"t": {"node": root.left}}, marks={"t": {root.right: "hit"}})
    root.left, root.right = root.right, root.left  # invert
    v.step(at="x", say="s")
    a, b = (f["structs"][0]["value"] for f in v.frames)
    assert a["nodes"] == [[0, 2, 1, 2], [1, 1, None, None], [2, 3, None, None]]
    assert b["nodes"] == [[0, 2, 2, 1], [2, 3, None, None], [1, 1, None, None]]
    assert v.frames[0]["structs"][0]["pointers"] == {"node": 1}


def test_fit_exponent_recovers_power_laws():
    from harness.runner import fit_exponent
    sizes = [100, 200, 400, 800]
    assert fit_exponent(sizes, [n * 0.01 for n in sizes]) == 1.0
    assert fit_exponent(sizes, [n * n * 1e-4 for n in sizes]) == 2.0
    assert fit_exponent([100], [1.0]) is None


def test_too_slow_perf_test_reports_a_growth_curve():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    from content_lib import build_spec, load_problem
    from harness import runner
    meta = load_problem(Path(__file__).resolve().parent.parent / "content" / "problems" / "two-sum")
    res = runner.run_suite(build_spec(meta), meta["_files"]["brute"], "submit")
    perf = [t for t in res["tests"] if "perf" in t["tags"]][0]
    assert perf["tle"] and len(perf["growth"]["n"]) >= 2
    assert perf["growth"]["exponent"] > 1.5  # the brute force is quadratic


def test_bug_lines_point_at_the_mutated_lines():
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
    from build_content import bug_lines
    ref = "def f(x):\n    if x > 0:  # positive\n        return 1\n    return 0\n"
    assert bug_lines(ref, "def f(x):\n    if x >= 0:\n        return 1\n    return 0\n") == [2]
    assert bug_lines(ref, "def f(x):\n    if x > 0:\n        return 1\n") == [3]  # a deleted line marks its neighbour


def test_trie_viz_snapshots_children_and_word_ends():
    from harness.viz import Viz

    class N:
        def __init__(self):
            self.children, self.end = {}, False
    root = N()
    v = Viz()
    v.trie("t", root)
    node = root
    for ch in "at":
        node = node.children.setdefault(ch, N())
    node.end = True
    root.children["b"] = N()
    v.step(at="x", say="s", pointers={"t": {"node": node}}, marks={"t": {root.children["a"]: "active"}})
    val = v.frames[0]["structs"][0]["value"]
    assert val["root"] == 0
    labels = {n[0]: (n[1], n[2], n[3]) for n in val["nodes"]}
    assert labels[0][0] == "" and len(labels[0][2]) == 2
    assert ("t", True, []) in labels.values()
    assert v.frames[0]["structs"][0]["pointers"]["node"] == [k for k, x in labels.items() if x[0] == "t"][0]


def test_heap_viz_draws_the_list_as_its_implicit_tree():
    from harness.viz import Viz

    h = [-9, -5, -7, -1]
    v = Viz()
    v.heap("h", h, show=lambda x: -x)
    v.step(at="x", say="s", pointers={"h": {"top": 0}}, marks={"h": {3: "insert"}})
    s = v.frames[0]["structs"][0]
    assert s["kind"] == "heap"
    assert s["value"] == {"root": 0, "nodes": [[0, 9, 1, 2], [1, 5, 3, None], [2, 7, None, None], [3, 1, None, None]]}
    assert s["pointers"] == {"top": 0} and s["marks"] == [[3, "insert"]]
    h.clear()
    v.step(at="x", say="s")
    assert v.frames[1]["structs"][0]["value"] == {"root": None, "nodes": []}


def test_calltree_viz_keeps_child_order_and_labels():
    from harness.viz import Viz

    class C:
        def __init__(self, label):
            self.label, self.kids, self.ok = label, [], False
    root = C("[]")
    v = Viz()
    v.calls("calls", root)
    b, a = C("[2]"), C("[1]")
    root.kids += [b, a]  # call order, not sorted
    a.ok = True
    v.step(at="x", say="s", pointers={"calls": {"call": a}})
    s = v.frames[0]["structs"][0]
    assert s["kind"] == "calltree"
    nodes = {n[0]: n for n in s["value"]["nodes"]}
    r = nodes[s["value"]["root"]]
    assert r[1] == "[]" and [nodes[c][1] for c in r[3]] == ["[2]", "[1]"]
    assert nodes[s["pointers"]["call"]][2] is True


def test_graph_nodes_round_trip_and_reject_original_nodes():
    import pytest
    from harness.structures import Node, deserialize, serialize

    adj = [[2, 4], [1, 3], [2, 4], [1, 3]]
    node = deserialize(adj, "Optional[GraphNode]")
    assert node.val == 1 and [m.val for m in node.neighbors] == [2, 4]
    with pytest.raises(ValueError, match="ORIGINAL"):
        serialize(node, "Optional[GraphNode]")
    copies = {i: Node(i) for i in range(1, 5)}
    for i, nbrs in enumerate(adj, 1):
        copies[i].neighbors = [copies[j] for j in nbrs]
    assert serialize(copies[1], "Optional[GraphNode]") == adj
    assert serialize(None, "Optional[GraphNode]") == []
    assert Node(3, []).neighbors == [] and Node(3).next is None


def test_graph_viz_snapshots_nodes_edges_and_edge_marks():
    from harness.viz import Viz

    nodes, edges = [0, 1], [[0, 1]]
    v = Viz()
    v.graph("g", nodes, edges, directed=True)
    nodes.append(2)
    edges.append([1, 2])
    v.step(at="x", say="s", pointers={"g": {"cur": 1}}, marks={"g": {2: "hit", (1, 2): "active"}})
    s = v.frames[0]["structs"][0]
    assert s["value"] == {"nodes": [0, 1, 2], "edges": [[0, 1], [1, 2]], "directed": True}
    assert s["pointers"] == {"cur": 1} and [[1, 2], "active"] in s["marks"] and [2, "hit"] in s["marks"]


def test_race_times_brute_and_reference_on_the_same_sizes():
    from content_lib import build_spec, load_problem
    from harness import race
    meta = load_problem(ROOT / "content" / "problems" / "two-sum")
    r = race.race(build_spec(meta), meta["_files"]["brute"])
    assert len(r["n"]) >= 2 and len(r["ms"]) == len(r["ref_ms"]) == len(r["n"])
    assert r["exponent"] > 1.5 and r["ms"][-1] > r["ref_ms"][-1]
    assert race.scaled({"n": 100, "dup": 100, "k": 3}, 25) == {"n": 25, "dup": 25, "k": 3}
    assert "error" in json.loads(race.race_json(json.dumps({**SPEC, "generator": None}), SPEC["reference"]))


def _problem(pid):
    from content_lib import build_spec, load_problem
    meta = load_problem(ROOT / "content" / "problems" / pid)
    return build_spec(meta), meta


def test_trace_draws_the_learners_code_with_inferred_pointers():
    from harness.trace import trace
    spec, meta = _problem("two-sum")
    out = trace(spec, meta["_files"]["solution"], {"nums": [2, 7, 11, 15], "target": 9})
    assert out["result"] == [0, 1] and not out["truncated"]
    kinds = {s["name"]: s["kind"] for s in out["frames"][-1]["structs"]}
    assert kinds == {"nums": "array", "seen": "map"}
    assert any(s.get("pointers") == {"i": 1} for f in out["frames"] for s in f["structs"])  # enumerate(nums) -> i
    assert any("`seen[2]` became 0" in f["say"] for f in out["frames"])


def test_trace_draws_linked_lists_and_pointers_to_nodes():
    from harness.trace import trace
    spec, meta = _problem("reverse-linked-list")
    out = trace(spec, meta["_files"]["solution"], {"head": [1, 2, 3]})
    assert out["result"] == [3, 2, 1]
    last = [s for s in out["frames"][-1]["structs"] if s["kind"] == "linked"][0]
    assert last["value"] == [[1, None], [2, 0], [3, 1]] and last["pointers"]["prev"] == 2


def test_divergence_points_at_the_first_differing_value():
    from harness.trace import divergence, trace_json
    spec, meta = _problem("two-sum")
    bad = (ROOT / "content" / "problems" / "two-sum" / "mutants" / "insert_before_check.py").read_text()
    d = divergence(spec, bad, {"nums": [2, 1, 3], "target": 4})
    assert d["mine"] == [0, 0] and d["mine_final"] and not d["reference_final"] and d["same_before"] == 1
    assert divergence(spec, meta["_files"]["solution"], {"nums": [2, 1, 3], "target": 4})["index"] is None
    out = json.loads(trace_json(json.dumps(spec), "class Solution:\n    def twoSum(self, nums, target):\n"
                                "        x = float('inf')\n        return [0, 1]\n", json.dumps({"nums": [1, 2], "target": 3})))
    assert any(f["vars"].get("x") == "inf" for f in out["frames"])  # JSON.parse can't read Infinity


def test_dp_intervals_unionfind_and_bits_snapshots():
    v = Viz()
    dp = [[0, 0], [0, 0]]
    parent = [0, 1, 1, 2]
    rows = [5, -1]
    v.dp("dp", dp, rows=["ε", "a"], cols=["ε", "b"])
    v.intervals("iv", [[1, 3], [2, 6]])
    v.union_find("uf", parent, hide=[0])
    v.bits("bits", rows, labels=["x", "y"], width=4)
    dp[1][1] = 1
    v.step(at="", say="", deps={"dp": {(1, 1): [(0, 0)]}}, pointers={"iv": {"t": 2}, "uf": {"a": 3}},
           marks={"iv": {1: "hit"}, "bits": {(0, 2): "insert"}})
    d, iv, uf, bits = v.frames[0]["structs"]
    assert d["value"] == [[0, 0], [0, 1]] and d["deps"] == [[[1, 1], [[0, 0]]]] and d["row_labels"] == ["ε", "a"]
    assert iv["value"] == [[1, 3], [2, 6]] and iv["pointers"] == {"t": 2} and iv["marks"] == [[1, "hit"]]
    assert uf["value"] == {"ids": [1, 2, 3], "nodes": [1, 2, 3], "parent": [0, 0, 1]} and uf["pointers"] == {"a": 3}
    assert bits["value"] == {"rows": [5, 15], "ints": [5, -1], "width": 4, "labels": ["x", "y"]}
    with pytest.raises(VizError):
        v.step(at="", say="", deps={"nope": {0: [1]}})


def test_sd_estimation_and_case_checks():
    import copy
    import sd_lib
    assert sd_lib.evaluate("ceil(log2(a) / log2(62)) + 2 ** 3 - 10 // 3", {"a": 62.0 ** 2}) == 2 + 8 - 3
    with pytest.raises(ValueError):
        sd_lib.evaluate("__import__('os')", {})
    data = sd_lib.load_all()
    case = data["cases"]["url-shortener"]
    assert sd_lib.check_case(case, data["components"], set(data["concepts"])) == []
    bad = copy.deepcopy(case)
    bad["flows"][0]["steps"][0]["to"] = "db"  # no client–db edge
    bad["estimation"]["outputs"][0]["stated"] = 5000  # formula gives ~1,157
    bad["stages"][1].pop("trigger")
    errs = " | ".join(sd_lib.check_case(bad, data["components"], set(data["concepts"])))
    assert "no edge client–db" in errs and "stated 5000" in errs and "needs a trigger" in errs
