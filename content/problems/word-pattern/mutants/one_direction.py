class Solution:
    def wordPattern(self, pattern: str, s: str) -> bool:
        words = s.split()
        if len(words) != len(pattern):
            return False
        to_word = {}
        for ch, w in zip(pattern, words):
            if to_word.get(ch, w) != w:
                return False
            to_word[ch] = w
        return True
