class TrieNode:
    def __init__(self):
        self.children = {}  # char -> TrieNode
        self.word = None  # the word that ends at this node, if any


class Solution:
    def findWords(self, board: list[list[str]], words: list[str]) -> list[str]:
        root = TrieNode()
        for w in words:
            node = root
            for ch in w:
                node = node.children.setdefault(ch, TrieNode())
            node.word = w

        rows, cols = len(board), len(board[0])
        found = []

        def dfs(r, c, parent):
            ch = board[r][c]
            node = parent.children.get(ch)
            if node is None:
                return  # no remaining word continues with this letter
            if node.word is not None:
                found.append(node.word)
                node.word = None  # report each word only once
                return
            board[r][c] = "#"  # this cell is on the current path
            for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
                if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] != "#":
                    dfs(nr, nc, node)
            board[r][c] = ch  # free the cell for other paths
            if not node.children and node.word is None:
                del parent.children[ch]  # prune: nothing left to find below

        for r in range(rows):
            for c in range(cols):
                dfs(r, c, root)
        return found
