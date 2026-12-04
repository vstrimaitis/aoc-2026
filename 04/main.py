import sys

def calc(code: str) -> int:
    def ok(l: int) -> bool:
        for i in range(len(code)):
            letters = set()
            for j in range(i, len(code), l):
                letters.add(code[j])
            letters.discard("?")
            if len(letters) > 1:
                return False
        return True
    for l in range(1, len(code)+1):
        if ok(l):
            return l
    assert False

codes = list(sys.stdin.read().strip().split())

ans1 = sum(map(calc, codes))
print(ans1)

ans2 = calc("".join(codes))
print(ans2)