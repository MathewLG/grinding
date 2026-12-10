def visualize(v, s):
    chars = list(s)
    v.array("s", chars)
    best_l, best_r = 0, 0
    v.step(at="best_l, best_r = 0, 0", say=f'Every palindrome has a center: a letter (odd length) or the gap between two '
           f"letters (even length). {len(s)} letters give {2 * len(s) - 1} centers. Start with \"{s[0]}\".",
           ranges={"s": [0, 0]})
    for center in range(2 * len(s) - 1):
        l, r = center // 2, (center + 1) // 2
        while l >= 0 and r < len(s) and s[l] == s[r]:
            l -= 1
            r += 1
        length = r - l - 1
        where = f"letter {center // 2}" if center % 2 == 0 else f"the gap between {center // 2} and {center // 2 + 1}"
        found = s[l + 1:r]
        improved = length > best_r - best_l + 1
        if improved:
            best_l, best_r = l + 1, r - 1
        if length == 0 and not improved:
            continue  # nothing to show for an even center whose two letters differ
        v.step(at="while l >= 0 and r < len(s) and s[l] == s[r]:", say=f"Center on {where}: expand while both ends "
               f'match. Got "{found}" (length {length}).' + (f" New best." if improved else
               f' Not longer than "{s[best_l:best_r + 1]}".'),
               ranges={"s": [l + 1, r - 1]},
               marks={"s": {i: "match" for i in range(l + 1, r)}}, vars={"best": s[best_l:best_r + 1]})
    v.step(at="return s[best_l:best_r + 1]", say=f'The longest palindrome is "{s[best_l:best_r + 1]}".',
           ranges={"s": [best_l, best_r]})
    return s[best_l:best_r + 1]
