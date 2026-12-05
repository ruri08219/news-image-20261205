#!/usr/bin/env python3
"""One page of Saturday 5 December 2026, drawn as a newspaper front page.

The program renders 36 date-checked stories into a single 1024x1024 PNG
using only the Python standard library. Running it twice produces
byte-identical output: no timestamps, no randomness, no network.

Composition, top to bottom: masthead, gold summary strip, the lead story
with a drawn polling-station scene, two second stories, a world map with
twelve numbered pins and its key, eight mid stories with flat icons, the
day's timeline in UTC, the numbered ALSO list, the day in numbers, the
stories-by-region bar, and a date-check footer naming what was left out.
"""

import math
import os
import struct
import zlib

W, H = 1024, 1024

PAL = {
    "paper": (247, 243, 232),
    "ink": (20, 20, 20),
    "soft": (107, 101, 88),
    "rule": (216, 210, 192),
    "red": (176, 30, 36),
    "gold": (200, 162, 74),
    "goldbg": (232, 214, 160),
    "navy": (30, 58, 95),
    "teal": (42, 127, 127),
    "green": (46, 107, 52),
    "sky": (186, 214, 232),
    "sea": (148, 184, 208),
    "land": (196, 205, 170),
    "sand": (226, 208, 170),
    "white": (255, 255, 255),
    "brown": (120, 82, 40),
    "orange": (214, 116, 40),
}

# --------------------------------------------------------------- 5x7 font
# One glyph per block: a header line with the character, then seven rows
# of five cells ('#' on, '.' off). Parsed once into GLYPH below.
FONT_SRC = """
A
..#..
.#.#.
#...#
#####
#...#
#...#
#...#

B
####.
#...#
#...#
####.
#...#
#...#
####.

C
.####
#....
#....
#....
#....
#....
.####

D
####.
#...#
#...#
#...#
#...#
#...#
####.

E
#####
#....
#....
####.
#....
#....
#####

F
#####
#....
#....
####.
#....
#....
#....

G
.####
#....
#....
#.###
#...#
#...#
.###.

H
#...#
#...#
#...#
#####
#...#
#...#
#...#

I
.###.
..#..
..#..
..#..
..#..
..#..
.###.

J
..###
...#.
...#.
...#.
...#.
#..#.
.##..

K
#...#
#..#.
#.#..
##...
#.#..
#..#.
#...#

L
#....
#....
#....
#....
#....
#....
#####

M
#...#
##.##
#.#.#
#.#.#
#...#
#...#
#...#

N
#...#
##..#
#.#.#
#..##
#...#
#...#
#...#

O
.###.
#...#
#...#
#...#
#...#
#...#
.###.

P
####.
#...#
#...#
####.
#....
#....
#....

Q
.###.
#...#
#...#
#...#
#.#.#
#..#.
.##.#

R
####.
#...#
#...#
####.
#.#..
#..#.
#...#

S
.####
#....
#....
.###.
....#
....#
####.

T
#####
..#..
..#..
..#..
..#..
..#..
..#..

U
#...#
#...#
#...#
#...#
#...#
#...#
.###.

V
#...#
#...#
#...#
#...#
#...#
.#.#.
..#..

W
#...#
#...#
#...#
#.#.#
#.#.#
##.##
#...#

X
#...#
#...#
.#.#.
..#..
.#.#.
#...#
#...#

Y
#...#
#...#
.#.#.
..#..
..#..
..#..
..#..

Z
#####
....#
...#.
..#..
.#...
#....
#####

0
.###.
#..##
#.#.#
##..#
#...#
#...#
.###.

1
..#..
.##..
..#..
..#..
..#..
..#..
.###.

2
.###.
#...#
....#
...#.
..#..
.#...
#####

3
####.
....#
....#
.###.
....#
....#
####.

4
...#.
..##.
.#.#.
#..#.
#####
...#.
...#.

5
#####
#....
####.
....#
....#
#...#
.###.

6
.###.
#....
####.
#...#
#...#
#...#
.###.

7
#####
....#
...#.
..#..
.#...
.#...
.#...

8
.###.
#...#
#...#
.###.
#...#
#...#
.###.

9
.###.
#...#
#...#
.####
....#
....#
.###.

space
.....
.....
.....
.....
.....
.....
.....

.
.....
.....
.....
.....
.....
.##..
.##..

,
.....
.....
.....
.....
.##..
.##..
.#...

:
.....
.##..
.##..
.....
.##..
.##..
.....

;
.....
.##..
.##..
.....
.##..
.##..
.#...

!
..#..
..#..
..#..
..#..
..#..
.....
..#..

?
.###.
#...#
....#
...#.
..#..
.....
..#..

-
.....
.....
.....
#####
.....
.....
.....

(
...#.
..#..
.#...
.#...
.#...
..#..
...#.

)
.#...
..#..
...#.
...#.
...#.
..#..
.#...

/
....#
....#
...#.
..#..
.#...
#....
#....

%
#...#
#..#.
...#.
..#..
.#...
#..#.
#...#

$
..#..
.####
#.#.#
.###.
..#.#
####.
..#..

&
.##..
#..#.
#.#..
.#...
#.#.#
#..#.
.##.#

+
.....
..#..
..#..
#####
..#..
..#..
.....

=
.....
.....
#####
.....
#####
.....
.....

*
.....
.#.#.
..#..
#####
..#..
.#.#.
.....

'
..#..
..#..
.#...
.....
.....
.....
.....

"
.#.#.
.#.#.
.....
.....
.....
.....
.....

#
.#.#.
.#.#.
#####
.#.#.
#####
.#.#.
.#.#.

[
.###.
.#...
.#...
.#...
.#...
.#...
.###.

]
.###.
...#.
...#.
...#.
...#.
...#.
.###.

_
.....
.....
.....
.....
.....
.....
#####

<
....#
...#.
..#..
.#...
..#..
...#.
....#

>
#....
.#...
..#..
...#.
..#..
.#...
#....

|
..#..
..#..
..#..
..#..
..#..
..#..
..#..

@
.###.
#...#
#.###
#.#.#
#.##.
#....
.###.
"""


