"""Backpack Heist -- 0/1 Knapsack with Dynamic Programming.

The player picks items under a weight limit. Then the DP table
dp[i][w] = best value using the first i items with capacity w
is filled in live, cell by cell, and the optimal haul is traced back.
"""
import random

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, save_score, score_line, efficiency)

GAME = "Backpack Heist"
NAMES = ["Gold Bar", "Laptop", "Painting", "Watch", "Necklace", "Camera",
         "Vase", "Phone", "Crown", "Tablet", "Ring", "Statue"]
N_ITEMS = 6


def make_items():
    while True:
        names = random.sample(NAMES, N_ITEMS)
        items = [{"name": nm, "w": random.randint(1, 6), "v": random.randint(2, 12) * 5} for nm in names]
        cap = random.randint(8, 12)
        if sum(it["w"] for it in items) >= cap + 4:
            return items, cap


def knapsack(items, cap):
    n = len(items)
    dp = [[0] * (cap + 1) for _ in range(n + 1)]
    for i in range(1, n + 1):
        wt, val = items[i - 1]["w"], items[i - 1]["v"]
        for w in range(cap + 1):
            dp[i][w] = dp[i - 1][w]
            if wt <= w and val + dp[i - 1][w - wt] > dp[i][w]:
                dp[i][w] = val + dp[i - 1][w - wt]
    chosen, path, w = [], [], cap
    for i in range(n, 0, -1):
        path.append((i, w))
        if dp[i][w] != dp[i - 1][w]:
            chosen.append(i - 1)
            w -= items[i - 1]["w"]
    path.append((0, w))
    return dp, sorted(chosen), path


