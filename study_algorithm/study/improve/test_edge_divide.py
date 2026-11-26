import importlib.util
import random
import subprocess
import sys
import unittest
from pathlib import Path


TEMPLATE = Path(__file__).with_name("树(边分治).py")
spec = importlib.util.spec_from_file_location("edge_divide", TEMPLATE)
edge_divide = importlib.util.module_from_spec(spec)
spec.loader.exec_module(edge_divide)


def all_distances(n, edges):
    graph = [[] for _ in range(n + 1)]
    for u, v, weight in edges:
        graph[u].append((v, weight))
        graph[v].append((u, weight))
    result = []
    for start in range(1, n + 1):
        distances = [0] * (n + 1)
        stack = [(start, 0)]
        while stack:
            u, parent = stack.pop()
            for v, weight in graph[u]:
                if v != parent:
                    distances[v] = distances[u] + weight
                    stack.append((v, u))
        result.append(distances)
    return result


class EdgeDivideTests(unittest.TestCase):
    def test_cli_color_changes_and_empty_set(self):
        data = """\
5
1 2 3
1 3 4
3 4 5
3 5 1
13
C
a 4
c
A 2
C
A 1
A 3
A 5
C
A 4
C
A 2
C
"""
        result = subprocess.run(
            [sys.executable, str(TEMPLATE)],
            input=data,
            text=True,
            capture_output=True,
            check=True,
        )
        self.assertEqual(result.stdout.splitlines(), ["12", "8", "5", "-1", "0", "12"])

    def test_rebuild_preserves_distances_and_degree(self):
        edges = [(1, 2, 4), (1, 3, 0), (1, 4, 8), (1, 5, -2), (3, 6, 7)]
        graph = edge_divide.rebuild_tree(6, edges)
        self.assertLessEqual(max(map(len, graph)), 3)
        self.assertEqual(sum(map(len, graph)) // 2, len(graph) - 2)
        expected = all_distances(6, edges)
        for start in range(1, 7):
            stack = [(start, 0, 0)]
            while stack:
                u, parent, distance = stack.pop()
                if u <= 6:
                    self.assertEqual(distance, expected[start - 1][u])
                for v, weight, _ in graph[u]:
                    if v != parent:
                        stack.append((v, u, distance + weight))

    def test_random_operations_against_brute_force(self):
        rng = random.Random(20261112)
        for trial in range(120):
            n = rng.randint(1, 20)
            edges = [(rng.randrange(1, v), v, rng.randint(-8, 15)) for v in range(2, n + 1)]
            distances = all_distances(n, edges)
            diameter = edge_divide.WhiteDiameter(n, edges)
            white = set(range(1, n + 1))

            for operation in range(100):
                if rng.randrange(3):
                    node = rng.randint(1, n)
                    diameter.toggle(node)
                    if node in white:
                        white.remove(node)
                    else:
                        white.add(node)
                if len(white) == 0:
                    expected = -1
                elif len(white) == 1:
                    expected = 0
                else:
                    expected = max(
                        distances[u - 1][v] for u in white for v in white if u < v
                    )
                self.assertEqual(diameter.query(), expected, (trial, operation, edges, white))

    def test_repeated_toggles_keep_heaps_bounded(self):
        edges = [(1, v, v) for v in range(2, 21)]
        diameter = edge_divide.WhiteDiameter(20, edges)
        for _ in range(3000):
            diameter.toggle(2)
            self.assertEqual(diameter.query(), 39)
        for heap, capacity in zip(diameter.heaps, diameter.capacity):
            self.assertLessEqual(len(heap), 2 * capacity)

    def test_large_and_negative_edge_weights(self):
        large = 1 << 350
        negative = -(1 << 300)
        diameter = edge_divide.WhiteDiameter(
            4, [(1, 2, negative), (2, 3, large), (2, 4, 1)]
        )
        self.assertEqual(diameter.query(), large + 1)
        diameter.toggle(3)
        self.assertEqual(diameter.query(), 1)
        diameter.toggle(4)
        self.assertEqual(diameter.query(), negative)

    def test_deep_chain_and_high_degree_star(self):
        n = 3000
        for edges in (
            [(v - 1, v, 1) for v in range(2, n + 1)],
            [(1, v, 1) for v in range(2, n + 1)],
        ):
            diameter = edge_divide.WhiteDiameter(n, edges)
            self.assertLess(max(map(len, diameter.records)), 40)
            self.assertEqual(diameter.query(), n - 1 if edges[1][0] == 2 else 2)
            diameter.toggle(n)
            self.assertEqual(diameter.query(), n - 2 if edges[1][0] == 2 else 2)


if __name__ == "__main__":
    unittest.main()
