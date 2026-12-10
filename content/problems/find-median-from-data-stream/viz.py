import heapq


def visualize(v, ops, args):
    low, high = [], []
    L, Hh = "low half (max on top)", "high half (min on top)"
    v.heap(L, low, show=lambda x: -x)
    v.heap(Hh, high)
    out = [None]
    v.step(at="self.low = []", say="Split the numbers into a smaller half and a larger half. A max-heap holds the smaller "
           "half and a min-heap the larger one, so the two middle values sit on the two tops.")
    for op, a in zip(ops[1:], args[1:]):
        if op == "addNum":
            x = a[0]
            heapq.heappush(low, -x)
            v.step(at="heapq.heappush(self.low, -num)", say=f"addNum({x}): push it into the low half first.",
                   marks={L: {low.index(-x): "insert"}}, vars={"num": x})
            y = -heapq.heappop(low)
            heapq.heappush(high, y)
            v.step(at="heapq.heappush(self.high, -heapq.heappop(self.low))",
                   say=f"Move the largest of the low half ({y}) to the high half. Now everything in low is ≤ everything in high.",
                   marks={Hh: {high.index(y): "insert"}}, vars={"num": x})
            if len(high) > len(low):
                z = heapq.heappop(high)
                heapq.heappush(low, -z)
                v.step(at="heapq.heappush(self.low, -heapq.heappop(self.high))",
                       say=f"High now has more items than low. Move its smallest ({z}) back, so low has the same count or one extra.",
                       marks={L: {low.index(-z): "insert"}}, vars={"num": x})
            out.append(None)
        else:
            if len(low) > len(high):
                m = float(-low[0])
                v.step(at="return float(-self.low[0])", say=f"{len(low) + len(high)} numbers (odd): the median is the top of the low half, {m:g}.",
                       pointers={L: {"top": 0}}, marks={L: {0: "hit"}})
            else:
                m = (-low[0] + high[0]) / 2
                v.step(at="return (-self.low[0] + self.high[0]) / 2",
                       say=f"{len(low) + len(high)} numbers (even): average the two tops, ({-low[0]} + {high[0]}) / 2 = {m:g}.",
                       pointers={L: {"top": 0}, Hh: {"top": 0}}, marks={L: {0: "hit"}, Hh: {0: "hit"}})
            out.append(m)
    return out
