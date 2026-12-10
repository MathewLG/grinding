class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        count = {}
        for ch in ransomNote:
            count[ch] = count.get(ch, 0) + 1
        for ch in magazine:
            if count.get(ch, 0) == 0:
                return False
            count[ch] -= 1
        return True
