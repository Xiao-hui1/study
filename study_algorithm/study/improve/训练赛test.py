import sys
from collections import defaultdict

it = iter(map(int, sys.stdin.buffer.read().split()))


def solve():
    _ = next(it)
    li = list(it)
    mp = defaultdict(int)
    ans = 0

    [mp.__setitem__(x, mp[x] + 1) for x in li]
    unset = set(li)
    li = unset
    li.sort()
    for x in li:
        ans += mp[x] - 1
    print(ans)


if __name__ == "__main__":
    solve()
