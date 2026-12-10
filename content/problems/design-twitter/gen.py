def generate(rng, n=8, users=0, heavy=False):
    """About n random operations over a few users (posts sometimes come in bursts). heavy=True: every user posts n tweets up front and follows
    everyone, then n news-feed requests (a brute force that scans all tweets per feed is slow)."""
    users = users or (3 if not heavy else 20)
    ops, args = ["Twitter"], [[]]
    tid = 100
    if heavy:
        for _ in range(n):
            for u in range(1, users + 1):
                tid += 1
                ops.append("postTweet"); args.append([u, tid])
        for a in range(1, users + 1):
            for b in range(1, users + 1):
                if a != b:
                    ops.append("follow"); args.append([a, b])
        for _ in range(n):
            ops.append("getNewsFeed"); args.append([rng.randint(1, users)])
        return {"ops": ops, "args": args}
    for _ in range(max(1, n)):
        k = rng.random()
        a, b = rng.randint(1, users), rng.randint(1, users)
        if k < 0.4:
            for _ in range(6 if rng.random() < 0.3 else 1):  # sometimes a burst, so feeds can pass 10 tweets
                tid += rng.randint(1, 5)
                ops.append("postTweet"); args.append([a, tid])
        elif k < 0.65:
            ops.append("getNewsFeed"); args.append([a])
        elif k < 0.85:
            ops.append("follow"); args.append([a, b])
        else:
            ops.append("unfollow"); args.append([a, b])
    if "getNewsFeed" not in ops:
        ops.append("getNewsFeed"); args.append([1])
    return {"ops": ops, "args": args}
