class Codec:
    def encode(self, strs: list[str]) -> str:
        return "".join(f"{len(s)}#{s}" for s in strs)

    def decode(self, s: str) -> list[str]:
        out = []
        while s:
            j = s.index("#")
            length = int(s[:j])
            out.append(s[j + 1:j + 1 + length])
            s = s[j + 1 + length:]  # copies the rest of the string every time: O(total²)
        return out