def _parse_font(src):
    out = {}
    blocks = src.strip().split("\n\n")
    for block in blocks:
        rows = block.split("\n")
        if len(rows) < 8:
            continue
        key = rows[0]
        if key == "space":
            key = " "
        out[key] = tuple(rows[1:8])
    return out


GLYPH = _parse_font(FONT_SRC)
EMPTY_GLYPH = (".....",) * 7


def glyph_rows(ch):
    return GLYPH.get(ch.upper(), EMPTY_GLYPH)


def measure(text, scale):
    return len(text) * 6 * scale - scale


def wrap_text(text, width):
    """Greedy word wrap into lines of at most `width` characters."""
    lines = []
    for para in text.split("\n"):
        words = para.split(" ")
        cur = ""
        for word in words:
            if cur == "":
                cur = word
            elif len(cur) + 1 + len(word) <= width:
                cur = cur + " " + word
            else:
                lines.append(cur)
                cur = word
        if cur != "" or len(lines) == 0:
            lines.append(cur)
    return lines

# ------------------------------------------------------------ canvas


class Canvas:
    def __init__(self):
        self.buf = bytearray(PAL["paper"] * W * H)

    def put(self, x, y, rgb):
        if 0 <= x < W and 0 <= y < H:
            off = (y * W + x) * 3
            self.buf[off] = rgb[0]
            self.buf[off + 1] = rgb[1]
            self.buf[off + 2] = rgb[2]

    def rect(self, x, y, w, h, rgb):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(W, x + w)
        y1 = min(H, y + h)
        for yy in range(y0, y1):
            base = (yy * W + x0) * 3
            for xx in range(x0, x1):
                off = base + (xx - x0) * 3
                self.buf[off] = rgb[0]
                self.buf[off + 1] = rgb[1]
                self.buf[off + 2] = rgb[2]

    def hrule(self, x, y, w, rgb):
        self.rect(x, y, w, 1, rgb)

    def vrule(self, x, y, h, rgb):
        self.rect(x, y, 1, h, rgb)

    def border(self, x, y, w, h, rgb, thick=1):
        self.rect(x, y, w, thick, rgb)
        self.rect(x, y + h - thick, w, thick, rgb)
        self.rect(x, y, thick, h, rgb)
        self.rect(x + w - thick, y, thick, h, rgb)

    def seg(self, x0, y0, x1, y1, rgb):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, rgb)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ball(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, rgb)

    def halo(self, cx, cy, r, rgb, thick=2):
        for yy in range(cy - r - thick, cy + r + thick + 1):
            for xx in range(cx - r - thick, cx + r + thick + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if (r - thick) ** 2 <= d <= (r + thick) ** 2:
                    self.put(xx, yy, rgb)

    def poly(self, pts, rgb):
        ys = [q[1] for q in pts]
        for yy in range(min(ys), max(ys) + 1):
            cuts = []
            for i in range(len(pts)):
                ax, ay = pts[i]
                bx, by = pts[(i + 1) % len(pts)]
                if ay == by:
                    continue
                if min(ay, by) <= yy <= max(ay, by):
                    cuts.append(ax + (bx - ax) * (yy - ay) / (by - ay))
            if len(cuts) >= 2:
                lo = int(min(cuts))
                hi = int(max(cuts))
                self.rect(lo, yy, hi - lo + 1, 1, rgb)

    def draw_text(self, x, y, s, scale, rgb):
        cx = x
        for ch in s:
            rows = glyph_rows(ch)
            for r in range(7):
                bits = rows[r]
                for c in range(5):
                    if bits[c] == "#":
                        self.rect(cx + c * scale, y + r * scale,
                                  scale, scale, rgb)
            cx += 6 * scale
        return cx

    def draw_text_c(self, cx, y, s, scale, rgb):
        self.draw_text(cx - measure(s, scale) // 2, y, s, scale, rgb)

    def draw_text_r(self, rx, y, s, scale, rgb):
        self.draw_text(rx - measure(s, scale), y, s, scale, rgb)


# -------------------------------------------------------------- PNG out


def _png_chunk(tag, data):
    blob = struct.pack(">I", len(data)) + tag + data
    blob += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
    return blob


def write_png(cv, path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw += cv.buf[yy * W * 3:(yy + 1) * W * 3]
    header = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    blob = b"\x89PNG\r\n\x1a\n"
    blob += _png_chunk(b"IHDR", header)
    blob += _png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    blob += _png_chunk(b"IEND", b"")
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(blob)
    os.chmod(tmp, 0o644)
    os.replace(tmp, path)

# -------------------------------------------------------------- pictures
# Flat drawings. The lead scene fills a 584x88 box; the mid icons each
# fit in a 44x44 box at (x, y).


def draw_ballot(cv, x, y, w, h):
    # Polling station at dawn: sky, sun, station building with a flag,
    # a metal drum topped with glass marbles, a red ballot box, and two
    # voters queuing behind a rope.
    cv.rect(x, y, w, h, PAL["sky"])
    cv.ball(x + w - 34, y + 18, 12, PAL["gold"])
    cv.rect(x, y + h - 22, w, 22, PAL["sand"])
    # station building
    cv.rect(x + 18, y + 34, 150, h - 56, PAL["white"])
    cv.border(x + 18, y + 34, 150, h - 56, PAL["ink"], 2)
    cv.poly([(x + 10, y + 34), (x + 93, y + 12), (x + 176, y + 34)],
            PAL["red"])
    for wx in (30, 56, 82, 108, 134):
        cv.rect(x + wx, y + 52, 22, 18, PAL["navy"])
    cv.rect(x + 88, y + 70, 12, 8, PAL["gold"])
    # flag pole + flag
    cv.rect(x + 178, y + 14, 3, 30, PAL["ink"])
    cv.rect(x + 181, y + 16, 26, 12, PAL["green"])
    cv.rect(x + 181, y + 28, 26, 4, PAL["white"])
    cv.rect(x + 181, y + 32, 26, 4, PAL["red"])
    # metal drum with glass marbles on top
    cv.rect(x + 216, y + 46, 58, h - 68, PAL["navy"])
    cv.rect(x + 216, y + 42, 58, 6, PAL["gold"])
    for mx, my, mc in ((226, 40, PAL["red"]), (240, 37, PAL["white"]),
                       (254, 40, PAL["green"]), (266, 38, PAL["gold"])):
        cv.ball(x + mx, y + my, 4, mc)
    cv.rect(x + 216, y + 52, 58, 2, (70, 100, 140))
    cv.rect(x + 216, y + 62, 58, 2, (70, 100, 140))
    # red ballot box with a slot and a paper ballot going in
    cv.rect(x + 296, y + 50, 72, h - 72, PAL["red"])
    cv.border(x + 296, y + 50, 72, h - 72, PAL["ink"], 2)
    cv.rect(x + 312, y + 47, 40, 4, PAL["ink"])
    cv.rect(x + 324, y + 30, 16, 18, PAL["white"])
    cv.rect(x + 324, y + 30, 16, 3, PAL["ink"])
    cv.draw_text(x + 306, y + 58, "VOTE", 1, PAL["white"])
    # two voters queuing, simple figures
    for vx, shirt in ((x + 400, PAL["teal"]), (x + 452, PAL["orange"])):
        cv.ball(vx + 8, y + 44, 7, (196, 150, 110))
        cv.rect(vx, y + 52, 16, 24, shirt)
        cv.rect(vx + 2, y + 76, 5, 4, PAL["ink"])
        cv.rect(vx + 9, y + 76, 5, 4, PAL["ink"])
    # queue rope
    cv.rect(x + 392, y + 56, 84, 2, PAL["gold"])


def draw_boat(cv, x, y):
    # small boat on three waves
    cv.rect(x + 6, y + 14, 32, 10, PAL["brown"])
    cv.poly([(x + 6, y + 14), (x + 38, y + 14), (x + 36, y + 24)],
            PAL["brown"])
    cv.rect(x + 20, y + 2, 3, 12, PAL["ink"])
    cv.poly([(x + 23, y + 3), (x + 34, y + 12), (x + 23, y + 12)],
            PAL["white"])
    for k, yy in enumerate((y + 28, y + 34, y + 40)):
        c = PAL["teal"] if k % 2 == 0 else PAL["navy"]
        for xx in range(x + 2, x + 42, 4):
            cv.rect(xx, yy + (2 if (xx // 4) % 2 else 0), 3, 3, c)


def draw_gavel(cv, x, y):
    cv.rect(x + 8, y + 6, 26, 9, PAL["brown"])
    cv.rect(x + 6, y + 4, 30, 3, (90, 60, 28))
    cv.rect(x + 20, y + 15, 5, 20, PAL["brown"])
    cv.rect(x + 10, y + 36, 26, 4, PAL["gold"])
    cv.rect(x + 8, y + 40, 30, 2, PAL["gold"])


def draw_plane(cv, x, y):
    cv.rect(x + 4, y + 18, 36, 6, PAL["navy"])
    cv.poly([(x + 38, y + 18), (x + 44, y + 21), (x + 38, y + 24)],
            PAL["navy"])
    cv.poly([(x + 18, y + 18), (x + 26, y + 4), (x + 30, y + 18)],
            PAL["navy"])
    cv.poly([(x + 20, y + 24), (x + 28, y + 38), (x + 32, y + 24)],
            PAL["navy"])
    cv.poly([(x + 4, y + 18), (x + 10, y + 8), (x + 12, y + 18)],
            PAL["navy"])
    cv.rect(x + 30, y + 20, 6, 2, PAL["white"])
    # leaflets falling behind
    cv.rect(x + 2, y + 30, 5, 7, PAL["white"])
    cv.rect(x + 10, y + 36, 5, 7, PAL["white"])


def draw_megaphone(cv, x, y):
    cv.poly([(x + 6, y + 16), (x + 38, y + 4), (x + 38, y + 28)],
            PAL["red"])
    cv.rect(x + 2, y + 14, 8, 10, PAL["red"])
    cv.rect(x + 10, y + 24, 6, 12, PAL["ink"])
    cv.rect(x + 38, y + 4, 4, 24, PAL["gold"])
    cv.seg(x + 24, y + 32, x + 30, y + 40, PAL["soft"])
    cv.seg(x + 30, y + 32, x + 36, y + 40, PAL["soft"])


def draw_target(cv, x, y):
    cv.ball(x + 22, y + 22, 19, PAL["white"])
    cv.halo(x + 22, y + 22, 19, PAL["red"], 2)
    cv.ball(x + 22, y + 22, 13, PAL["red"])
    cv.ball(x + 22, y + 22, 7, PAL["white"])
    cv.ball(x + 22, y + 22, 3, PAL["red"])
    cv.seg(x + 34, y + 8, x + 22, y + 22, PAL["ink"])
    cv.poly([(x + 38, y + 4), (x + 42, y + 10), (x + 34, y + 10)],
            PAL["ink"])


def draw_football(cv, x, y):
    cv.ball(x + 22, y + 22, 19, PAL["white"])
    cv.halo(x + 22, y + 22, 19, PAL["ink"], 2)
    cv.ball(x + 22, y + 22, 5, PAL["ink"])
    for px, py in ((x + 22, y + 4), (x + 8, y + 14), (x + 36, y + 14),
                   (x + 10, y + 34), (x + 34, y + 34)):
        cv.ball(px, py, 3, PAL["ink"])
    cv.seg(x + 22, y + 9, x + 22, y + 17, PAL["ink"])
    cv.seg(x + 11, y + 16, x + 17, y + 20, PAL["ink"])
    cv.seg(x + 33, y + 16, x + 27, y + 20, PAL["ink"])
    cv.seg(x + 13, y + 31, x + 18, y + 25, PAL["ink"])
    cv.seg(x + 31, y + 31, x + 26, y + 25, PAL["ink"])


def draw_chess(cv, x, y):
    # 4x4 board + a red pawn
    for r in range(4):
        for c in range(4):
            shade = PAL["white"] if (r + c) % 2 == 0 else PAL["ink"]
            cv.rect(x + 2 + c * 10, y + 2 + r * 10, 10, 10, shade)
    cv.border(x + 2, y + 2, 40, 40, PAL["ink"], 1)
    cv.ball(x + 33, y + 13, 5, PAL["red"])
    cv.rect(x + 28, y + 18, 10, 6, PAL["red"])
    cv.rect(x + 26, y + 24, 14, 4, PAL["red"])


def draw_sun(cv, x, y):
    cv.ball(x + 22, y + 20, 12, PAL["gold"])
    for k in range(8):
        ang = k * math.pi / 4
        dx = math.cos(ang)
        dy = math.sin(ang)
        cv.seg(int(x + 22 + dx * 15), int(y + 20 + dy * 15),
               int(x + 22 + dx * 21), int(y + 20 + dy * 21), PAL["gold"])
    # thermometer
    cv.rect(x + 6, y + 30, 6, 12, PAL["white"])
    cv.border(x + 6, y + 30, 6, 12, PAL["ink"], 1)
    cv.ball(x + 9, y + 42, 4, PAL["red"])
    cv.rect(x + 8, y + 34, 2, 8, PAL["red"])


ICONS = {
    "boat": draw_boat,
    "gavel": draw_gavel,
    "plane": draw_plane,
    "megaphone": draw_megaphone,
    "target": draw_target,
    "football": draw_football,
    "chess": draw_chess,
    "sun": draw_sun,
}

# ------------------------------------------------------------------ data

LEAD = {
    "num": 1, "region": "AFRICA", "kicker": "LEAD - GAMBIA",
    "head": "GAMBIA VOTES: BARROW SEEKS THIRD TERM",
    "deck": "Polls open 08:00 GMT today in The Gambia's presidential "
            "election, the first since the 2016 vote that ended Yahya "
            "Jammeh's 22-year rule. Barrow seeks a third term against six "
            "challengers. Voters drop glass marbles into drums at 1,773 "
            "stations; no runoff, results in 48 hours.",
    "src": "The Point / Al Jazeera",
}

SECOND = [
    {
        "num": 2, "region": "AMERICAS", "kicker": "FIRST IN 65 YEARS",
        "head": "FORT HOOD FIRING SQUAD: HASAN EXECUTION TO PROCEED TODAY",
        "deck": "US Army carries out its first execution in 65 years: "
                "ex-Major Nidal Hasan dies by firing squad 1pm CST for the "
                "2009 shooting, after the Supreme Court denied his appeal.",
        "src": "Al Jazeera",
    },
    {
        "num": 3, "region": "MIDDLE EAST", "kicker": "WINTER IN THE CAMPS",
        "head": "NEWBORN DIES OF COLD IN GAZA TENT",
        "deck": "A newborn dies of cold in a tent as winter rain floods "
                "Gaza displacement camps and swamps hospital wards, as the "
                "US-backed stabilisation force prepares to deploy.",
        "src": "Al Jazeera",
    },
]

MID = [
    {"num": 4, "region": "TUNISIA", "kicker": "MEDITERRANEAN",
     "head": "23 MIGRANTS DROWN OFF TUNISIA",
     "deck": "Boat sinks in the Mediterranean; 23 dead, four of them "
             "children.",
     "src": "Al Jazeera", "icon": "boat"},
    {"num": 5, "region": "USA", "kicker": "CLASSIFIED FILES",
     "head": "BOLTON GETS SIX MONTHS",
     "deck": "Trump's ex-adviser gets six months after pleading guilty in "
             "June to mishandling classified information.",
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
     "deck": "Gukesh goes all-out with black in a wild ninth game; "
             "Sindarov misses a win in time trouble, drawn in 41 moves.",
     "src": "The Hindu", "icon": "chess"},
    {"num": 11, "region": "AUSTRALIA", "kicker": "FIRST SUMMER WEEKEND",
     "head": "HEAT PAST 40C SWEEPS AUSTRALIA'S EAST",
     "deck": "Millions swelter as an extreme heatwave pushes past 40C "
             "across several states on the first weekend of summer.",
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
    (20, "Powerball jackpot hits $150m for tonight's draw",
     "The West Australian"),
    (21, "ASIO warns of copycat attacks near Bondi anniv.",
     "The West Australian"),
    (22, "The Economist 5 Dec: 'When China Makes Everything'",
     "The Economist"),
    (23, "Andhra and Baroda reach SMAT cricket final", "Cricbuzz"),
    (24, "Gagan Narang takes charge as IOA president today", "PTI"),
    (25, "UAE hosts Greece PM Mitsotakis in Abu Dhabi", "Reuters diary"),
    (26, "Belgium's King Philippe in Lebanon, visit ends today",
     "Reuters diary"),
    (27, "Vanuatu PM Napat's Vietnam visit ends today", "Reuters diary"),
    (28, "Mosquitoes swarm Khartoum as war fuels disease", "Al Jazeera"),
    (29, "Pakistan's deaf squash star Sana Bahadar", "Al Jazeera"),
    (30, "Kushner sues author over $2bn Gulf access book", "Al Jazeera"),
    (31, "US judge says Kennedy Center can close", "Al Jazeera"),
    (32, "What is Sarov, centre of Russia's nuclear programme?",
     "Al Jazeera"),
    (33, "Allies vow clampdown on Russia 'shadow fleet'", "Al Jazeera"),
    (34, "Russia lost 68,000 soldiers in November for 20 sq km",
     "Al Jazeera"),
    (35, "Thousands rally in Iraq as al-Sadr calls prayers", "Al Jazeera"),
    (36, "Activists open spoof Ray-Ban store, demand Meta ban",
     "Al Jazeera"),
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
    ("ASIA", 10, "navy"), ("AMERICAS", 8, "teal"),
    ("MID EAST", 7, "gold"), ("EUROPE", 6, "red"),
    ("AFRICA", 3, "green"), ("WORLD", 2, "soft"),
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


def lonlat_to_xy(lon, lat):
    px = MAP_X + int((lon + 180.0) / 360.0 * MAP_W)
    py = MAP_Y + int((75.0 - lat) / 130.0 * MAP_H)
    return px, py


# -------------------------------------------------------------- map


def render_map(cv):
    cv.rect(MAP_X, MAP_Y, MAP_W, MAP_H, PAL["sea"])
    cv.border(MAP_X, MAP_Y, MAP_W, MAP_H, PAL["ink"], 2)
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
    for shape in continents:
        cv.poly(shape, PAL["land"])
    # graticule
    for gx in range(MAP_X + 105, MAP_X + MAP_W, 105):
        for yy in range(MAP_Y + 4, MAP_Y + MAP_H - 4, 8):
            cv.put(gx, yy, (170, 200, 220))
    for gy in range(MAP_Y + 24, MAP_Y + MAP_H, 24):
        for xx in range(MAP_X + 4, MAP_X + MAP_W - 4, 8):
            cv.put(xx, gy, (170, 200, 220))
    cv.draw_text(MAP_X + 6, MAP_Y + 5, "THE WORLD AT A GLANCE", 1,
                 PAL["navy"])
    for _name, lon, lat, num, (dx, dy) in PINS:
        tx, ty = lonlat_to_xy(lon, lat)
        px, py = tx + dx, ty + dy
        if dx or dy:
            cv.put(tx, ty, PAL["red"])
            cv.seg(tx, ty, px, py, PAL["red"])
        cv.ball(px, py, 8, PAL["red"])
        cv.halo(px, py, 8, PAL["white"], 1)
        label = str(num)
        cv.draw_text(px - measure(label, 1) // 2, py - 3, label, 1,
                     PAL["white"])


def render_pin_key(cv, x, y, w):
    cv.draw_text(x, y, "PIN KEY", 1, PAL["red"])
    col_w = w // 2
    for i, (name, _lon, _lat, num, _off) in enumerate(PINS):
        cx = x + (i // 6) * col_w
        cy = y + 14 + (i % 6) * 17
        cv.ball(cx + 7, cy + 3, 7, PAL["red"])
        cv.draw_text(cx + 4, cy, str(num), 1, PAL["white"])
        cv.draw_text(cx + 18, cy, name, 1, PAL["ink"])


# ------------------------------------------------------------ sections


def kicker(cv, x, y, num, region, tag):
    cv.draw_text(x, y, "%d  %s  |  %s" % (num, region, tag), 1, PAL["red"])


def render_lead(cv):
    x, y, w = 16, 100, 584
    kicker(cv, x, y, 1, "AFRICA", "LEAD - GAMBIA")
    cv.draw_text_r(x + w, y, LEAD["src"], 1, PAL["soft"])
    head_lines = wrap_text(LEAD["head"], 32)
    yy = y + 12
    for ln in head_lines:
        cv.draw_text(x, yy, ln, 3, PAL["ink"])
        yy += 18
    deck_lines = wrap_text(LEAD["deck"], 92)
    yy += 6
    for ln in deck_lines:
        cv.draw_text(x, yy, ln, 1, PAL["ink"])
        yy += 9
    draw_ballot(cv, x, yy + 6, w, 88)
    cv.draw_text(x, yy + 98, "Voters drop glass marbles into metal drums "
                             "at 1,773 polling stations.", 1, PAL["soft"])


def render_second(cv, st, x, y, w, h):
    cv.border(x, y, w, h, PAL["rule"], 1)
    cv.rect(x, y, w, 3, PAL["gold"])
    kicker(cv, x + 10, y + 10, st["num"], st["region"], st["kicker"])
    head_lines = wrap_text(st["head"], 30)
    yy = y + 24
    for ln in head_lines:
        cv.draw_text(x + 10, yy, ln, 2, PAL["ink"])
        yy += 16
    for ln in wrap_text(st["deck"], 60):
        cv.draw_text(x + 10, yy, ln, 1, PAL["ink"])
        yy += 9
    cv.draw_text_r(x + w - 10, y + h - 12, st["src"], 1, PAL["soft"])


def render_mid(cv, st, x, y, w, h):
    cv.border(x, y, w, h, PAL["rule"], 1)
    kicker(cv, x + 8, y + 6, st["num"], st["region"], st["kicker"])
    head_lines = wrap_text(st["head"], 29)
    hy = y + 16
    for ln in head_lines:
        cv.draw_text(x + 56, hy, ln, 1, PAL["ink"])
        hy += 9
    body_y = y + 16 + 9 * len(head_lines) + 5
    ICONS[st["icon"]](cv, x + 8, body_y)
    yy = body_y
    for ln in wrap_text(st["deck"], 29)[:4]:
        cv.draw_text(x + 56, yy, ln, 1, PAL["ink"])
        yy += 9
    cv.draw_text_r(x + w - 8, y + h - 12, st["src"], 1, PAL["soft"])


def render_utc(cv):
    y, h = 640, 30
    cv.rect(16, y, 992, h, PAL["goldbg"])
    cv.border(16, y, 992, h, PAL["gold"], 1)
    cv.draw_text(26, y + 4, "THE DAY IN UTC:  08:00 POLLS OPEN IN THE "
                            "GAMBIA  |  08:20 WBBL FINAL BEGINS (19:20 "
                            "AEDT)  |  12:30 CHELSEA VS LIVERPOOL KICK OFF",
                 1, PAL["ink"])
    cv.draw_text(26, y + 16, "17:00 POLLS CLOSE IN THE GAMBIA  |  19:00 "
                             "HASAN EXECUTION SCHEDULED, FORT HOOD",
                 1, PAL["ink"])


def render_also(cv):
    cv.draw_text(16, 676, "ALSO ON 5 DECEMBER", 2, PAL["ink"])
    cv.hrule(16, 692, 992, PAL["ink"])
    cols = [ALSO[0:9], ALSO[9:17], ALSO[17:25]]
    for ci, col in enumerate(cols):
        cx = 16 + ci * 336
        for ri, (num, head, src) in enumerate(col):
            cy = 698 + ri * 20
            cv.draw_text(cx, cy, "%d %s" % (num, head), 1, PAL["ink"])
            cv.draw_text(cx + 18, cy + 9, src, 1, PAL["soft"])


def render_numbers(cv):
    y, h = 880, 48
    cv.border(16, y, 992, h, PAL["ink"], 2)
    cv.rect(16, y, 992, 2, PAL["gold"])
    for i, (big, label) in enumerate(NUMBERS):
        cx = 16 + i * 99
        if i:
            cv.vrule(cx, y + 4, h - 8, PAL["rule"])
        cv.draw_text_c(cx + 49, y + 7, big, 2, PAL["red"])
        for li, ln in enumerate(wrap_text(label, 15)[:2]):
            cv.draw_text_c(cx + 49, y + 25 + li * 9, ln, 1, PAL["ink"])


def render_regions(cv):
    y = 934
    cv.draw_text(16, y + 6, "STORIES BY REGION", 1, PAL["ink"])
    bx, bw, bh = 140, 868, 18
    total = sum(n for _name, n, _c in REGIONS)
    x = bx
    overflow = []
    for name, n, colour in REGIONS:
        wseg = int(round(bw * n / total))
        cv.rect(x, y, wseg, bh, PAL[colour])
        tag = "%s %d" % (name, n)
        if measure(tag, 1) <= wseg - 6:
            cv.draw_text_c(x + wseg // 2, y + 6, tag, 1, PAL["white"])
        else:
            overflow.append((x, wseg, tag, colour))
        x += wseg
    cv.border(bx, y, bw, bh, PAL["ink"], 1)
    for sx, sw, tag, colour in overflow:
        cv.draw_text_c(sx + sw // 2, y + bh + 4, tag, 1, PAL[colour])


def render_footer(cv):
    y = 958
    cv.hrule(16, y, 992, PAL["ink"])
    cv.draw_text(16, y + 4, "DATE CHECK: Every story on this page "
                            "happened, or was first reported, on Saturday "
                            "5 December 2026.", 1, PAL["ink"])
    cv.draw_text(16, y + 12, "HOW SURE: CONFIRMED = 2+ MAJOR OUTLETS  |  "
                             "OFFICIAL = ON THE RECORD  |  REPORTED = 1 "
                             "OUTLET", 1, PAL["ink"])
    cv.draw_text(16, y + 20, "Sources: Al Jazeera, Reuters, TNT Sports, "
                             "The Hindu, The West Australian, ABC News, "
                             "Cricbuzz, PTI, The Economist.", 1, PAL["soft"])
    left_out = ("LEFT OUT AS OTHER DAYS' NEWS: Bitcoin below $50,000 - "
                "4 Dec; RBI hikes repo rate to 6% - 4 Dec; Cheetah cubs "
                "born at Kuno - 4 Dec; Fire at Russia's Sarov nuclear "
                "centre - 4 Dec; German embassy damaged in Kyiv - 2 Dec; "
                "Grenade attack wounds Lebanese soldiers - 3 Dec; Papua "
                "unrest toll 62 - 4 Dec; Kim returns home from China - "
                "4 Dec; UN Horn famine appeal $2.8bn - 2 Dec; Democrats "
                "260 House seats - 3 Dec; US lost 6,000 jobs in Nov - "
                "4 Dec; NBA wins, Thompson passes Allen - 3 Dec; "
                "Hezbollah 'Friday of Rage' - 4 Dec; Germany summons "
                "Russian ambassador - 4 Dec; Narang elected IOA president "
                "- 3 Dec (declaration 5 Dec); MEP Rima Hassan guilty - "
                "4 Dec; Huang to testify 10 Dec - announced 4 Dec.")
    for i, ln in enumerate(wrap_text(left_out, 165)):
        cv.draw_text(16, y + 28 + i * 8, ln, 1, PAL["soft"])


# -------------------------------------------------------------- compose


def compose():
    cv = Canvas()
    cv.rect(0, 0, W, 4, PAL["ink"])
    cv.draw_text_c(W // 2, 10, "THE WORLD IN ONE DAY", 5, PAL["ink"])
    cv.draw_text_c(W // 2, 52, "SATURDAY 5 DECEMBER 2026", 2, PAL["ink"])
    cv.rect(16, 70, 992, 24, PAL["goldbg"])
    cv.border(16, 70, 992, 24, PAL["gold"], 1)
    cv.draw_text_c(W // 2, 77, "36 DATE-CHECKED STORIES | 10 DRAWN | "
                               "RANKED BY CONSEQUENCE | DAY 339 OF 2026",
                   1, PAL["ink"])
    cv.draw_text_r(1000, 77, "No. 339", 1, PAL["ink"])
    render_lead(cv)
    render_second(cv, SECOND[0], 616, 100, 392, 96)
    render_second(cv, SECOND[1], 616, 204, 392, 96)
    render_map(cv)
    render_pin_key(cv, 664, 306, 344)
    for r in range(2):
        for c in range(4):
            st = MID[r * 4 + c]
            render_mid(cv, st, 16 + c * 250, 430 + r * 104, 242, 100)
    render_utc(cv)
    render_also(cv)
    render_numbers(cv)
    render_regions(cv)
    render_footer(cv)
    cv.rect(0, 1020, W, 4, PAL["ink"])
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    write_png(compose(), os.path.join(out_dir, "entry.png"))


if __name__ == "__main__":
    main()
