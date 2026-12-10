def visualize(v, nums):
    points = [0] * (max(nums) + 1)
    for x in nums:
        points[x] += x
    P = "points[v] (all copies of v)"
    v.array("nums", nums)
    v.dp(P, points)
    v.step(at="points[x] += x", say="Taking one copy of v deletes every v − 1 and v + 1, but not the other copies of v, so once "
           "you take v you may as well take all its copies. Sum them per value: points = "
           f"{points}. Now it's House Robber over values: no two neighbouring values.")
    skip, take = 0, 0
    for val in range(len(points)):
        skip, take = max(skip, take), skip + points[val]
        if points[val] or val == len(points) - 1:
            v.step(at="skip, take = max(skip, take), skip + points[v]", say=f"Value {val}: taking it earns {points[val]} on top of "
                   f"the best that skipped {val - 1} ({take - points[val]}) → {take}. Skipping it keeps the best so far → {skip}.",
                   marks={P: {val: "active"}}, vars={"skip": skip, "take": take})
    ans = max(skip, take)
    v.step(at="return max(skip, take)", say=f"The best total is {ans}.", vars={"skip": skip, "take": take})
    return ans
