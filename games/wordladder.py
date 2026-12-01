"""Word Ladder Challenge -- BFS / Graph Traversal.

Each 3-letter word is a node; two words are connected if they differ by one
letter. The player builds a ladder by hand, then BFS is shown exploring the
graph level by level and finding the guaranteed shortest ladder.
"""
import random
import time
from collections import deque

import pygame

from common import (W, H, FPS, BG, PANEL, PANEL2, WHITE, GREY, ACCENT, GREEN, RED,
                    YELLOW, ORANGE, PURPLE, DARK, text, paragraph, panel, Button,
                    handle_quit, header, fmt_time, save_score, score_line, efficiency, font)

GAME = "Word Ladder"

WORDS = set("""
ace act add age ago aid aim air all and ant any ape arm art ash ask ate bad bag ban bar bat bay
bog cog
bed bee beg bet bid big bin bit bow box boy bud bug bun bus but buy cab can cap car cat cop cot
cow cry cub cue cup cut dad day den dew did die dig dim dip doe dog don dot dry due dug dye ear
eat egg ego elf end era eve eye fan far fat fed fee few fig fin fir fit fix fly foe fog for fox
fry fun fur gap gas gel gem get gin god got gum gun gut guy gym had ham has hat hay hem hen her
hid him hip his hit hog hop hot how hub hue hug hum hut ice ill ink inn ion jab jam jar jaw jet
job jog joy jug keg key kid kin kit lab lad lag lap law lay led leg let lid lie lip lit log lot
low mad man map mat may men met mid mix mob mom mop mud mug nab nag nap net new nod nor not now
nun nut oak oar oat odd off oil old one orb ore our out owl own pad pal pan pat paw pay pea peg
pen pet pie pig pin pit pod pop pot pub pug pun pup put rag ram ran rap rat raw ray red rib rid
rig rim rip rob rod rot row rub rug rum run rut sad sag sap sat saw say sea see set sew shy sin
sip sir sit six ski sky sly sob sod son sow soy spa spy sub sum sun tab tag tan tap tar tax tea
ten tie tin tip toe ton top toy try tub tug two use van vat vet vow wag war was wax way web wed
wet wig win wit woe wok won wow yak yam yap yes yet zap zip zoo
""".split())


def neighbours(word):
    out = []
    for i in range(len(word)):
        for ch in "abcdefghijklmnopqrstuvwxyz":
            if ch != word[i]:
                cand = word[:i] + ch + word[i + 1:]
                if cand in WORDS:
                    out.append(cand)
    return out


def bfs(start, target):
    """Return (shortest path, list of levels explored)."""
    parent = {start: None}
    levels = [[start]]
    queue = deque([start])
    while queue:
        next_level = []
        for _ in range(len(queue)):           # process one whole level at a time
            word = queue.popleft()
            for nb in neighbours(word):
                if nb not in parent:
                    parent[nb] = word
                    next_level.append(nb)
                    queue.append(nb)
        if not next_level:
            break
        levels.append(sorted(next_level))
        if target in parent:
            break
    if target not in parent:
        return None, levels
    path, w = [], target
    while w is not None:
        path.append(w)
        w = parent[w]
    return path[::-1], levels


def make_puzzle():
    words = sorted(WORDS)
    while True:
        start = random.choice(words)
        _, levels = bfs(start, "###")       # full BFS from start (target unreachable)
        far = [w for d in (3, 4, 5) if d < len(levels) for w in levels[d]]
        if far:
            return start, random.choice(far)


def draw_words(surf, words, x, y, width, highlight, size=16):
    """Draw comma separated words, wrapping lines, highlighted ones in green."""
    cx = x
    for i, w in enumerate(words):
        label = w.upper() + ("," if i < len(words) - 1 else "")
        wpx = font(size).size(label + " ")[0]
        if cx + wpx > x + width:
            cx = x
            y += size + 4
        text(surf, label, cx, y, size, GREEN if w in highlight else WHITE, bold=w in highlight)
        cx += wpx
    return y + size + 6


