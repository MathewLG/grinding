class Solution:
    def numRescueBoats(self, people: List[int], limit: int) -> int:
        people.sort()
        i = 0
        boats = 0
        while i < len(people):
            if i + 1 < len(people) and people[i] + people[i + 1] <= limit:
                i += 2
            else:
                i += 1
            boats += 1
        return boats
