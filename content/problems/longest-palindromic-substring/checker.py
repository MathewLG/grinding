def check(inp, expected, actual):
    s = inp["s"]
    return isinstance(actual, str) and len(actual) == len(expected) and actual == actual[::-1] and actual in s
