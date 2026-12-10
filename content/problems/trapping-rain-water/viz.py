def visualize(v, height):
    v.array("height", height)
    water_at = v.array("water", [0] * len(height))
    l, r = 0, len(height) - 1
    left_max = right_max = 0
    water = 0
    v.step(at="water = 0",
           say="Water above bar i = min(tallest bar to its left, tallest to its right) − height[i]. "
               "We'll fill bars from both ends, always working on the side whose wall is lower.",
           pointers={"height": {"l": l, "r": r}}, vars={"left_max": 0, "right_max": 0, "water": 0})
    while l < r:
        if height[l] < height[r]:
            left_max = max(left_max, height[l])
            add = left_max - height[l]
            water += add
            water_at[l] = add
            v.step(at="water += left_max - height[l]",
                   say=f"height[l] = {height[l]} < height[r] = {height[r]}, so there's a wall of at least {height[r]} on the right. "
                       f"The left side is the limit: the tallest bar on the left is {left_max}, so bar {l} holds "
                       f"{left_max} − {height[l]} = {add}.",
                   pointers={"height": {"l": l, "r": r}, "water": {"l": l}},
                   marks={"water": {l: "insert" if add else "done"}},
                   vars={"left_max": left_max, "right_max": right_max, "water": water})
            l += 1
        else:
            right_max = max(right_max, height[r])
            add = right_max - height[r]
            water += add
            water_at[r] = add
            v.step(at="water += right_max - height[r]",
                   say=f"height[r] = {height[r]} ≤ height[l] = {height[l]}, so the left side has a wall at least that tall. "
                       f"The right side is the limit: the tallest bar on the right is {right_max}, so bar {r} holds "
                       f"{right_max} − {height[r]} = {add}.",
                   pointers={"height": {"l": l, "r": r}, "water": {"r": r}},
                   marks={"water": {r: "insert" if add else "done"}},
                   vars={"left_max": left_max, "right_max": right_max, "water": water})
            r -= 1
    v.step(at="return water", say=f"The pointers met at the tallest bar, which holds nothing. Total water: {water}.",
           vars={"left_max": left_max, "right_max": right_max, "water": water})
    return water
