def visualize(v, board):
    v.grid("board", [list(row) for row in board], blocks=3)
    rows, cols, boxes = {}, {}, {}
    v.map("rows", rows)
    v.map("cols", cols)
    v.map("boxes", boxes)
    v.step(at="rows = defaultdict(set)",
           say="Scan the board cell by cell. For each row, column and 3×3 box we keep the set of digits seen so far. "
               "A digit that's already in its row's, column's or box's set is a repeat.")
    done = {}
    for r in range(9):
        for c in range(9):
            d = board[r][c]
            if d == ".":
                continue
            box = (r // 3, c // 3)
            clash = [name for name, seen in (("row", d in rows.get(r, ())), ("column", d in cols.get(c, ())),
                                             ("box", d in boxes.get(box, ()))) if seen]
            if clash:
                where = []
                for rr in range(9):
                    for cc in range(9):
                        if (rr, cc) in done and board[rr][cc] == d and (
                                ("row" in clash and rr == r) or ("column" in clash and cc == c)
                                or ("box" in clash and (rr // 3, cc // 3) == box)):
                            where.append((rr, cc))
                marks = dict(done)
                marks.update({p: "mismatch" for p in where})
                marks[(r, c)] = "mismatch"
                v.step(at="return False  # d already appeared",
                       say=f"Cell ({r}, {c}) holds {d}, but {d} is already in this {' and '.join(clash)}"
                           f" (at {', '.join(str(p) for p in where)}). The board is invalid.",
                       marks={"board": marks, "rows": {r: "miss"} if "row" in clash else {},
                              "cols": {c: "miss"} if "column" in clash else {},
                              "boxes": {box: "miss"} if "box" in clash else {}},
                       vars={"r": r, "c": c, "d": d, "box": box})
                return False
            rows.setdefault(r, set()).add(d)
            cols.setdefault(c, set()).add(d)
            boxes.setdefault(box, set()).add(d)
            marks = dict(done)
            marks[(r, c)] = "insert"
            v.step(at="boxes[box].add(d)",
                   say=f"Cell ({r}, {c}) holds {d}: not yet in row {r}, column {c} or box {box}. Record it in all three.",
                   marks={"board": marks, "rows": {r: "insert"}, "cols": {c: "insert"}, "boxes": {box: "insert"}},
                   vars={"r": r, "c": c, "d": d, "box": box})
            done[(r, c)] = "done"
    v.step(at="return True", say="Every filled cell was checked and nothing repeated: the board is valid.",
           marks={"board": dict(done)})
    return True
