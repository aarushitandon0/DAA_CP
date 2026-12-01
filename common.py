"""Shared helpers for AlgoArcade: window, colours, text, buttons, scoreboard."""
import json
import os
import sys
import time

import pygame

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def load_env():
    """Read KEY=VALUE lines from .env (optional). Real environment variables win."""
    values = {}
    try:
        with open(os.path.join(BASE_DIR, ".env"), encoding="utf-8-sig") as f:
            for line in f:
                key, sep, value = line.strip().partition("=")
                if sep and not key.startswith("#"):
                    values[key.strip()] = value.strip()
    except (OSError, UnicodeError):
        pass
    values.update(os.environ)
    return values


def read_fps(value):
    try:
        return max(10, min(240, int(value)))
    except (TypeError, ValueError):
        return 60


ENV = load_env()

W, H = 1100, 720
FPS = read_fps(ENV.get("ALGOARCADE_FPS"))

BG = (22, 25, 37)
PANEL = (38, 43, 62)
PANEL2 = (52, 58, 82)
WHITE = (235, 238, 245)
GREY = (140, 146, 165)
DARK = (15, 17, 26)
ACCENT = (80, 160, 255)
GREEN = (80, 200, 120)
RED = (235, 85, 85)
YELLOW = (245, 200, 70)
ORANGE = (245, 145, 60)
PURPLE = (170, 120, 240)

SCORE_FILE = os.path.join(BASE_DIR, ENV.get("ALGOARCADE_SCORE_FILE") or "scores.json")

_fonts = {}


def font(size, bold=False):
    key = (size, bold)
    if key not in _fonts:
        _fonts[key] = pygame.font.SysFont("arial", size, bold)
    return _fonts[key]


def text(surf, msg, x, y, size=20, color=WHITE, center=False, bold=False, right=False):
    img = font(size, bold).render(str(msg), True, color)
    rect = img.get_rect()
    if center:
        rect.center = (x, y)
    elif right:
        rect.topright = (x, y)
    else:
        rect.topleft = (x, y)
    surf.blit(img, rect)
    return rect


def wrap(msg, size, max_width, bold=False):
    """Split a string into lines that fit max_width pixels."""
    words = str(msg).split(" ")
    lines, cur = [], ""
    for w in words:
        test = (cur + " " + w).strip()
        if font(size, bold).size(test)[0] <= max_width:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def paragraph(surf, lines, x, y, width, size=18, color=WHITE, gap=4):
    """Draw a list of strings (each wrapped). Returns the y after the last line.
    A line may be a (string, colour) tuple."""
    for item in lines:
        col = color
        if isinstance(item, tuple):
            item, col = item
        for ln in wrap(item, size, width):
            text(surf, ln, x, y, size, col)
            y += size + gap
    return y


def panel(surf, rect, color=PANEL, radius=10, border=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border:
        pygame.draw.rect(surf, border, rect, 2, border_radius=radius)


class Button:
    def __init__(self, x, y, w, h, label, color=ACCENT, size=18):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.color = color
        self.size = size
        self.enabled = True
        self.visible = True

    def draw(self, surf):
        if not self.visible:
            return
        hover = self.rect.collidepoint(pygame.mouse.get_pos())
        col = self.color if self.enabled else (70, 74, 90)
        if hover and self.enabled:
            col = tuple(min(255, c + 30) for c in col)
        pygame.draw.rect(surf, col, self.rect, border_radius=8)
        text(surf, self.label, self.rect.centerx, self.rect.centery, self.size,
             WHITE if self.enabled else GREY, center=True, bold=True)

    def clicked(self, event):
        return (self.visible and self.enabled and event.type == pygame.MOUSEBUTTONDOWN
                and event.button == 1 and self.rect.collidepoint(event.pos))


def handle_quit(event):
    if event.type == pygame.QUIT:
        pygame.quit()
        sys.exit()


def header(surf, title, concept):
    pygame.draw.rect(surf, DARK, (0, 0, W, 56))
    text(surf, title, 20, 12, 28, WHITE, bold=True)
    text(surf, "DAA concept: " + concept, W - 20, 18, 18, YELLOW, right=True)


def fmt_time(seconds):
    return "%.1fs" % seconds


# ---------------------------------------------------------------- scoreboard

def load_scores():
    try:
        with open(SCORE_FILE, "r") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_score(game, player, score, detail=""):
    """Store one result. Score is 0-100 (100 = matched the optimal answer)."""
    data = load_scores()
    data.setdefault(game, []).append({
        "player": player,
        "score": int(score),
        "detail": detail,
        "when": time.strftime("%Y-%m-%d %H:%M"),
    })
    try:
        with open(SCORE_FILE, "w") as f:
            json.dump(data, f, indent=2)
    except OSError:
        pass


def best_score(game):
    entries = load_scores().get(game, [])
    if not entries:
        return None
    return max(entries, key=lambda e: e["score"])


def score_line(game):
    b = best_score(game)
    if b is None:
        return "High score: none yet"
    return "High score: %d by %s" % (b["score"], b["player"])


def efficiency(optimal, player, higher_is_better=False):
    """Percentage of the optimal result the player achieved (0-100)."""
    if higher_is_better:
        if optimal <= 0:
            return 100
        return max(0, min(100, round(100 * player / optimal)))
    if player <= 0:
        return 0
    return max(0, min(100, round(100 * optimal / player)))
