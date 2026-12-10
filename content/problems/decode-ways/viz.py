def pl(k, word):
    return f"{k} {word}" + ("" if k == 1 else "s")


def visualize(v, s):
    v.array("s", list(s))
    ways = [1, 0 if s[0] == "0" else 1]
    v.array("ways[i] (decodings of the first i digits)", ways)
    prev, cur = ways
    v.step(at='cur = 0 if s[0] == "0" else 1', say="The empty prefix has 1 decoding (nothing to decode). The first digit "
           + (f'is "0", which isn\'t a letter: 0 ways.' if s[0] == "0" else f'"{s[0]}" is one letter: 1 way.'),
           vars={"prev": prev, "cur": cur}, marks={"s": {0: "miss" if s[0] == "0" else "hit"}})
    for i in range(2, len(s) + 1):
        one = cur if s[i - 1] != "0" else 0
        pair = s[i - 2:i]
        two = prev if "10" <= pair <= "26" else 0
        prev, cur = cur, one + two
        ways.append(cur)
        say = (f'Digit {i - 1} is "{s[i - 1]}". As a one-digit letter: '
               + (f"{pl(one, 'way')} (the decodings of the first {pl(i - 1, 'digit')})" if s[i - 1] != "0" else '"0" alone isn\'t a letter, 0')
               + f'. As part of "{pair}": ' + (f"a letter, adding the {pl(two, 'decoding')} of the first {pl(i - 2, 'digit')}"
                                              if two or "10" <= pair <= "26" else "not a letter (needs 10-26), adding 0")
               + f". Total {cur}.")
        v.step(at="prev, cur = cur, ways", say=say, vars={"prev": prev, "cur": cur},
               marks={"s": {i - 1: "active", i - 2: "active" if "10" <= pair <= "26" else "skip"},
                      "ways[i] (decodings of the first i digits)": {i: "insert"}})
    v.step(at="return cur", say=f"{pl(cur, 'way')} to decode \"{s}\".", vars={"prev": prev, "cur": cur})
    return cur
