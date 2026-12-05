#!/usr/bin/env python3
"""THE WORLD IN ONE DAY - Saturday 5 December 2026.

A one-page newspaper front page that sums up 5 December 2026 world news
in a single 1024x1024 PNG. Standard library only, fully deterministic:
two runs write byte-identical output.

Layout (one iterated template): masthead + gold strip, lead story with a
drawn polling-station scene, two second stories, a world map with 12
numbered pins + pin key, 8 mid stories with flat icons, THE DAY IN UTC
timeline, ALSO ON 5 DECEMBER list, THE DAY IN NUMBERS strip, STORIES BY
REGION bar, and a DATE CHECK footer with the stories left out as other
days' news.
"""

import math
import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (247, 243, 232)
INK = (20, 20, 20)
SOFT = (107, 101, 88)
RULE = (216, 210, 192)
RED = (176, 30, 36)
GOLD = (200, 162, 74)
GOLD_BG = (232, 214, 160)
NAVY = (30, 58, 95)
TEAL = (42, 127, 127)
GREEN = (46, 107, 52)
SKY = (186, 214, 232)
SEA = (148, 184, 208)
LAND = (196, 205, 170)
SAND = (226, 208, 170)
WHITE = (255, 255, 255)
BROWN = (120, 82, 40)
ORANGE = (214, 116, 40)

