def visualize(v, s):
    S = "s"
    v.array(S, s)
    lo = hi = 0
    v.step(at="lo = hi = 0", say="Track a range: lo = fewest '(' that could be open, hi = the most, over every way "
           "of reading the '*'s.", vars={"lo": 0, "hi": 0})
    for i, ch in enumerate(s):
        if ch == "(":
            lo, hi = lo + 1, hi + 1
            say = f"'(' at {i} opens one more in every reading: range [{lo}, {hi}]."
            at = 'lo, hi = lo + 1, hi + 1'
        elif ch == ")":
            lo, hi = lo - 1, hi - 1
            say = f"')' at {i} closes one in every reading: range [{lo}, {hi}]."
            at = 'lo, hi = lo - 1, hi - 1'
        else:
            lo, hi = lo - 1, hi + 1
            say = f"'*' at {i} can close one, open one, or be empty: range widens to [{lo}, {hi}]."
            at = "lo, hi = lo - 1, hi + 1  # '*' as ')' lowers the count, as '(' raises it"
        if hi < 0:
            v.step(at="return False  # too many ')' even if every '*' so far is '('",
                   say=f"')' at {i} leaves hi = {hi}: even reading every '*' as '(' there's nothing left to close.",
                   pointers={S: {"i": i}}, marks={S: {i: "miss"}}, vars={"lo": lo, "hi": hi})
            return False
        if lo < 0:
            say += f" A negative count means a ')' with nothing to close, so those readings are dropped: lo = 0."
            lo = 0
        v.step(at=at, say=say, pointers={S: {"i": i}}, marks={S: {i: "active"}}, vars={"lo": lo, "hi": hi})
    ok = lo == 0
    v.step(at="return lo == 0  # some choice closes every '('", say=(f"0 is in the range [{lo}, {hi}]: some reading "
           "of the stars leaves nothing open, so s is valid." if ok else f"Even the best reading leaves {lo} '(' open, "
           "so s is invalid."), vars={"lo": lo, "hi": hi})
    return ok
