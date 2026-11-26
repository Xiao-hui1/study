import sys

sys.setrecursionlimit(10**6)
it = iter(sys.stdin.read().split())

total = 1
n, m = int(next(it)), int(next(it))
w = [0] * (n + 1)
tree = [[0, 0] for _ in range(4 * n + 5)]  # [区间和, 区间最大值]
lazy = [0] * (4 * n + 5)  # 区间加的懒标记
g = [[] for _ in range(n + 1)]
dep, fa, sz, son, top, idf, rev = ([0] * (n + 1) for _ in range(7))


def dfs1(u, f):
    # 第一次dfs，计算子树的大小，深度，父节点，重儿子
    sz[u] = 1
    for v in g[u]:
        if v == f:
            continue
        dep[v] = dep[u] + 1
        fa[v] = u
        dfs1(v, u)
        sz[u] += sz[v]
        if sz[v] > sz[son[u]]:
            son[u] = v


def dfs2(u, t):
    # 第二次dfs，计算重链的top节点和节点的id
    global total
    top[u] = t
    idf[u] = total
    rev[total] = u
    total += 1
    if son[u]:
        dfs2(son[u], t)  # 先处理重儿子，保持重链的连续性
        for v in g[u]:
            if v != fa[u] and v != son[u]:
                dfs2(v, v)


def apply(k, l, r, val):
    # 当前区间整体加上 val，标记先不下传
    tree[k][0] += val * (r - l + 1)
    tree[k][1] += val
    lazy[k] += val


def pushdown(k, l, r):
    if not lazy[k]:
        return
    mid = (l + r) // 2
    apply(k * 2, l, mid, lazy[k])
    apply(k * 2 + 1, mid + 1, r, lazy[k])
    lazy[k] = 0


def pushup(k):
    tree[k][0] = tree[k * 2][0] + tree[k * 2 + 1][0]
    tree[k][1] = max(tree[k * 2][1], tree[k * 2 + 1][1])


def build(k, l, r):
    lazy[k] = 0
    if l == r:
        tree[k][0] = tree[k][1] = w[rev[l]]
        return
    mid = (l + r) // 2
    build(k * 2, l, mid)
    build(k * 2 + 1, mid + 1, r)
    pushup(k)


def query(k, l, r, x, y):
    if x <= l and r <= y:
        return tree[k]
    pushdown(k, l, r)
    mid = (l + r) // 2
    res = None
    if x <= mid:
        res = query(k * 2, l, mid, x, y)
    if y > mid:
        right = query(k * 2 + 1, mid + 1, r, x, y)
        if res is None:
            return right
        return [res[0] + right[0], max(res[1], right[1])]
    return res


def ask(u, v):
    # 查询u到v路径上节点的权值的最值与和
    res = None
    while top[u] != top[v]:
        if dep[top[u]] < dep[top[v]]:
            u, v = v, u
        tmp = query(1, 1, n, idf[top[u]], idf[u])  # 查询从top[u]到u的路径信息
        if res is None:
            res = [tmp[0], tmp[1]]
        else:
            res[0] += tmp[0]
            res[1] = max(res[1], tmp[1])
        u = fa[top[u]]

    # 处理u和v在同一条重链上的情况
    if dep[u] > dep[v]:
        u, v = v, u
    tmp = query(1, 1, n, idf[u], idf[v])  # 查询从u到v的路径信息
    if res is None:
        return [tmp[0], tmp[1]]
    res[0] += tmp[0]
    res[1] = max(res[1], tmp[1])
    return res


def modify(k, l, r, x, y, val):
    # 把 DFS 序 [x, y] 上的点权都加上 val
    if x <= l and r <= y:
        apply(k, l, r, val)
        return
    pushdown(k, l, r)
    mid = (l + r) // 2
    if x <= mid:
        modify(k * 2, l, mid, x, y, val)
    if y > mid:
        modify(k * 2 + 1, mid + 1, r, x, y, val)
    pushup(k)


def add_path(u, v, val):
    # 路径 u 到 v 区间加
    while top[u] != top[v]:
        if dep[top[u]] < dep[top[v]]:
            u, v = v, u
        modify(1, 1, n, idf[top[u]], idf[u], val)
        u = fa[top[u]]
    if dep[u] > dep[v]:
        u, v = v, u
    modify(1, 1, n, idf[u], idf[v], val)


def add_subtree(u, val):
    # 子树 u 区间加，DFS 序是连续的一段
    modify(1, 1, n, idf[u], idf[u] + sz[u] - 1, val)


def update(k, l, r, x, val):
    # 单点赋值。先下传懒标记，避免被之后的 pushdown 再加一次
    if l == r:
        tree[k][0] = tree[k][1] = val
        lazy[k] = 0
        return
    pushdown(k, l, r)
    mid = (l + r) // 2
    if x <= mid:
        update(k * 2, l, mid, x, val)
    else:
        update(k * 2 + 1, mid + 1, r, x, val)
    pushup(k)


def solve():
    for i in range(1, n + 1):
        w[i] = int(next(it))

    for _ in range(m):
        u, v = int(next(it)), int(next(it))
        g[u].append(v)
        g[v].append(u)

    dfs1(1, 0)
    dfs2(1, 1)
    build(1, 1, n)


if __name__ == "__main__":
    solve()
