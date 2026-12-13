"""PathForge desktop workbench."""

import json
from pathlib import Path
from random import Random
import pygame as pg
from planner import W, H, CELLS, VALID, METHODS, search

FILE = Path("map.json")
MINT = "#4de6bd"
LIGHT = "#edf3ff"
MUTED = "#a1b3ca"
BLUE = "#78acff"


def demo():
    return (
        (2, 19),
        (33, 4),
        {
            (x, y)
            for x in range(6, 33, 6)
            for y in range(H)
            if abs(y - (6 if x % 12 else 17)) > 1
        },
    )


def load_map():
    a, b, blocks = json.loads(FILE.read_text())
    if not isinstance(blocks, list) or not all(
        isinstance(p, list) and len(p) == 2 and all(type(i) == int for i in p)
        for p in [a, b, *blocks]
    ):
        raise ValueError
    a, b, w = tuple(a), tuple(b), set(map(tuple, blocks))
    if not w <= VALID or not {a, b} <= VALID - w:
        raise ValueError
    return a, b, w


from simulation import Lab
from functools import lru_cache

ROOT = Path(__file__).parent
BG = "#0a101b"
PANEL = "#121e30"
ACC = [MINT, "#b29aff", "#ffc15c"]


@lru_cache(None)
def font(size, bold):
    return pg.font.Font(
        str(ROOT / ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf")), size
    )


class UI:
    def __init__(self, screen):
        self.s = screen
        self.lab = Lab(demo())
        self.tr = True
        self.speed = 12
        self.drag = False
        self.msg = ""
        self.buttons = []
        self.maps = []

    def t(self, tr, en):
        return tr if self.tr else en

    def box(self, r, color, radius=10):
        pg.draw.rect(self.s, color, r, border_radius=radius)

    def text(self, x, y, msg, size=14, color=LIGHT, bold=False):
        self.s.blit(font(size, bold).render(str(msg), True, color), (x, y))

    def button(self, r, msg, key, on=False):
        rect = pg.Rect(r)
        self.buttons.append((rect, key))
        self.box(rect, MINT if on else "#223249", 8)
        label = font(13, True).render(msg, True, BG if on else LIGHT)
        self.s.blit(label, label.get_rect(center=rect.center))

    def grid(self, x, y, n, i):
        l = self.lab
        self.maps.append((pg.Rect(x, y, W * n, H * n), n))

        def pt(p):
            return x + p[0] * n + n // 2, y + p[1] * n + n // 2

        seen = set(l.results[i].visited[: l.reveal])
        for p in CELLS:
            cx, cy = pt(p)
            col = (
                "#556780"
                if p in l.w
                else ("#164149" if not i else "#332f53") if p in seen else "#192538"
            )
            self.box((cx - n // 2, cy - n // 2, n - 1, n - 1), col, 3)
            if p in l.w:
                pg.draw.line(
                    self.s,
                    "#8397af",
                    (cx - n // 3, cy - n // 3),
                    (cx + n // 3, cy - n // 3),
                )
        for p, d in l.movers:
            cx, cy = pt(p)
            self.box((cx - 6, cy - 6, 12, 12), "#ff606c", 3)
            pg.draw.line(self.s, "white", (cx - 3, cy - 2 * d), (cx, cy + 2 * d), 2)
            pg.draw.line(self.s, "white", (cx + 3, cy - 2 * d), (cx, cy + 2 * d), 2)
        for j in (range(len(l.pos)) if l.mode == 2 else [i]):
            c = ACC[j]
            path = l.paths[j]
            if l.reveal >= len(l.results[j].visited) and len(path) > 1:
                pg.draw.lines(self.s, c, False, list(map(pt, path)), max(2, n // 5))
            pg.draw.circle(self.s, c, pt(l.goals[j]), n // 2 - 1, 2)
            cx, cy = pt(l.pos[j])
            r = n // 2
            self.box((cx - r, cy - r, n, n), "#050915", 4)
            self.box((cx - r + 3, cy - r + 1, n - 6, n - 2), c, 3)
            self.box((cx - r + 4, cy - 3, n - 8, 5), BG, 2)
            pg.draw.circle(self.s, "white", (cx, cy - 1), 1)

    def draw(self):
        self.buttons = []
        self.maps = []
        l = self.lab
        t = self.t
        self.s.fill(BG)
        self.text(26, 19, "PathForge", 26, LIGHT, True)
        self.text(188, 30, "2.0", 13, MINT, True)
        for i, name in enumerate(
            [t("Simülasyon", "Simulation"), t("Yarış", "Race"), t("Filo", "Fleet")]
        ):
            self.button(
                (315 + 134 * i, 18, 126, 37), name, "mode" + str(i), l.mode == i
            )
        self.button((1070, 18, 70, 37), "EN" if self.tr else "TR", "lang")
        self.button((1150, 18, 96, 37), t("Sıfırla", "Reset"), "reset")
        race = l.mode == 1
        if race:
            for i in range(2):
                x = 24 + i * 624
                self.box((x, 78, 608, 476), PANEL)
                self.text(x + 16, 92, METHODS[l.pair[i]], 20, ACC[i], True)
                self.text(
                    x + 290,
                    95,
                    t("Adım", "Steps")
                    + f"  {l.steps[i]}    /    "
                    + t("Bitiş turu", "Finish tick")
                    + f'  {l.finish[i] or "—"}',
                    15,
                )
                self.grid(x + 16, 132, 16, i)
                self.text(
                    x + 16,
                    523,
                    t("Yöntem seç", "Choose planner") + "   " + str(i + 1),
                    13,
                    MUTED,
                )
                for j, m in enumerate(METHODS):
                    self.button(
                        (x + 98 * j, 568, 92, 34), m, f"pick{i}{j}", l.pair[i] == j
                    )
        else:
            self.grid(24, 76, 23, 0)
            self.box((870, 76, 376, 552), PANEL, 15)
            self.text(890, 94, t("Planlayıcılar", "Planners"), 20, LIGHT, True)
            self.text(
                890,
                133,
                t(
                    "YÖNTEM          ADIM       DÜĞÜM         SÜRE (ms)",
                    "METHOD        STEPS       NODES         TIME (ms)",
                ),
                12,
                MUTED,
                True,
            )
            for i, r in enumerate(l.stats):
                y = 160 + i * 56
                active = i == l.pair[0]
                self.buttons.append((pg.Rect(880, y, 356, 53), f"pick0{i}"))
                if active:
                    self.box((880, y, 356, 53), "#1a4247")
                for x, v in zip(
                    [890, 996, 1070, 1159],
                    [
                        METHODS[i],
                        len(r.path) - 1 if r.path else "—",
                        len(r.visited),
                        f"{r.ms:.2f}",
                    ],
                ):
                    self.text(x, y + 6, v, 14, MINT if active else LIGHT, True)
                self.box((891, y + 35, 330, 5), "#2b3b52", 2)
                self.box(
                    (
                        891,
                        y + 35,
                        max(1, int(330 * r.ms / max(q.ms for q in l.stats))),
                        5,
                    ),
                    MINT if active else "#7195cf",
                    2,
                )
            self.text(
                890,
                508,
                t("Planlama süresi  •  son ölçüm", "Planning time  •  last sample"),
                13,
                MUTED,
            )
            for i, p in enumerate(l.paths):
                self.text(
                    890,
                    536 + i * 27,
                    f"R{i+1}     "
                    + t("Adım", "Steps")
                    + f"  {l.steps[i]}      "
                    + t("Kalan", "Left")
                    + "  "
                    + (
                        str(len(p) - 1)
                        if l.results[i].path
                        else t("Yol yok", "Blocked")
                    ),
                    14,
                    ACC[i],
                    True,
                )
        self.button(
            (24, 652, 140, 40),
            t("Duraklat", "Pause") if l.running else t("Başlat", "Run"),
            "run",
            True,
        )
        self.button((176, 652, 158, 40), t("Aramayı izle", "Replay search"), "show")
        self.button(
            (346, 652, 173, 40),
            t("Hareketli engel", "Moving obstacles"),
            "move",
            bool(l.movers),
        )
        self.button((531, 652, 110, 40), t("Rastgele", "Random"), "random")
        self.button((653, 652, 96, 40), t("Temizle", "Clear"), "clear")
        self.button((761, 652, 90, 40), "Demo", "demo")
        self.text(877, 663, t("Hız", "Speed") + f"   {self.speed} /s", 14)
        self.box((999, 669, 235, 6), "#32455d")
        pg.draw.circle(self.s, MINT, (999 + (self.speed - 1) * 10, 672), 9)
        self.text(
            25,
            713,
            t(
                "Sol: engel    Sağ: sil    Shift: başlangıç    Ctrl: hedef    S / L: kaydet / yükle    Boşluk: başlat / duraklat",
                "Left: draw    Right: erase    Shift: start    Ctrl: goal    S / L: save / load    Space: run / pause",
            ),
            14,
            MUTED,
        )
        self.text(
            25,
            745,
            self.msg
            or (
                t("Hedefe ulaşıldı", "Arrived")
                if l.pos == l.goals
                else (
                    t("Rota bulunamadı", "No route")
                    if not l.results[0].path
                    else t(
                        "Izgara 36 × 24   /   Dört yönlü hareket",
                        "Grid 36 × 24   /   Four-way movement",
                    )
                )
            ),
            14,
            MINT,
        )
        if l.mode == 2:
            self.text(
                770,
                745,
                t(
                    "Grafik R1 için • Öncelik sırası R1, R2, R3",
                    "Chart for R1 • Priority R1, R2, R3",
                ),
                14,
                MUTED,
            )

    def action(self, k):
        l = self.lab
        self.msg = ""
        if k == "lang":
            self.tr = not self.tr
        elif k.startswith("mode"):
            l.mode = int(k[-1])
            l.reset()
        elif k.startswith("pick"):
            l.pair[int(k[-2])] = int(k[-1])
            l.reset()
        elif k == "run":
            l.running = not l.running
        elif k == "reset":
            l.reset()
        elif k == "show":
            l.reset()
            l.reveal = 0
            l.running = True
        elif k == "move":
            l.toggle()
        elif k in ("demo", "random", "clear"):
            if k == "demo":
                l.a, l.b, l.w = demo()
            else:
                l.w = (
                    set(Random().sample(sorted(VALID - {l.a, l.b}), 165))
                    if k == "random"
                    else set()
                )
            l.reset()
        elif k in ("save", "load"):
            try:
                if k == "save":
                    FILE.write_text(json.dumps([l.a, l.b, sorted(l.w)]))
                else:
                    l.a, l.b, l.w = load_map()
                    l.reset()
                self.msg = "map.json ✓"
            except (OSError, ValueError, TypeError, RecursionError):
                self.msg = self.t("Dosya hatası", "File error")

    def pointer(self, pos, left, right, down, mods):
        x, y = pos
        if down and left:
            for r, k in self.buttons:
                if r.collidepoint(pos):
                    self.action(k)
                    return
            self.drag = 990 <= x <= 1245 and 650 <= y <= 694
        if left and self.drag:
            self.speed = max(1, min(24, round((x - 999) / 10) + 1))
            return
        l = self.lab
        for rect, n in self.maps:
            if not rect.collidepoint(pos):
                continue
            p = ((x - rect.x) // n, (y - rect.y) // n)
            if down and left and mods & (pg.KMOD_SHIFT | pg.KMOD_CTRL):
                if mods & pg.KMOD_SHIFT:
                    l.a = p
                else:
                    l.b = p
                l.w.discard(p)
                l.reset()
            elif left and p not in l.blocked | set(l.pos + l.goals + [l.a]):
                l.w.add(p)
                l.plan()
            elif right and p in l.w:
                l.w.remove(p)
                l.plan()


def main():
    pg.init()
    screen = pg.display.set_mode((1270, 784), pg.RESIZABLE)
    pg.display.set_caption("PathForge 2.0")
    ui = UI(pg.Surface((1270, 784)))
    ui.draw()
    clock = pg.time.Clock()
    last = 0
    keys = dict(
        zip(
            "123456rdcs lm".replace(" ", ""),
            [f"pick0{i}" for i in range(6)]
            + ["random", "demo", "clear", "save", "load", "move"],
        )
    )
    while True:
        w, h = screen.get_size()
        for e in pg.event.get():
            if e.type == pg.QUIT:
                pg.quit()
                return
            if e.type == pg.KEYDOWN:
                if e.key == pg.K_SPACE:
                    ui.action("run")
                elif e.unicode.lower() in keys:
                    ui.action(keys[e.unicode.lower()])
            if e.type == pg.MOUSEBUTTONUP:
                ui.drag = False
            if e.type in (pg.MOUSEBUTTONDOWN, pg.MOUSEMOTION):
                down = e.type == pg.MOUSEBUTTONDOWN
                left, _, right = (
                    (e.button == 1, False, e.button == 3) if down else e.buttons[:3]
                )
                if left or right:
                    ui.pointer(
                        (e.pos[0] * 1270 // w, e.pos[1] * 784 // h),
                        left,
                        right,
                        down,
                        pg.key.get_mods(),
                    )
        now = pg.time.get_ticks()
        if ui.lab.running and now - last >= 1000 / ui.speed:
            ui.lab.tick()
            last = now
        ui.draw()
        pg.transform.smoothscale(ui.s, (w, h), screen)
        pg.display.flip()
        clock.tick(60)


if __name__ == "__main__":
    main()
