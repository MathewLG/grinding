class _Node:
    def __init__(self):
        self.children = {}
        self.word = None


def visualize(v, board, words):
    board = [list(row) for row in board]
    root = _Node()
    for w in words:
        node = root
        for ch in w:
            node = node.children.setdefault(ch, _Node())
        node.word = w
    v.grid("board", board)
    v.trie("trie", root, end="word")
    found = []
    v.array("found", found)
    rows, cols = len(board), len(board[0])
    budget = [150]
    path = []
    letters = []

    def show(at, say, node=None, cell=None, mark=None, tmark=None):
        if budget[0] <= 0:
            return
        budget[0] -= 1
        gm = {p: "active" for p in path}
        if cell is not None and mark:
            gm[cell] = mark
        tm = {node: tmark} if node is not None and tmark else {}
        v.step(at=at, say=say, pointers={"trie": {"node": node}} if node is not None else None,
               marks={"board": gm, "trie": tm})

    v.step(at="node.word = w", say=f"Put all {len(words)} words in one trie, storing each word on the node where it ends. "
           "Now one walk over the board can follow every word at once.", pointers={"trie": {"node": root}})

    def dfs(r, c, parent):
        ch = board[r][c]
        node = parent.children.get(ch)
        spelled = "".join(letters)
        if node is None:
            if path:
                show("return  # no remaining word continues", f"No remaining word starts with '{spelled}{ch}', so don't step "
                     f"onto ({r}, {c}).", parent, (r, c), "miss", "active")
            return
        path.append((r, c))
        letters.append(ch)
        if node.word is not None:
            found.append(node.word)
            show("found.append(node.word)", f"The path spells '{node.word}', and a word ends at this trie node: found it. "
                 "Clear it so another path can't report it again.", node, (r, c), "hit", "insert")
            node.word = None
        else:
            show('board[r][c] = "#"', f"'{spelled}{ch}' is a prefix of some word: keep going from ({r}, {c}). "
                 "The cell is marked used so this path can't step on it twice.", node, (r, c), "active", "active")
        board[r][c] = "#"
        for nr, nc in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            if 0 <= nr < rows and 0 <= nc < cols and board[nr][nc] != "#":
                dfs(nr, nc, node)
        board[r][c] = ch
        path.pop()
        letters.pop()
        if not node.children and node.word is None:
            del parent.children[ch]
            show("del parent.children[ch]", f"Everything below '{spelled}{ch}' has been found, so cut that branch off "
                 "the trie: later starts won't waste time on it.", parent, None, None, "done")

    for r in range(rows):
        for c in range(cols):
            dfs(r, c, root)
    v.step(at="return found", say=f"Every cell has been a starting point. Found {len(found)} of the {len(words)} words: "
           f"{', '.join(found) or 'none'}.", marks={"found": {i: "done" for i in range(len(found))}})
    return found
