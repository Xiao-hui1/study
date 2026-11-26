import sys

# 求树的重心并计算满足条件的路径数

it = iter(sys.stdin.read().split())

root = S = ans = 0
n, m = int(next(it)), int(next(it))
vis, dep, d, sz, fa = [[0] * (n + 1) for _ in range(5)]


def getroot(u, f):
    # 获取树的重心
    global root
    sz[u] = 1
    fa[u] = 0

    for v in g[u]:
        if v == fa[u] or vis[v]:
            continue

        getroot(v, u)
        sz[u] += sz[v]
        fa[u] = max(fa[u], sz[v])

    fa[u] = max(fa[u], S - sz[u])  # S为当前子树的大小
    if fa[u] < fa[root]:
        root = u


def getdep(u, f):
    # 计算节点u的距离
    dep[0] += 1
    dep[dep[0]] = d[u]
    for v, w in g[u]:
        if v == f or vis[v]:
            continue
        d[v] = d[u] + w
        getdep(v, u)


def getsum(u, dis):
    # 获取以重心为根的子树上满足条件的路径数
    d[u] = dis
    dep[0] = 0
    getdep(u, 0)

    l = 1
    r = dep[0]
    dep[0] = 0
    dep.sort()

    while l < r:
        if dep[l] + dep[r] <= m:
            dep[0] += r - l
            l += 1
        else:
            r -= 1

    return dep[0]


def solve(u):
    global S, root, ans
    vis[u] = 1
    ans += getsum(u, 0)
    for v, w in g[u]:
        if not vis[v]:
            ans -= getsum(v, w)  # 去重
            root = 0
            S = sz[v]
            getroot(v, 0)
            solve(root)
    return ans


g = [[] for _ in range(n + 1)]

for _ in range(n - 1):
    u, v, w = int(next(it)), int(next(it)), int(next(it))
    g[u].append((v, w))
    g[v].append((u, w))

getroot(1, 0)
print(solve(root))
