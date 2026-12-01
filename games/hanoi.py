"""Tower of Hanoi Speedrun -- Recursion / Divide and Conquer.

Player races a recursive solver. The solver's moves come from the classic
recursive algorithm, and the current recursion call stack is shown live.
"""
import time

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, text, paragraph, panel, Button,
                    handle_quit, header, fmt_time, save_score, score_line, efficiency)

GAME = "Tower of Hanoi"
PEG_NAMES = "ABC"
DISK_COLORS = [RED, ORANGE, YELLOW, GREEN, ACCENT, PURPLE, (240, 120, 200)]
SPEEDS = [("Slow", 1.2), ("Normal", 0.8), ("Fast", 0.4)]


def hanoi_moves(n):
    """Return the list of moves made by the recursive algorithm.
    Each move = (disk, src, dst, call_stack_at_that_moment)."""
    moves = []
    stack = []

    def solve(k, src, dst, aux):
        if k == 0:
            return
        stack.append("hanoi(%d, %s -> %s, via %s)" % (k, PEG_NAMES[src], PEG_NAMES[dst], PEG_NAMES[aux]))
        solve(k - 1, src, aux, dst)          # 1) move k-1 disks out of the way
        moves.append((k, src, dst, list(stack)))  # 2) move the biggest disk
        solve(k - 1, aux, dst, src)          # 3) put the k-1 disks back on top
        stack.pop()

    solve(n, 0, 2, 1)
    return moves


