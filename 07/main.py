from collections import defaultdict
import sys
from dataclasses import dataclass


@dataclass
class Between:
    a: str
    b: str

@dataclass
class Shift:
    vec: tuple[int, int]
    other: str

def read() -> dict[str, tuple[int, int] | Between | Shift]:
    res = defaultdict(list)
    for line in sys.stdin.read().strip().splitlines():
        parts = line.split()
        name = parts[0]
        if parts[2] == "at":
            p = [int(x) for x in parts[3].split(",")]
            res[name].append(tuple(p))
        elif parts[2] == "between":
            a = parts[3]
            b = parts[5]
            res[name].append(Between(a, b))
        else:
            p = [int(x) for x in parts[2].split(",")]
            other = parts[4]
            res[name].append(Shift(tuple(p), other))
    return res

def solve(need: str) -> str:
    cache = dict()
    def get(name: str) -> tuple[int, int]:
        desc = descriptions[name][0] # ignore duplicates
        if desc is tuple:
            return desc
        if name in cache:
            return cache[name]
        if isinstance(desc, Between):
            a = get(desc.a)
            b = get(desc.b)
            res = ((a[0]+b[0])//2, (a[1]+b[1])//2)
        elif isinstance(desc, Shift):
            other = get(desc.other)
            res = (other[0]+desc.vec[0], other[1]+desc.vec[1])
        elif isinstance(desc, tuple):
            res = desc
        cache[name] = res
        return res
    return ",".join(str(x) for x in get(need))

def solve2(need: str):
    from z3 import Real, Solver, sat

    s = Solver()
    vars = dict()
    def get(s: str):
        if s not in vars:
            vars[s] = (Real(f"x_{s}"), Real(f"y_{s}"))
        return vars[s]
    for name, ds in descriptions.items():
        p1 = get(name)
        for d in ds:
            if isinstance(d, Between):
                p2 = get(d.a)
                p3 = get(d.b)
                s.add(p1[0]*2 == p2[0]+p3[0])
                s.add(p1[1]*2 == p2[1]+p3[1])
            elif isinstance(d, Shift):
                p2 = get(d.other)
                s.add(p1[0] == p2[0] + d.vec[0])
                s.add(p1[1] == p2[1] + d.vec[1])
            elif isinstance(d, tuple):
                s.add(p1[0] == d[0])
                s.add(p1[1] == d[1])
    assert s.check() == sat
    m = s.model()
    x = m[get(need)[0]]
    y = m[get(need)[1]]
    return f"{x},{y}"

descriptions = read()
print(solve("SHOVEL"))
print(solve2("X"))
