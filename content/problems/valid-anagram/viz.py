def visualize(v, s, t):
    v.array("s", s)
    v.array("t", t)
    if len(s) != len(t):
        v.step(at="if len(s) != len(t)",
               say=f"len(s) = {len(s)} but len(t) = {len(t)}. Anagrams must have the same length, so return False immediately.")
        return False
    count = v.map("count", {})
    v.step(at="count = {}", say="Same length. Now count how many times each letter appears in s.")
    for i, ch in enumerate(s):
        count[ch] = count.get(ch, 0) + 1
        v.step(at="count[ch] = count.get(ch, 0) + 1", say=f"s[{i}] = '{ch}' → count['{ch}'] is now {count[ch]}.",
               pointers={"s": {"i": i}}, marks={"count": {ch: "insert"}}, vars={"ch": ch})
    v.step(at="for ch in t", say="Every letter of t must 'spend' one of those counts. If a count is already 0, t has an extra letter.")
    for j, ch in enumerate(t):
        if count.get(ch, 0) == 0:
            v.step(at="if count.get(ch, 0) == 0",
                   say=f"t[{j}] = '{ch}', but count['{ch}'] is 0: t uses '{ch}' more often than s does. Not an anagram.",
                   pointers={"t": {"j": j}}, marks={"t": {j: "mismatch"}, "count": {ch: "miss"}}, vars={"ch": ch})
            return False
        count[ch] -= 1
        v.step(at="count[ch] -= 1", say=f"t[{j}] = '{ch}' uses one '{ch}': count['{ch}'] drops to {count[ch]}.",
               pointers={"t": {"j": j}}, marks={"count": {ch: "hit"}}, vars={"ch": ch})
    v.step(at="return True",
           say="Every letter of t matched a letter of s, and the lengths are equal, so all counts are back to 0. It's an anagram.")
    return True
