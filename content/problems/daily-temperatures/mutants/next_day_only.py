class Solution:
    def dailyTemperatures(self, temperatures: List[int]) -> List[int]:
        n = len(temperatures)
        answer = [0] * n
        for i in range(n - 1):
            if temperatures[i + 1] > temperatures[i]:
                answer[i] = 1
        return answer
