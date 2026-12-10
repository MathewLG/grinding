class Solution:
    def replaceWords(self, dictionary: List[str], sentence: str) -> str:
        out = []
        for word in sentence.split():
            best = word
            for root in dictionary:
                if word.startswith(root) and len(root) < len(best):
                    best = root
            out.append(best)
        return " ".join(out)
