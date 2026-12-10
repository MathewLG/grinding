class Solution:
    def canFinish(self, numCourses: int, prerequisites: list[list[int]]) -> bool:
        done = [False] * numCourses
        for _ in range(numCourses):  # each round, rescan every course for one whose prerequisites are all done
            for c in range(numCourses):
                if not done[c] and all(done[b] for a, b in prerequisites if a == c):
                    done[c] = True
                    break
            else:
                return all(done)
        return all(done)
