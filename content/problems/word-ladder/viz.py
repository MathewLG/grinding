from collections import defaultdict, deque


def visualize(v, beginWord, endWord, wordList):
    if endWord not in wordList:
        v.step(at="if endWord not in wordList:", say=f'"{endWord}" isn\'t in the word list, so no ladder can end there: 0.')
        return 0
    words = ([beginWord] if beginWord not in wordList else []) + list(wordList)
    one = lambda x, y: sum(a != b for a, b in zip(x, y)) == 1
    G = "words (edge = one letter apart)"
    v.graph(G, words, [[x, y] for i, x in enumerate(words) for y in words[i + 1:] if one(x, y)])
    buckets = defaultdict(list)
    for word in wordList:
        for i in range(len(word)):
            buckets[word[:i] + "*" + word[i + 1:]].append(word)
    v.step(at="buckets = defaultdict(list)", say=f'Group words by pattern: "{wordList[0]}" goes into '
           + ", ".join(f'"{wordList[0][:i]}*{wordList[0][i + 1:]}"' for i in range(len(wordList[0])))
           + ". Words sharing a pattern are one letter apart, so a bucket lists neighbors without comparing pairs.")
    seen = {beginWord}
    queue = deque([(beginWord, 1)])
    level = {beginWord: 1}
    qv = [w for w, s in queue]
    v.array("queue", qv)
    while queue:
        word, steps = queue.popleft()
        mk = {w: "done" for w in seen}
        mk[word] = "active"
        if word == endWord:
            qv[:] = [w for w, s in queue]
            v.step(at="if word == endWord:", say=f'Reached "{endWord}" with {steps} words in the ladder. BFS pops words '
                   f"in order of ladder length, so no shorter ladder exists.", pointers={G: {"word": word}},
                   marks={G: {**mk, word: "match"}})
            return steps
        new = []
        for i in range(len(word)):
            key = word[:i] + "*" + word[i + 1:]
            for nxt in buckets[key]:
                if nxt not in seen:
                    seen.add(nxt)
                    queue.append((nxt, steps + 1))
                    level[nxt] = steps + 1
                    new.append(nxt)
            buckets[key] = []
        qv[:] = [w for w, s in queue]
        v.step(at="word, steps = queue.popleft()", say=f'Pop "{word}" ({steps} word' + ("" if steps == 1 else "s")
               + " so far). " + ((f"Its unseen neighbor {new[0]} joins" if len(new) == 1 else f"Its unseen neighbors {', '.join(new)} join")
                                 + f" the queue with {steps + 1}."
                                 if new else "It has no unseen neighbors."),
               pointers={G: {"word": word}}, vars={"steps": steps}, marks={G: {**mk, **{w: "insert" for w in new},
                                                        **{(word, w): "active" for w in new}}})
    v.step(at="return 0  # the queue ran dry", say=f'The queue is empty and "{endWord}" was never reached: no ladder exists.')
    return 0
