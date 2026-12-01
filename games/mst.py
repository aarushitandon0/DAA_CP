"""Island Hopper -- Minimum Spanning Tree (Kruskal and Prim).

The player builds bridges so every island is connected, trying to keep the
total cost low. Then Kruskal's algorithm is animated on the same map:
edges sorted by cost, each accepted unless it would form a cycle
(checked with Union-Find). Prim's algorithm is also run to show it gives
the same minimum cost.
"""
import math
import random

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, save_score, score_line, efficiency)

GAME = "Island Hopper"
N = 8
MAP = pygame.Rect(20, 70, 680, 590)
NAMES = "ABCDEFGH"


class DSU:
    """Union-Find: tells if two islands are already connected."""
    def __init__(self, n):
        self.parent = list(range(n))

    def find(self, x):
        while self.parent[x] != x:
            self.parent[x] = self.parent[self.parent[x]]
            x = self.parent[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        self.parent[ra] = rb
        return True


def make_map():
    while True:
        pts = []
        tries = 0
        while len(pts) < N and tries < 5000:
            tries += 1
            p = (random.randint(MAP.x + 50, MAP.right - 50), random.randint(MAP.y + 50, MAP.bottom - 50))
            if all(math.dist(p, q) >= 130 for q in pts):
                pts.append(p)
        if len(pts) < N:
            continue
        edges = set()
        for i in range(N):
            near = sorted((j for j in range(N) if j != i), key=lambda j: math.dist(pts[i], pts[j]))[:3]
            for j in near:
                edges.add((min(i, j), max(i, j)))
        edges = [(round(math.dist(pts[a], pts[b]) / 10), a, b) for a, b in edges]
        dsu = DSU(N)
        for _, a, b in edges:
            dsu.union(a, b)
        if len({dsu.find(i) for i in range(N)}) == 1:
            return pts, edges


def kruskal_steps(edges):
    """Return list of (edge, accepted?) in the order Kruskal looks at them."""
    dsu = DSU(N)
    steps, taken = [], 0
    for e in sorted(edges):
        if taken == N - 1:
            break
        ok = dsu.union(e[1], e[2])
        taken += ok
        steps.append((e, ok))
    return steps


def prim_cost(edges):
    INF = float("inf")
    cost = [[INF] * N for _ in range(N)]
    for c, a, b in edges:
        cost[a][b] = cost[b][a] = c
    in_tree = [False] * N
    key = [INF] * N
    key[0] = 0
    total = 0
    for _ in range(N):
        u = min((i for i in range(N) if not in_tree[i]), key=lambda i: key[i])
        in_tree[u] = True
        total += key[u]
        for v in range(N):
            if not in_tree[v] and cost[u][v] < key[v]:
                key[v] = cost[u][v]
    return total


def seg_dist(p, a, b):
    ax, ay = a
    bx, by = b
    dx, dy = bx - ax, by - ay
    t = max(0, min(1, ((p[0] - ax) * dx + (p[1] - ay) * dy) / (dx * dx + dy * dy)))
    return math.dist(p, (ax + t * dx, ay + t * dy))


def run(screen, player):
    clock = pygame.time.Clock()
    btn_build = Button(720, 70, 170, 40, "Build! (submit)", GREEN)
    btn_skip = Button(900, 70, 180, 40, "Skip animation", PANEL2)
    btn_new = Button(900, 70, 180, 40, "New Map", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)

    def new_game():
        pts, edges = make_map()
        steps = kruskal_steps(edges)
        mst = sum(e[0] for e, ok in steps if ok)
        return {"pts": pts, "edges": edges, "mine": set(), "phase": "build", "steps": steps,
                "mst": mst, "prim": prim_cost(edges), "k": 0, "timer": 0.0, "score": 0}

    s = new_game()

    while True:
        dt = clock.tick(FPS) / 1000
        pts, edges = s["pts"], s["edges"]
        dsu = DSU(N)
        for e in s["mine"]:
            dsu.union(e[1], e[2])
        groups = len({dsu.find(i) for i in range(N)})
        my_cost = sum(e[0] for e in s["mine"])
        btn_build.enabled = s["phase"] == "build" and groups == 1
        btn_skip.visible = s["phase"] == "kruskal"
        btn_new.visible = s["phase"] != "kruskal"

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_new.clicked(event):
                s = new_game()
                continue
            if btn_skip.clicked(event):
                s["k"] = len(s["steps"])
            if s["phase"] == "build":
                if btn_build.clicked(event):
                    s["phase"] = "kruskal"
                    s["score"] = efficiency(s["mst"], my_cost)
                    save_score(GAME, player, s["score"], "cost %d (MST %d)" % (my_cost, s["mst"]))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and MAP.collidepoint(event.pos):
                    best = min(edges, key=lambda e: seg_dist(event.pos, pts[e[1]], pts[e[2]]))
                    if seg_dist(event.pos, pts[best[1]], pts[best[2]]) < 12:
                        s["mine"] ^= {best}

        if s["phase"] == "kruskal":
            s["timer"] += dt
            if s["timer"] >= 0.8 and s["k"] < len(s["steps"]):
                s["timer"] = 0
                s["k"] += 1
            if s["k"] >= len(s["steps"]):
                s["phase"] = "done"

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Island Hopper", "Minimum Spanning Tree (Kruskal / Prim)")
        pygame.draw.rect(screen, (25, 60, 100), MAP, border_radius=12)
        seen = s["steps"][:s["k"]]
        accepted = {e for e, ok in seen if ok}
        rejected = {e for e, ok in seen if not ok}
        current = seen[-1][0] if seen and s["phase"] == "kruskal" else None
        for e in edges:
            c, a, b = e
            pa, pb = pts[a], pts[b]
            if e in s["mine"]:
                pygame.draw.line(screen, GREEN, pa, pb, 9)
            if e in accepted:
                pygame.draw.line(screen, YELLOW, pa, pb, 4)
            elif e in rejected:
                pygame.draw.line(screen, RED, pa, pb, 3)
            elif e not in s["mine"]:
                pygame.draw.line(screen, (90, 120, 150), pa, pb, 2)
            if e == current:
                pygame.draw.line(screen, WHITE, pa, pb, 2)
            mx, my = (pa[0] + pb[0]) // 2, (pa[1] + pb[1]) // 2
            pygame.draw.rect(screen, DARK, (mx - 15, my - 11, 30, 22), border_radius=6)
            text(screen, c, mx, my, 15, WHITE, center=True, bold=True)
        for i, p in enumerate(pts):
            pygame.draw.circle(screen, (225, 200, 130), p, 24)
            pygame.draw.circle(screen, (60, 150, 70), p, 18)
            text(screen, NAMES[i], p[0], p[1], 20, WHITE, center=True, bold=True)

        # right panel
        btn_build.draw(screen)
        btn_skip.draw(screen)
        btn_new.draw(screen)
        panel(screen, pygame.Rect(720, 120, 360, 540))
        x0, y0 = 735, 130
        text(screen, "Your bridges: %d   cost: %d" % (len(s["mine"]), my_cost), x0, y0, 18, GREEN, bold=True)
        text(screen, "Island groups: %d %s" % (groups, "(all connected!)" if groups == 1 else "(need 1)"),
             x0, y0 + 24, 16, WHITE)
        if s["phase"] == "build":
            paragraph(screen, [
                "Click a bridge (line) to build / remove it. Connect ALL islands as cheaply as possible.",
                ("Kruskal's algorithm (greedy):", YELLOW),
                "1. Sort all bridges by cost.",
                "2. Take the cheapest bridge that does NOT make a cycle (Union-Find check).",
                "3. Stop after N-1 = %d bridges." % (N - 1),
                "Time: O(E log E).",
                ("Prim's algorithm grows one tree from a start island, always adding the cheapest "
                 "edge leaving the tree. O(V^2) here. Both give the same minimum cost.", GREY),
                (score_line(GAME), GREY),
            ], x0, y0 + 56, 330, 16)
        else:
            text(screen, "Kruskal: sorted edges", x0, y0 + 52, 17, YELLOW, bold=True)
            y = y0 + 76
            for idx, (e, ok) in enumerate(s["steps"]):
                c, a, b = e
                label = "%s-%s  cost %d" % (NAMES[a], NAMES[b], c)
                if idx < s["k"]:
                    status, colr = ("ACCEPT", YELLOW) if ok else ("REJECT (cycle)", RED)
                else:
                    status, colr = "", GREY
                text(screen, label, x0, y, 15, colr)
                text(screen, status, x0 + 150, y, 15, colr, bold=True)
                y += 18
            if s["phase"] == "done":
                paragraph(screen, [
                    ("MST cost (Kruskal) = %d,  Prim = %d" % (s["mst"], s["prim"]), YELLOW),
                    ("Your cost = %d.  Score: %d / 100" % (my_cost, s["score"]), GREEN),
                    ("Gold = optimal MST, green = your bridges.", WHITE),
                    (score_line(GAME), GREY),
                ], x0, y + 10, 330, 16)
        btn_menu.draw(screen)
        pygame.display.flip()
