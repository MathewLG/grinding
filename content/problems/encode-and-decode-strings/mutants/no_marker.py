class Codec:
    def encode(self, strs: list[str]) -> str:
        return "".join(f"{len(s)}{s}" for s in strs)

    def decode(self, s: str) -> list[str]:
        out, i = [], 0
        while i < len(s):
            j = i
            while s[j].isdigit():
                j += 1
            length = int(s[i:j])
            out.append(s[j:j + length])
            i = j + length
        return out
