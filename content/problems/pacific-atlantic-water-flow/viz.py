def visualize(v, heights):
    rows, cols = len(heights), len(heights[0])
    v.grid("heights", heights)
    budget = [55]

    def reach(starts, name, mark, other=None):
        seen = set(starts)
        stack = list(starts)

        def marks(cur=None):
            m = {}
            for p in other or ():
                m[p] = "active"
            for p in seen:
                m[p] = "match" if other and p in other else mark
            if cur:
                m[cur] = "push"
            return {"heights": m}

        v.step(at=("pacific = reach(" if name == "Pacific" else "atlantic = reach("),
               say=f"Start from every {name} border cell: water there flows straight into the {name}. Now walk uphill: "
                   "a neighbor at least as high can drain into a cell we've reached.", marks=marks())
        while stack:
            r, c = stack.pop()
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and (nr, nc) not in seen and heights[nr][nc] >= heights[r][c]:
                    seen.add((nr, nc))
                    stack.append((nr, nc))
                    if budget[0] > 0:
                        budget[0] -= 1
                        v.step(at="heights[nr][nc] >= heights[r][c]", say=f"({nr}, {nc}) has height {heights[nr][nc]} ≥ "
                               f"{heights[r][c]} at ({r}, {c}): its water can flow down into ({r}, {c}) and on to the {name}.",
                               marks=marks((nr, nc)))
        return seen

    pac = reach([(0, c) for c in range(cols)] + [(r, 0) for r in range(rows)], "Pacific", "hit")
    atl = reach([(rows - 1, c) for c in range(cols)] + [(r, cols - 1) for r in range(rows)], "Atlantic", "active", pac)
    both = sorted(pac & atl)
    v.step(at="return [[r, c] for r, c in sorted(pacific & atlantic)]", say=f"{len(both)} cell(s) were reached from both oceans: "
           "their water can flow to either.", marks={"heights": {p: "match" for p in both}})
    return [[r, c] for r, c in both]
