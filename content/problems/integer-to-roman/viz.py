def visualize(v, num):
    symbols = [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"), (100, "C"), (90, "XC"),
               (50, "L"), (40, "XL"), (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]
    v.array("symbols", [f"{s}={val}" for val, s in symbols])
    out = v.array("out", [])
    v.step(at="largest first", say=f"Build {num} from the 13 values (7 symbols plus the 6 subtractive pairs), "
           "always taking the largest one that still fits.", vars={"num": num})
    for k, (value, sym) in enumerate(symbols):
        if num < value:
            continue
        while num >= value:
            out.append(sym)
            num -= value
            v.step(at="out.append(sym)", say=f"{value} still fits: write {sym}. {num} left.",
                   pointers={"symbols": {"k": k}}, marks={"symbols": {k: "hit"}, "out": {len(out) - 1: "insert"}},
                   vars={"num": num})
    result = "".join(out)
    v.step(at='return "".join(out)', say=f"Nothing left: the numeral is {result}.", vars={"num": num})
    return result
