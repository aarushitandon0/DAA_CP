"""Job Slot Rush -- Job Sequencing with Deadlines (Greedy).

Each job takes 1 time slot, has a deadline and a profit. The player fills the
time slots by hand. Then the greedy algorithm is animated:
sort jobs by profit (high to low) and put each job in the LATEST free slot
on or before its deadline; skip it if none is free.
"""
import random

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, save_score, score_line, efficiency)

GAME = "Job Slot Rush"
N_JOBS = 7


def make_jobs():
    jobs = [{"d": random.randint(1, 5), "p": random.randint(2, 20) * 5} for _ in range(N_JOBS)]
    jobs[random.randrange(N_JOBS)]["d"] = 5          # make sure we have 5 slots
    return jobs, 5


def greedy_schedule(jobs, slots):
    table = [None] * (slots + 1)                    # table[t] = job in slot t (1-based)
    steps = []
    for j in sorted(range(len(jobs)), key=lambda i: -jobs[i]["p"]):
        placed = None
        for t in range(jobs[j]["d"], 0, -1):         # latest free slot first
            if table[t] is None:
                table[t] = j
                placed = t
                break
        steps.append((j, placed))
    return steps


def card_rect(i):
    return pygame.Rect(25 + i * 150, 100, 140, 90)


def slot_rect(t, row):
    return pygame.Rect(150 + (t - 1) * 185, 240 + row * 110, 175, 80)


def run(screen, player):
    clock = pygame.time.Clock()
    btn_done = Button(20, 470, 200, 40, "Done (submit)", GREEN)
    btn_skip = Button(230, 470, 200, 40, "Skip animation", PANEL2)
    btn_new = Button(230, 470, 200, 40, "New Jobs", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)

    def new_game():
        jobs, slots = make_jobs()
        steps = greedy_schedule(jobs, slots)
        best = sum(jobs[j]["p"] for j, t in steps if t)
        return {"jobs": jobs, "slots": slots, "steps": steps, "best": best,
                "mine": {}, "sel": None, "phase": "play", "k": 0, "timer": 0.0, "score": 0,
                "msg": "Click a job, then click a time slot to schedule it."}

    s = new_game()

    while True:
        dt = clock.tick(FPS) / 1000
        jobs, slots = s["jobs"], s["slots"]
        my_profit = sum(jobs[j]["p"] for j in s["mine"].values())
        btn_done.visible = s["phase"] == "play"
        btn_skip.visible = s["phase"] == "anim"
        btn_new.visible = s["phase"] != "anim"

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_new.clicked(event):
                s = new_game()
                continue
            if btn_skip.clicked(event):
                s["k"] = len(s["steps"])
            if s["phase"] != "play":
                continue
            if btn_done.clicked(event):
                s["phase"] = "anim"
                s["sel"] = None
                s["score"] = efficiency(s["best"], my_profit, higher_is_better=True)
                save_score(GAME, player, s["score"], "profit %d (optimal %d)" % (my_profit, s["best"]))
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(N_JOBS):
                    if card_rect(i).collidepoint(event.pos) and i not in s["mine"].values():
                        s["sel"] = None if s["sel"] == i else i
                for t in range(1, slots + 1):
                    if slot_rect(t, 0).collidepoint(event.pos):
                        if s["sel"] is None:
                            if t in s["mine"]:
                                del s["mine"][t]          # click a filled slot to clear it
                        elif t > jobs[s["sel"]]["d"]:
                            s["msg"] = "J%d has deadline %d - it can't run in slot %d!" % (
                                s["sel"] + 1, jobs[s["sel"]]["d"], t)
                        else:
                            s["mine"][t] = s["sel"]
                            s["sel"] = None
                            s["msg"] = "Scheduled. Click a filled slot to remove a job."

        if s["phase"] == "anim":
            s["timer"] += dt
            if s["timer"] >= 0.9 and s["k"] < len(s["steps"]):
                s["timer"] = 0
                s["k"] += 1
            if s["k"] >= len(s["steps"]):
                s["phase"] = "done"

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Job Slot Rush", "Job Sequencing with Deadlines (Greedy)")
        text(screen, "Jobs (each takes 1 slot, must finish by its deadline):", 25, 70, 18, GREY)
        for i, jb in enumerate(jobs):
            r = card_rect(i)
            used = i in s["mine"].values()
            col = PANEL2 if s["sel"] == i else PANEL
            panel(screen, r, col, border=YELLOW if s["sel"] == i else None)
            text(screen, "J%d" % (i + 1), r.x + 10, r.y + 6, 22, GREY if used else WHITE, bold=True)
            text(screen, "$%d" % jb["p"], r.right - 10, r.y + 8, 20, GREEN, right=True, bold=True)
            text(screen, "deadline: %d" % jb["d"], r.x + 10, r.y + 40, 17, ORANGE)
            if used:
                text(screen, "scheduled", r.x + 10, r.y + 64, 14, ACCENT)

        greedy_table = {}
        for j, t in s["steps"][:s["k"]]:
            if t:
                greedy_table[t] = j
        for row, (label, table, colr) in enumerate([("YOU", s["mine"], ACCENT),
                                                    ("GREEDY", greedy_table, YELLOW)]):
            text(screen, label, 25, 270 + row * 110, 22, colr, bold=True)
            for t in range(1, slots + 1):
                r = slot_rect(t, row)
                panel(screen, r, PANEL2 if t in table else PANEL)
                text(screen, "slot %d  (time %d-%d)" % (t, t - 1, t), r.x + 8, r.y + 5, 14, GREY)
                if t in table:
                    j = table[t]
                    text(screen, "J%d   $%d" % (j + 1, jobs[j]["p"]), r.centerx, r.y + 48, 22, colr,
                         center=True, bold=True)

        for b in (btn_done, btn_skip, btn_new):
            b.draw(screen)
        text(screen, "Your profit: $%d" % my_profit, 460, 478, 22, ACCENT, bold=True)

        panel(screen, pygame.Rect(20, 525, W - 40, 135))
        if s["phase"] == "play":
            paragraph(screen, [
                s["msg"],
                ("Greedy rule: sort jobs by profit (highest first). Put each job in the LATEST free slot "
                 "on or before its deadline, so earlier slots stay free for others. If no slot is free, "
                 "skip the job.  Time: O(n^2), or O(n log n) with Union-Find.", YELLOW),
                (score_line(GAME), GREY),
            ], 35, 535, W - 80, 17)
        else:
            lines = []
            for j, t in s["steps"][:s["k"]][-3:]:
                jb = jobs[j]
                if t:
                    lines.append("J%d ($%d, deadline %d) -> latest free slot is %d. ACCEPT" % (
                        j + 1, jb["p"], jb["d"], t))
                else:
                    lines.append(("J%d ($%d, deadline %d) -> no free slot before deadline. SKIP" % (
                        j + 1, jb["p"], jb["d"]), RED))
            if s["phase"] == "done":
                lines = lines[-1:] + [
                    ("Greedy (optimal) profit: $%d  |  Your profit: $%d  |  Score: %d / 100" % (
                        s["best"], my_profit, s["score"]), GREEN),
                    (score_line(GAME), GREY),
                ]
            paragraph(screen, lines, 35, 535, W - 80, 17)
        btn_menu.draw(screen)
        pygame.display.flip()
