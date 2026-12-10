class Solution:
    def canConstruct(self, ransomNote: str, magazine: str) -> bool:
        left = list(magazine)
        for ch in ransomNote:
            if ch not in left:
                return False
            left.remove(ch)
        return True
