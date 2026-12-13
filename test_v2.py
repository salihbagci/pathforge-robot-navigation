import unittest
from random import Random
import pygame as pg
from app import UI, demo
from planner import search, DStar, VALID, distance
from simulation import Lab, fleet_step


class V2(unittest.TestCase):
    def test_repair(self):
        rng = Random(24)
        a, b, w = demo()
        d = DStar(a, b)
        for _ in range(150):
            w.symmetric_difference_update(rng.sample(sorted(VALID - {a, b}), 10))
            path = d.plan(a, w).path
            self.assertEqual(len(path), len(search("BFS", a, b, w).path))
            self.assertFalse(set(path) & w)
            if len(path) > 1:
                a = path[1]

    def test_open_gate(self):
        a, b, w = demo()
        d = DStar(a, b)
        self.assertFalse(d.plan(a, w | {(6, y) for y in range(24)}).path)
        self.assertEqual(len(d.plan(a, w).path), 83)

    def test_race(self):
        lab = Lab(demo(), 1, (0, 3))
        for _ in range(346):
            lab.tick()
        self.assertEqual(lab.finish, [82, 346])

    def test_fleet(self):
        for movers in (False, True):
            lab = Lab(demo(), 2, (5, 0))
            if movers:
                lab.toggle()
            for _ in range(200):
                old = lab.pos.copy()
                lab.tick()
                self.assertEqual(len(set(lab.pos)), 3)
                self.assertFalse(set(lab.pos) & lab.blocked)
                for i, p in enumerate(lab.pos):
                    self.assertLessEqual(distance(old[i], p), 1)
                    self.assertNotIn(p, set(old) - {old[i]})
                if lab.pos == lab.goals:
                    break
            self.assertEqual(lab.pos, lab.goals)

    def test_conflict(self):
        paths = [[0, 1], [2, 1]]
        fleet_step(paths)
        self.assertEqual(paths, [[1], [2, 1]])

    def test_ui(self):
        pg.font.init()
        ui = UI(pg.Surface((1270, 784)))
        for mode in range(3):
            ui.action("mode" + str(mode))
            ui.action("lang")
            ui.draw()
            ui.pointer((1010, 670), True, False, True, 0)
            self.assertEqual(ui.speed, 2)
            ui.action("show")
            ui.lab.tick()
            self.assertEqual(ui.lab.reveal, 22)
