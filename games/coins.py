"""Coin Rush -- Greedy algorithm (coin change), and where greedy fails.

The player pays an exact amount using as few coins as possible.
We then show the greedy answer (always take the largest coin that fits)
and the true optimum (dynamic programming), so the player can see that
greedy is optimal for normal coins but can FAIL for a "tricky" coin system.
"""
import random
import time

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, fmt_time, save_score, score_line, efficiency)

GAME = "Coin Rush"
SYSTEMS = {
    "normal": [1, 2, 5, 10, 20, 50, 100, 200, 500],   # canonical: greedy is optimal
    "tricky": [1, 7, 10, 25],                        # non-canonical: greedy can fail
}


def greedy_change(coins, amount):
    """Greedy: repeatedly take the largest coin that still fits."""
    picked, trace = [], []
    left = amount
    for c in sorted(coins, reverse=True):
        while c <= left:
            picked.append(c)
            left -= c
            trace.append("take %d (left %d)" % (c, left))
    return picked, trace


def optimal_change(coins, amount):
    """DP: best[x] = 1 + min(best[x - c]) over coins c <= x."""
    INF = float("inf")
    best = [0] + [INF] * amount
    last = [0] * (amount + 1)
    for x in range(1, amount + 1):
        for c in coins:
            if c <= x and best[x - c] + 1 < best[x]:
                best[x] = best[x - c] + 1
                last[x] = c
    picked, x = [], amount
    while x > 0:
        picked.append(last[x])
        x -= last[x]
    return sorted(picked, reverse=True)


def new_amount(mode):
    coins = SYSTEMS[mode]
    if mode == "normal":
        return random.randint(30, 499)
    # tricky: usually pick an amount where greedy is NOT optimal, to show the failure
    amounts = list(range(11, 61))
    fails = [a for a in amounts if len(greedy_change(coins, a)[0]) > len(optimal_change(coins, a))]
    if random.random() < 0.75:
        return random.choice(fails)
    return random.choice(amounts)


def coin_positions(coins):
    gap = 110
    start = W // 2 - gap * (len(coins) - 1) // 2
    return [(start + i * gap, 250) for i in range(len(coins))]


