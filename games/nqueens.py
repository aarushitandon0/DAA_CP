"""N-Queens Chess Puzzle -- Backtracking.

The player places N queens so none attack each other. At any time they can
watch the backtracking solver work row by row: try a column, place if safe,
and BACKTRACK (remove the last queen) when a row has no safe column.
"""
import time

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, fmt_time, save_score, score_line, efficiency)

GAME = "N-Queens"
BOARD_X, BOARD_Y, BOARD_SIZE = 20, 70, 580
SPEEDS = [2, 6, 20, 80]   # solver steps per second
WATCHED = set()           # (player, n) pairs whose solution was shown; kept until the program closes


def safe(cols, row, col):
    """cols[r] = column of the queen in row r (only rows < row are filled)."""
    for r in range(row):
        c = cols[r]
        if c == col or abs(c - col) == row - r:
            return False
    return True


def solver_steps(n):
    """Backtracking as a generator so we can animate every step."""
    cols = [-1] * n

    def place_row(row):
        if row == n:
            yield ("done", row, -1)
            return True
        for col in range(n):
            if safe(cols, row, col):
                cols[row] = col
                yield ("place", row, col)
                found = yield from place_row(row + 1)
                if found:
                    return True
                cols[row] = -1
                yield ("backtrack", row, col)
            else:
                yield ("fail", row, col)
        return False

    yield from place_row(0)


def solver_stats(n):
    places = backs = 0
    for kind, _, _ in solver_steps(n):
        places += kind == "place"
        backs += kind == "backtrack"
    return places, backs


def count_solutions(n):
    count = 0
    cols = [-1] * n

    def go(row):
        nonlocal count
        if row == n:
            count += 1
            return
        for c in range(n):
            if safe(cols, row, c):
                cols[row] = c
                go(row + 1)
        cols[row] = -1

    go(0)
    return count


def attacks(a, b):
    return a[0] == b[0] or a[1] == b[1] or abs(a[0] - b[0]) == abs(a[1] - b[1])