class Board:
    def __init__(self, x, n, title):
        self.x = x
        self.n = n
        self.title = title
        self.pegs = [list(range(n, 0, -1)), [], []]

    def peg_x(self, i):
        return self.x + 90 + i * 170

    def peg_at(self, mx):
        if not (self.x <= mx <= self.x + 520):
            return None
        return min(range(3), key=lambda i: abs(self.peg_x(i) - mx))

    def can_move(self, src, dst):
        if not self.pegs[src]:
            return False
        return not self.pegs[dst] or self.pegs[dst][-1] > self.pegs[src][-1]

    def move(self, src, dst):
        self.pegs[dst].append(self.pegs[src].pop())

    def solved(self):
        return len(self.pegs[2]) == self.n

    def draw(self, surf, selected=None, highlight=None):
        panel(surf, pygame.Rect(self.x, 70, 520, 420))
        text(surf, self.title, self.x + 260, 88, 22, WHITE, center=True, bold=True)
        base_y = 460
        pygame.draw.rect(surf, GREY, (self.x + 15, base_y, 490, 10), border_radius=4)
        for i in range(3):
            px = self.peg_x(i)
            col = YELLOW if selected == i else GREY
            pygame.draw.rect(surf, col, (px - 4, 190, 8, base_y - 190), border_radius=3)
            text(surf, PEG_NAMES[i], px, base_y + 20, 18, col, center=True, bold=True)
            for level, disk in enumerate(self.pegs[i]):
                width = 40 + (disk - 1) * (120 // max(1, self.n - 1))
                rect = pygame.Rect(0, 0, width, 24)
                rect.midbottom = (px, base_y - level * 26)
                if selected == i and level == len(self.pegs[i]) - 1:
                    rect.y -= 12
                pygame.draw.rect(surf, DISK_COLORS[(disk - 1) % len(DISK_COLORS)], rect, border_radius=6)
                if highlight == disk:
                    pygame.draw.rect(surf, WHITE, rect, 2, border_radius=6)
                text(surf, disk, rect.centerx, rect.centery, 15, (20, 20, 20), center=True, bold=True)


def run(screen, player):
    clock = pygame.time.Clock()
    n = 4
    speed_i = 1

    btn_minus = Button(30, 510, 40, 36, "-")
    btn_plus = Button(160, 510, 40, 36, "+")
    btn_speed = Button(220, 510, 200, 36, "", PANEL2)
    btn_start = Button(440, 510, 140, 36, "START RACE", GREEN)
    btn_again = Button(430, 420, 120, 40, "Play Again", GREEN)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)
    btn_menu2 = Button(560, 420, 120, 40, "Menu", PANEL2)

    def reset():
        return {
            "phase": "setup", "me": Board(20, n, "YOU"), "bot": Board(560, n, "RECURSIVE ALGORITHM"),
            "moves": hanoi_moves(n), "bot_i": 0, "bot_timer": 0.0, "sel": None,
            "my_moves": 0, "start": 0.0, "my_time": None, "bot_time": None,
            "msg": "Choose number of disks, then press START RACE.", "score": None,
        }

    s = reset()

    while True:
        dt = clock.tick(FPS) / 1000
        now = time.time()
        btn_speed.label = "Bot speed: " + SPEEDS[speed_i][0]

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event) or (s["phase"] == "done" and btn_menu2.clicked(event)):
                return
            if s["phase"] == "setup":
                if btn_minus.clicked(event) and n > 3:
                    n -= 1
                    s = reset()
                elif btn_plus.clicked(event) and n < 7:
                    n += 1
                    s = reset()
                elif btn_speed.clicked(event):
                    speed_i = (speed_i + 1) % len(SPEEDS)
                elif btn_start.clicked(event):
                    s["phase"] = "race"
                    s["start"] = now
                    s["msg"] = "Click a peg to pick its top disk, click another to drop it (or keys 1/2/3)."
            elif s["phase"] == "race":
                peg = None
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1 and 70 <= event.pos[1] <= 490:
                    peg = s["me"].peg_at(event.pos[0])
                elif event.type == pygame.KEYDOWN and event.key in (pygame.K_1, pygame.K_2, pygame.K_3):
                    peg = event.key - pygame.K_1
                if peg is not None:
                    if s["sel"] is None:
                        if s["me"].pegs[peg]:
                            s["sel"] = peg
                    elif peg == s["sel"]:
                        s["sel"] = None
                    elif s["me"].can_move(s["sel"], peg):
                        s["me"].move(s["sel"], peg)
                        s["my_moves"] += 1
                        s["sel"] = None
                        s["msg"] = "Good move."
                    else:
                        s["msg"] = "Illegal! A bigger disk can never sit on a smaller one."
                        s["sel"] = None
            elif s["phase"] == "done":
                if btn_again.clicked(event):
                    s = reset()

        # --- algorithm makes its moves on a timer
        if s["phase"] in ("race", "done") and s["bot_i"] < len(s["moves"]):
            s["bot_timer"] += dt
            if s["bot_timer"] >= SPEEDS[speed_i][1]:
                s["bot_timer"] = 0
                disk, src, dst, _ = s["moves"][s["bot_i"]]
                s["bot"].move(src, dst)
                s["bot_i"] += 1
                if s["bot_i"] == len(s["moves"]) and s["bot_time"] is None:
                    s["bot_time"] = now - s["start"]

        # --- player finished?
        if s["phase"] == "race" and s["me"].solved():
            s["phase"] = "done"
            s["my_time"] = now - s["start"]
            optimal = 2 ** n - 1
            s["score"] = efficiency(optimal, s["my_moves"])
            save_score(GAME, player, s["score"], "%d disks, %d moves, %s" % (n, s["my_moves"], fmt_time(s["my_time"])))

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Tower of Hanoi Speedrun", "Recursion / Divide & Conquer")
        last = s["moves"][s["bot_i"] - 1] if s["bot_i"] > 0 else None
        s["me"].draw(screen, s["sel"])
        s["bot"].draw(screen, highlight=last[0] if last else None)

        optimal = 2 ** n - 1
        elapsed = (s["my_time"] if s["my_time"] is not None else (now - s["start"])) if s["phase"] != "setup" else 0

        # left info panel
        panel(screen, pygame.Rect(20, 500, 520, 210))
        if s["phase"] == "setup":
            text(screen, "Disks: %d" % n, 115, 528, 22, WHITE, center=True, bold=True)
            for b in (btn_minus, btn_plus, btn_speed, btn_start):
                b.draw(screen)
            paragraph(screen, [
                "Move all disks from peg A to peg C. Only the top disk moves, never put big on small.",
                "Race the recursive algorithm on the right!",
                ("Minimum moves for %d disks = 2^%d - 1 = %d" % (n, n, optimal), YELLOW),
            ], 35, 560, 490, 17)
        else:
            text(screen, "Your moves: %d" % s["my_moves"], 35, 512, 24, WHITE, bold=True)
            text(screen, "Optimal: 2^%d - 1 = %d" % (n, optimal), 35, 545, 20, YELLOW)
            text(screen, "Time: " + fmt_time(elapsed), 35, 575, 20, WHITE)
            text(screen, "Extra moves so far: %d" % max(0, s["my_moves"] - optimal), 300, 575, 18,
                 RED if s["my_moves"] > optimal else GREEN)
            paragraph(screen, [s["msg"]], 35, 610, 490, 17, GREY)
            text(screen, score_line(GAME), 35, 680, 16, GREY)

        # right info panel: recursion
        panel(screen, pygame.Rect(560, 500, 520, 160))
        text(screen, "Algorithm moves: %d / %d" % (s["bot_i"], optimal), 575, 508, 20, WHITE, bold=True)
        text(screen, "T(n) = 2T(n-1) + 1  =>  2^n - 1  (O(2^n))", 575, 534, 17, YELLOW)
        if last:
            disk, src, dst, stack = last
            text(screen, "Last: disk %d  %s -> %s.   Call stack (depth %d):" % (
                disk, PEG_NAMES[src], PEG_NAMES[dst], len(stack)), 575, 558, 16, GREEN)
            for i, call in enumerate(stack[-4:]):
                depth = len(stack) - len(stack[-4:]) + i
                text(screen, "  " * depth + call, 590, 580 + i * 19, 15, WHITE)
        else:
            paragraph(screen, ["Idea: to move n disks, recursively move n-1 to the spare peg, "
                               "move the biggest disk, then move the n-1 disks back on top."],
                      575, 562, 490, 16, GREY)
        btn_menu.draw(screen)

        if s["phase"] == "done":
            box = pygame.Rect(250, 140, 600, 340)
            panel(screen, box, (30, 34, 50), border=YELLOW)
            text(screen, "SOLVED!", box.centerx, box.y + 30, 32, GREEN, center=True, bold=True)
            if s["bot_time"] is None or s["my_time"] < s["bot_time"]:
                race = "You beat the algorithm in the race!"
            else:
                race = "The algorithm finished first (%s)." % fmt_time(s["bot_time"])
            paragraph(screen, [
                "Your moves: %d   |   Optimal (2^n - 1): %d" % (s["my_moves"], optimal),
                "Your time: %s" % fmt_time(s["my_time"]),
                race,
                ("Score (optimal / your moves): %d / 100" % s["score"], YELLOW),
                (score_line(GAME), GREY),
            ], box.x + 30, box.y + 70, 540, 20)
            btn_again.draw(screen)
            btn_menu2.draw(screen)

        pygame.display.flip()
