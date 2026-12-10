class TrieNode:
    def __init__(self):
        self.children = {}  # char -> TrieNode
        self.end = False  # True if a word ends at this node


class WordDictionary:
    def __init__(self):
        self.root = TrieNode()

    def addWord(self, word: str) -> None:
        node = self.root
        for ch in word:
            node = node.children.setdefault(ch, TrieNode())
        node.end = True

    def search(self, word: str) -> bool:
        def dfs(node, i):  # can word[i:] be matched starting at node?
            if i == len(word):
                return node.end  # the whole pattern is used up: a word must end here
            ch = word[i]
            if ch == ".":
                return any(dfs(child, i + 1) for child in node.children.values())  # try every letter
            child = node.children.get(ch)
            return child is not None and dfs(child, i + 1)

        return dfs(self.root, 0)