def draw_coin(surf, x, y, value, r):
    col = YELLOW if value < 10 else (ACCENT if value < 100 else GREEN)
    pygame.draw.circle(surf, col, (x, y), r)
    pygame.draw.circle(surf, WHITE, (x, y), r, 2)
    text(surf, value, x, y, max(12, r * 2 // 3), DARK, center=True, bold=True)


def run(screen, player):
    clock = pygame.time.Clock()
    mode = "normal"

    btn_normal = Button(20, 70, 230, 36, "Normal coins (canonical)", PANEL2, 16)
    btn_tricky = Button(260, 70, 250, 36, "Tricky coins {1,7,10,25}", PANEL2, 16)
    btn_undo = Button(330, 400, 120, 38, "Undo", PANEL2)
    btn_clear = Button(460, 400, 120, 38, "Clear", PANEL2)
    btn_pay = Button(590, 400, 180, 38, "PAY", GREEN)
    btn_next = Button(780, 400, 160, 38, "Next Round", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)

    def new_round():
        return {"amount": new_amount(mode), "picked": [], "start": time.time(),
                "done": False, "time": 0, "score": 0, "greedy": None, "trace": None, "opt": None}

    s = new_round()

    while True:
        clock.tick(FPS)
        coins = SYSTEMS[mode]
        positions = coin_positions(coins)
        total = sum(s["picked"])
        btn_pay.enabled = (total == s["amount"]) and not s["done"]
        btn_normal.color = ACCENT if mode == "normal" else PANEL2
        btn_tricky.color = ORANGE if mode == "tricky" else PANEL2

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_normal.clicked(event) and mode != "normal":
                mode = "normal"
                s = new_round()
            elif btn_tricky.clicked(event) and mode != "tricky":
                mode = "tricky"
                s = new_round()
            elif btn_next.clicked(event):
                s = new_round()
            elif not s["done"]:
                if btn_undo.clicked(event) and s["picked"]:
                    s["picked"].pop()
                elif btn_clear.clicked(event):
                    s["picked"] = []
                elif btn_pay.clicked(event):
                    s["done"] = True
                    s["time"] = time.time() - s["start"]
                    s["greedy"], s["trace"] = greedy_change(coins, s["amount"])
                    s["opt"] = optimal_change(coins, s["amount"])
                    s["score"] = efficiency(len(s["opt"]), len(s["picked"]))
                    save_score(GAME, player, s["score"], "%s amount %d: %d coins (opt %d)" % (
                        mode, s["amount"], len(s["picked"]), len(s["opt"])))
                elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    for (cx, cy), c in zip(positions, coins):
                        if (event.pos[0] - cx) ** 2 + (event.pos[1] - cy) ** 2 <= 40 ** 2:
                            s["picked"].append(c)

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Coin Rush", "Greedy Algorithms")
        btn_normal.draw(screen)
        btn_tricky.draw(screen)
        text(screen, "Pay EXACTLY this amount with the FEWEST coins:", 560, 70, 18, GREY)
        text(screen, str(s["amount"]), 720, 122, 48, YELLOW, center=True, bold=True)
        elapsed = s["time"] if s["done"] else time.time() - s["start"]
        text(screen, "Time: " + fmt_time(elapsed), W - 20, 180, 20, WHITE, right=True)

        text(screen, "Click coins to add them:", 20, 180, 18, GREY)
        for (cx, cy), c in zip(positions, coins):
            draw_coin(screen, cx, cy, c, 40)

        # what the player picked
        panel(screen, pygame.Rect(20, 310, W - 40, 80))
        col = GREEN if total == s["amount"] else (RED if total > s["amount"] else WHITE)
        text(screen, "Your total: %d / %d    coins used: %d" % (total, s["amount"], len(s["picked"])),
             35, 318, 20, col, bold=True)
        if total > s["amount"]:
            text(screen, "Too much! Undo some coins.", W - 40, 320, 18, RED, right=True)
        for i, c in enumerate(s["picked"][:38]):
            draw_coin(screen, 50 + i * 27, 365, c, 12)
        if len(s["picked"]) > 38:
            text(screen, "...", 50 + 38 * 27, 355, 20, WHITE)

        for b in (btn_undo, btn_clear, btn_pay, btn_next):
            b.draw(screen)

        # results
        panel(screen, pygame.Rect(20, 450, W - 40, 210))
        if not s["done"]:
            paragraph(screen, [
                ("How greedy works: always take the LARGEST coin that still fits, then repeat.", YELLOW),
                "For normal (canonical) coin systems like 1, 2, 5, 10, 20, 50... greedy always gives "
                "the minimum number of coins. For a strange system like {1, 7, 10, 25} it can fail!",
                "Try the Tricky coins mode, then press PAY to compare yourself with Greedy and with the "
                "true optimum (found by Dynamic Programming).",
                (score_line(GAME), GREY),
            ], 35, 465, W - 80, 18)
        else:
            g, o, p = s["greedy"], s["opt"], s["picked"]
            cols = [("YOU", p, ACCENT), ("GREEDY (largest first)", g, ORANGE), ("OPTIMAL (DP)", o, GREEN)]
            for i, (name, lst, colr) in enumerate(cols):
                x = 35 + i * 350
                text(screen, "%s: %d coins" % (name, len(lst)), x, 460, 20, colr, bold=True)
                shown = " + ".join(map(str, lst[:14])) + (" + ..." if len(lst) > 14 else "")
                paragraph(screen, [shown], x, 488, 320, 16, WHITE)
            if len(g) > len(o):
                verdict = ("GREEDY FAILED: it used %d coins but %d is possible. "
                           "Taking the biggest coin first is not always best here!" % (len(g), len(o)), RED)
            else:
                verdict = ("Greedy found the optimal answer (%d coins)." % len(o), GREEN)
            paragraph(screen, [
                verdict,
                ("Greedy steps: " + ", ".join(s["trace"][:7]) + (" ..." if len(s["trace"]) > 7 else ""), GREY),
                ("Your score (optimal / your coins): %d / 100   |   time %s   |   %s" % (
                    s["score"], fmt_time(s["time"]), score_line(GAME)), YELLOW),
            ], 35, 560, W - 80, 17)
        text(screen, "Greedy: O(k) choices, fast.  DP: O(amount x coins), always optimal.", 20, 680, 16, GREY)
        btn_menu.draw(screen)
        pygame.display.flip()
