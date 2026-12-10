"""Turn Python exceptions in user code into a line number and a plain-English explanation."""
from __future__ import annotations

import re
import traceback
from typing import Dict, List, Optional

USER_FILENAME = "<solution>"


def user_line(exc: BaseException) -> Optional[int]:
    """Line number of the deepest traceback frame that belongs to the user's code."""
    line = None
    for frame in traceback.extract_tb(exc.__traceback__):
        if frame.filename == USER_FILENAME:
            line = frame.lineno
    if line is None and isinstance(exc, SyntaxError) and exc.filename == USER_FILENAME:
        line = exc.lineno
    return line


def explain(exc: BaseException, code_line: str = "") -> str:
    name = type(exc).__name__
    msg = str(exc)
    src = f" in `{code_line.strip()}`" if code_line.strip() else ""

    if isinstance(exc, IndexError):
        return (f"An index went out of range{src}. Check loop bounds and any `i + 1` / `i - 1` access: "
                "the last valid index is `len(x) - 1`, and an empty input has no valid index at all.")
    if isinstance(exc, KeyError):
        return (f"Key {msg} isn't in the dictionary{src}. Use `d.get(key, default)`, check `key in d` first, "
                "or use `collections.defaultdict` / `Counter`.")
    if isinstance(exc, AttributeError) and "NoneType" in msg:
        return (f"You used an attribute of `None`{src}. Usually a node (`.next`, `.left`, `.right`) is `None` "
                "at the end of a list or at a leaf. Check for `None` before following the pointer.")
    if isinstance(exc, TypeError) and "NoneType" in msg:
        return (f"A value was `None` where something else was expected{src}. A helper may be missing a "
                "`return`, or an in-place method such as `list.sort()` returned `None`.")
    if isinstance(exc, RecursionError):
        return ("The recursion went too deep. Either the base case is never reached (check it handles the "
                "smallest input) or the input is very deep, in which case an iterative version is needed.")
    if isinstance(exc, ZeroDivisionError):
        return f"Division by zero{src}. Guard the divisor, especially for empty inputs or zero counts."
    if isinstance(exc, UnboundLocalError):
        return (f"A variable was used before it was assigned{src}. It may only be set inside a branch or a loop "
                "that didn't run.")
    if isinstance(exc, NameError):
        return f"{msg}{src}. Check spelling, and that the name is defined before it's used."
    if isinstance(exc, TypeError):
        return f"Type mismatch{src}: {msg}."
    if isinstance(exc, ValueError):
        return f"Invalid value{src}: {msg}."
    if isinstance(exc, SyntaxError):
        return f"Syntax error: {exc.msg}. Check brackets, colons and indentation on or just before this line."
    return f"{name}{src}: {msg}"


def describe(exc: BaseException, user_code: str) -> Dict:
    line = user_line(exc)
    lines: List[str] = user_code.splitlines()
    code_line = lines[line - 1] if line and 0 < line <= len(lines) else ""
    message = exc.msg if isinstance(exc, SyntaxError) else str(exc)
    return {
        "type": type(exc).__name__,
        "message": re.sub(r"\s+", " ", message)[:500],
        "line": line,
        "explain": explain(exc, code_line),
    }
