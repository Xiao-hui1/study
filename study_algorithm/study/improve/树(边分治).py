"""动态维护白点间的最大距离：二叉树重建 + 边分治。

输入：
    n
    u v w                 接下来 n - 1 行，表示带权无向边
    q
    A x 或 C              接下来 q 行，分别表示反转颜色、查询答案

初始所有原节点都是白色。没有白点时输出 -1，只有一个白点时输出 0。
虚点不是查询端点。操作字母大小写均可。

每条分治边维护两侧白点到边端点的最大距离；跨边最远距离为两者之和加边权。
预处理和空间为 O(n log n)，颜色反转均摊 O(log² n)，查询 O(1)。
"""

import heapq
import sys

NEG_INF = float("-inf")


def rebuild_tree(n, edges):
    """把多叉树变成每个节点度数不超过 3 的二叉树。"""
    raw = [[] for _ in range(n + 1)]
    for u, v, weight in edges:
        raw[u].append((v, weight))
        raw[v].append((u, weight))

    graph = [[] for _ in range(n + 1)]
    edge_count = 0

    def link(u, v, weight):
        nonlocal edge_count
        graph[u].append((v, weight, edge_count))
        graph[v].append((u, weight, edge_count))
        edge_count += 1

    def hang(sons, left, right):
        # 虚点连边权为 0；连向原儿子的边保留原边权。
        if left == right:
            return sons[left]
        mid = (left + right) // 2
        a, wa = hang(sons, left, mid)
        b, wb = hang(sons, mid + 1, right)
        virtual = len(graph)
        graph.append([])
        link(virtual, a, wa)
        link(virtual, b, wb)
        return virtual, 0

    stack = [(1, 0)]
    while stack:
        u, parent = stack.pop()
        sons = [(v, w) for v, w in raw[u] if v != parent]
        stack.extend((v, u) for v, _ in sons)
        if len(sons) == 1:
            child, weight = sons[0]
            link(u, child, weight)
        elif sons:
            mid = len(sons) // 2
            left, left_weight = hang(sons, 0, mid - 1)
            right, right_weight = hang(sons, mid, len(sons) - 1)
            link(u, left, left_weight)
            link(u, right, right_weight)
    return graph


class WhiteDiameter:
    def __init__(self, n, edges):
        self.n = n
        self.white = bytearray([1]) * (n + 1)
        self.white_count = n

        # 将距离和编号打包成整数，避免 O(n log n) 个元组占用过多空间。
        self.node_bits = n.bit_length()
        self.node_mask = (1 << self.node_bits) - 1
        self.heap_bits = (4 * n).bit_length()
        self.heap_mask = (1 << self.heap_bits) - 1
        # 每个分治边对应两个堆；records[x] 记录原点 x 所在的堆和距离。
        self.heaps = []
        self.capacity = []
        self.records = [[] for _ in range(n + 1)]
        self.cut_weights = []
        self._decompose(rebuild_tree(n, edges))

        self.base = 1
        while self.base < len(self.cut_weights):
            self.base *= 2
        self.best = [NEG_INF] * (2 * self.base)
        for cut in range(len(self.cut_weights)):
            self.best[self.base + cut] = self._candidate(cut)
        for i in range(self.base - 1, 0, -1):
            self.best[i] = max(self.best[2 * i], self.best[2 * i + 1])

    def _decompose(self, graph):
        total_nodes = len(graph) - 1
        banned = bytearray(total_nodes - 1)
        parent = [0] * (total_nodes + 1)
        parent_edge = [0] * (total_nodes + 1)
        parent_weight = [0] * (total_nodes + 1)
        size = [0] * (total_nodes + 1)
        components = [1]

        def collect(start):
            heap_id = len(self.heaps)
            heap = []
            stack = [(start, 0, 0)]
            while stack:
                u, father, distance = stack.pop()
                if u <= self.n:
                    neg_distance = -distance
                    heap.append((neg_distance << self.node_bits) | u)
                    self.records[u].append((neg_distance << self.heap_bits) | heap_id)
                for v, weight, edge_id in graph[u]:
                    if v != father and not banned[edge_id]:
                        stack.append((v, u, distance + weight))
            heapq.heapify(heap)
            self.heaps.append(heap)
            self.capacity.append(len(heap))

        while components:
            root = components.pop()
            parent[root] = 0
            size[root] = 1
            order = [root]
            for u in order:
                for v, weight, edge_id in graph[u]:
                    if v == parent[u] or banned[edge_id]:
                        continue
                    parent[v] = u
                    parent_edge[v] = edge_id
                    parent_weight[v] = weight
                    size[v] = 1
                    order.append(v)

            count = len(order)
            if count == 1:
                continue

            # 删除后较大一侧最小的边，即当前连通块的中心边。
            best_size = count
            child = 0
            for u in reversed(order[1:]):
                size[parent[u]] += size[u]
                larger = max(size[u], count - size[u])
                if larger < best_size:
                    best_size = larger
                    child = u

            father = parent[child]
            banned[parent_edge[child]] = 1
            self.cut_weights.append(parent_weight[child])
            collect(father)
            collect(child)
            components.append(father)
            components.append(child)

    def _candidate(self, cut):
        left = self.heaps[2 * cut]
        right = self.heaps[2 * cut + 1]
        if not left or not right:
            return NEG_INF
        return (
            -(left[0] >> self.node_bits)
            - (right[0] >> self.node_bits)
            + self.cut_weights[cut]
        )

    def toggle(self, node):
        if not 1 <= node <= self.n:
            raise ValueError("节点编号必须在 1 到 n 之间")
        self.white[node] ^= 1
        self.white_count += 1 if self.white[node] else -1

        for record in self.records[node]:
            heap_id = record & self.heap_mask
            neg_distance = record >> self.heap_bits
            heap = self.heaps[heap_id]
            if self.white[node]:
                heapq.heappush(heap, (neg_distance << self.node_bits) | node)

            # 同一节点在同一堆中的距离不变，变白后旧堆项也可以复用。
            while heap and not self.white[heap[0] & self.node_mask]:
                heapq.heappop(heap)

            # 定期清除黑点和重复项，避免空间随着操作次数无限增长。
            if len(heap) > 2 * self.capacity[heap_id]:
                heap[:] = [
                    item for item in set(heap) if self.white[item & self.node_mask]
                ]
                heapq.heapify(heap)

            cut = heap_id // 2
            pos = self.base + cut
            self.best[pos] = self._candidate(cut)
            pos //= 2
            while pos:
                value = max(self.best[2 * pos], self.best[2 * pos + 1])
                if self.best[pos] == value:
                    break
                self.best[pos] = value
                pos //= 2

    def query(self):
        if self.white_count == 0:
            return -1
        if self.white_count == 1:
            return 0
        return self.best[1]


def solve():
    data = iter(sys.stdin.buffer.read().split())
    n = int(next(data))
    if n < 1:
        raise ValueError("节点数必须为正数")
    edges = [(int(next(data)), int(next(data)), int(next(data))) for _ in range(n - 1)]
    diameter = WhiteDiameter(n, edges)
    q = int(next(data))
    answers = []
    for _ in range(q):
        operation = next(data).lower()
        if operation == b"a":
            diameter.toggle(int(next(data)))
        elif operation == b"c":
            answers.append(str(diameter.query()))
        else:
            raise ValueError(f"未知操作: {operation!r}")
    sys.stdout.write("\n".join(answers))


if __name__ == "__main__":
    solve()
