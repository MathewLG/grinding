class TrieNode:
    def __init__(self):
        self.children = {}  # char -> TrieNode
        self.end = False  # True if a word ends at this node


class Trie:
    def __init__(self):
        self.root = TrieNode()

    def insert(self, word: str) -> None:
        node = self.root
        for ch in word:
            if ch not in node.children:
                node.children[ch] = TrieNode()  # extend the path only where it's missing
            node = node.children[ch]
        node.end = True  # the word ends here

    def _walk(self, s):
        node = self.root
        for ch in s:
            if ch not in node.children:
                return None  # the path breaks: no stored word starts with s
            node = node.children[ch]
        return node

    def search(self, word: str) -> bool:
        node = self._walk(word)
        return node is not None and node.end  # the path must exist AND end a word

    def startsWith(self, prefix: str) -> bool:
        return self._walk(prefix) is not None  # any path is a prefix of some word
