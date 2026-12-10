class Solution:
    def replaceWords(self, dictionary: List[str], sentence: str) -> str:
        trie = {}
        for root in dictionary:
            node = trie
            for ch in root:
                node = node.setdefault(ch, {})
            node["$"] = True  # a root ends here

        def shortest_root(word):
            node = trie
            best = word
            for i, ch in enumerate(word):
                if ch not in node:
                    break
                node = node[ch]
                if "$" in node:
                    best = word[:i + 1]
            return best

        return " ".join(shortest_root(w) for w in sentence.split())
