def visualize(v, matrix, target):
    rows, cols = len(matrix), len(matrix[0])
    flat = [x for row in matrix for x in row]
    v.array("matrix read row by row", flat)
    l, r = 0, rows * cols - 1
    gone = {}
    v.step(at="l, r = 0, rows * cols - 1",
           say=f"Each row starts above the previous row's end, so reading the {rows}×{cols} matrix row by row gives one sorted "
               f"list of {rows * cols} values. Binary-search positions 0..{rows * cols - 1}.",
           pointers={"matrix read row by row": {"l": l, "r": r}}, ranges={"matrix read row by row": [l, r]},
           vars={"l": l, "r": r})
    name = "matrix read row by row"
    while l <= r:
        mid = (l + r) // 2
        value = matrix[mid // cols][mid % cols]
        v.step(at="value = matrix[mid // cols][mid % cols]",
               say=f"mid = {mid} is row {mid} // {cols} = {mid // cols}, column {mid} % {cols} = {mid % cols}: value {value}.",
               pointers={name: {"l": l, "mid": mid, "r": r}}, ranges={name: [l, r]}, marks={name: dict(gone)},
               vars={"l": l, "r": r, "mid": mid, "row": mid // cols, "col": mid % cols, "value": value})
        if value == target:
            v.step(at="return True", say=f"Found {target} at row {mid // cols}, column {mid % cols}.",
                   marks={name: {**gone, mid: "match"}}, vars={"mid": mid})
            return True
        if value < target:
            for k in range(l, mid + 1):
                gone[k] = "skip"
            l = mid + 1
            v.step(at="l = mid + 1", say=f"{value} < {target}: discard positions up to {mid}.",
                   pointers={name: {"l": l, "r": r}}, ranges={name: [l, r]} if l <= r else None, marks={name: dict(gone)},
                   vars={"l": l, "r": r})
        else:
            for k in range(mid, r + 1):
                gone[k] = "skip"
            r = mid - 1
            v.step(at="r = mid - 1", say=f"{value} > {target}: discard positions from {mid} on.",
                   pointers={name: {"l": l, "r": r}}, ranges={name: [l, r]} if l <= r else None, marks={name: dict(gone)},
                   vars={"l": l, "r": r})
    v.step(at="return False", say=f"The range is empty: {target} isn't in the matrix.", marks={name: dict(gone)})
    return False
