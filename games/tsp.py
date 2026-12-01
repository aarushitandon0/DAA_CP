"""Escape the NP-Hard Maze -- Travelling Salesman (NP-hard) and Approximation.

The player plans a tour through 10 cities by clicking them in order.
Then the game shows:
  * why brute force explodes: (n-1)!/2 possible tours, with real timing
  * an approximation: Nearest Neighbour (greedy) + 2-opt improvement, O(n^2)
  * the exact optimum (Held-Karp DP, O(n^2 * 2^n) - only OK for small n)
"""
import itertools
import math
import random
import time

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, save_score, score_line, efficiency)

GAME = "NP-Hard Maze (TSP)"
N = 10
MAP = pygame.Rect(20, 70, 660, 590)


def make_cities():
    pts = []
    while len(pts) < N:
        p = (random.randint(MAP.x + 40, MAP.right - 40), random.randint(MAP.y + 40, MAP.bottom - 40))
        if all(math.dist(p, q) >= 70 for q in pts):
            pts.append(p)
    return pts


def dist_matrix(pts):
    return [[math.dist(a, b) / 10 for b in pts] for a in pts]


def tour_length(tour, d):
    return sum(d[tour[i]][tour[(i + 1) % len(tour)]] for i in range(len(tour)))


def nearest_neighbour(d):
    """Greedy: from the current city always go to the closest unvisited one."""
    tour = [0]
    left = set(range(1, len(d)))
    while left:
        nxt = min(left, key=lambda c: d[tour[-1]][c])
        tour.append(nxt)
        left.remove(nxt)
    return tour


def two_opt(tour, d):
    """Keep reversing a segment while it makes the tour shorter (removes crossings)."""
    tour = list(tour)
    n = len(tour)
    improved = True
    while improved:
        improved = False
        for i in range(1, n - 1):
            for j in range(i + 1, n):
                a, b = tour[i - 1], tour[i]
                c, e = tour[j], tour[(j + 1) % n]
                if d[a][c] + d[b][e] < d[a][b] + d[c][e] - 1e-9:
                    tour[i:j + 1] = reversed(tour[i:j + 1])
                    improved = True
    return tour


def held_karp(d):
    """Exact TSP with dynamic programming over subsets. O(n^2 * 2^n)."""
    n = len(d)
    best = {(1, 0): (0.0, None)}            # (visited mask, last city) -> (cost, previous city)
    for mask in range(1, 1 << n):
        if not mask & 1:
            continue
        for j in range(n):
            if (mask, j) not in best:
                continue
            cost = best[(mask, j)][0]
            for k in range(n):
                if mask & (1 << k):
                    continue
                key = (mask | (1 << k), k)
                new = cost + d[j][k]
                if key not in best or new < best[key][0]:
                    best[key] = (new, j)
    full = (1 << n) - 1
    cost, last = min((best[(full, j)][0] + d[j][0], j) for j in range(1, n))
    tour, mask, j = [], full, last
    while j is not None:
        tour.append(j)
        prev = best[(mask, j)][1]
        mask ^= 1 << j
        j = prev
    return cost, tour[::-1]


def brute_force(d):
    n = len(d)
    best, best_tour = float("inf"), None
    for perm in itertools.permutations(range(1, n)):
        tour = (0,) + perm
        length = tour_length(tour, d)
        if length < best:
            best, best_tour = length, list(tour)
    return best, best_tour


def time_per_tour():
    """Measure how long brute force takes per tour on THIS computer (8 cities)."""
    pts = [(random.randint(0, 500), random.randint(0, 500)) for _ in range(8)]
    d = dist_matrix(pts)
    t = time.perf_counter()
    brute_force(d)
    return (time.perf_counter() - t) / math.factorial(7)


