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
            for i, ch in enumerate(word):
                if ch not in node:
                    return word  # no root is a prefix of word
                node = node[ch]
                if "$" in node:
                    return word[:i + 1]  # the first root we meet is the shortest
            return word  # the word ended before any root did

        return " ".join(shortest_root(w) for w in sentence.split())
