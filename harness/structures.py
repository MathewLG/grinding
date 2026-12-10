"""Helper data structures and (de)serialization between JSON values and Python objects."""
from __future__ import annotations

from collections import deque
import weakref
from typing import Any, Dict, List, Optional


class ListNode:
    def __init__(self, val: int = 0, next: "Optional[ListNode]" = None):
        self.val = val
        self.next = next

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"ListNode({self.val})"


class TreeNode:
    def __init__(self, val: int = 0, left: "Optional[TreeNode]" = None, right: "Optional[TreeNode]" = None):
        self.val = val
        self.left = left
        self.right = right

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"TreeNode({self.val})"


class Node:
    """Two problems' `Node`: a linked-list node with a `random` pointer (Copy List with Random Pointer), and a graph
    node with a list of `neighbors` (Clone Graph). Node(val), Node(val, next, random) and Node(val, neighbors) work."""
    def __init__(self, x: int = 0, next: Any = None, random: "Optional[Node]" = None,
                 neighbors: "Optional[List[Node]]" = None, val: Any = None):
        if val is not None:
            x = val
        if isinstance(next, list):  # Node(val, neighbors), as written for graph problems
            next, neighbors = None, next
        self.val = x
        self.next = next
        self.random = random
        self.neighbors = neighbors if neighbors is not None else []

    def __repr__(self) -> str:  # pragma: no cover - debugging aid
        return f"Node({self.val})"


# Nodes built from test input. A returned node found here means the answer reused the input instead of copying it.
_INPUT_NODES: "weakref.WeakSet" = weakref.WeakSet()


def list_to_random(pairs: Optional[List[Any]]) -> Optional[Node]:
    """[[val, random_index or None], ...] -> head of a list with random pointers."""
    nodes = [Node(v) for v, _ in pairs or []]
    for i, (_, r) in enumerate(pairs or []):
        if i + 1 < len(nodes):
            nodes[i].next = nodes[i + 1]
        nodes[i].random = nodes[r] if r is not None else None
    for n in nodes:
        _INPUT_NODES.add(n)
    return nodes[0] if nodes else None


def random_to_list(head: Optional[Node]) -> List[Any]:
    nodes, index = [], {}
    while head is not None:
        if id(head) in index:
            raise ValueError("The returned list has a cycle (some node's .next points back into it)")
        if head in _INPUT_NODES:
            raise ValueError(f"The returned list contains an ORIGINAL node (value {head.val!r}): "
                             "the answer must be made of new nodes, a deep copy")
        index[id(head)] = len(nodes)
        nodes.append(head)
        head = head.next
    out = []
    for n in nodes:
        r = n.random
        if r is not None and id(r) not in index:
            raise ValueError(f"The random pointer of the copied node {n.val!r} points outside the copied list "
                             "(probably at an original node)")
        out.append([n.val, None if r is None else index[id(r)]])
    return out


def list_to_linked(values: Optional[List[Any]]) -> Optional[ListNode]:
    dummy = ListNode()
    tail = dummy
    for v in values or []:
        tail.next = ListNode(v)
        tail = tail.next
    return dummy.next


def linked_to_list(head: Optional[ListNode]) -> List[Any]:
    out = []
    seen = set()
    while head is not None:
        if id(head) in seen:
            raise ValueError(f"The returned linked list has a cycle: the node with value {head.val!r} is reached twice "
                             "(some node's .next points back into the list)")
        seen.add(id(head))
        out.append(head.val)
        head = head.next
    return out


def list_to_tree(values: Optional[List[Any]]) -> Optional[TreeNode]:
    """Level-order list (LeetCode style, None for gaps) -> tree."""
    if not values or values[0] is None:
        return None
    it = iter(values)
    root = TreeNode(next(it))
    queue = deque([root])
    while queue:
        node = queue.popleft()
        for side in ("left", "right"):
            try:
                v = next(it)
            except StopIteration:
                return root
            if v is not None:
                child = TreeNode(v)
                setattr(node, side, child)
                queue.append(child)
    return root


def tree_to_list(root: Optional[TreeNode]) -> List[Any]:
    if root is None:
        return []
    out: List[Any] = []
    queue = deque([root])
    while queue:
        node = queue.popleft()
        if node is None:
            out.append(None)
            continue
        out.append(node.val)
        queue.append(node.left)
        queue.append(node.right)
    while out and out[-1] is None:
        out.pop()
    return out


def _base(type_str: str) -> str:
    t = type_str.replace(" ", "")
    if t.startswith("Optional[") and t.endswith("]"):
        t = t[len("Optional["):-1]
    return t