def human_time(sec):
    if sec < 1:
        return "%.3f s" % sec
    if sec < 60:
        return "%.1f s" % sec
    if sec < 3600:
        return "%.1f min" % (sec / 60)
    if sec < 86400:
        return "%.1f hours" % (sec / 3600)
    if sec < 3.15e7:
        return "%.1f days" % (sec / 86400)
    years = sec / 3.15e7
    return "%.1f years" % years if years < 1e6 else "%.1e years" % years


def draw_tour(surf, pts, tour, colr, width, closed=True, dashed=False):
    seq = tour + [tour[0]] if closed and len(tour) > 1 else tour
    for a, b in zip(seq, seq[1:]):
        pa, pb = pts[a], pts[b]
        if not dashed:
            pygame.draw.line(surf, colr, pa, pb, width)
        else:
            length = math.dist(pa, pb)
            steps = max(1, int(length // 12))
            for k in range(0, steps, 2):
                t0, t1 = k / steps, min(1, (k + 1) / steps)
                p0 = (pa[0] + (pb[0] - pa[0]) * t0, pa[1] + (pb[1] - pa[1]) * t0)
                p1 = (pa[0] + (pb[0] - pa[0]) * t1, pa[1] + (pb[1] - pa[1]) * t1)
                pygame.draw.line(surf, colr, p0, p1, width)


def run(screen, player):
    clock = pygame.time.Clock()
    rx = 700
    btn_undo = Button(rx, 70, 120, 36, "Undo", PANEL2)
    btn_new = Button(rx + 130, 70, 140, 36, "New Map", ACCENT)
    btn_mine = Button(rx, 70, 120, 36, "Yours", ACCENT, 16)
    btn_apx = Button(rx + 125, 70, 120, 36, "Approx", ORANGE, 16)
    btn_opt = Button(rx + 250, 70, 130, 36, "Optimal", GREEN, 16)
    btn_new2 = Button(rx + 130, 625, 140, 36, "New Map", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)
    per_tour = time_per_tour()

    def new_game():
        pts = make_cities()
        return {"pts": pts, "d": dist_matrix(pts), "tour": [0], "done": False, "show": [True, True, True],
                "anim": 0, "timer": 0.0, "t0": time.time()}

    s = new_game()

    def finish():
        d = s["d"]
        s["done"] = True
        s["time"] = time.time() - s["t0"]
        s["mine"] = tour_length(s["tour"], d)
        s["nn"] = nearest_neighbour(d)
        s["nn_len"] = tour_length(s["nn"], d)
        s["apx"] = two_opt(s["nn"], d)
        s["apx_len"] = tour_length(s["apx"], d)
        t = time.perf_counter()
        s["opt_len"], s["opt"] = held_karp(d)
        s["hk_time"] = time.perf_counter() - t
        s["score"] = efficiency(s["opt_len"], s["mine"])
        save_score(GAME, player, s["score"], "tour %.1f (optimal %.1f)" % (s["mine"], s["opt_len"]))

    while True:
        dt = clock.tick(FPS) / 1000
        pts = s["pts"]
        for b in (btn_undo, btn_new):
            b.visible = not s["done"]
        for b in (btn_mine, btn_apx, btn_opt, btn_new2):
            b.visible = s["done"]

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_new.clicked(event) or btn_new2.clicked(event):
                s = new_game()
                continue
            if not s["done"]:
                if btn_undo.clicked(event) and len(s["tour"]) > 1:
                    s["tour"].pop()
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i, p in enumerate(pts):
                        if i not in s["tour"] and math.dist(event.pos, p) < 20:
                            s["tour"].append(i)
                            if len(s["tour"]) == N:
                                finish()
                            break
            else:
                for idx, b in enumerate((btn_mine, btn_apx, btn_opt)):
                    if b.clicked(event):
                        s["show"][idx] = not s["show"][idx]

        if s["done"] and s["anim"] < N:
            s["timer"] += dt
            if s["timer"] >= 0.3:
                s["timer"] = 0
                s["anim"] += 1

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Escape the NP-Hard Maze", "NP-Completeness / Approximation (TSP)")
        pygame.draw.rect(screen, (30, 36, 54), MAP, border_radius=12)
        if s["done"]:
            if s["show"][2]:
                draw_tour(screen, pts, s["opt"], GREEN, 3, dashed=True)
            if s["show"][1]:
                if s["anim"] < N:
                    draw_tour(screen, pts, s["nn"][:s["anim"] + 1], ORANGE, 4, closed=False)
                else:
                    draw_tour(screen, pts, s["apx"], ORANGE, 4)
            if s["show"][0]:
                draw_tour(screen, pts, s["tour"], ACCENT, 2)
        else:
            draw_tour(screen, pts, s["tour"], ACCENT, 3, closed=False)
        for i, p in enumerate(pts):
            visited = i in s["tour"]
            colr = YELLOW if i == 0 else (ACCENT if visited else WHITE)
            pygame.draw.circle(screen, colr, p, 16)
            text(screen, "H" if i == 0 else i, p[0], p[1], 16, DARK, center=True, bold=True)

        for b in (btn_undo, btn_new, btn_mine, btn_apx, btn_opt, btn_new2):
            b.draw(screen)
        panel(screen, pygame.Rect(rx, 115, W - 20 - rx, 500))
        x0, wid = rx + 14, W - 50 - rx
        if not s["done"]:
            so_far = tour_length(s["tour"], s["d"]) if len(s["tour"]) > 1 else 0
            paragraph(screen, [
                ("Start at H (home), click every city once. The tour returns home automatically.", WHITE),
                ("Cities visited: %d / %d" % (len(s["tour"]), N), YELLOW),
                ("Length so far: %.1f km" % (so_far - (s["d"][s["tour"][-1]][0] if len(s["tour"]) > 1 else 0)), WHITE),
                "",
                ("Why is this hard?", ORANGE),
                "This is the Travelling Salesman Problem, which is NP-hard. No known algorithm "
                "finds the best tour in polynomial time. Checking all tours means (n-1)!/2 tours: "
                "for 10 cities that is 181,440, for 20 cities about 6 x 10^16!",
                "So in practice we use APPROXIMATION algorithms that are fast and give a near-optimal tour.",
                (score_line(GAME), GREY),
            ], x0, 125, wid, 16)
        else:
            y = paragraph(screen, [
                ("Your tour: %.1f km" % s["mine"], ACCENT),
                ("Nearest Neighbour (greedy): %.1f km" % s["nn_len"], ORANGE),
                ("NN + 2-opt (approx, O(n^2)): %.1f km" % s["apx_len"], ORANGE),
                ("Exact optimum (Held-Karp DP): %.1f km" % s["opt_len"], GREEN),
                ("Approx is %.1f%% above optimal." % (100 * (s["apx_len"] / s["opt_len"] - 1)), WHITE),
                ("Score (optimal / yours): %d / 100" % s["score"], YELLOW),
            ], x0, 125, wid, 16)
            text(screen, "Brute force explosion (on this PC):", x0, y + 6, 16, RED, bold=True)
            y += 30
            text(screen, "Cities", x0, y, 15, GREY)
            text(screen, "Tours (n-1)!/2", x0 + 70, y, 15, GREY)
            text(screen, "Brute-force time", x0 + 210, y, 15, GREY)
            for n in (5, 8, 10, 15, 20, 25):
                y += 20
                tours = math.factorial(n - 1) // 2
                text(screen, n, x0, y, 15, WHITE)
                text(screen, "{:,}".format(tours) if tours < 10 ** 9 else "%.1e" % tours, x0 + 70, y, 15, WHITE)
                text(screen, human_time(tours * per_tour), x0 + 210, y, 15, YELLOW if n <= 10 else RED)
            paragraph(screen, [
                ("Held-Karp took %.2f s for 10 cities, but grows as 2^n: 40 cities would be impossible." % s["hk_time"], GREY),
                (score_line(GAME), GREY),
            ], x0, y + 26, wid, 15)
        btn_menu.draw(screen)
        pygame.display.flip()
