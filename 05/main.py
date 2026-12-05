from collections import deque
import sys

def press(val: str, button: str) -> str:
    button = button[1:-1]
    if button.isdigit():
        if val == "0":
            return button
        return val + button
    elif "*" in button:
        return str(int(val) * int(button[1:]))
    elif "/" in button:
        return str(int(val) // int(button[1:]))
    elif "->" in button:
        [a, b] = button.split("->")
        return val.replace(a, b)
    elif button == "oct":
        return oct(int(val))[2:]
    elif button == "bksp":
        val = val[:-1]
        if not val:
            return "0"
        return val
    assert False

def part1(buttons: list[str]) -> int:
    reached = {0}
    for b1 in buttons:
        for b2 in buttons:
            for b3 in buttons:
                val = press("0", b1)
                reached.add(int(val))
                val = press(val, b2)
                reached.add(int(val))
                val = press(val, b3)
                reached.add(int(val))
    return sum(reached)

def part2(buttons: list[str]) -> int:
    q = deque()
    q.append("0")
    visited = {0}
    while q:
        val = q.popleft()
        if len(val) > 4:
            continue
        visited.add(int(val))
        for b in buttons:
            new_val = press(val, b)
            if int(new_val) not in visited:
                q.append(new_val)
    return sum(visited)

buttons = sys.stdin.read().strip().split()

print(part1(buttons))
print(part2(buttons))