import heapq


def visualize(v, ops, args):
    time = 0
    tweets = {}
    following = {}
    shown_tweets = {}
    shown_follow = {}
    v.map("tweets (oldest → newest)", shown_tweets)
    v.map("following", shown_follow)
    heap = []
    H = "heap (newest candidate on top)"
    v.heap(H, heap, show=lambda e: e[1])
    feed = []
    v.array("feed", feed)
    T, F = "tweets (oldest → newest)", "following"
    out = [None]
    v.step(at="self.tweets = defaultdict(list)", say="Each user keeps their own tweets in posting order, with a global clock "
           "to compare times across users. A feed merges the newest tweets of the user and everyone they follow.")
    for op, a in zip(ops[1:], args[1:]):
        if op == "postTweet":
            u, tid = a
            time += 1
            tweets.setdefault(u, []).append((time, tid))
            shown_tweets[f"user {u}"] = [t for _, t in tweets[u]]
            v.step(at="self.tweets[userId].append((self.time, tweetId))", say=f"User {u} posts tweet {tid} at time {time}.",
                   marks={T: {f"user {u}": "insert"}})
            out.append(None)
        elif op in ("follow", "unfollow"):
            a_, b = a
            s = following.setdefault(a_, set())
            (s.add if op == "follow" else s.discard)(b)
            shown_follow[f"user {a_}"] = sorted(s)
            v.step(at=("self.following[followerId].add(followeeId)" if op == "follow" else
                       "self.following[followerId].discard(followeeId)"),
                   say=(f"User {a_} follows user {b}." if op == "follow" else
                        f"User {a_} unfollows user {b}. discard (not remove) does nothing if they weren't "
                        "following, so it can't raise an error."),
                   marks={F: {f"user {a_}": "insert" if op == "follow" else "skip"}})
            out.append(None)
        else:
            u = a[0]
            srcs = sorted(following.get(u, set()) | {u})
            heap.clear()
            feed.clear()
            for w in srcs:
                if tweets.get(w):
                    i = len(tweets[w]) - 1
                    t, tid = tweets[w][i]
                    heap.append((-t, tid, w, i))
            heapq.heapify(heap)
            v.step(at="heapq.heapify(heap)", say=f"Feed for user {u}: sources are {', '.join(map(str, srcs))}. Put each source's "
                   "newest tweet in a max-heap by time (only one per source, not all of them).",
                   pointers={H: {"top": 0}} if heap else None)
            while heap and len(feed) < 10:
                t, tid, w, i = heapq.heappop(heap)
                feed.append(tid)
                more = i > 0
                if more:
                    pt, nxt = tweets[w][i - 1]
                    heapq.heappush(heap, (-pt, nxt, w, i - 1))
                v.step(at="_, tid, u, i = heapq.heappop(heap)", say=f"The newest remaining tweet is {tid} (user {w}, time {-t}). "
                       + (f"User {w}'s next-newest, {tweets[w][i - 1][1]}, joins the heap." if more else
                          f"User {w} has no older tweets."), marks={"feed": {len(feed) - 1: "insert"}})
            v.step(at="return feed", say=(f"The feed: {feed}." if len(feed) < 10 else f"10 tweets: the feed is full.")
                   if feed else "Nobody in this feed has tweeted: the feed is empty.",
                   marks={"feed": {i: "done" for i in range(len(feed))}})
            out.append(list(feed))
    return out