def run(screen, player):
    clock = pygame.time.Clock()
    pygame.key.start_text_input()            # typed letters arrive as TEXTINPUT events
    btn_add = Button(470, 200, 100, 40, "Add", GREEN)
    btn_undo = Button(580, 200, 100, 40, "Undo", PANEL2)
    btn_giveup = Button(690, 200, 170, 40, "Show BFS answer", ORANGE)
    btn_new = Button(870, 200, 130, 40, "New Puzzle", ACCENT)
    btn_menu = Button(W - 130, 670, 110, 36, "Menu", PANEL2)

    def new_game():
        start, target = make_puzzle()
        path, levels = bfs(start, target)
        return {"start": start, "target": target, "path": path, "levels": levels,
                "chain": [start], "typed": "", "msg": "Type a word that changes ONE letter, press Enter.",
                "t0": time.time(), "time": 0, "done": False, "won": False, "score": 0,
                "shown_levels": 0, "timer": 0.0}

    s = new_game()

    def try_add():
        w = s["typed"].lower()
        last = s["chain"][-1]
        s["typed"] = ""
        if len(w) != 3:
            s["msg"] = "Words must have 3 letters."
        elif w not in WORDS:
            s["msg"] = "'%s' is not in the dictionary." % w.upper()
        elif sum(a != b for a, b in zip(w, last)) != 1:
            s["msg"] = "%s -> %s must change exactly one letter." % (last.upper(), w.upper())
        elif w in s["chain"]:
            s["msg"] = "You already used %s." % w.upper()
        else:
            s["chain"].append(w)
            s["msg"] = "Nice!"
            if w == s["target"]:
                finish(True)

    def finish(won):
        s["done"] = True
        s["won"] = won
        s["time"] = time.time() - s["t0"]
        if won:
            opt = len(s["path"]) - 1
            s["score"] = efficiency(opt, len(s["chain"]) - 1)
            save_score(GAME, player, s["score"], "%s->%s in %d steps (opt %d)" % (
                s["start"].upper(), s["target"].upper(), len(s["chain"]) - 1, opt))

    while True:
        dt = clock.tick(FPS) / 1000
        btn_add.enabled = btn_undo.enabled = btn_giveup.enabled = not s["done"]

        for event in pygame.event.get():
            handle_quit(event)
            if btn_menu.clicked(event):
                return
            if btn_new.clicked(event):
                s = new_game()
                continue
            if s["done"]:
                continue
            if btn_add.clicked(event):
                try_add()
            elif btn_undo.clicked(event) and len(s["chain"]) > 1:
                s["chain"].pop()
            elif btn_giveup.clicked(event):
                finish(False)
            elif event.type == pygame.TEXTINPUT:
                for ch in event.text:
                    if ch.isalpha() and ch.isascii() and len(s["typed"]) < 3:
                        s["typed"] += ch.lower()
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                    try_add()
                elif event.key == pygame.K_BACKSPACE:
                    s["typed"] = s["typed"][:-1]

        # reveal BFS one level at a time after the round ends
        if s["done"] and s["shown_levels"] < len(s["levels"]):
            s["timer"] += dt
            if s["timer"] >= 0.9:
                s["timer"] = 0
                s["shown_levels"] += 1

        # ------------------------------------------------------------ drawing
        screen.fill(BG)
        header(screen, "Word Ladder Challenge", "BFS / Graph Traversal")
        text(screen, "Turn", 30, 80, 22, GREY)
        text(screen, s["start"].upper(), 90, 70, 40, ACCENT, bold=True)
        text(screen, "into", 200, 80, 22, GREY)
        text(screen, s["target"].upper(), 255, 70, 40, YELLOW, bold=True)
        text(screen, "changing one letter at a time.", 370, 80, 22, GREY)
        elapsed = s["time"] if s["done"] else time.time() - s["t0"]
        text(screen, "Time: " + fmt_time(elapsed), W - 20, 80, 20, WHITE, right=True)

        # ladder so far
        text(screen, "Your ladder (%d steps):" % (len(s["chain"]) - 1), 30, 130, 18, GREY)
        x = 30
        for i, w in enumerate(s["chain"]):
            label = w.upper()
            colr = YELLOW if w == s["target"] else WHITE
            r = text(screen, label, x, 155, 26, colr, bold=True)
            x = r.right + 8
            if i < len(s["chain"]) - 1:
                r = text(screen, "->", x, 160, 20, GREY)
                x = r.right + 8
            if x > W - 120:
                text(screen, "...", x, 155, 26, GREY)
                break

        # input box
        box = pygame.Rect(30, 200, 420, 40)
        pygame.draw.rect(screen, PANEL2, box, border_radius=8)
        cursor = "_" if (not s["done"] and int(time.time() * 2) % 2 == 0) else ""
        text(screen, "Next word: " + s["typed"].upper() + cursor, box.x + 12, box.y + 9, 20, WHITE)
        for b in (btn_add, btn_undo, btn_giveup, btn_new):
            b.draw(screen)
        text(screen, s["msg"], 30, 250, 17, GREY)

        # BFS panel
        panel(screen, pygame.Rect(20, 280, W - 40, 380))
        x0, y0, wid = 35, 290, W - 80
        if not s["done"]:
            paragraph(screen, [
                ("How BFS solves it:", YELLOW),
                "Think of every word as a node in a graph. Two words are joined by an edge if they "
                "differ by exactly one letter (CAT - COT).",
                "Breadth-First Search uses a QUEUE: it visits all words 1 step away, then all words "
                "2 steps away, and so on. So the FIRST time it reaches the target, that ladder is the "
                "shortest possible one.  Time: O(V + E).",
                "Finish your ladder (or give up) to watch BFS explore level by level.",
                (score_line(GAME), GREY),
            ], x0, y0, wid, 18)
        else:
            opt = len(s["path"]) - 1
            if s["won"]:
                head = ("You reached %s in %d steps. BFS shortest: %d steps.  Score: %d / 100" % (
                    s["target"].upper(), len(s["chain"]) - 1, opt, s["score"]), GREEN)
            else:
                head = ("Gave up - no score. BFS shortest ladder has %d steps." % opt, ORANGE)
            y = paragraph(screen, [head], x0, y0, wid, 18)
            explored = sum(len(l) for l in s["levels"][:s["shown_levels"]])
            text(screen, "BFS levels (queue order). Words explored so far: %d" % explored, x0, y + 2, 16, YELLOW)
            y += 26
            path_set = set(s["path"])
            for d in range(s["shown_levels"]):
                lvl = s["levels"][d]
                shown = lvl if len(lvl) <= 30 else [w for w in lvl if w in path_set] + lvl[:30]
                shown = list(dict.fromkeys(shown))          # keep order, drop duplicates
                more = len(lvl) - len(shown)
                text(screen, "Level %d:" % d, x0, y, 16, ACCENT, bold=True)
                y = draw_words(screen, shown + (["(+%d more)" % more] if more > 0 else []),
                               x0 + 80, y, wid - 80, path_set, 15)
                if y > 600:
                    break
            if s["shown_levels"] >= len(s["levels"]):
                text(screen, "Shortest ladder: " + " -> ".join(w.upper() for w in s["path"]),
                     x0, 625, 20, GREEN, bold=True)
        btn_menu.draw(screen)
        pygame.display.flip()
