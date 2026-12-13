import unittest
from random import Random
from planner import METHODS, CELLS, search, distance
from app import demo


class SearchTests(unittest.TestCase):
    def test_maps(self):
        a, b, w = demo()
        for walls in [
            w,
            set(),
            *(set(Random(i).sample(CELLS, 160)) - {a, b} for i in range(10)),
        ]:
            results = [search(m, a, b, walls).path for m in METHODS]
            self.assertEqual(len(set(map(len, results[:3]))), 1)
            for path in results:
                self.assertEqual(bool(path), bool(results[0]))
                if path:
                    self.assertEqual((path[0], path[-1]), (a, b))
                    self.assertFalse(walls.intersection(path))
                    self.assertTrue(
                        all(distance(p, q) == 1 for p, q in zip(path, path[1:]))
                    )

    def test_blocked(self):
        for m in METHODS:
            self.assertFalse(search(m, (0, 0), (2, 2), {(0, 1), (1, 0)}).path)

    def test_same(self):
        for m in METHODS:
            self.assertEqual(search(m, (0, 0), (0, 0), set()).path, [(0, 0)])

    def test_replan(self):
        a, b, w = demo()
        path = search("A*", a, b, w).path
        new = search("A*", path[3], b, w | {path[4]}).path
        self.assertEqual(new[0], path[3])
        self.assertNotIn(path[4], new)
