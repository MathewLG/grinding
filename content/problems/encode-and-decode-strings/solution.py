class Codec:
    def encode(self, strs: list[str]) -> str:
        return "".join(f"{len(s)}#{s}" for s in strs)  # length, a marker, then the raw text

    def decode(self, s: str) -> list[str]:
        out, i = [], 0
        while i < len(s):
            j = s.index("#", i)  # the first '#' after i ends the length
            length = int(s[i:j])
            out.append(s[j + 1:j + 1 + length])  # take exactly length chars, whatever they are
            i = j + 1 + length
        return out