def list_to_graph(adj: Optional[List[List[int]]]) -> Optional[Node]:
    """Adjacency lists of nodes 1..n ([[2, 4], [1, 3], ...]) -> node 1 of a connected graph (None if empty)."""
    nodes = [Node(i + 1) for i in range(len(adj or []))]
    for i, nbrs in enumerate(adj or []):
        nodes[i].neighbors = [nodes[j - 1] for j in nbrs]
    for n in nodes:
        _INPUT_NODES.add(n)
    return nodes[0] if nodes else None


def graph_to_list(node: Optional[Node]) -> List[List[int]]:
    """Node reachable graph -> adjacency lists ordered by value 1..n. Rejects original (input) nodes."""
    if node is None:
        return []
    seen: Dict[int, Node] = {}
    queue = deque([node])
    seen[id(node)] = node
    while queue:
        n = queue.popleft()
        if n in _INPUT_NODES:
            raise ValueError(f"The returned graph contains an ORIGINAL node (value {n.val!r}): "
                             "the answer must be made of new nodes, a deep copy")
        for m in getattr(n, "neighbors", None) or []:
            if id(m) not in seen:
                seen[id(m)] = m
                queue.append(m)
    by_val: Dict[Any, Node] = {}
    for n in seen.values():
        if n.val in by_val:
            raise ValueError(f"The returned graph has two different nodes with value {n.val!r}")
        by_val[n.val] = n
    if sorted(by_val) != list(range(1, len(by_val) + 1)):
        raise ValueError("The returned graph's values should be 1..n, like the input's")
    return [[m.val for m in by_val[v].neighbors] for v in range(1, len(by_val) + 1)]


def deserialize(value: Any, type_str: str) -> Any:
    t = _base(type_str)
    if t == "ListNode":
        return list_to_linked(value)
    if t == "Node":
        return list_to_random(value)
    if t == "GraphNode":
        return list_to_graph(value)
    if t == "TreeNode":
        return list_to_tree(value)
    if t == "List[ListNode]":
        return [list_to_linked(v) for v in value]
    return value


def find_tree_node(root: Optional[TreeNode], val: Any, name: str = "node") -> TreeNode:
    """The first node (in level order) of the tree holding val."""
    queue = [root] if root is not None else []
    for node in queue:
        if node.val == val:
            return node
        queue += [c for c in (node.left, node.right) if c is not None]
    raise ValueError(f"{name} = {val!r} is not a value in the tree")


def build_args(params: List[Dict[str, Any]], raw_input: Dict[str, Any]) -> List[Any]:
    """Turn a JSON test input into call arguments. A param with `input_only` is part of the input (shown and
    editable) but not passed to the function; `cycle_to: <param>` links a linked list's tail to the node at that
    index (-1: no cycle); `node_in: <tree param>` turns a value into the node of that tree holding it."""
    import copy
    built = {p["name"]: copy.deepcopy(raw_input[p["name"]]) if p.get("node_in")
             else deserialize(copy.deepcopy(raw_input[p["name"]]), p["type"]) for p in params}
    for p in params:
        if p.get("node_in"):  # the input gives a value; pass the node of that tree holding it
            built[p["name"]] = find_tree_node(built[p["node_in"]], built[p["name"]], p["name"])
    for p in params:
        if p.get("cycle_to"):
            pos = raw_input[p["cycle_to"]]
            head = built[p["name"]]
            if head is not None and pos is not None and pos >= 0:
                nodes = []
                node = head
                while node:
                    nodes.append(node)
                    node = node.next
                if pos >= len(nodes):
                    raise ValueError(f"{p['cycle_to']} = {pos} is past the end of the list")
                nodes[-1].next = nodes[pos]
    return [built[p["name"]] for p in params if not p.get("input_only")]


def serialize(value: Any, type_str: Optional[str] = None) -> Any:
    """Python object -> JSON-friendly value (used for actual outputs). With the declared return type, an empty
    linked list or tree (None) becomes []."""
    if value is None and type_str and _base(type_str) in ("ListNode", "TreeNode", "Node", "GraphNode"):
        return []
    if type_str and _base(type_str) == "GraphNode":
        return graph_to_list(value)
    if isinstance(value, ListNode):
        return linked_to_list(value)
    if isinstance(value, Node):
        return random_to_list(value)
    if isinstance(value, TreeNode):
        return tree_to_list(value)
    if isinstance(value, tuple):
        return [serialize(v) for v in value]
    if isinstance(value, list):
        return [serialize(v) for v in value]
    if isinstance(value, (set, frozenset)):
        try:
            return sorted(serialize(v) for v in value)
        except TypeError:
            return [serialize(v) for v in value]
    if isinstance(value, dict):
        return {str(k): serialize(v) for k, v in value.items()}
    return value
