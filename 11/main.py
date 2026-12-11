import sys
from dataclasses import dataclass

@dataclass
class Interval:
    l: int
    r: int

    @property
    def is_valid(self) -> bool:
        return self.length > 0

    @property
    def length(self) -> int:
        return self.r - self.l + 1

    def __lt__(self, other: Interval) -> bool:
        return (self.l, self.r) < (other.l, other.r)

@dataclass
class Condition:
    is_less: bool
    operand: int

    @classmethod
    def from_str(cls, s: str) -> "Condition":
        parts = s.split()
        assert len(parts) == 3
        return cls(is_less=parts[1] == "<", operand=int(parts[2]))

    def evaluate(self, acc: int) -> bool:
        if self.is_less:
            return acc < self.operand
        return acc > self.operand

@dataclass
class Op:
    operand: int
    is_add: bool
    condition: Condition | None = None

    @classmethod
    def from_str(cls, s: str) -> "Op":
        assert s.startswith("acc = ")
        parts = s[len("acc = "):].split(" if ")
        op: Op
        if parts[0].startswith("acc"):
            x = int(parts[0].split(" + ")[1])
            op = Op(operand=x, is_add=True)
        else:
            x = int(parts[0].split(" - ")[0])
            op = Op(operand=x, is_add=False)
        if len(parts) > 1:
            op.condition = Condition.from_str(parts[1])
        return op

    def evaluate(self, acc: int) -> int:
        if self.condition and not self.condition.evaluate(acc):
            return acc
        if self.is_add:
            return acc + self.operand
        return self.operand - acc

    def evaluate_reverse(self, acc_after: Interval) -> Interval:
        if self.is_add:
            return Interval(
                acc_after.l - self.operand,
                acc_after.r - self.operand
            )
        return Interval(
            self.operand - acc_after.r,
            self.operand - acc_after.l,
        )

    def reverse(self, results: Interval) -> list[Interval]:
        if self.condition is None:
            return [self.evaluate_reverse(results)]
        i1 = self.evaluate_reverse(results)
        i2 = results
        mid = self.condition.operand
        if self.condition.is_less:
            i1.r = min(i1.r, mid-1)
            i2.l = max(i2.l, mid)
        else:
            i1.l = max(i1.l, mid+1)
            i2.r = min(i2.r, mid)
        return [i for i in [i1, i2] if i.is_valid]

def merge(intervals: list[Interval]) -> list[Interval]:
    intervals = list(sorted(intervals))
    ans = []
    i = 0
    while i < len(intervals):
        j = i+1
        while j < len(intervals) and intervals[i].r+1 == intervals[j].l:
            intervals[i] = Interval(intervals[i].l, intervals[j].r)
            j += 1
        ans.append(intervals[i])
        i = j
    return ans
        
def solve1(ops: list[Op]) -> int:
    acc = 2026
    for op in ops:
        acc = op.evaluate(acc)
    return acc

def solve2(ops: list[Op]) -> int:
    res = [Interval(2026, 2026)]
    for op in reversed(ops):
        res = merge([
            x
            for r in res
            for x in op.reverse(r)
        ])
    return sum(i.length for i in res)

lines = sys.stdin.read().strip().split("\n")
ops = list(map(Op.from_str, lines))
print(solve1(ops))
print(solve2(ops))

