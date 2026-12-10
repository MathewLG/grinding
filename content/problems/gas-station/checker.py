def check(inp, expected, actual):
    gas, cost = inp["gas"], inp["cost"]
    n = len(gas)
    if expected == -1:
        return actual == -1
    if not isinstance(actual, int) or not 0 <= actual < n:
        return False
    tank = 0
    for k in range(n):  # any start that completes the loop is accepted
        i = (actual + k) % n
        tank += gas[i] - cost[i]
        if tank < 0:
            return False
    return True
