import sys
from collections import defaultdict

COLS = "roygbv"

def dist(a: str, b: str) -> int:
    have = COLS.index(a) % len(COLS)
    need = COLS.index(b) % len(COLS)
    if need <= have:
        need += len(COLS)
    return need - have

code = sys.stdin.read().strip()

ans1 = 0
for c in code:
    ans1 += dist(COLS[ans1 % len(COLS)], c)
print(ans1)

counts = defaultdict(lambda: 0)
for c in code:
    counts[c] += 1

ans2 = 0
for _ in range(len(code)):
    curr = COLS[ans2 % len(COLS)]
    best_d = -1
    best_c = None
    for c in COLS:
        if counts[c] > 0 and dist(curr, c) > best_d:
            best_d = dist(curr, c)
            best_c = c
    counts[best_c] -= 1
    ans2 += best_d
print(ans2)
