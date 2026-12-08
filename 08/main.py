import sys

lines = sys.stdin.read().strip().splitlines()
seed = lines[0].lstrip("Seed: ")
start = int(lines[1].lstrip("Password start: "))
length = int(lines[2].lstrip("Password length: "))

# 0-indexing
start -= 1

def solve(seed: str, start: int, length: int) -> str:
    def L(n: int) -> int:
        return len(seed) + n*(n+1)//2

    # smallest n such that need <= L(n)
    def find_n(need: int) -> int:
        lo = 1
        hi = 10**18
        while lo < hi:
            mid = (lo + hi) // 2
            l = L(mid)
            if need <= l:
                hi = mid
            else:
                lo = mid + 1
        return lo
    
    def char_at(i: int) -> str:
        if i < len(seed):
            return seed[i]
        n = find_n(i+1)
        return char_at(L(n) - i - 1 + n - 1)

    indices = range(start, start+length)
    return "".join(map(char_at, indices))

print(solve(seed, start, length))
print(solve(seed, start + 100000000000000, length))