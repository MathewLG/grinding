from collections import deque


class Solution:
    def canFinish(self, numCourses: int, prerequisites: list[list[int]]) -> bool:
        after = [[] for _ in range(numCourses)]  # after[b]: the courses that need b first
        need = [0] * numCourses  # how many prerequisites each course is still waiting for
        for a, b in prerequisites:
            after[b].append(a)
            need[a] += 1
        ready = deque(c for c in range(numCourses) if need[c] == 0)
        taken = 0
        while ready:
            b = ready.popleft()
            taken += 1
            for a in after[b]:
                need[a] -= 1
                if need[a] == 0:  # its last prerequisite is done: it can be taken now
                    ready.append(a)
        return taken == numCourses  # courses on (or behind) a cycle never become ready
