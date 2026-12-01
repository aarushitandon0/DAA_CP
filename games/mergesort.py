"""Merge Master -- Divide and Conquer (Merge Sort).

The player sorts 8 blocks by dragging one block onto another (swap).
At the same time merge sort runs as an animated tree: the array is split
in halves down to single blocks (divide), then sorted halves are merged
back up (conquer). The player races the algorithm.
"""
import random
import time

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, fmt_time, save_score, score_line, efficiency)

GAME = "Merge Master"
N = 8
SPEEDS = [("Slow", 1.0), ("Normal", 0.6), ("Fast", 0.3)]
BLOCK_W, BLOCK_GAP, BLOCK_X, BASE_Y = 70, 14, 40, 330
TREE_X, TREE_Y, CELL, GAP, ROW_H = 40, 380, 44, 14, 40


def merge_sort_events(arr):
    """Record every split and merge that recursive merge sort performs."""
    events = []

    def sort(lo, hi, depth):
        events.append(("split", depth, lo, list(arr[lo:hi]), 0))
        if hi - lo <= 1:
            return list(arr[lo:hi])
        mid = (lo + hi) // 2
        left = sort(lo, mid, depth + 1)
        right = sort(mid, hi, depth + 1)
        merged, i, j, comps = [], 0, 0, 0
        while i < len(left) and j < len(right):
            comps += 1
            if left[i] <= right[j]:
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged += left[i:] + right[j:]
        events.append(("merge", depth, lo, merged, comps, left, right))
        return merged

    sort(0, len(arr), 0)
    return events


def min_swaps(arr):
    """Fewest swaps needed to sort = n - (number of cycles)."""
    pos = {v: i for i, v in enumerate(sorted(arr))}
    seen = [False] * len(arr)
    total = 0
    for i in range(len(arr)):
        if seen[i] or pos[arr[i]] == i:
            continue
        j, cycle = i, 0
        while not seen[j]:
            seen[j] = True
            j = pos[arr[j]]
            cycle += 1
        total += cycle - 1
    return total


def block_x(i):
    return BLOCK_X + i * (BLOCK_W + BLOCK_GAP)


