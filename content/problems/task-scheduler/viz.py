import heapq
from collections import Counter, deque


def visualize(v, tasks, n):
    count = Counter(tasks)
    heap = [(-c, t) for t, c in count.items()]
    heapq.heapify(heap)
    H = "heap (most copies left on top)"
    v.heap(H, heap, show=lambda e: f"{e[1]}{-e[0]}")
    cool = {}
    v.map("cooling (task → ready after time)", cool)
    sched = []
    v.array("schedule", sched)
    cooling = deque()
    v.step(at="heapq.heapify(heap)", say=f"Count each task type ({', '.join(f'{t}×{c}' for t, c in sorted(count.items()))}). "
           f"Always run the type with the most copies left: it's the one most likely to force idle time later. "
           f"After running, a type cools down for n = {n} slots.", pointers={H: {"top": 0}})
    time = 0
    budget = [90]

    def show(at, say, **kw):
        cool.clear()
        cool.update({t: r for r, _, t in cooling})
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at=at, say=say, **kw)

    while heap or cooling:
        time += 1
        if heap:
            c, t = heapq.heappop(heap)
            left = c + 1
            sched.append(t)
            if left:
                cooling.append((time + n, left, t))
            show("left = heapq.heappop(heap) + 1", f"Time {time}: run {t} (it had the most copies left). "
                 + (f"{-left} left; it may run again at time {time + n + 1}." if left else f"That was the last {t}."),
                 marks={"schedule": {len(sched) - 1: "insert"}}, vars={"time": time})
        else:
            start = time
            time = cooling[0][0]
            sched.extend(["idle"] * (time - start + 1))
            show("time = cooling[0][0]", (f"Time {start}" if time == start else f"Times {start}–{time}") + ": every remaining type is cooling "
                 f"down, so the CPU idles. {cooling[0][2]} may run again at time {time + 1}.", marks={"schedule": {i: "skip" for i in range(len(sched) - (time - start + 1), len(sched))}},
                 vars={"time": time})
        if cooling and cooling[0][0] == time:
            r, left, t = cooling.popleft()
            heapq.heappush(heap, (left, t))
            j = heap.index((left, t))
            show("heapq.heappush(heap, cooling.popleft()[1])", f"At time {time}, {t}'s cooldown ends: it goes back into the heap "
                 f"and may run at time {time + 1}.", marks={H: {j: "insert"}}, vars={"time": time})
    show("return time", f"Every task has run. Total time: {time} slots ({len(tasks)} tasks, {time - len(tasks)} idle).",
         vars={"time": time})
    return time