def card_rect(i):
    return pygame.Rect(20 + (i % 2) * 215, 110 + (i // 2) * 92, 205, 82)


def run(screen, player):
    clock = pygame.time.Clock()
    btn_steal = Button(20, 470, 200, 40, "STEAL! (submit)", GREEN)
    btn_skip = Button(230, 470, 200, 40, "Skip animation", PANEL2)
    btn_new = Button(230, 470, 200, 40, "New Heist", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)

    def new_game():
        items, cap = make_items()
        dp, chosen, path = knapsack(items, cap)
        return {"items": items, "cap": cap, "dp": dp, "chosen": chosen, "path": path,
                "mine": set(), "phase": "pick", "cells": 0, "timer": 0.0, "score": 0,
                "msg": "Click items to put them in (or take them out of) your backpack."}

    s = new_game()

    while True:
        dt = clock.tick(FPS) / 1000
        items, cap, dp = s["items"], s["cap"], s["dp"]
        n = len(items)
        total_cells = n * (cap + 1)
        my_w = sum(items[i]["w"] for i in s["mine"])
        my_v = sum(items[i]["v"] for i in s["mine"])
        best = dp[n][cap]
        btn_skip.visible = s["phase"] == "solving"
        btn_new.visible = s["phase"] != "solving"
        btn_steal.visible = s["phase"] == "pick"

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_new.clicked(event):
                s = new_game()
                continue
            if btn_skip.clicked(event):
                s["cells"] = total_cells
            if s["phase"] == "pick":
                if btn_steal.clicked(event):
                    s["phase"] = "solving"
                    s["score"] = efficiency(best, my_v, higher_is_better=True)
                    save_score(GAME, player, s["score"], "value %d (optimal %d)" % (my_v, best))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for i in range(n):
                        if card_rect(i).collidepoint(event.pos):
                            if i in s["mine"]:
                                s["mine"].remove(i)
                            elif my_w + items[i]["w"] <= cap:
                                s["mine"].add(i)
                                s["msg"] = "Added %s." % items[i]["name"]
                            else:
                                s["msg"] = "Too heavy! The backpack would break."

        # fill the DP table one cell at a time
        if s["phase"] == "solving":
            s["timer"] += dt
            while s["timer"] >= 0.06 and s["cells"] < total_cells:
                s["timer"] -= 0.06
                s["cells"] += 1
            if s["cells"] >= total_cells:
                s["phase"] = "done"

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Backpack Heist", "0/1 Knapsack - Dynamic Programming")
        text(screen, "Items in the room (W = weight, V = value):", 20, 72, 18, GREY)
        for i, it in enumerate(items):
            r = card_rect(i)
            mine = i in s["mine"]
            panel(screen, r, PANEL2 if mine else PANEL, border=ACCENT if mine else None)
            if s["phase"] == "done" and i in s["chosen"]:
                pygame.draw.rect(screen, YELLOW, r, 3, border_radius=10)
                text(screen, "OPTIMAL", r.right - 10, r.y + 8, 14, YELLOW, right=True, bold=True)
            text(screen, "%d. %s" % (i + 1, it["name"]), r.x + 12, r.y + 8, 19, WHITE, bold=True)
            text(screen, "W: %d kg" % it["w"], r.x + 12, r.y + 38, 18, ORANGE)
            text(screen, "V: $%d" % it["v"], r.x + 105, r.y + 38, 18, GREEN)
            if mine:
                text(screen, "IN BAG", r.x + 12, r.y + 60, 13, ACCENT, bold=True)

        # backpack bar
        panel(screen, pygame.Rect(20, 390, 420, 70))
        text(screen, "Your bag: %d / %d kg    value $%d" % (my_w, cap, my_v), 32, 398, 19, WHITE, bold=True)
        pygame.draw.rect(screen, DARK, (32, 428, 396, 20), border_radius=6)
        pygame.draw.rect(screen, ACCENT, (32, 428, int(396 * my_w / cap), 20), border_radius=6)
        btn_steal.draw(screen)
        btn_skip.draw(screen)
        btn_new.draw(screen)
        paragraph(screen, [s["msg"]], 20, 520, 420, 16, GREY)

        # DP table
        tx, ty = 460, 72
        label_w = 120
        cw = min(42, (W - 20 - tx - label_w) // (cap + 1))
        rh = 30
        text(screen, "DP table: dp[i][w] = best value using items 1..i with capacity w", tx, ty, 17, YELLOW)
        ty += 26
        text(screen, "i \\ w", tx + 6, ty + 6, 15, GREY)
        for w in range(cap + 1):
            text(screen, w, tx + label_w + w * cw + cw // 2, ty + rh // 2, 15, GREY, center=True)
        cur = None
        if s["phase"] != "pick" and s["cells"] < total_cells:
            cur = (s["cells"] // (cap + 1) + 1, s["cells"] % (cap + 1))
        path = set(s["path"]) if s["phase"] == "done" else set()
        for i in range(n + 1):
            y = ty + (i + 1) * rh
            label = "0 (none)" if i == 0 else "%d %s" % (i, items[i - 1]["name"][:9])
            text(screen, label, tx + 4, y + 7, 14, WHITE)
            for w in range(cap + 1):
                rect = pygame.Rect(tx + label_w + w * cw, y, cw - 2, rh - 2)
                filled = i == 0 or (s["phase"] != "pick" and (i - 1) * (cap + 1) + w < s["cells"])
                col = PANEL
                if (i, w) in path:
                    col = (110, 90, 20)
                if cur and (i, w) == cur:
                    col = YELLOW
                pygame.draw.rect(screen, col, rect, border_radius=4)
                if cur and i == cur[0] - 1:
                    wt = items[cur[0] - 1]["w"]
                    if w == cur[1]:
                        pygame.draw.rect(screen, ACCENT, rect, 2, border_radius=4)
                    if cur[1] - wt >= 0 and w == cur[1] - wt:
                        pygame.draw.rect(screen, GREEN, rect, 2, border_radius=4)
                if filled:
                    text(screen, dp[i][w], rect.centerx, rect.centery, 14,
                         DARK if col == YELLOW else WHITE, center=True)

        # explanation of the current cell
        ey = ty + (n + 2) * rh + 10
        panel(screen, pygame.Rect(tx, ey, W - 20 - tx, 660 - ey))
        if s["phase"] == "pick":
            paragraph(screen, [
                "Rule for each cell (item i has weight wt and value v):",
                ("dp[i][w] = dp[i-1][w]   if wt > w   (can't take it)", WHITE),
                ("dp[i][w] = max(dp[i-1][w],  v + dp[i-1][w-wt])   otherwise", YELLOW),
                "Skip it (blue) or take it (green). Pick your loot, then press STEAL to watch the table fill.",
                "Time O(n x W), space O(n x W).",
                (score_line(GAME), GREY),
            ], tx + 12, ey + 10, W - 50 - tx, 16)
        elif cur:
            i, w = cur
            it = items[i - 1]
            if it["w"] > w:
                line = "dp[%d][%d]: %s weighs %d > %d, can't take it -> dp[%d][%d] = %d" % (
                    i, w, it["name"], it["w"], w, i - 1, w, dp[i - 1][w])
            else:
                line = "dp[%d][%d] = max(skip: dp[%d][%d] = %d,  take: %d + dp[%d][%d] = %d) = %d" % (
                    i, w, i - 1, w, dp[i - 1][w], it["v"], i - 1, w - it["w"],
                    it["v"] + dp[i - 1][w - it["w"]], dp[i][w])
            paragraph(screen, [("Computing cell (yellow):", YELLOW), line,
                               ("Blue = skip option, green = take option.", GREY)],
                      tx + 12, ey + 10, W - 50 - tx, 16)
        else:
            opt_items = ", ".join(items[i]["name"] for i in s["chosen"])
            opt_w = sum(items[i]["w"] for i in s["chosen"])
            paragraph(screen, [
                ("Optimal haul: $%d  (%d kg)" % (best, opt_w), GREEN),
                "Items: " + opt_items,
                ("Your haul: $%d  (%d kg)" % (my_v, my_w), ACCENT),
                "Traceback (gold cells): if dp[i][w] != dp[i-1][w], item i was taken.",
                ("Score (your value / optimal): %d / 100   |   %s" % (s["score"], score_line(GAME)), YELLOW),
            ], tx + 12, ey + 10, W - 50 - tx, 16)

        btn_menu.draw(screen)
        pygame.display.flip()
