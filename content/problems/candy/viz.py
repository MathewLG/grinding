def visualize(v, ratings):
    n = len(ratings)
    v.array("ratings", ratings)
    candies = [1] * n
    v.array("candies", candies)
    v.step(at="candies = [1] * n", say="Two rules: everyone gets at least 1, and a child rated higher than a neighbour gets more "
           "than that neighbour. Handle left neighbours in one pass and right neighbours in another.")
    budget = [70]
    for i in range(1, n):
        if ratings[i] > ratings[i - 1]:
            candies[i] = candies[i - 1] + 1
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at="candies[i] = candies[i - 1] + 1", say=f"Left pass: rating {ratings[i]} > {ratings[i - 1]} on the left, "
                       f"so child {i} needs {candies[i - 1]} + 1 = {candies[i]}.", pointers={"ratings": {"i": i}},
                       marks={"candies": {i: "insert", i - 1: "hit"}})
    v.step(at="for i in range(n - 2, -1, -1):", say="Left neighbours are satisfied. Now sweep from the right so that each child "
           "also beats a lower-rated right neighbour, without breaking what the left pass required.")
    for i in range(n - 2, -1, -1):
        if ratings[i] > ratings[i + 1]:
            old = candies[i]
            candies[i] = max(candies[i], candies[i + 1] + 1)
            if budget[0] > 0:
                budget[0] -= 1
                v.step(at="candies[i] = max(candies[i], candies[i + 1] + 1)", say=f"Right pass: rating {ratings[i]} > "
                       f"{ratings[i + 1]} on the right, so child {i} needs at least {candies[i + 1] + 1}; the left pass gave {old}. "
                       f"Keep the larger: {candies[i]}.", pointers={"ratings": {"i": i}},
                       marks={"candies": {i: "insert" if candies[i] != old else "done", i + 1: "hit"}})
    total = sum(candies)
    v.step(at="return sum(candies)", say=f"Both rules hold with the fewest candies: {total} in total.",
           marks={"candies": {i: "done" for i in range(n)}})
    return total
