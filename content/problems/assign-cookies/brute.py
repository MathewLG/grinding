class Solution:
    def findContentChildren(self, g: list[int], s: list[int]) -> int:
        cookies = sorted(s)
        content = 0
        for need in sorted(g):  # least greedy child first
            for k, size in enumerate(cookies):  # scan for the smallest cookie that's big enough
                if size >= need:
                    cookies.pop(k)
                    content += 1
                    break
        return content
