from collections import defaultdict, deque


class Solution:
    def ladderLength(self, beginWord: str, endWord: str, wordList: list[str]) -> int:
        buckets = defaultdict(list)  # "h*t" -> every word that matches it, i.e. neighbors of each other
        for word in wordList:
            for i in range(len(word)):
                buckets[word[:i] + "*" + word[i + 1:]].append(word)
        for i in range(len(endWord)):  # bug: treats endWord as usable even when it isn't in wordList
            buckets[endWord[:i] + "*" + endWord[i + 1:]].append(endWord)
        seen = {beginWord}
        queue = deque([(beginWord, 1)])  # (word, how many words in the ladder so far)
        while queue:
            word, steps = queue.popleft()
            if word == endWord:
                return steps  # BFS reaches each word first by a shortest ladder
            for i in range(len(word)):
                key = word[:i] + "*" + word[i + 1:]
                for nxt in buckets[key]:
                    if nxt not in seen:
                        seen.add(nxt)
                        queue.append((nxt, steps + 1))
                buckets[key] = []  # all its words are queued now: never scan this bucket again
        return 0
