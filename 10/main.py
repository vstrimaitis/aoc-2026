import sys
from collections import deque, defaultdict
from heapq import heappush, heappop

def bfs(g: list[str], start: tuple[int, int]) -> dict[tuple[int, int], int]:
    n = len(g)
    m = len(g[0])
    q = deque()
    dist = dict()
    q.append(start)
    dist[start] = 0
    while q:
        i, j = q.popleft()
        for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            ii = i + di
            jj = j + dj
            if 0 <= ii < n and 0 <= jj < m and g[ii][jj] != "#" and (ii,jj) not in dist:
                dist[(ii, jj)] = dist[(i, j)] + 1
                q.append((ii, jj))
    return dist

def solve1(g: list[str]) -> int:
    n = len(g)
    m = len(g[0])

    ans = 0
    for i in range(n):
        for j in range(m):
            if g[i][j] == "@":
                ds = bfs(g, (i, j))
                ans += [d for (ii, jj), d in ds.items() if g[ii][jj] == "S"][0]
    return ans

def solve2(g: list[str]) -> int:
    n = len(g)
    m = len(g[0])

    dists_to_goal = []
    starts = []
    for i in range(n):
        for j in range(m):
            if g[i][j] == "S":
                dists_to_goal.append(bfs(g, (i, j)))
            elif g[i][j] == "@":
                starts.append((i, j))

    def get_h(pos: list[tuple[int, int]]) -> int:
        return max(ds[p] for ds, p in zip(dists_to_goal, pos))

    q = []
    dist = defaultdict(lambda: 10**100)
    starts = tuple(starts)
    dist[starts] = 0
    heappush(q, (0, 0, starts))
    while q:
        _, d, pos = heappop(q)
        if d > dist[pos]:
            continue

        if all(g[i][j] == "S" for i, j in pos):
            return dist[pos]
        for di, dj in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            new_pos = []
            for i, j in pos:
                ii = i + di
                jj = j + dj
                if not (0 <= ii < n and 0 <= jj < m and g[ii][jj] != "#"):
                    ii = i
                    jj = j
                new_pos.append((ii,jj))
            new_pos = tuple(new_pos)
            if dist[new_pos] > dist[pos] + 1:
                dist[new_pos] = dist[pos] + 1
                heappush(q, (dist[new_pos]+get_h(new_pos), dist[new_pos], new_pos))
    assert False


boards = [
    b.split() for b in sys.stdin.read().split("\n\n")
]

ans1 = 1
for b in boards:
    ans1 *= solve1(b)
print(ans1)

ans2 = 1
for b in boards:
    ans2 *= solve2(b)
print(ans2)
