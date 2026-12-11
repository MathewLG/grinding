def visualize(v, prices):
    v.array("prices", prices)
    profit = 0
    v.step(at="profit = 0", say="You may buy and sell as often as you like (holding one share at a time). Any trade from day "
           "a to day b earns the same as the sum of the day-to-day changes in between, so just collect every rise.",
           vars={"profit": 0})
    budget = [80]
    for i in range(1, len(prices)):
        if prices[i] > prices[i - 1]:
            profit += prices[i] - prices[i - 1]
            at, say, mark = ("profit += prices[i] - prices[i - 1]",
                             f"Day {i - 1} → {i}: {prices[i - 1]} → {prices[i]}, a rise of {prices[i] - prices[i - 1]}. Collect it.", "hit")
        else:
            at, say, mark = ("if prices[i] > prices[i - 1]:",
                             f"Day {i - 1} → {i}: {prices[i - 1]} → {prices[i]}, no rise. Don't hold through it.", "skip")
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at=at, say=say, ranges={"prices": [i - 1, i]}, marks={"prices": {i - 1: mark, i: mark}}, vars={"profit": profit})
    v.step(at="return profit", say=f"Total of all rises: {profit}.", vars={"profit": profit})
    return profit
