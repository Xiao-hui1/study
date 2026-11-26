import sys
from collections import deque

input = sys.stdin.readline


class Dinic:
    def __init__(self, n):
        self.n = n
        self.g = [[] for _ in range(n + 1)]
        self.dep = [0] * (n + 1)
        self.cur = [0] * (n + 1)

    # 添加边
    def add_edge(self, u, v, w):
        a = [v, w, None]
        b = [u, 0, a]

        a[2] = b

        self.g[u].append(a)
        self.g[v].append(b)

    # BFS：建立分层图
    def bfs(self, s, t):
        self.dep = [-1] * (self.n + 1)

        q = deque([s])
        self.dep[s] = 0

        while q:
            u = q.popleft()

            for v, w, rev in self.g[u]:
                if w > 0 and self.dep[v] == -1:
                    self.dep[v] = self.dep[u] + 1
                    q.append(v)

        return self.dep[t] != -1

    # DFS：寻找增广路
    def dfs(self, u, t, flow):
        if u == t:
            return flow

        while self.cur[u] < len(self.g[u]):
            i = self.cur[u]
            e = self.g[u][i]

            v, w, rev = e

            if w > 0 and self.dep[v] == self.dep[u] + 1:
                f = self.dfs(v, t, min(flow, w))

                if f > 0:
                    e[1] -= f
                    rev[1] += f
                    return f

            self.cur[u] += 1

        return 0

    # Dinic：计算最大流
    def max_flow(self, s, t):
        ans = 0
        INF = 10**30

        while self.bfs(s, t):
            self.cur = [0] * (self.n + 1)

            while True:
                f = self.dfs(s, t, INF)

                if f == 0:
                    break

                ans += f

        return ans


def solve():
    n, m, s, t = map(int, input().split())

    dinic = Dinic(n)

    for _ in range(m):
        u, v, w = map(int, input().split())
        dinic.add_edge(u, v, w)

    print(dinic.max_flow(s, t))


if __name__ == "__main__":
    solve()
