def check(inp, expected, actual):
    n, pairs = inp["numCourses"], inp["prerequisites"]
    if expected == []:
        return actual == []
    if not isinstance(actual, list) or sorted(actual) != list(range(n)):
        return False
    pos = {c: i for i, c in enumerate(actual)}
    return all(pos[b] < pos[a] for a, b in pairs)  # b must come before a
