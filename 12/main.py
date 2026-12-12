import sys
from collections import deque, defaultdict
from heapq import heappush, heappop
from dataclasses import dataclass
from enum import Enum
from functools import cache

Coord = tuple[int, int]

class Dir(Enum):
    Up = 0
    Down = 1
    Left = 2
    Right = 3

    @property
    def vec(self) -> Coord:
        match self:
            case Dir.Up: return (-1, 0)
            case Dir.Down: return (1, 0)
            case Dir.Left: return (0, -1)
            case Dir.Right: return (0, 1)

    @property
    def opposite(self) -> "Dir":
        match self:
            case Dir.Up: return Dir.Down
            case Dir.Down: return Dir.Up
            case Dir.Left: return Dir.Right
            case Dir.Right: return Dir.Left

    def __lt__(self, other: Dir) -> bool:
        return self.value < other.value

FancyCell = tuple[int, int, Dir]

@dataclass
class Room:
    name: str
    recursive: list[str]
    mundane: list[str]

    def __hash__(self):
        return hash(self.name)

    @classmethod
    def from_str(cls, s: str) -> "Room":
        parts = s.split("\n\n")
        assert len(parts) == 3
        return Room(
            name=parts[0].split('"')[1][0],
            recursive = parts[1].split(),
            mundane = parts[2].split(),
        )

    @property
    def n(self) -> int:
        return len(self.mundane)

    @property
    def m(self) -> int:
        return len(self.mundane[0])

    def entrance(self, d: Dir) -> Coord:
        n = self.n
        m = self.m
        match d:
            case Dir.Up: return (0, m//2)
            case Dir.Down: return (n-1, m//2)
            case Dir.Left: return (n//2, 0)
            case Dir.Right: return (n//2, m-1)

    def calc_dists(self) -> dict[tuple[Dir, Dir], int]:
        ans = dict()
        for d1 in Dir:
            dists = self._bfs(self.entrance(d1))
            for d2 in Dir:
                if d2 == d1:
                    continue
                i, j = self.entrance(d2)
                if (i, j) in dists:
                    ans[(d1, d2)] = dists[(i, j)]
        return ans

    @cache
    def calc_dists_recursive(self, n_rec: int) -> dict[tuple[Dir, Dir], int]:
        global ROOMS_BY_NAME
        if n_rec == 0:
            return self.calc_dists()
        adj: dict[FancyCell, list[tuple[FancyCell, int]]] = defaultdict(list)

        n = self.n
        m = self.m
        for i in range(n):
            for j in range(m):
                subroom = ROOMS_BY_NAME[self.recursive[i][j]]
                for (d1, d2), d in subroom.calc_dists_recursive(n_rec-1).items():
                    cell1 = (i, j, d1)
                    cell2 = (i, j, d2)
                    adj[cell1].append((cell2, d))

        for i in range(n):
            for j in range(m):
                for d in Dir:
                    ii = i + d.vec[0]
                    jj = j + d.vec[1]
                    if 0 <= ii < n and 0 <= jj < m:
                        cell1 = (i, j, d)
                        cell2 = (ii, jj, d.opposite)
                        adj[cell1].append((cell2, 1))

        edges = [
            (i, j, d)
            for (i, j, d) in adj.keys()
            if (j == 0 and d == Dir.Left) or (i == 0 and d == Dir.Up) or (i == n-1 and d == Dir.Down) or (j == m-1 and d == Dir.Right)
        ]

        ans = dict()
        for i, e1 in enumerate(edges):
            dists = self._dijkstra(adj, e1)
            for e2 in edges[i+1:]:
                if e2 in dists:
                    _, _, d1 = e1
                    _, _, d2 = e2
                    ans[(d1, d2)] = dists[e2]
                    ans[(d2, d1)] = dists[e2]
        return ans

    def _dijkstra(self, adj: dict[FancyCell, list[tuple[FancyCell, int]]], start: FancyCell) -> dict[FancyCell, int]:
        q = []
        dists: dict[FancyCell, int] = dict()

        heappush(q, (0, start))
        dists[start] = 0

        while q:
            d, u = heappop(q)
            if d > dists[u]:
                continue
            for v, w in adj[u]:
                if v not in dists or d + w < dists[v]:
                    dists[v] = d + w
                    heappush(q, (dists[v], v))

        return dists

    def _bfs(self, start: Coord) -> dict[Coord, int]:
        n = self.n
        m = self.m
        g = self.mundane
        dist = dict()
        q = deque()

        q.append(start)
        dist[start] = 0
        while q:
            i, j = q.popleft()
            for d in Dir:
                ii = i + d.vec[0]
                jj = j + d.vec[1]
                if 0 <= ii < n and 0 <= jj < m and (ii, jj) not in dist and g[ii][jj] == ".":
                    dist[(ii, jj)] = dist[(i, j)] + 1
                    q.append((ii, jj))
        return dist

rooms = list(map(Room.from_str, sys.stdin.read().strip().split("\n\n\n")))
ROOMS_BY_NAME = {r.name: r for r in rooms}

n_rec = 8
dists = ROOMS_BY_NAME["T"].calc_dists_recursive(n_rec + 1) # n_rec recursive + 1 mundane
print(dists[(Dir.Left, Dir.Right)])
