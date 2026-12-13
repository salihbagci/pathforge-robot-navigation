"""Discrete simulation with independent race lanes and reserved fleet cells."""

from planner import DStar, METHODS, search, VALID


def fleet_step(paths):
    occupied = {p[0] for p in paths}
    for p in paths:
        if len(p) > 1 and p[1] not in occupied:
            occupied.add(p[1])
            p.pop(0)


class Lab:
    def __init__(self, data, mode=0, pair=(0, 5)):
        self.a, self.b, w = data
        self.w = set(w)
        self.mode = mode
        self.pair = list(pair)
        self.movers = []
        self.running = False
        self.frame = 0
        self.reset()

    def reset(self):
        self.running = False
        self.frame = 0
        self.movers = []
        pairs = [(self.a, self.b)]
        if self.mode == 1:
            pairs *= 2
        if self.mode == 2:
            free = sorted(VALID - self.w - {self.a, self.b})
            for y in (11, 2):
                if len(free) < 2:
                    break
                s = min(free, key=lambda p: abs(p[0] - 2) + abs(p[1] - y))
                free.remove(s)
                g = min(free, key=lambda p: abs(p[0] - 33) + abs(p[1] - y))
                free.remove(g)
                pairs.append((s, g))
        self.pos = [p for p, q in pairs]
        self.goals = [q for p, q in pairs]
        self.engines = [DStar(p, q) for p, q in pairs]
        self.steps = [0] * len(pairs)
        self.finish = [None] * len(pairs)
        self.plan()

    def plan(self):
        self.results = []
        self.paths = []
        self.blocked = self.w | {p for p, d in self.movers}
        for i, (s, g) in enumerate(zip(self.pos, self.goals)):
            obstacles = self.blocked.copy()
            if self.mode == 2:
                obstacles.update(set(self.pos + self.goals) - {s, g})
            idx = self.pair[i if self.mode == 1 else 0]

            def solve(j):
                return (
                    self.engines[i].plan(s, obstacles)
                    if j == 5
                    else search(METHODS[j], s, g, obstacles)
                )

            if i == 0:
                self.stats = [solve(j) for j in range(6)]
                result = self.stats[idx]
            else:
                result = solve(idx)
            self.results.append(result)
            self.paths.append(result.path.copy() or [s])
        self.reveal = max(len(r.visited) for r in self.results)

    def toggle(self):
        self.movers = (
            []
            if self.movers
            else [
                ((x, 12), d)
                for x, d in ((9, 1), (21, -1), (27, 1))
                if (x, 12) not in self.w | set(self.pos + self.goals)
            ]
        )
        self.plan()

    def tick(self):
        if self.reveal < max(len(r.visited) for r in self.results):
            self.reveal += 22
            return
        self.frame += 1
        if self.movers and self.frame % 2 == 0:
            taken = self.w | set(self.pos + self.goals)
            for i, ((x, y), d) in enumerate(self.movers):
                if (x, y + d) not in VALID - taken:
                    d = -d
                if (x, y + d) in VALID - taken:
                    y += d
                self.movers[i] = ((x, y), d)
            self.plan()
        if self.mode == 2:
            self.plan()
            fleet_step(self.paths)
        else:
            for path in self.paths:
                if len(path) > 1:
                    path.pop(0)
        for i, p in enumerate(self.paths):
            self.steps[i] += int(p[0] != self.pos[i])
            self.pos[i] = p[0]
            if p[0] == self.goals[i] and self.finish[i] is None:
                self.finish[i] = self.frame
        if self.pos == self.goals or (
            not self.movers and all(len(p) == 1 for p in self.paths)
        ):
            self.running = False
