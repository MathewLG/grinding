def visualize(v, ransomNote, magazine):
    v.array("magazine", magazine)
    v.array("ransomNote", ransomNote)
    count = v.map("count", {})
    v.step(at="count = {}", say="First count the letters the magazine offers.")
    for i, ch in enumerate(magazine):
        count[ch] = count.get(ch, 0) + 1
        v.step(at="count[ch] = count.get(ch, 0) + 1", say=f"magazine[{i}] = '{ch}': {count[ch]} available now.",
               pointers={"magazine": {"i": i}}, marks={"count": {ch: "insert"}}, vars={"ch": ch})
    for j, ch in enumerate(ransomNote):
        if count.get(ch, 0) == 0:
            v.step(at="if count.get(ch, 0) == 0",
                   say=f"The note needs '{ch}' at position {j}, but the magazine has no '{ch}' left. Can't build it.",
                   pointers={"ransomNote": {"j": j}}, marks={"ransomNote": {j: "mismatch"}, "count": {ch: "miss"}}, vars={"ch": ch})
            return False
        count[ch] -= 1
        v.step(at="count[ch] -= 1", say=f"Cut out one '{ch}' for position {j}: {count[ch]} left.",
               pointers={"ransomNote": {"j": j}}, marks={"ransomNote": {j: "match"}, "count": {ch: "hit"}}, vars={"ch": ch})
    v.step(at="return True", say="Every letter of the note found an unused letter in the magazine.")
    return True
