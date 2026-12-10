def visualize(v, left, right):
    width = max(4, right.bit_length())
    cur = [left, right]
    v.bits("left and right", lambda: cur[:], labels=["left", "right"], width=width)
    shift = 0
    v.step(at="shift = 0", say=f"Counting from {left} to {right}, any bit position where left and right differ (and every "
           "position below it) takes both values 0 and 1 somewhere in the range, so it ANDs to 0. Only the common prefix "
           "of their binary forms survives.")
    while cur[0] != cur[1]:
        cur[0] >>= 1
        cur[1] >>= 1
        shift += 1
        v.step(at="shift += 1", say=f"They still differ: drop the lowest bit of both. left = {cur[0]}, right = {cur[1]}, "
               f"{shift} bit(s) dropped.", vars={"shift": shift})
    ans = cur[0] << shift
    v.step(at="return left << shift", say=f"left == right == {cur[0]}: that's the common prefix. Put back {shift} zero bit(s): "
           f"{ans}.", vars={"shift": shift, "answer": ans})
    return ans
