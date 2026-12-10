class Solution:
    def reorganizeString(self, s: str) -> str:
        count = collections.Counter(s)
        if max(count.values()) > (len(s) + 1) // 2:
            return ""  # the most common letter can't be spread out
        heap = [(-c, ch) for ch, c in count.items()]
        heapq.heapify(heap)
        out = []
        held = None  # the letter just used must sit out one turn
        while heap:
            c, ch = heapq.heappop(heap)  # the most common letter that's allowed now
            out.append(ch)
            if held:
                heapq.heappush(heap, held)
            held = (c + 1, ch) if c + 1 < 0 else None
        return "".join(out)