# ---------------------------------------------------------------- font
# My own 5x7 pixel font. Each glyph is 7 rows of 5 cells; '#' is on.
FONT = {
    "A": ("..#..", ".#.#.", "#...#", "#####", "#...#", "#...#", "#...#"),
    "B": ("####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."),
    "C": (".####", "#....", "#....", "#....", "#....", "#....", ".####"),
    "D": ("####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."),
    "E": ("#####", "#....", "#....", "####.", "#....", "#....", "#####"),
    "F": ("#####", "#....", "#....", "####.", "#....", "#....", "#...."),
    "G": (".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."),
    "H": ("#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"),
    "I": (".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "J": ("..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."),
    "K": ("#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"),
    "L": ("#....", "#....", "#....", "#....", "#....", "#....", "#####"),
    "M": ("#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"),
    "N": ("#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"),
    "O": (".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "P": ("####.", "#...#", "#...#", "####.", "#....", "#....", "#...."),
    "Q": (".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"),
    "R": ("####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"),
    "S": (".####", "#....", "#....", ".###.", "....#", "....#", "####."),
    "T": ("#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "U": ("#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."),
    "V": ("#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."),
    "W": ("#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"),
    "X": ("#...#", "#...#", ".#.#.", "..#..", ".#.#.", "#...#", "#...#"),
    "Y": ("#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."),
    "Z": ("#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"),
    "0": (".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."),
    "1": ("..#..", ".##..", "..#..", "..#..", "..#..", "..#..", ".###."),
    "2": (".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"),
    "3": ("####.", "....#", "....#", ".###.", "....#", "....#", "####."),
    "4": ("...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."),
    "5": ("#####", "#....", "####.", "....#", "....#", "#...#", ".###."),
    "6": (".###.", "#....", "####.", "#...#", "#...#", "#...#", ".###."),
    "7": ("#####", "....#", "...#.", "..#..", ".#...", ".#...", ".#..."),
    "8": (".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."),
    "9": (".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."),
    " ": (".....", ".....", ".....", ".....", ".....", ".....", "....."),
    ".": (".....", ".....", ".....", ".....", ".....", ".##..", ".##.."),
    ",": (".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."),
    ":": (".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."),
    ";": (".....", ".##..", ".##..", ".....", ".##..", ".##..", ".#..."),
    "!": ("..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."),
    "?": (".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."),
    "-": (".....", ".....", ".....", "#####", ".....", ".....", "....."),
    "(": ("...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."),
    ")": (".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."),
    "/": ("....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."),
    "%": ("#...#", "#..#.", "...#.", "..#..", ".#...", "#..#.", "#...#"),
    "$": ("..#..", ".####", "#.#.#", ".###.", "..#.#", "####.", "..#.."),
    "&": (".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"),
    "+": (".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."),
    "=": (".....", ".....", "#####", ".....", "#####", ".....", "....."),
    "*": (".....", ".#.#.", "..#..", "#####", "..#..", ".#.#.", "....."),
    "'": ("..#..", "..#..", ".#...", ".....", ".....", ".....", "....."),
    '"': (".#.#.", ".#.#.", ".....", ".....", ".....", ".....", "....."),
    "#": (".#.#.", ".#.#.", "#####", ".#.#.", "#####", ".#.#.", ".#.#."),
    "[": (".###.", ".#...", ".#...", ".#...", ".#...", ".#...", ".###."),
    "]": (".###.", "...#.", "...#.", "...#.", "...#.", "...#.", ".###."),
    "_": (".....", ".....", ".....", ".....", ".....", ".....", "#####"),
    "<": ("....#", "...#.", "..#..", ".#...", "..#..", "...#.", "....#"),
    ">": ("#....", ".#...", "..#..", "...#.", "..#..", ".#...", "#...."),
    "|": ("..#..", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."),
    "@": (".###.", "#...#", "#.###", "#.#.#", "#.##.", "#....", ".###."),
}

BLANK = (".....",) * 7


def glyph(ch):
    # single-case font: lowercase renders as its capital (all-caps paper)
    return FONT.get(ch.upper(), BLANK)


def text_w(s, sc):
    return len(s) * 6 * sc - sc


def wrap(s, max_chars):
    """Greedy word wrap; returns a list of lines, each <= max_chars."""
    out = []
    for chunk in s.split("\n"):
        words = chunk.split(" ")
        line = ""
        for word in words:
            if not line:
                line = word
            elif len(line) + 1 + len(word) <= max_chars:
                line += " " + word
            else:
                out.append(line)
                line = word
        if line or not out:
            out.append(line)
    return out

# ---------------------------------------------------------------- canvas


class Page:
    def __init__(self):
        self.px = bytearray(PAPER * W * H)

    def dot(self, x, y, c):
        if 0 <= x < W and 0 <= y < H:
            i = (y * W + x) * 3
            self.px[i] = c[0]
            self.px[i + 1] = c[1]
            self.px[i + 2] = c[2]

    def fill(self, x, y, w, h, c):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.px[i] = c[0]
                self.px[i + 1] = c[1]
                self.px[i + 2] = c[2]

    def hline(self, x, y, w, c):
        self.fill(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.fill(x, y, 1, h, c)

    def frame(self, x, y, w, h, c, t=1):
        self.fill(x, y, w, t, c)
        self.fill(x, y + h - t, w, t, c)
        self.fill(x, y, t, h, c)
        self.fill(x + w - t, y, t, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.dot(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def disc(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                    self.dot(xx, yy, c)

    def ring(self, cx, cy, r, c, t=2):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy)
                if (r - t) * (r - t) <= d <= (r + t) * (r + t):
                    self.dot(xx, yy, c)

    def tri(self, x0, y0, x1, y1, x2, y2, c):
        ys = sorted([y0, y1, y2])
        for yy in range(ys[0], ys[2] + 1):
            xs = []
            for (ax, ay, bx, by) in ((x0, y0, x1, y1), (x1, y1, x2, y2),
                                     (x2, y2, x0, y0)):
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    xs.append(ax + (bx - ax) * (yy - ay) / (by - ay))
            if len(xs) >= 2:
                a = int(min(xs))
                b = int(max(xs))
                self.fill(a, yy, b - a + 1, 1, c)

    def text(self, x, y, s, sc, c):
        cx = x
        for ch in s:
            g = glyph(ch)
            for row in range(7):
                bits = g[row]
                for col in range(5):
                    if bits[col] == "#":
                        self.fill(cx + col * sc, y + row * sc, sc, sc, c)
            cx += 6 * sc
        return cx

    def text_c(self, cx, y, s, sc, c):
        self.text(cx - text_w(s, sc) // 2, y, s, sc, c)

    def text_r(self, rx, y, s, sc, c):
        self.text(rx - text_w(s, sc), y, s, sc, c)


def chunk(tag, data):
    out = struct.pack(">I", len(data)) + tag + data
    out += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return out


def save_png(page, path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += page.px[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += chunk(b"IHDR", ihdr)
    blob += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += chunk(b"IEND", b"")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(blob)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)

# ---------------------------------------------------------------- icons
# Small flat drawings. The lead scene fills a 584x100 box; mid icons fit
# in a 44x44 box at (x, y) unless noted.


def icon_ballot(p, x, y, w, h):
    # Polling station at dawn: sky, sun, station building with flag,
    # metal drum with glass marbles, red ballot box, two voters queuing.
    p.fill(x, y, w, h, SKY)
    p.disc(x + w - 34, y + 18, 12, GOLD)
    p.fill(x, y + h - 22, w, 22, SAND)
    # station building
    p.fill(x + 18, y + 34, 150, h - 56, WHITE)
    p.frame(x + 18, y + 34, 150, h - 56, INK, 2)
    p.tri(x + 10, y + 34, x + 93, y + 12, x + 176, y + 34, RED)
    p.fill(x + 30, y + 52, 22, 18, NAVY)
    p.fill(x + 56, y + 52, 22, 18, NAVY)
    p.fill(x + 82, y + 52, 22, 18, NAVY)
    p.fill(x + 108, y + 52, 22, 18, NAVY)
    p.fill(x + 134, y + 52, 22, 18, NAVY)
    p.fill(x + 88, y + 70, 12, 8, GOLD)
    # flag pole + flag
    p.fill(x + 178, y + 14, 3, 30, INK)
    p.fill(x + 181, y + 16, 26, 12, GREEN)
    p.fill(x + 181, y + 28, 26, 4, WHITE)
    p.fill(x + 181, y + 32, 26, 4, RED)
    # metal drum with glass marbles on top
    p.fill(x + 216, y + 46, 58, h - 68, NAVY)
    p.fill(x + 216, y + 42, 58, 6, GOLD)
    p.disc(x + 226, y + 40, 4, RED)
    p.disc(x + 240, y + 37, 4, WHITE)
    p.disc(x + 254, y + 40, 4, GREEN)
    p.disc(x + 266, y + 38, 4, GOLD)
    p.fill(x + 216, y + 52, 58, 2, (70, 100, 140))
    p.fill(x + 216, y + 62, 58, 2, (70, 100, 140))
    # red ballot box with slot and a paper ballot going in
    p.fill(x + 296, y + 50, 72, h - 72, RED)
    p.frame(x + 296, y + 50, 72, h - 72, INK, 2)
    p.fill(x + 312, y + 47, 40, 4, INK)
    p.fill(x + 324, y + 30, 16, 18, WHITE)
    p.fill(x + 324, y + 30, 16, 3, INK)
    p.text(x + 306, y + 58, "VOTE", 1, WHITE)
    # two voters queuing, simple figures
    for vx, shirt in ((x + 400, TEAL), (x + 452, ORANGE)):
        p.disc(vx + 8, y + 44, 7, (196, 150, 110))
        p.fill(vx, y + 52, 16, 24, shirt)
        p.fill(vx + 2, y + 76, 5, 4, INK)
        p.fill(vx + 9, y + 76, 5, 4, INK)
    # queue rope
    p.fill(x + 392, y + 56, 84, 2, GOLD)


def icon_boat(p, x, y):
    # small boat on three waves
    p.fill(x + 6, y + 14, 32, 10, BROWN)
    p.tri(x + 6, y + 14, x + 38, y + 14, x + 36, y + 24, BROWN)
    p.fill(x + 20, y + 2, 3, 12, INK)
    p.tri(x + 23, y + 3, x + 34, y + 12, x + 23, y + 12, WHITE)
    for k, yy in enumerate((y + 28, y + 34, y + 40)):
        c = TEAL if k % 2 == 0 else NAVY
        for xx in range(x + 2, x + 42, 4):
            p.fill(xx, yy + (2 if (xx // 4) % 2 else 0), 3, 3, c)


def icon_gavel(p, x, y):
    p.fill(x + 8, y + 6, 26, 9, BROWN)
    p.fill(x + 6, y + 4, 30, 3, (90, 60, 28))
    p.fill(x + 20, y + 15, 5, 20, BROWN)
    p.fill(x + 10, y + 36, 26, 4, GOLD)
    p.fill(x + 8, y + 40, 30, 2, GOLD)


def icon_plane(p, x, y):
    p.fill(x + 4, y + 18, 36, 6, NAVY)
    p.tri(x + 38, y + 18, x + 44, y + 21, x + 38, y + 24, NAVY)
    p.tri(x + 18, y + 18, x + 26, y + 4, x + 30, y + 18, NAVY)
    p.tri(x + 20, y + 24, x + 28, y + 38, x + 32, y + 24, NAVY)
    p.tri(x + 4, y + 18, x + 10, y + 8, x + 12, y + 18, NAVY)
    p.fill(x + 30, y + 20, 6, 2, WHITE)
    # leaflets falling behind
    p.fill(x + 2, y + 30, 5, 7, WHITE)
    p.fill(x + 10, y + 36, 5, 7, WHITE)


def icon_megaphone(p, x, y):
    p.tri(x + 6, y + 16, x + 38, y + 4, x + 38, y + 28, RED)
    p.fill(x + 2, y + 14, 8, 10, RED)
    p.fill(x + 10, y + 24, 6, 12, INK)
    p.fill(x + 38, y + 4, 4, 24, GOLD)
    p.line(x + 24, y + 32, x + 30, y + 40, SOFT)
    p.line(x + 30, y + 32, x + 36, y + 40, SOFT)


def icon_target(p, x, y):
    p.disc(x + 22, y + 22, 19, WHITE)
    p.ring(x + 22, y + 22, 19, RED, 2)
    p.disc(x + 22, y + 22, 13, RED)
    p.disc(x + 22, y + 22, 7, WHITE)
    p.disc(x + 22, y + 22, 3, RED)
    p.line(x + 34, y + 8, x + 22, y + 22, INK)
    p.tri(x + 38, y + 4, x + 42, y + 10, x + 34, y + 10, INK)


def icon_football(p, x, y):
    p.disc(x + 22, y + 22, 19, WHITE)
    p.ring(x + 22, y + 22, 19, INK, 2)
    p.disc(x + 22, y + 22, 5, INK)
    for (px, py) in ((x + 22, y + 4), (x + 8, y + 14), (x + 36, y + 14),
                     (x + 10, y + 34), (x + 34, y + 34)):
        p.disc(px, py, 3, INK)
    p.line(x + 22, y + 9, x + 22, y + 17, INK)
    p.line(x + 11, y + 16, x + 17, y + 20, INK)
    p.line(x + 33, y + 16, x + 27, y + 20, INK)
    p.line(x + 13, y + 31, x + 18, y + 25, INK)
    p.line(x + 31, y + 31, x + 26, y + 25, INK)


def icon_chess(p, x, y):
    # 4x4 board + a pawn
    for r in range(4):
        for c in range(4):
            col = WHITE if (r + c) % 2 == 0 else INK
            p.fill(x + 2 + c * 10, y + 2 + r * 10, 10, 10, col)
    p.frame(x + 2, y + 2, 40, 40, INK, 1)
    p.disc(x + 33, y + 13, 5, RED)
    p.fill(x + 28, y + 18, 10, 6, RED)
    p.fill(x + 26, y + 24, 14, 4, RED)


def icon_sun(p, x, y):
    p.disc(x + 22, y + 20, 12, GOLD)
    for k in range(8):
        ang = k * 3.14159 / 4
        dx = math.cos(ang)
        dy = math.sin(ang)
        p.line(int(x + 22 + dx * 15), int(y + 20 + dy * 15),
               int(x + 22 + dx * 21), int(y + 20 + dy * 21), GOLD)
    # thermometer
    p.fill(x + 6, y + 30, 6, 12, WHITE)
    p.frame(x + 6, y + 30, 6, 12, INK, 1)
    p.disc(x + 9, y + 42, 4, RED)
    p.fill(x + 8, y + 34, 2, 8, RED)


ICONS = {
    "boat": icon_boat,
    "gavel": icon_gavel,
    "plane": icon_plane,
    "megaphone": icon_megaphone,
    "target": icon_target,
    "football": icon_football,
    "chess": icon_chess,
    "sun": icon_sun,
}

# ---------------------------------------------------------------- data

LEAD = {
    "num": 1, "region": "AFRICA", "kicker": "LEAD - GAMBIA",
    "head": "GAMBIA VOTES: BARROW SEEKS THIRD TERM",
    "deck": "Polls open 08:00 GMT today in The Gambia's presidential election, "
            "the first since the 2016 vote that ended Yahya Jammeh's 22-year "
            "rule. Barrow seeks a third term against six challengers. Voters "
            "drop glass marbles into drums at 1,773 stations; no runoff, "
            "results in 48 hours.",
    "src": "The Point / Al Jazeera",
}

SECOND = [
    {
        "num": 2, "region": "AMERICAS", "kicker": "FIRST IN 65 YEARS",
        "head": "FORT HOOD FIRING SQUAD: HASAN EXECUTION TO PROCEED TODAY",
        "deck": "US Army carries out its first execution in 65 years: ex-Major "
                "Nidal Hasan dies by firing squad 1pm CST for the 2009 "
                "shooting, after the Supreme Court denied his appeal.",
        "src": "Al Jazeera",
    },
    {
        "num": 3, "region": "MIDDLE EAST", "kicker": "WINTER IN THE CAMPS",
        "head": "NEWBORN DIES OF COLD IN GAZA TENT",
        "deck": "A newborn dies of cold in a tent as winter rain floods Gaza "
                "displacement camps and swamps hospital wards, as the "
                "US-backed stabilisation force prepares to deploy.",
        "src": "Al Jazeera",
    },
]

MID = [
    {"num": 4, "region": "TUNISIA", "kicker": "MEDITERRANEAN",
     "head": "23 MIGRANTS DROWN OFF TUNISIA",
     "deck": "Boat sinks in the Mediterranean; 23 dead, four of them children.",
     "src": "Al Jazeera", "icon": "boat"},
    {"num": 5, "region": "USA", "kicker": "CLASSIFIED FILES",
     "head": "BOLTON GETS SIX MONTHS",
     "deck": "Trump's ex-adviser gets six months after pleading guilty in June "
             "to mishandling classified information.",
     "src": "Al Jazeera", "icon": "gavel"},
    {"num": 6, "region": "CUBA", "kicker": "LEAFLET DROP",
     "head": "MYSTERY PLANES DROP LEAFLETS OVER HAVANA",
     "deck": "Small planes drop leaflets calling for free elections; Cuba "
             "condemns the incident as tensions run high.",
     "src": "Al Jazeera", "icon": "plane"},
    {"num": 7, "region": "LEBANON", "kicker": "STREET PRESSURE",
     "head": "BEIRUT PROTESTS INTENSIFY",
     "deck": "Hezbollah supporters protest as the government refers the "
             "Dahr al-Baidar explosives case to the Judicial Council.",
     "src": "Al Jazeera", "icon": "megaphone"},
    {"num": 8, "region": "SYRIA", "kicker": "BUFFER ZONE",
     "head": "ISRAEL KILLS SIX NEAR SYRIA BUFFER ZONE",
     "deck": "Israeli forces say they struck six armed suspects near the "
             "buffer zone; Al Jazeera reports four killed.",
     "src": "Al Jazeera", "icon": "target"},
    {"num": 9, "region": "ENGLAND", "kicker": "GAMEWEEK 14",
     "head": "CHELSEA VS LIVERPOOL AT THE BRIDGE",
     "deck": "Gameweek 14 opens 12:30 GMT: Chelsea boss Xabi Alonso faces "
             "Liverpool, his former club, after late midweek wins.",
     "src": "TNT Sports", "icon": "football"},
    {"num": 10, "region": "CHESS", "kicker": "WORLD CHAMPIONSHIP",
     "head": "GUKESH SURVIVES: GAME 9 DRAWN",
     "deck": "Gukesh goes all-out with black in a wild ninth game; Sindarov "
             "misses a win in time trouble, drawn in 41 moves.",
     "src": "The Hindu", "icon": "chess"},
    {"num": 11, "region": "AUSTRALIA", "kicker": "FIRST SUMMER WEEKEND",
     "head": "HEAT PAST 40C SWEEPS AUSTRALIA'S EAST",
     "deck": "Millions swelter as an extreme heatwave pushes past 40C across "
             "several states on the first weekend of summer.",
     "src": "The West Australian", "icon": "sun"},
]

ALSO = [
    (12, "Mirziyoyeva elected Uzbek ruling party leader", "Al Jazeera"),
    (13, "Lagarde picked to head World Economic Forum", "Al Jazeera"),
    (14, "Trump joins TSMC Arizona groundbreaking, $100bn", "Al Jazeera"),
    (15, "Nearly 30m Americans uninsured in 2026, CDC", "Al Jazeera"),
    (16, "Colombia arrests three over media-outlet bombings", "Al Jazeera"),
    (17, "Hamilton urges urgent Gaza flood relief", "Al Jazeera"),
    (18, "WBBL final: Sixers vs Scorchers, Nth Sydney", "Aust. Ent. News"),
    (19, "Virgin Australia cabin crew work bans begin today", "ABC News"),
    (20, "Powerball jackpot hits $150m for tonight's draw", "The West Australian"),
    (21, "ASIO warns of copycat attacks near Bondi anniv.", "The West Australian"),
    (22, "The Economist 5 Dec: 'When China Makes Everything'", "The Economist"),
    (23, "Andhra and Baroda reach SMAT cricket final", "Cricbuzz"),
    (24, "Gagan Narang takes charge as IOA president today", "PTI"),
    (25, "UAE hosts Greece PM Mitsotakis in Abu Dhabi", "Reuters diary"),
    (26, "Belgium's King Philippe in Lebanon, visit ends today", "Reuters diary"),
    (27, "Vanuatu PM Napat's Vietnam visit ends today", "Reuters diary"),
    (28, "Mosquitoes swarm Khartoum as war fuels disease", "Al Jazeera"),
    (29, "Pakistan's deaf squash star Sana Bahadar", "Al Jazeera"),
    (30, "Kushner sues author over $2bn Gulf access book", "Al Jazeera"),
    (31, "US judge says Kennedy Center can close", "Al Jazeera"),
    (32, "What is Sarov, centre of Russia's nuclear programme?", "Al Jazeera"),
    (33, "Allies vow clampdown on Russia 'shadow fleet'", "Al Jazeera"),
    (34, "Russia lost 68,000 soldiers in November for 20 sq km", "Al Jazeera"),
    (35, "Thousands rally in Iraq as al-Sadr calls prayers", "Al Jazeera"),
    (36, "Activists open spoof Ray-Ban store, demand Meta ban", "Al Jazeera"),
]

NUMBERS = [
    ("1.15M", "GAMBIA VOTERS"),
    ("1,773", "POLLING STATIONS"),
    ("23", "DROWNED OFF TUNISIA"),
    ("6", "KILLED AT BUFFER ZONE"),
    ("68,000", "RUSSIAN LOSSES IN NOV"),
    ("30M", "AMERICANS UNINSURED"),
    ("$100BN", "TSMC ARIZONA BOOST"),
    ("$150M", "POWERBALL JACKPOT"),
    ("40C+", "AUSTRALIA HEAT"),
    ("5.5-3.5", "SINDAROV LEADS GUKESH"),
]

REGIONS = [
    ("ASIA", 10, NAVY), ("AMERICAS", 8, TEAL), ("MID EAST", 7, GOLD),
    ("EUROPE", 6, RED), ("AFRICA", 3, GREEN), ("WORLD", 2, SOFT),
]

# name, lon, lat, pin number, nudge (dx, dy) to dodge a neighbour
PINS = [
    ("BANJUL", -16.5790, 13.4549, 1, (0, 0)),
    ("FORT HOOD", -97.7751, 31.1348, 2, (0, 0)),
    ("GAZA CITY", 34.4668, 31.5017, 3, (0, 0)),
    ("TUNIS", 10.1815, 36.8065, 4, (0, 16)),
    ("WASHINGTON", -77.0369, 38.9072, 5, (0, 0)),
    ("HAVANA", -82.3666, 23.1136, 6, (0, 14)),
    ("BEIRUT", 35.5016, 33.8938, 7, (18, -16)),
    ("QUNEITRA", 35.8236, 33.1256, 8, (-18, 16)),
    ("LONDON", -0.1910, 51.4817, 9, (-16, -10)),
    ("GENEVA", 6.1820, 46.2200, 10, (14, -8)),
    ("SYDNEY", 151.2093, -33.8688, 11, (0, 0)),
    ("TASHKENT", 69.2401, 41.2995, 12, (0, 0)),
]

MAP_X, MAP_Y, MAP_W, MAP_H = 16, 302, 632, 122


def lonlat(lon, lat):
    x = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
    y = MAP_Y + int((75.0 - lat) / 130.0 * MAP_H)
    return x, y


def draw_map(p):
    p.fill(MAP_X, MAP_Y, MAP_W, MAP_H, SEA)
    p.frame(MAP_X, MAP_Y, MAP_W, MAP_H, INK, 2)
    # coarse continents, my own simplified polygons (map-local coords)
    continents = [
        [(60, 330), (110, 315), (170, 312), (210, 318), (225, 335),
         (200, 355), (180, 360), (170, 375), (150, 385), (120, 380),
         (90, 375), (60, 355)],
        [(210, 375), (240, 370), (265, 378), (270, 395), (250, 415),
         (230, 405)],
        [(330, 322), (355, 315), (380, 318), (395, 330), (385, 345),
         (360, 348), (340, 338)],
        [(340, 355), (370, 352), (400, 360), (415, 380), (400, 405),
         (375, 412), (355, 395), (340, 375)],
        [(400, 320), (480, 312), (560, 318), (600, 330), (590, 348),
         (540, 355), (480, 352), (430, 345), (405, 332)],
        [(555, 390), (595, 385), (605, 398), (580, 408), (560, 400)],
    ]
    for poly in continents:
        xs = [q[0] for q in poly]
        ys = [q[1] for q in poly]
        for yy in range(min(ys), max(ys) + 1):
            cuts = []
            for i in range(len(poly)):
                ax, ay = poly[i]
                bx, by = poly[(i + 1) % len(poly)]
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    cuts.append(ax + (bx - ax) * (yy - ay) / (by - ay))
            if len(cuts) >= 2:
                p.fill(int(min(cuts)), yy,
                       int(max(cuts)) - int(min(cuts)) + 1, 1, LAND)
    # graticule
    for gx in range(MAP_X + 105, MAP_X + MAP_W, 105):
        for yy in range(MAP_Y + 4, MAP_Y + MAP_H - 4, 8):
            p.dot(gx, yy, (170, 200, 220))
    for gy in range(MAP_Y + 24, MAP_Y + MAP_H, 24):
        for xx in range(MAP_X + 4, MAP_X + MAP_W - 4, 8):
            p.dot(xx, gy, (170, 200, 220))
    p.text(MAP_X + 6, MAP_Y + 5, "THE WORLD AT A GLANCE", 1, NAVY)
    for name, lon, lat, num, (dx, dy) in PINS:
        tx, ty = lonlat(lon, lat)
        px, py = tx + dx, ty + dy
        if dx or dy:
            p.dot(tx, ty, RED)
            p.line(tx, ty, px, py, RED)
        p.disc(px, py, 8, RED)
        p.ring(px, py, 8, WHITE, 1)
        num_s = str(num)
        p.text(px - text_w(num_s, 1) // 2, py - 3, num_s, 1, WHITE)


def draw_pin_key(p, x, y, w):
    p.text(x, y, "PIN KEY", 1, RED)
    col_w = w // 2
    for i, (name, lon, lat, num, off) in enumerate(PINS):
        cx = x + (i // 6) * col_w
        cy = y + 14 + (i % 6) * 17
        p.disc(cx + 7, cy + 3, 7, RED)
        p.text(cx + 4, cy, str(num), 1, WHITE)
        p.text(cx + 18, cy, name, 1, INK)


def draw_lead(p):
    x, y, w = 16, 100, 584
    p.text(x, y, "1  AFRICA  |  LEAD - GAMBIA", 1, RED)
    p.text_r(x + w, y, LEAD["src"], 1, SOFT)
    head_lines = wrap(LEAD["head"], 32)
    yy = y + 12
    for ln in head_lines:
        p.text(x, yy, ln, 3, INK)
        yy += 18
    deck_lines = wrap(LEAD["deck"], 92)
    yy += 6
    for ln in deck_lines:
        p.text(x, yy, ln, 1, INK)
        yy += 9
    icon_ballot(p, x, yy + 6, w, 88)
    p.text(x, yy + 98, "Voters drop glass marbles into metal drums at "
                       "1,773 polling stations.", 1, SOFT)


def draw_second(p, st, x, y, w, h):
    p.frame(x, y, w, h, RULE, 1)
    p.fill(x, y, w, 3, GOLD)
    p.text(x + 10, y + 10, "%d  %s  |  %s" % (st["num"], st["region"],
                                              st["kicker"]), 1, RED)
    head_lines = wrap(st["head"], 30)
    yy = y + 24
    for ln in head_lines:
        p.text(x + 10, yy, ln, 2, INK)
        yy += 16
    deck_lines = wrap(st["deck"], 60)
    for ln in deck_lines:
        p.text(x + 10, yy, ln, 1, INK)
        yy += 9
    p.text_r(x + w - 10, y + h - 12, st["src"], 1, SOFT)


def draw_mid(p, st, x, y, w, h):
    p.frame(x, y, w, h, RULE, 1)
    p.text(x + 8, y + 6, "%d  %s  |  %s" % (st["num"], st["region"],
                                            st["kicker"]), 1, RED)
    head_lines = wrap(st["head"], 29)
    hy = y + 16
    for ln in head_lines:
        p.text(x + 56, hy, ln, 1, INK)
        hy += 9
    body_y = y + 16 + 9 * len(head_lines) + 5
    ICONS[st["icon"]](p, x + 8, body_y)
    deck_lines = wrap(st["deck"], 29)
    yy = body_y
    for ln in deck_lines[:4]:
        p.text(x + 56, yy, ln, 1, INK)
        yy += 9
    p.text_r(x + w - 8, y + h - 12, st["src"], 1, SOFT)

# ---------------------------------------------------------------- sections


def draw_utc(p):
    y, h = 640, 30
    p.fill(16, y, 992, h, GOLD_BG)
    p.frame(16, y, 992, h, GOLD, 1)
    p.text(26, y + 4, "THE DAY IN UTC:  08:00 POLLS OPEN IN THE GAMBIA  |  "
                      "08:20 WBBL FINAL BEGINS (19:20 AEDT)  |  12:30 "
                      "CHELSEA VS LIVERPOOL KICK OFF", 1, INK)
    p.text(26, y + 16, "17:00 POLLS CLOSE IN THE GAMBIA  |  19:00 HASAN "
                        "EXECUTION SCHEDULED, FORT HOOD", 1, INK)


def draw_also(p):
    p.text(16, 676, "ALSO ON 5 DECEMBER", 2, INK)
    p.hline(16, 692, 992, INK)
    cols = [ALSO[0:9], ALSO[9:17], ALSO[17:25]]
    for ci, col in enumerate(cols):
        cx = 16 + ci * 336
        for ri, (num, head, src) in enumerate(col):
            cy = 698 + ri * 20
            p.text(cx, cy, "%d %s" % (num, head), 1, INK)
            p.text(cx + 18, cy + 9, src, 1, SOFT)


def draw_numbers(p):
    y, h = 880, 48
    p.frame(16, y, 992, h, INK, 2)
    p.fill(16, y, 992, 2, GOLD)
    for i, (big, label) in enumerate(NUMBERS):
        cx = 16 + i * 99
        if i:
            p.vline(cx, y + 4, h - 8, RULE)
        p.text_c(cx + 49, y + 7, big, 2, RED)
        lines = wrap(label, 15)
        for li, ln in enumerate(lines[:2]):
            p.text_c(cx + 49, y + 25 + li * 9, ln, 1, INK)


def draw_regions(p):
    y = 934
    p.text(16, y + 6, "STORIES BY REGION", 1, INK)
    bx, bw, bh = 140, 868, 18
    total = sum(n for _, n, _ in REGIONS)
    x = bx
    small = []
    for name, n, col in REGIONS:
        wseg = int(round(bw * n / total))
        p.fill(x, y, wseg, bh, col)
        tag = "%s %d" % (name, n)
        if text_w(tag, 1) <= wseg - 6:
            p.text_c(x + wseg // 2, y + 6, tag, 1, WHITE)
        else:
            small.append((x, wseg, tag, col))
        x += wseg
    p.frame(bx, y, bw, bh, INK, 1)
    for sx, sw, tag, col in small:
        p.text_c(sx + sw // 2, y + bh + 4, tag, 1, col)


def draw_footer(p):
    y = 958
    p.hline(16, y, 992, INK)
    lines = [
        (y + 4, "DATE CHECK: Every story on this page happened, or was first "
                "reported, on Saturday 5 December 2026.", INK),
        (y + 12, "HOW SURE: CONFIRMED = 2+ MAJOR OUTLETS  |  OFFICIAL = ON "
                 "THE RECORD  |  REPORTED = 1 OUTLET", INK),
        (y + 20, "Sources: Al Jazeera, Reuters, TNT Sports, The Hindu, The "
                 "West Australian, ABC News, Cricbuzz, PTI, The Economist.",
         SOFT),
    ]
    for ly, txt, col in lines:
        p.text(16, ly, txt, 1, col)
    left_out = ("LEFT OUT AS OTHER DAYS' NEWS: Bitcoin below $50,000 - 4 Dec; "
                "RBI hikes repo rate to 6% - 4 Dec; Cheetah cubs born at Kuno "
                "- 4 Dec; Fire at Russia's Sarov nuclear centre - 4 Dec; "
                "German embassy damaged in Kyiv - 2 Dec; Grenade attack "
                "wounds Lebanese soldiers - 3 Dec; Papua unrest toll 62 - "
                "4 Dec; Kim returns home from China - 4 Dec; UN Horn famine "
                "appeal $2.8bn - 2 Dec; Democrats 260 House seats - 3 Dec; "
                "US lost 6,000 jobs in Nov - 4 Dec; NBA wins, Thompson passes "
                "Allen - 3 Dec; Hezbollah 'Friday of Rage' - 4 Dec; Germany "
                "summons Russian ambassador - 4 Dec; Narang elected IOA "
                "president - 3 Dec (declaration 5 Dec); MEP Rima Hassan "
                "guilty - 4 Dec; Huang to testify 10 Dec - announced 4 Dec.")
    lo_lines = wrap(left_out, 165)
    for i, ln in enumerate(lo_lines):
        p.text(16, y + 28 + i * 8, ln, 1, SOFT)


def build():
    p = Page()
    p.fill(0, 0, W, 4, INK)
    p.text_c(W // 2, 10, "THE WORLD IN ONE DAY", 5, INK)
    p.text_c(W // 2, 52, "SATURDAY 5 DECEMBER 2026", 2, INK)
    p.fill(16, 70, 992, 24, GOLD_BG)
    p.frame(16, 70, 992, 24, GOLD, 1)
    p.text_c(W // 2, 77, "36 DATE-CHECKED STORIES | 10 DRAWN | RANKED BY "
                          "CONSEQUENCE | DAY 339 OF 2026", 1, INK)
    p.text_r(1000, 77, "No. 339", 1, INK)
    draw_lead(p)
    draw_second(p, SECOND[0], 616, 100, 392, 96)
    draw_second(p, SECOND[1], 616, 204, 392, 96)
    draw_map(p)
    draw_pin_key(p, 664, 306, 344)
    for r in range(2):
        for c in range(4):
            st = MID[r * 4 + c]
            draw_mid(p, st, 16 + c * 250, 430 + r * 104, 242, 100)
    draw_utc(p)
    draw_also(p)
    draw_numbers(p)
    draw_regions(p)
    draw_footer(p)
    p.fill(0, 1020, W, 4, INK)
    return p


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    page = build()
    save_png(page, os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