def tree_cell_x(idx, depth):
    size = N >> depth
    return TREE_X + idx * CELL + (idx // size) * GAP


def run(screen, player):
    clock = pygame.time.Clock()
    speed_i = 1
    btn_speed = Button(720, 70, 200, 36, "", PANEL2)
    btn_start = Button(930, 70, 150, 36, "START RACE", GREEN)
    btn_new = Button(930, 70, 150, 36, "New Round", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)

    def new_game():
        arr = random.sample(range(5, 100), N)
        while arr == sorted(arr):
            random.shuffle(arr)
        return {"arr": arr, "orig": list(arr), "events": merge_sort_events(arr), "k": 0,
                "timer": 0.0, "phase": "ready", "drag": None, "swaps": 0, "t0": 0.0,
                "my_time": None, "bot_time": None, "score": 0, "opt_swaps": min_swaps(arr)}

    s = new_game()

    while True:
        dt = clock.tick(FPS) / 1000
        now = time.time()
        btn_speed.label = "Algorithm speed: " + SPEEDS[speed_i][0]
        btn_start.visible = s["phase"] == "ready"
        btn_new.visible = s["phase"] != "ready"
        btn_speed.enabled = s["phase"] == "ready"

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_speed.clicked(event):
                speed_i = (speed_i + 1) % len(SPEEDS)
            elif btn_start.clicked(event):
                s["phase"] = "race"
                s["t0"] = now
            elif btn_new.clicked(event):
                s = new_game()
            elif s["phase"] == "race":
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i in range(N):
                        if pygame.Rect(block_x(i), 100, BLOCK_W, BASE_Y - 100).collidepoint(event.pos):
                            s["drag"] = i
                elif event.type == pygame.MOUSEBUTTONUP and event.button == 1 and s["drag"] is not None:
                    mx = event.pos[0]
                    target = min(range(N), key=lambda i: abs(block_x(i) + BLOCK_W // 2 - mx))
                    i = s["drag"]
                    if target != i:
                        s["arr"][i], s["arr"][target] = s["arr"][target], s["arr"][i]
                        s["swaps"] += 1
                    s["drag"] = None

        # algorithm progress
        if s["phase"] in ("race", "done") and s["k"] < len(s["events"]):
            s["timer"] += dt
            if s["timer"] >= SPEEDS[speed_i][1]:
                s["timer"] = 0
                s["k"] += 1
                if s["k"] == len(s["events"]):
                    s["bot_time"] = now - s["t0"]

        if s["phase"] == "race" and s["arr"] == sorted(s["arr"]):
            s["phase"] = "done"
            s["my_time"] = now - s["t0"]
            s["score"] = efficiency(s["opt_swaps"], s["swaps"])
            save_score(GAME, player, s["score"], "%d swaps (min %d), %s" % (
                s["swaps"], s["opt_swaps"], fmt_time(s["my_time"])))

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Merge Master", "Divide & Conquer - Merge Sort")
        btn_speed.draw(screen)
        btn_start.draw(screen)
        btn_new.draw(screen)
        text(screen, "YOU: drag a block onto another to swap them. Sort small -> big!", 40, 70, 18, GREY)

        mouse = pygame.mouse.get_pos()
        for i, v in enumerate(s["arr"]):
            h = 40 + v * 1.7
            x = block_x(i)
            if s["drag"] == i:
                x = mouse[0] - BLOCK_W // 2
            rect = pygame.Rect(x, BASE_Y - h, BLOCK_W, h)
            in_place = v == sorted(s["arr"])[i]
            colr = GREEN if in_place else ACCENT
            if s["drag"] == i:
                colr = YELLOW
            pygame.draw.rect(screen, colr, rect, border_radius=6)
            text(screen, v, rect.centerx, rect.bottom - 18, 20, DARK, center=True, bold=True)
        pygame.draw.line(screen, GREY, (30, BASE_Y + 2), (block_x(N - 1) + BLOCK_W + 10, BASE_Y + 2), 2)

        # player stats (to the right of the blocks)
        elapsed = 0 if s["phase"] == "ready" else (s["my_time"] if s["my_time"] is not None else now - s["t0"])
        panel(screen, pygame.Rect(720, 120, 360, 215))
        lines = [("Your swaps: %d   Time: %s" % (s["swaps"], fmt_time(elapsed)), WHITE),
                 ("Fewest swaps possible: %d" % s["opt_swaps"], YELLOW)]
        if s["phase"] == "ready":
            lines.append("Press START RACE. Merge sort (below) races you!")
        elif s["phase"] == "done":
            if s["bot_time"] is None or s["my_time"] < s["bot_time"]:
                lines.append(("You beat merge sort!", GREEN))
            else:
                lines.append(("Merge sort finished first (%s)." % fmt_time(s["bot_time"]), ORANGE))
            lines.append(("Score (min swaps / your swaps): %d / 100" % s["score"], GREEN))
        lines.append((score_line(GAME), GREY))
        paragraph(screen, lines, 735, 130, 330, 17)

        # merge sort tree
        shown = s["events"][:s["k"]]
        rows = {}
        for ev in shown:
            kind, depth, lo, vals = ev[0], ev[1], ev[2], ev[3]
            row = depth if kind == "split" else 2 * 3 - depth
            rows.setdefault(row, {})[lo] = vals
        last = shown[-1] if shown else None
        labels = ["split", "split", "split", "single", "merge", "merge", "merge"]
        for row in range(7):
            depth = row if row <= 3 else 6 - row
            y = TREE_Y + row * ROW_H
            text(screen, labels[row], TREE_X - 35, y + 10, 12, GREY)
            for lo, vals in rows.get(row, {}).items():
                for k, v in enumerate(vals):
                    x = tree_cell_x(lo + k, depth)
                    colr = ORANGE if row < 3 else (PURPLE if row == 3 else GREEN)
                    pygame.draw.rect(screen, colr, (x, y, CELL - 4, ROW_H - 8), border_radius=5)
                    text(screen, v, x + (CELL - 4) // 2, y + (ROW_H - 8) // 2, 15, DARK, center=True, bold=True)
                if last and last[2] == lo and (row == (last[1] if last[0] == "split" else 6 - last[1])):
                    x0 = tree_cell_x(lo, depth) - 3
                    x1 = tree_cell_x(lo + len(vals) - 1, depth) + CELL - 1
                    pygame.draw.rect(screen, YELLOW, (x0, y - 3, x1 - x0, ROW_H - 2), 3, border_radius=6)

        # explanation / log on the right
        panel(screen, pygame.Rect(560, 350, W - 580, 310))
        comps = sum(ev[4] for ev in shown if ev[0] == "merge")
        status = "DONE in %s" % fmt_time(s["bot_time"]) if s["bot_time"] is not None else "step %d / %d" % (
            s["k"], len(s["events"]))
        lines = [("Merge sort: %s,  comparisons: %d" % (status, comps), YELLOW)]
        if last is None:
            lines.append("Waiting to start...")
        elif last[0] == "split":
            if len(last[3]) > 1:
                lines.append("DIVIDE: split %s into two halves" % last[3])
            else:
                lines.append("Base case: [%d] has one element, already sorted" % last[3][0])
        else:
            lines.append("CONQUER: merge %s + %s -> %s  (%d comparisons)" % (last[5], last[6], last[3], last[4]))
        lines += [
            ("Orange rows = divide, purple = single blocks, green = merged (sorted) results.", GREY),
            "Recurrence: T(n) = 2T(n/2) + n  =>  O(n log n).",
            "For n = 8: log2(8) = 3 levels, about n log n = 24 comparisons at most.",
            "Original array: %s" % s["orig"],
        ]
        paragraph(screen, lines, 575, 362, W - 610, 16)
        btn_menu.draw(screen)
        pygame.display.flip()
