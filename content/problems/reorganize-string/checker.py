def check(inp, expected, actual):
    """Any arrangement with no two equal neighbours is accepted; "" only when none exists."""
    s = inp["s"]
    if expected == "":
        return actual == ""
    if not isinstance(actual, str) or sorted(actual) != sorted(s):
        return False
    return all(a != b for a, b in zip(actual, actual[1:]))
