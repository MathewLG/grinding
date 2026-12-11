def visualize(v, n):
    powers = []
    p = 5
    while p <= n:
        powers.append(p)
        p *= 5
    v.array("powers of 5 ≤ n", powers)
    count = 0
    v.step(at="count = 0", say=f"A trailing zero needs a 10 = 2 × 5. {n}! has far more 2s than 5s, so count the factors "
           f"of 5 in 2, 3, ..., {n}.", vars={"n": n, "count": 0})
    for k, power in enumerate(powers):
        add = n // power
        count += add
        say = (f"{add} numbers up to {n} are multiples of {power}" +
               (": each gives one factor of 5." if k == 0 else f": each gives one more 5 on top of those already counted."))
        v.step(at="count += n // power", say=f"{say} count = {count}.", pointers={"powers of 5 ≤ n": {"power": k}},
               marks={"powers of 5 ≤ n": {k: "hit"}}, vars={"n": n, "power": power, "count": count})
    v.step(at="return count", say=f"{5 * powers[-1] if powers else 5} > {n}, so no more 5s: {n}! ends in {count} zeros.",
           vars={"n": n, "count": count})
    return count
