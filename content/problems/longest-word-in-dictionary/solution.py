class Solution:
    def longestWord(self, words: List[str]) -> str:
        trie = {}
        for w in words:
            node = trie
            for ch in w:
                node = node.setdefault(ch, {})
            node["$"] = w  # the word that ends here

        best = ""
        stack = [trie]
        while stack:
            node = stack.pop()
            for ch in sorted((c for c in node if c != "$"), reverse=True):
                child = node[ch]
                if "$" in child:  # only step onto nodes that finish a word
                    w = child["$"]
                    if len(w) > len(best) or (len(w) == len(best) and w < best):
                        best = w
                    stack.append(child)
        return best
