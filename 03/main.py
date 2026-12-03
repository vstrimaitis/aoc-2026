import sys
from collections import defaultdict

def get_square(points: set[tuple[int, int]], p1: tuple[int, int], p2: tuple[int, int]) -> list[tuple[int, int]] | None:
    a = (p2[0]-p1[0], p2[1]-p1[1])
    b = (-a[1], a[0])
    c = (a[0]+b[0], a[1]+b[1])
    p3 = (p1[0]+b[0], p1[1]+b[1])
    p4 = (p1[0]+c[0], p1[1]+c[1])
    if p3 in points and p4 in points:
        return [p1, p2, p3, p4]
    return None

grid = sys.stdin.read().strip().split()
n = len(grid)
m = len(grid[0])

points = set([(i, j) for i in range(n) for j in range(m) if grid[i][j] == "#"])

squares1 = set()
for p1 in points:
    for p2 in points:
        if p1 == p2:
            continue
        if p1[0] != p2[0] and p1[1] != p2[1]:
            # not axis-aligned
            continue
        if s := get_square(points, p1, p2):
            squares1.add(tuple(sorted(s)))
print(len(squares1))

squares2 = set()
for p1 in points:
    for p2 in points:
        if p1 == p2:
            continue
        if s := get_square(points, p1, p2):
            squares2.add(tuple(sorted(s)))
print(len(squares2))
