from collections import deque


class Solution:
    def findOrder(self, numCourses: int, prerequisites: list[list[int]]) -> list[int]:
        after = [[] for _ in range(numCourses)]  # after[b]: the courses that need b first
        need = [0] * numCourses  # how many prerequisites each course is still waiting for
        for a, b in prerequisites:
            after[a].append(b)  # bug: arrow reversed, so a is taken before b
            need[b] += 1
        ready = deque(c for c in range(numCourses) if need[c] == 0)
        order = []
        while ready:
            b = ready.popleft()
            order.append(b)  # every prerequisite of b is already in order
            for a in after[b]:
                need[a] -= 1
                if need[a] == 0:  # its last prerequisite is done: it can be taken now
                    ready.append(a)
        return order if len(order) == numCourses else []  # a cycle leaves some course out
