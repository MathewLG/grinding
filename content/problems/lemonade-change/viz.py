def visualize(v, bills):
    v.array("bills", bills)
    five = ten = 0
    v.step(at="five = ten = 0", say="Keep count of the 5s and 10s in the till; they're the only bills that can be given back "
           "as change.", vars={"five": 0, "ten": 0})
    budget = [80]
    for i, b in enumerate(bills):
        if b == 5:
            five += 1
            at, say = "five += 1", "A 5 needs no change: one more 5 in the till."
        elif b == 10:
            if five == 0:
                v.step(at="return False  # owe 5", say="A 10 needs 5 back, and there's no 5: impossible.",
                       pointers={"bills": {"i": i}}, marks={"bills": {i: "miss"}}, vars={"five": five, "ten": ten})
                return False
            five -= 1
            ten += 1
            at, say = "ten += 1", "A 10: give back a 5, keep the 10."
        elif ten > 0 and five > 0:
            ten -= 1
            five -= 1
            at, say = "ten -= 1  # owe 15", "A 20: owe 15. Pay 10 + 5, keeping the 5s, which every later 10 or 20 may need."
        elif five >= 3:
            five -= 3
            at, say = "five -= 3", "A 20 with no 10 in the till: pay 5 + 5 + 5."
        else:
            v.step(at="return False  # can't make 15", say="A 20, but neither 10 + 5 nor 5 + 5 + 5 is available: impossible.",
                   pointers={"bills": {"i": i}}, marks={"bills": {i: "miss"}}, vars={"five": five, "ten": ten})
            return False
        if budget[0] > 0:
            budget[0] -= 1
            v.step(at=at, say=say, pointers={"bills": {"i": i}}, marks={"bills": {i: "done"}}, vars={"five": five, "ten": ten})
    v.step(at="return True", say="Every customer got correct change.", vars={"five": five, "ten": ten})
    return True
