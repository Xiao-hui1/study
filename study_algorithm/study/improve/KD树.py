"""使用二维 KD 树查找距离目标点最近的 m 个点。"""

import heapq


class KDTree:
    def __init__(self, points):
        """构建 KD 树；每个点应为包含两个坐标的序列。"""
        indexed = []
        for index, point in enumerate(points):
            x, y = point
            indexed.append(((x, y), index))
        self.root = self._build(indexed, 0)

    @classmethod
    def _build(cls, points, depth):
        if not points:
            return None
        axis = depth % 2
        points.sort(key=lambda item: (item[0][axis], item[1]))
        mid = len(points) // 2
        return (
            points[mid],
            axis,
            cls._build(points[:mid], depth + 1),
            cls._build(points[mid + 1 :], depth + 1),
        )

    def nearest(self, p, m):
        """返回最近的 m 个点，按距离升序排列；距离相同时按输入顺序排列。"""
        if m < 0:
            raise ValueError("m 必须非负")
        if m == 0:
            return []
        x, y = p
        target = (x, y)
        heap = []

        def search(node):
            if node is None:
                return
            (point, index), axis, left, right = node
            distance = (point[0] - x) ** 2 + (point[1] - y) ** 2
            entry = (-distance, -index, point)
            if len(heap) < m:
                heapq.heappush(heap, entry)
            elif entry[:2] > heap[0][:2]:
                heapq.heapreplace(heap, entry)

            delta = target[axis] - point[axis]
            near, far = (left, right) if delta < 0 else (right, left)
            search(near)
            if len(heap) < m or delta * delta <= -heap[0][0]:
                search(far)

        search(self.root)
        return [entry[2] for entry in sorted(heap, key=lambda e: (-e[0], -e[1]))]


def nearest_points(points, p, m):
    """一次性查找二维平面上离 p 最近的 m 个点。"""
    return KDTree(points).nearest(p, m)
