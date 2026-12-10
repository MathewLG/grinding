def check(raw, expected, actual):
    """Any shortest window is accepted: same length as the reference's, a real substring of s, and it covers t."""
    if not isinstance(actual, str) or len(actual) != len(expected):
        return False
    if expected == "":
        return actual == ""
    if actual not in raw["s"]:
        return False
    for ch in set(raw["t"]):
        if actual.count(ch) < raw["t"].count(ch):
            return False
    return True
