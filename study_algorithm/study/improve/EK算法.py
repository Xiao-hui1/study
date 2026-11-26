import sys
from collections import deque


def EK(n, edges, source, sink):
    """使用 Edmonds-Karp 算法求解最大流，顶点编号为 0..n-1。"""
    if n < 0:
        raise ValueError("顶点数量不能为负数")
    if not (0 <= source < n and 0 <= sink < n):
        raise ValueError("源点或汇点编号超出范围")
    if source == sink:
        raise ValueError("源点和汇点不能相同")

    graph = [[] for _ in range(n)]
    to = []
    capacity = []

    for u, v, cap in edges:
        if not (0 <= u < n and 0 <= v < n):
            raise ValueError("边的端点编号超出范围")
        if cap < 0:
            raise ValueError("边的容量不能为负数")

        edge_id = len(to)
        to.extend((v, u))
        capacity.extend((cap, 0))
        graph[u].append(edge_id)
        graph[v].append(edge_id ^ 1)

    max_flow = 0
    while True:
        parent_edge = [-1] * n
        parent_edge[source] = -2
        queue = deque([source])

        while queue and parent_edge[sink] == -1:
            u = queue.popleft()
            for edge_id in graph[u]:
                v = to[edge_id]
                if parent_edge[v] == -1 and capacity[edge_id] > 0:
                    parent_edge[v] = edge_id
                    queue.append(v)
                    if v == sink:
                        break

        if parent_edge[sink] == -1:
            break

        flow = capacity[parent_edge[sink]]
        v = sink
        while v != source:
            edge_id = parent_edge[v]
            flow = min(flow, capacity[edge_id])
            v = to[edge_id ^ 1]

        v = sink
        while v != source:
            edge_id = parent_edge[v]
            capacity[edge_id] -= flow
            capacity[edge_id ^ 1] += flow
            v = to[edge_id ^ 1]

        max_flow += flow

    return max_flow


def main():
    # 输入格式：n m s t，随后 m 行 u v capacity，顶点编号从 1 开始。
    data = list(map(int, sys.stdin.buffer.read().split()))
    if not data:
        return

    n, m, source, sink = data[:4]
    edges = []
    index = 4
    for _ in range(m):
        u, v, cap = data[index:index + 3]
        edges.append((u - 1, v - 1, cap))
        index += 3

    print(EK(n, edges, source - 1, sink - 1))


if __name__ == "__main__":
    main()
