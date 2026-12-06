from collections import deque, defaultdict
import sys

Point = tuple[int, int]

def read_graph():
    adj: dict[int, list[int]] = defaultdict(list)
    for line in sys.stdin.read().strip().split():
        [u, vs] = line.split("-")
        vs = [int(v) for v in vs.split(",")]
        u = int(u)
        adj[u].extend(vs)
        for v in vs:
            adj[v].append(u)
    return adj

def bfs(adj: dict[int, list[int]], start: int) -> dict[int, int]:
    q = deque()
    q.append(start)
    dist = {start: 0}
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                q.append(v)
    return dist

def get_grid(adj: dict[int, list[int]]) -> tuple[int, int, dict[int, Point]]:
    corners = [u for u, vs in adj.items() if len(vs) == 2]
    assert len(corners) == 4
    c1 = corners[0]
    d1 = bfs(adj, c1)
    c2 = min([(d1[u], u) for u in corners if u != c1])[1]
    d2 = bfs(adj, c2)
    coords = {}
    for u in adj.keys():
        i = (d1[u] + d2[u]) // 2
        j = (d1[u] - d2[u]) // 2
        coords[u] = (i, j)

    shift_j = min(j for _, j in coords.values())
    shift_i = min(i for i, _ in coords.values())
    for u in coords.keys():
        i, j = coords[u]
        coords[u] = (i - shift_i, j - shift_j)
    
    n = max(i for i, _ in coords.values()) + 1
    m = max(j for _, j in coords.values()) + 1
    return (n, m, coords)

def get_transform(adj: dict[int, list[int]], pairs: list[tuple[Point, Point]]) -> None:
    from z3 import Ints, Solver, sat

    s = Solver()

    a, b, c, d, tx, ty = Ints("a b c d tx ty")

    for (x, y), (xx, yy) in pairs:
        s.add(a * x + b * y + tx == xx)
        s.add(c * x + d * y + ty == yy)

    assert s.check() == sat, "no solution found"

    m = s.model()
    def map(p: Point) -> Point:
        x, y = p
        xx = m[a].as_long() * x + m[b].as_long() * y + m[tx].as_long()
        yy = m[c].as_long() * x + m[d].as_long() * y + m[ty].as_long()
        return (xx, yy)
    return map

adj = read_graph()
n, m, coords = get_grid(adj)

ans1 = [u for u, (i, j) in coords.items() if i == n//2 and j == m//2][0]
print(ans1)

# corresponds to s0.txt
# t = get_transform(adj, [
#     (coords[1], (11, 20)),
#     (coords[2], (10, 22)),
#     (coords[3], (12, 20))
# ])
# print(t(coords[7]))

t = get_transform(adj, [
    (coords[1], (47, 30)),
    (coords[2], (29, 59)),
    (coords[3], (56, 35))
])
print(",".join(str(x) for x in t(coords[2026])))