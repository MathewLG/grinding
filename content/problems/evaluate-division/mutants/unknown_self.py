class Solution:
    def calcEquation(self, equations: list[list[str]], values: list[float], queries: list[list[str]]) -> list[float]:
        graph = {}  # graph[a] = list of (b, a / b)
        for (a, b), k in zip(equations, values):
            graph.setdefault(a, []).append((b, k))
            graph.setdefault(b, []).append((a, 1 / k))  # the reverse edge: b / a = 1 / k

        def ratio(x, y):  # x / y, multiplying the edges along a path from x to y
            if x == y:
                return 1.0  # anything divided by itself
            if x not in graph or y not in graph:
                return -1.0  # a variable no equation mentions
            seen = {x}
            stack = [(x, 1.0)]  # (node, x / node)
            while stack:
                node, acc = stack.pop()
                if node == y:
                    return acc
                for nxt, k in graph[node]:
                    if nxt not in seen:
                        seen.add(nxt)
                        stack.append((nxt, acc * k))  # x / nxt = (x / node) · (node / nxt)
            return -1.0  # x and y are never linked by the equations

        return [ratio(x, y) for x, y in queries]
