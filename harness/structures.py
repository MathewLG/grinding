"""Helper data structures and (de)serialization between JSON values and Python objects."""
from __future__ import annotations

from collections import deque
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


def deserialize(value: Any, type_str: str) -> Any:
    t = _base(type_str)
    if t == "ListNode":
        return list_to_linked(value)
    if t == "TreeNode":
        return list_to_tree(value)
    if t == "List[ListNode]":
        return [list_to_linked(v) for v in value]
    return value


def build_args(params: List[Dict[str, Any]], raw_input: Dict[str, Any]) -> List[Any]:
    """Turn a JSON test input into call arguments. A param with `input_only` is part of the input (shown and
    editable) but not passed to the function; `cycle_to: <param>` links a linked list's tail to the node at that
    index (-1: no cycle)."""
    import copy
    built = {p["name"]: deserialize(copy.deepcopy(raw_input[p["name"]]), p["type"]) for p in params}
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
    if value is None and type_str and _base(type_str) in ("ListNode", "TreeNode"):
        return []
    if isinstance(value, ListNode):
        return linked_to_list(value)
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
