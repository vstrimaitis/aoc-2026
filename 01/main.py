import sys
from collections import Counter

ids = [int(l) for l in sys.stdin.read().splitlines()]

ans1 = 1
for x, _ in Counter(ids).most_common(3):
    ans1 *= x
print(ans1)

ans2 = 1
for x, _ in list(reversed(Counter(ids).most_common()))[:3]:
    ans2 *= x
print(ans2)
