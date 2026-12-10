def check(inp, expected, actual):
    """Any happy string of the longest possible length is accepted."""
    if not isinstance(actual, str) or len(actual) != len(expected):
        return False
    if actual.count("a") > inp["a"] or actual.count("b") > inp["b"] or actual.count("c") > inp["c"]:
        return False
    if any(ch not in "abc" for ch in actual):
        return False
    return "aaa" not in actual and "bbb" not in actual and "ccc" not in actual
