"""AlgoArcade -- a menu of mini games, one per DAA paradigm.

Run:  python main.py
"""
import pygame

pygame.init()

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, panel, Button, handle_quit,
                    load_scores, best_score)
from games import hanoi, coins, knapsack, nqueens, wordladder, mst, jobs, mergesort, tsp

GAMES = [
    (hanoi.GAME, "Recursion / Divide & Conquer", hanoi),
    (coins.GAME, "Greedy (and when it fails)", coins),
    (knapsack.GAME, "0/1 Knapsack - DP", knapsack),
    (nqueens.GAME, "Backtracking", nqueens),
    (wordladder.GAME, "BFS / Graph Traversal", wordladder),
    (mst.GAME, "MST - Kruskal / Prim", mst),
    (jobs.GAME, "Job Sequencing - Greedy", jobs),
    (mergesort.GAME, "Divide & Conquer - Merge Sort", mergesort),
    (tsp.GAME, "NP-Hard / Approximation", tsp),
]


def ask_name(screen, current=""):
    """Name entry box. Typed letters arrive as TEXTINPUT events;
    Backspace / Enter / Esc arrive as KEYDOWN events."""
    clock = pygame.time.Clock()
    name = current
    ok = Button(W // 2 - 170, 420, 160, 44, "Let's play!", GREEN)
    clear = Button(W // 2 + 10, 420, 160, 44, "Clear", PANEL2)
    pygame.key.start_text_input()
    pygame.key.set_repeat(400, 40)          # holding Backspace keeps deleting
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            handle_quit(event)
            done = ok.clicked(event) or (event.type == pygame.KEYDOWN and
                                         event.key in (pygame.K_RETURN, pygame.K_KP_ENTER))
            if done and name.strip():
                pygame.key.set_repeat()
                return name.strip()
            if clear.clicked(event):
                name = ""
            elif event.type == pygame.TEXTINPUT:
                for ch in event.text:
                    if ch.isprintable() and len(name) < 16:
                        name += ch
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    name = name[:-1]
                elif event.key == pygame.K_ESCAPE and current:
                    pygame.key.set_repeat()
                    return current          # cancel: keep the old name
        screen.fill(BG)
        text(screen, "AlgoArcade", W // 2, 180, 64, YELLOW, center=True, bold=True)
        text(screen, "Design & Analysis of Algorithms - Game Suite", W // 2, 240, 22, GREY, center=True)
        text(screen, "Type your name, then press Enter:", W // 2, 320, 22, WHITE, center=True)
        box = pygame.Rect(W // 2 - 180, 350, 360, 48)
        pygame.draw.rect(screen, PANEL2, box, border_radius=8)
        pygame.draw.rect(screen, ACCENT, box, 2, border_radius=8)
        cursor = "|" if (pygame.time.get_ticks() // 500) % 2 == 0 else " "
        if name:
            text(screen, name + cursor, box.centerx, box.centery, 26, WHITE, center=True, bold=True)
        else:
            text(screen, "your name..." + cursor, box.centerx, box.centery, 24, GREY, center=True)
        ok.enabled = bool(name.strip())
        ok.draw(screen)
        clear.draw(screen)
        hint = "Backspace = delete,  Clear = empty the box" + (",  Esc = cancel" if current else "")
        text(screen, hint, W // 2, 490, 16, GREY, center=True)
        pygame.display.flip()


def scoreboard(screen, player):
    clock = pygame.time.Clock()
    back = Button(W // 2 - 70, 660, 140, 40, "Back", PANEL2)
    data = load_scores()
    while True:
        clock.tick(FPS)
        for event in pygame.event.get():
            handle_quit(event)
            if back.clicked(event) or (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE):
                return
        screen.fill(BG)
        text(screen, "SCOREBOARD", W // 2, 40, 40, YELLOW, center=True, bold=True)
        text(screen, "Score = how close you got to the optimal answer (100 = optimal)", W // 2, 82, 17, GREY,
             center=True)
        panel(screen, pygame.Rect(40, 105, W - 80, 340))
        cols = [60, 330, 410, 520, 700]
        for x, h in zip(cols, ["Game", "Plays", "Top", "By", "Your best (%s)" % player]):
            text(screen, h, x, 115, 18, ACCENT, bold=True)
        for i, (name, _, _) in enumerate(GAMES):
            y = 148 + i * 32
            entries = data.get(name, [])
            top = best_score(name)
            mine = [e["score"] for e in entries if e["player"] == player]
            text(screen, name, cols[0], y, 18, WHITE)
            text(screen, len(entries), cols[1], y, 18, WHITE)
            text(screen, top["score"] if top else "-", cols[2], y, 18, GREEN)
            text(screen, top["player"] if top else "-", cols[3], y, 18, WHITE)
            text(screen, max(mine) if mine else "-", cols[4], y, 18, YELLOW)

        text(screen, "Recent games", 40, 460, 20, ACCENT, bold=True)
        recent = sorted(((e["when"], g, e) for g, lst in data.items() for e in lst),
                        key=lambda t: t[0], reverse=True)[:7]
        for i, (when, g, e) in enumerate(recent):
            text(screen, "%s   %-12s  %s: %d   (%s)" % (when, e["player"], g, e["score"], e["detail"]),
                 40, 490 + i * 23, 16, WHITE)
        if not recent:
            text(screen, "No games played yet.", 40, 490, 16, GREY)
        back.draw(screen)
        pygame.display.flip()


def main():
    screen = pygame.display.set_mode((W, H))
    pygame.display.set_caption("AlgoArcade - DAA Game Suite")
    clock = pygame.time.Clock()
    player = ask_name(screen)

    cards = []
    for i in range(9):
        cards.append(pygame.Rect(40 + (i % 3) * 345, 120 + (i // 3) * 165, 330, 150))
    btn_scores = Button(240, 640, 180, 44, "Scoreboard", ACCENT)
    btn_name = Button(460, 640, 180, 44, "Change Player", PANEL2)
    btn_quit = Button(680, 640, 180, 44, "Quit", RED)
    colors = [ACCENT, YELLOW, GREEN, ORANGE, PURPLE, (80, 200, 200), YELLOW, ACCENT, RED]
    tops = None

    while True:
        clock.tick(FPS)
        if tops is None:                       # reload high scores after each game
            tops = [best_score(name) for name, _, _ in GAMES]
        for event in pygame.event.get():
            handle_quit(event)
            if btn_quit.clicked(event):
                pygame.quit()
                return
            if btn_scores.clicked(event):
                scoreboard(screen, player)
            elif btn_name.clicked(event):
                player = ask_name(screen, player)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for rect, (_, _, module) in zip(cards, GAMES):
                    if rect.collidepoint(event.pos):
                        module.run(screen, player)
                        pygame.event.clear()
                        tops = None

        screen.fill(BG)
        text(screen, "AlgoArcade", W // 2, 45, 48, YELLOW, center=True, bold=True)
        text(screen, "Player: %s   -   pick a game. Each one teaches a DAA paradigm." % player,
             W // 2, 92, 19, GREY, center=True)
        mouse = pygame.mouse.get_pos()
        for i, (rect, (name, concept, _)) in enumerate(zip(cards, GAMES)):
            hover = rect.collidepoint(mouse)
            panel(screen, rect, PANEL2 if hover else PANEL, border=colors[i] if hover else None)
            text(screen, "%d" % (i + 1), rect.x + 16, rect.y + 12, 30, colors[i], bold=True)
            text(screen, name, rect.x + 55, rect.y + 18, 22, WHITE, bold=True)
            text(screen, concept, rect.x + 16, rect.y + 65, 17, colors[i])
            top = tops[i] if tops else None
            text(screen, "High score: %s" % ("%d by %s" % (top["score"], top["player"]) if top else "-"),
                 rect.x + 16, rect.y + 110, 15, GREY)
        for b in (btn_scores, btn_name, btn_quit):
            b.draw(screen)
        pygame.display.flip()


if __name__ == "__main__":
    main()
