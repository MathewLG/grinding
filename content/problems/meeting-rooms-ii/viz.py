import heapq


def visualize(v, intervals):
    I, H = "meetings sorted by start", "ends (min-heap: when each room frees up)"
    srt = sorted(intervals)
    v.array(I, [f"[{a}, {b}]" for a, b in srt])
    ends = []
    v.heap(H, ends)
    v.step(at="ends = []  # min-heap of end times: one entry per room in use", say="Handle meetings in the order they "
           "start. The heap holds when each room frees up; its top is the room that frees up first.")
    for i, (start, end) in enumerate(srt):
        if ends and ends[0] <= start:
            freed = ends[0]
            heapq.heappop(ends)
            heapq.heappush(ends, end)
            v.step(at="heapq.heappop(ends)", say=f"[{start}, {end}] starts at {start}. The earliest room frees at "
                   f"{freed} ≤ {start}, so reuse it: replace {freed} with {end}. Still {len(ends)} room"
                   + ("" if len(ends) == 1 else "s") + ".", pointers={I: {"i": i}}, marks={I: {i: "active"}},
                   vars={"rooms": len(ends)})
        else:
            why = (f"Every room is busy past {start} (the earliest frees at {ends[0]})" if ends else
                   "No room is in use yet")
            heapq.heappush(ends, end)
            v.step(at="heapq.heappush(ends, end)", say=f"[{start}, {end}] starts at {start}. {why}, so open a new room: "
                   f"{len(ends)} room" + ("" if len(ends) == 1 else "s") + ".", pointers={I: {"i": i}},
                   marks={I: {i: "insert"}}, vars={"rooms": len(ends)})
    v.step(at="return len(ends)", say=("1 room was" if len(ends) == 1 else f"{len(ends)} rooms were")
           + " needed at the busiest moment.", vars={"rooms": len(ends)})
    return len(ends)
