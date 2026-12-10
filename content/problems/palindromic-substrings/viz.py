def visualize(v, s):
    v.array("s", list(s))
    count = 0
    v.step(at="count = 0", say=f"Every palindrome has a center: a letter or a gap between letters. Count, for each of the "
           f"{2 * len(s) - 1} centers, how far it can grow.", vars={"count": 0})
    for center in range(2 * len(s) - 1):
        l, r = center // 2, (center + 1) // 2
        found = []
        while l >= 0 and r < len(s) and s[l] == s[r]:
            count += 1
            found.append(s[l:r + 1])
            l -= 1
            r += 1
        if not found:
            continue
        where = f"letter {center // 2}" if center % 2 == 0 else f"the gap between {center // 2} and {center // 2 + 1}"
        v.step(at="count += 1  # s[l:r + 1]", say=f"Center on {where}: " + ", ".join(f'"{p}"' for p in found)
               + f" ({len(found)} palindrome{'s' if len(found) > 1 else ''}). Total {count}.",
               ranges={"s": [l + 1, r - 1]}, marks={"s": {i: "match" for i in range(l + 1, r)}}, vars={"count": count})
    v.step(at="return count", say=f"{count} palindromic substrings in total.", vars={"count": count})
    return count
