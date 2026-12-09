import sys
from collections import defaultdict, deque
from dataclasses import dataclass
from enum import Enum
sys.setrecursionlimit(100000)

class Dir(Enum):
    Up = 0
    Down = 1
    Left = 2
    Right = 3

    @property
    def opposite(self) -> "Dir":
        match self:
            case Dir.Up: return Dir.Down
            case Dir.Down: return Dir.Up
            case Dir.Left: return Dir.Right
            case Dir.Right: return Dir.Left

    @property
    def vec(self) -> tuple[int, int]:
        match self:
            case Dir.Up: return (-1, 0)
            case Dir.Down: return (1, 0)
            case Dir.Left: return (0, -1)
            case Dir.Right: return (0, 1)

@dataclass
class Trace:
    char: str
    weight: int
    mask: str

    def can_connect_to(self, d: Dir, other: "Trace") -> bool:
        m1 = self.mask[d.value]
        m2 = other.mask[d.opposite.value]
        return m1 == "?" or m2 == "?" or m1 == m2

    @property
    def valid_dirs(self) -> list[Dir]:
        return [d for d in Dir if self.mask[d.value] == "1"]

    def __str__(self) -> str:
        return self.char

    def __repr__(self) -> str:
        return str(self)


TRACES = {
    t.char: t
    for t in [
        Trace(".", 0, "????"),
        Trace("#", 0, "0000"),
        Trace("|", 2, "1100"),
        Trace("-", 3, "0011"),
        Trace("F", 5, "0101"),
        Trace("7", 7, "0110"),
        Trace("L", 11, "1001"),
        Trace("J", 13, "1010"),
    ]
}

VALID_TRACES = {k: v for k, v in TRACES.items() if k not in ".#"}

@dataclass
class Grid:
    cells: list[list[Trace]]

    @classmethod
    def from_str(cls, s: str) -> "Grid":
        lines = s.strip().split()
        cells = [
            [
                TRACES[c] for c in r
            ]
            for r in lines
        ]
        return cls(cells)

    def get(self, i: int, j: int) -> Trace:
        if self.is_inside(i, j):
            return self.cells[i][j]
        return TRACES["#"]

    @property
    def n(self) -> int:
        return len(self.cells)
    
    @property
    def m(self) -> int:
        return len(self.cells[0])

    def is_inside(self, i: int, j: int) -> bool:
        return 0 <= i < self.n and 0 <= j < self.m

    @property
    def cost(self) -> int:
        ans = 0
        for i in range(self.n):
            for j in range(self.m):
                multiplier = 1 + 1*i + 1000*j
                ans += multiplier * self.cells[i][j].weight
        return ans

    def __str__(self) -> str:
        return "\n".join("".join(c.char for c in r) for r in self.cells)

def deduce_one(g: Grid, i: int, j: int) -> list[Trace]:
    if g.get(i, j).char != ".":
        return []
    ans = []
    for pt in VALID_TRACES.values():
        ok = True
        for d in Dir:
            neigh = g.get(i + d.vec[0], j + d.vec[1])
            if not pt.can_connect_to(d, neigh):
                ok = False
                break
        if ok:
            ans.append(pt)
    return ans

def deduce(g: Grid, start: tuple[int, int] | None = None) -> list[tuple[int, int]]:
    q = deque()
    if start is None:
        for i in range(g.n):
            for j in range(g.m):
                ps = deduce_one(g, i, j)

                if len(ps) == 1:
                    q.append((i, j))
    else:
        for d in Dir:
            i = start[0] + d.vec[0]
            j = start[1] + d.vec[1]
            ps = deduce_one(g, i, j)
            if len(ps) == 1:
                q.append((i, j))

    changed = []
    while q:
        i, j = q.popleft()
        ps = deduce_one(g, i, j)
        if len(ps) == 0:
            continue
        assert len(ps) == 1
        g.cells[i][j] = ps[0]
        changed.append((i,j))
        for d in Dir:
            ii = i + d.vec[0]
            jj = j + d.vec[1]
            if len(deduce_one(g, ii, jj)) == 1:
                q.append((ii, jj))
    return changed

def closes_loop(g: Grid, i: int, j: int) -> bool:
    for d in g.get(i, j).valid_dirs:
        prev_dir = d
        ii, jj = i + d.vec[0], j + d.vec[1]
        while g.is_inside(ii, jj) and g.get(ii, jj).char not in ".#":
            if (ii, jj) == (i, j):
                return True
            ds = g.get(ii, jj).valid_dirs
            dd = ds[0] if ds[1].opposite == prev_dir else ds[1]
            ii += dd.vec[0]
            jj += dd.vec[1]
            prev_dir = dd
    return False

def find_loop(g: Grid) -> None:
    def gen(i: int, j: int, dots_left: int) -> bool:
        if i >= g.n:
            # should never happen since we check the loop earlier
            return True
        if j >= g.m:
            return gen(i+1, 0, dots_left)
        if g.get(i, j).char != ".":
            return gen(i, j+1, dots_left)
        for t in deduce_one(g, i, j):
            g.cells[i][j] = t
            changed = [(i, j)] + deduce(g, (i,j))
            dots_left -= len(changed)
            if any(closes_loop(g, ii, jj) for ii, jj in changed):
                if dots_left == 0: return True
                # undo
                for ii, jj in changed: g.cells[ii][jj] = TRACES["."]
                dots_left += len(changed)
                continue
            if gen(i, j+1, dots_left):
                return True
            # undo
            for ii, jj in changed: g.cells[ii][jj] = TRACES["."]
            dots_left += len(changed)
        return False
    gen(0, 0, sum(1 for i in range(g.n) for j in range(g.m) if g.get(i, j).char == "."))
        

g = Grid.from_str(sys.stdin.read())
deduce(g)
print("Part 1:", g.cost)
find_loop(g)
print("Part 2:", g.cost)
