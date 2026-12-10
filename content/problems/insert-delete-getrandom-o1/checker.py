def check(inp, expected, actual):
    """insert/remove results must match exactly; getRandom must return a value that is in the set right then."""
    if not isinstance(actual, list) or len(actual) != len(expected):
        return False
    present = set()
    for op, args, exp, got in zip(inp["ops"], inp["args"], expected, actual):
        if op == "getRandom":
            if got not in present:
                return False
            continue
        if got != exp:
            return False
        if op == "insert":
            present.add(args[0])
        elif op == "remove":
            present.discard(args[0])
    return True
