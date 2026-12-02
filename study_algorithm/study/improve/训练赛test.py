import sys


def solve():
    n = int(sys.stdin.readline())
    p = list(map(int, sys.stdin.readline().split()))
    s = sys.stdin.readline().strip()

    vis = [False] * n
    ans = [0] * n

    for i in range(n):
        if vis[i]:
            continue
        cycle = []
        j = i
        while not vis[j]:
            vis[j] = True
            cycle.append(j)
            j = p[j] - 1

        black = sum(1 for idx in cycle if s[idx] == "0")
        for idx in cycle:
            ans[idx] = black

    print(*ans)


t = int(sys.stdin.readline())
for _ in range(t):
    solve()
