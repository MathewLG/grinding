class Solution:
    def wordPattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False
        to_word, to_letter = {}, {}
        for ch, w in zip(pattern, words):
            if to_word.get(ch, w) != w or to_letter.get(w, ch) != ch:
                return False
            to_word[ch] = w
            to_letter[w] = ch
        return True
