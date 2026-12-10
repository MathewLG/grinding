class Codec:
    def encode(self, strs: list[str]) -> str:
        return "".join(f"{len(s)}{s}" for s in strs)

    def decode(self, s: str) -> list[str]:
        out, i = [], 0
        while i < len(s):
            length = int(s[i])
            out.append(s[i + 1:i + 1 + length])
            i = i + 1 + length
        return out
