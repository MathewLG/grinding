from collections import deque


class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int:
        if endWord not in wordList:
            return 0
        seen = {beginWord}
        queue = deque([(beginWord, 1)])
        while queue:
            word, steps = queue.popleft()
            if word == endWord:
                return steps
            for nxt in wordList:  # compare against every word: O(N · L) per word popped
                if nxt not in seen and sum(x != y for x, y in zip(word, nxt)) == 1:
                    seen.add(nxt)
                    queue.append((nxt, steps + 1))
        return 0
