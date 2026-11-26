"""
欧拉回路模板（Hierholzer 算法）

适用于有向图和无向图，时间复杂度 O(n + m)。
边编号从 0 开始；输入函数中会自动把 1-based 顶点转换为 0-based。
"""


def euler_circuit(n, edges, directed=False, start=None):
    """返回 (顶点序列, 边编号序列)，不存在欧拉回路时返回 None。

    edges 中每条边为 (u, v)，表示无向边或 u -> v 的有向边。
    欧拉回路包含全部 m 条边；孤立点不影响结果。
    """
    if n <= 0:
        return None if edges else ([], [])

    graph = [[] for _ in range(n)]
    degree = [0] * n
    in_degree = [0] * n
    out_degree = [0] * n

    for edge_id, (u, v) in enumerate(edges):
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError(f"edge {edge_id}: vertex is out of range")

        graph[u].append((v, edge_id))
        out_degree[u] += 1
        in_degree[v] += 1

        if directed:
            continue

        graph[v].append((u, edge_id))
        degree[u] += 1
        degree[v] += 1

    if directed:
        if any(in_degree[u] != out_degree[u] for u in range(n)):
            return None
    elif any(degree[u] % 2 for u in range(n)):
        return None

    if start is None:
        start = next(
            (u for u in range(n) if out_degree[u] > 0 or degree[u] > 0),
            0,
        )
    if not 0 <= start < n:
        raise ValueError("start vertex is out of range")

    used = [False] * len(edges)
    vertex_stack = [start]
    edge_stack = []
    reverse_vertices = []
    reverse_edges = []

    while vertex_stack:
        u = vertex_stack[-1]

        while graph[u] and used[graph[u][-1][1]]:
            graph[u].pop()

        if graph[u]:
            v, edge_id = graph[u].pop()
            if not used[edge_id]:
                used[edge_id] = True
                vertex_stack.append(v)
                edge_stack.append(edge_id)
        else:
            reverse_vertices.append(vertex_stack.pop())
            if edge_stack:
                reverse_edges.append(edge_stack.pop())

    if len(reverse_edges) != len(edges):
        return None

    reverse_vertices.reverse()
    reverse_edges.reverse()
    return reverse_vertices, reverse_edges


def solve():
    import sys

    input = sys.stdin.readline
    n, m, directed = map(int, input().split())
    edges = []

    for _ in range(m):
        u, v = map(int, input().split())
        edges.append((u - 1, v - 1))

    result = euler_circuit(n, edges, directed=bool(directed))
    if result is None:
        print("NO")
        return

    vertices, edge_ids = result
    print("YES")
    print(*(u + 1 for u in vertices))
    print(" ".join(str(edge_id + 1) for edge_id in edge_ids))


if __name__ == "__main__":
    solve()