def run(screen, player):
    clock = pygame.time.Clock()
    n = 6
    speed_i = 1
    rx = 620
    btn_minus = Button(rx, 110, 40, 36, "-")
    btn_plus = Button(rx + 150, 110, 40, 36, "+")
    btn_clear = Button(rx + 210, 110, 120, 36, "Clear", PANEL2)
    btn_solve = Button(rx, 160, 240, 40, "Watch Backtracking", ORANGE)
    btn_speed = Button(rx + 250, 160, 210, 40, "", PANEL2)
    btn_back = Button(rx + 340, 110, 120, 36, "My board", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)

    def reset():
        return {"queens": set(), "placements": 0, "start": time.time(), "won": False, "time": 0,
                "score": 0, "watch": False, "gen": None, "sboard": [-1] * n, "last": None,
                "log": [], "timer": 0.0, "sdone": False, "splaces": 0, "sbacks": 0,
                "stats": solver_stats(n), "nsol": count_solutions(n), "used_solver": (player, n) in WATCHED}

    s = reset()

    while True:
        dt = clock.tick(FPS) / 1000
        cell = BOARD_SIZE // n
        btn_speed.label = "Speed: %d steps/s" % SPEEDS[speed_i]
        btn_back.visible = s["watch"]

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_minus.clicked(event) and n > 4:
                n -= 1
                s = reset()
            elif btn_plus.clicked(event) and n < 8:
                n += 1
                s = reset()
            elif btn_clear.clicked(event):
                s = reset()
            elif btn_speed.clicked(event):
                speed_i = (speed_i + 1) % len(SPEEDS)
            elif btn_solve.clicked(event):
                s.update({"watch": True, "gen": solver_steps(n), "sboard": [-1] * n, "last": None,
                          "log": [], "timer": 0.0, "sdone": False, "splaces": 0, "sbacks": 0})
                WATCHED.add((player, n))
                if not s["won"]:
                    s["used_solver"] = True
            elif btn_back.clicked(event):
                s["watch"] = False
            elif (not s["watch"] and not s["won"] and event.type == pygame.MOUSEBUTTONDOWN
                  and event.button == 1):
                mx, my = event.pos
                if BOARD_X <= mx < BOARD_X + cell * n and BOARD_Y <= my < BOARD_Y + cell * n:
                    sq = ((my - BOARD_Y) // cell, (mx - BOARD_X) // cell)
                    if sq in s["queens"]:
                        s["queens"].remove(sq)
                    elif len(s["queens"]) < n:
                        s["queens"].add(sq)
                        s["placements"] += 1

        # --- check if the player solved it
        q = list(s["queens"])
        bad = {a for a in q for b in q if a != b and attacks(a, b)}
        if not s["won"] and len(q) == n and not bad:
            s["won"] = True
            s["time"] = time.time() - s["start"]
            if s["used_solver"]:
                s["score"] = 0
            else:
                s["score"] = efficiency(n, s["placements"])
                save_score(GAME, player, s["score"], "N=%d, %d placements, %s" % (
                    n, s["placements"], fmt_time(s["time"])))

        # --- advance the solver animation
        if s["watch"] and not s["sdone"]:
            s["timer"] += dt
            while s["timer"] >= 1 / SPEEDS[speed_i] and not s["sdone"]:
                s["timer"] -= 1 / SPEEDS[speed_i]
                kind, r, c = next(s["gen"])
                s["last"] = (kind, r, c)
                if kind == "place":
                    s["sboard"][r] = c
                    s["splaces"] += 1
                    s["log"].append(("Row %d: column %d is safe -> place queen" % (r + 1, c + 1), GREEN))
                elif kind == "fail":
                    s["log"].append(("Row %d: column %d is attacked" % (r + 1, c + 1), GREY))
                elif kind == "backtrack":
                    s["sboard"][r] = -1
                    s["sbacks"] += 1
                    s["log"].append(("BACKTRACK: no safe spot in row %d, remove queen (%d,%d)" % (
                        r + 2, r + 1, c + 1), ORANGE))
                else:
                    s["sdone"] = True
                    s["log"].append(("All %d queens placed - solution found!" % n, YELLOW))
            s["log"] = s["log"][-14:]

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "N-Queens Chess Puzzle", "Backtracking")
        if s["watch"]:
            shown = {(r, c) for r, c in enumerate(s["sboard"]) if c >= 0}
            shown_bad = set()
        else:
            shown, shown_bad = s["queens"], bad
        attacked = {(r, c) for r in range(n) for c in range(n)
                    for qq in shown if (r, c) != qq and attacks((r, c), qq)}
        for r in range(n):
            for c in range(n):
                rect = pygame.Rect(BOARD_X + c * cell, BOARD_Y + r * cell, cell, cell)
                col = (200, 190, 170) if (r + c) % 2 == 0 else (120, 100, 85)
                if (r, c) in attacked:
                    col = (col[0] * 3 // 4, col[1] // 2, col[2] // 2)
                pygame.draw.rect(screen, col, rect)
                if s["watch"] and s["last"] and (r, c) == s["last"][1:]:
                    kind = s["last"][0]
                    hl = {"place": GREEN, "fail": RED, "backtrack": ORANGE}.get(kind)
                    if hl:
                        pygame.draw.rect(screen, hl, rect, 5)
                    if kind == "fail":
                        text(screen, "X", rect.centerx, rect.centery, cell // 2, RED, center=True, bold=True)
                if (r, c) in shown:
                    qc = RED if (r, c) in shown_bad else DARK
                    pygame.draw.circle(screen, qc, rect.center, cell // 3)
                    text(screen, "Q", rect.centerx, rect.centery, cell // 3, WHITE, center=True, bold=True)
        pygame.draw.rect(screen, WHITE, (BOARD_X, BOARD_Y, cell * n, cell * n), 2)

        # right panel
        text(screen, "Board size N = %d" % n, rx + 95, 90, 18, WHITE, center=True)
        for b in (btn_minus, btn_plus, btn_clear, btn_solve, btn_speed, btn_back):
            b.draw(screen)
        panel(screen, pygame.Rect(rx, 215, W - 20 - rx, 440))
        x0, y0, wid = rx + 14, 225, W - 50 - rx
        if s["watch"]:
            text(screen, "Backtracking: placed %d, backtracked %d" % (s["splaces"], s["sbacks"]),
                 x0, y0, 18, YELLOW, bold=True)
            y = y0 + 28
            for msg, colr in s["log"]:
                text(screen, msg, x0, y, 15, colr)
                y += 20
            if s["sdone"]:
                text(screen, "Try a solution yourself: press 'My board'.", x0, 620, 16, GREY)
        else:
            lines = [
                "Place %d queens so that no two share a row, column or diagonal." % n,
                "Click a square to add/remove a queen. Red queens are attacking each other; "
                "darker squares are under attack.",
                ("Queens placed: %d / %d    Total placements: %d" % (len(q), n, s["placements"]), WHITE),
                ("Backtracking idea: fill row by row; if a row has no safe column, undo the "
                 "previous queen and try its next column. Worst case O(N!).", YELLOW),
            ]
            if s["won"]:
                pl, bk = s["stats"]
                lines += [
                    ("SOLVED in %s with %d placements!" % (fmt_time(s["time"]), s["placements"]), GREEN),
                    "Optimal = %d placements (one per queen). The backtracking algorithm needed %d "
                    "placements and %d backtracks for its first solution. N=%d has %d solutions in total."
                    % (n, pl, bk, n, s["nsol"]),
                    ("Score (N / your placements): %d / 100%s" % (
                        s["score"], "  (solver used: not saved)" if s["used_solver"] else ""), YELLOW),
                ]
            else:
                if s["used_solver"]:
                    hint = "You watched the solution for N=%d, so this size is not scored until you restart." % n
                else:
                    hint = "Stuck? Press 'Watch Backtracking' (N=%d then gives no score until you restart)." % n
                lines.append((hint, GREY))
            lines.append((score_line(GAME), GREY))
            paragraph(screen, lines, x0, y0, wid, 17)
        btn_menu.draw(screen)
        pygame.display.flip()
