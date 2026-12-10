class Twitter:
    def __init__(self):
        self.time = 0
        self.tweets = []  # (time, user, tweetId) for every tweet ever posted
        self.following = {}

    def postTweet(self, userId: int, tweetId: int) -> None:
        self.time += 1
        self.tweets.append((self.time, userId, tweetId))

    def getNewsFeed(self, userId: int) -> list[int]:
        sources = self.following.get(userId, set()) | {userId}
        mine = [(t, tid) for t, u, tid in self.tweets if u in sources]  # scan every tweet
        mine.sort(reverse=True)
        return [tid for _, tid in mine[:10]]

    def follow(self, followerId: int, followeeId: int) -> None:
        self.following.setdefault(followerId, set()).add(followeeId)

    def unfollow(self, followerId: int, followeeId: int) -> None:
        self.following.get(followerId, set()).discard(followeeId)
