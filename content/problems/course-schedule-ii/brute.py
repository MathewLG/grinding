class Solution:
    def findOrder(self, numCourses: int, prerequisites: list[list[int]]) -> list[int]:
        done = [False] * numCourses
        order = []
        for _ in range(numCourses):  # each round, rescan every course for one whose prerequisites are all done
            for c in range(numCourses):
                if not done[c] and all(done[b] for a, b in prerequisites if a == c):
                    done[c] = True
                    order.append(c)
                    break
            else:
                return []
        return order
