def visualize(v, pattern, s):
    words = s.split()
    v.array("pattern", pattern)
    v.array("words", words)
    v.step(at="words = s.split()", say=f"Split the sentence into {len(words)} words; the pattern has {len(pattern)} letters.")
    if len(words) != len(pattern):
        v.step(at="if len(words) != len(pattern)",
               say=f"{len(pattern)} letters but {len(words)} words: they can't pair up one to one. False.")
        return False
    to_word = v.map("to_word", {})
    to_letter = v.map("to_letter", {})
    v.step(at="to_word, to_letter = {}, {}", say="Two maps: letter → word, and word → letter.")
    for i, (ch, w) in enumerate(zip(pattern, words)):
        ptr = {"pattern": {"i": i}, "words": {"i": i}}
        if to_word.get(ch, w) != w:
            v.step(at="if to_word.get(ch, w) != w or to_letter.get(w, ch) != ch",
                   say=f"'{ch}' already stands for \"{to_word[ch]}\", but here it lines up with \"{w}\". False.",
                   pointers=ptr, marks={"pattern": {i: "mismatch"}, "words": {i: "mismatch"}, "to_word": {ch: "miss"}}, vars={"ch": ch, "w": w})
            return False
        if to_letter.get(w, ch) != ch:
            v.step(at="if to_word.get(ch, w) != w or to_letter.get(w, ch) != ch",
                   say=f"\"{w}\" already belongs to '{to_letter[w]}', so '{ch}' can't use it too. False.",
                   pointers=ptr, marks={"pattern": {i: "mismatch"}, "words": {i: "mismatch"}, "to_letter": {w: "miss"}}, vars={"ch": ch, "w": w})
            return False
        known = ch in to_word
        to_word[ch] = w
        v.step(at="to_word[ch] = w",
               say=(f"'{ch}' → \"{w}\" again, as before." if known else f"New pair: '{ch}' ↔ \"{w}\"."),
               pointers=ptr, marks={"pattern": {i: "match"}, "words": {i: "match"}, "to_word": {ch: "hit" if known else "insert"}}, vars={"ch": ch, "w": w})
        to_letter[w] = ch
        v.step(at="to_letter[w] = ch", say=f"And \"{w}\" belongs to '{ch}'.", pointers=ptr,
               marks={"to_letter": {w: "hit" if known else "insert"}}, vars={"ch": ch, "w": w})
    v.step(at="return True", say="Every letter and word paired up consistently, both ways. The sentence follows the pattern.")
    return True
