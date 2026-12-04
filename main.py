#!/usr/bin/env python3
"""news-image-20261204 -- sum up Friday 4 December 2026 world news in one image.

Pure Python 3 stdlib only (struct, zlib, math, os, hashlib). Draws a
1024x1024 PNG with an embedded 5x7 bitmap font, a hand-written PNG encoder,
and simple symbolic scenes per story. No network, no timestamps, no
unseeded randomness: the output bytes are identical on every run.
"""
import hashlib
import math
import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
INK = (14, 27, 46)        # deep navy background
PANEL = (24, 44, 71)      # panel slate blue
PANEL2 = (30, 54, 86)     # alternate panel
GOLD = (232, 178, 62)
WHITE = (245, 246, 248)
SOFT = (196, 210, 228)    # soft blue-grey body text
RED = (198, 47, 47)
GREEN = (46, 160, 90)
SKY = (86, 165, 220)
ORANGE = (240, 120, 40)
YELLOW = (250, 210, 70)
DARK = (10, 18, 32)

# ---------------------------------------------------------------- 5x7 font
# Each glyph: 7 rows of 5 cells, '#' = on.
_G = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
}
BLANK = ("00000",) * 7


def text_width(s, scale):
    return len(s) * 6 * scale - scale


# ---------------------------------------------------------------- canvas
class Canvas:
    def __init__(self, w, h, bg):
        self.w, self.h = w, h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i:i + 3] = bytes(c)

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def hline(self, x, y, w, c):
        self.rect(x, y, w, 1, c)

    def vline(self, x, y, h, c):
        self.rect(x, y, 1, h, c)

    def line(self, x0, y0, x1, y1, c):
        dx, dy = abs(x1 - x0), abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx - dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 > -dy:
                err -= dy
                x0 += sx
            if e2 < dx:
                err += dx
                y0 += sy

    def thick_line(self, x0, y0, x1, y1, t, c):
        for d in range(-t // 2, t // 2 + 1):
            self.line(x0 + d, y0, x1 + d, y1, c)
            self.line(x0, y0 + d, x1, y1 + d, c)

    def circle(self, cx, cy, r, c):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.set(xx, yy, c)

    def ring(self, cx, cy, r, t, c):
        for yy in range(cy - r - t, cy + r + t + 1):
            for xx in range(cx - r - t, cx + r + t + 1):
                d = math.hypot(xx - cx, yy - cy)
                if r - t <= d <= r + t:
                    self.set(xx, yy, c)

    def triangle(self, pts, c):
        (x0, y0), (x1, y1), (x2, y2) = pts
        ymin, ymax = min(y0, y1, y2), max(y0, y1, y2)
        for yy in range(ymin, ymax + 1):
            xs = []
            for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)),
                                       ((x1, y1), (x2, y2)),
                                       ((x2, y2), (x0, y0))):
                if ay == by:
                    continue
                if min(ay, by) <= yy < max(ay, by):
                    xs.append(ax + (yy - ay) * (bx - ax) / (by - ay))
            if len(xs) >= 2:
                for xx in range(int(min(xs)), int(max(xs)) + 1):
                    self.set(xx, yy, c)

    def star(self, cx, cy, r_out, r_in, c, points=5, rot=-math.pi / 2):
        pts = []
        for i in range(points * 2):
            r = r_out if i % 2 == 0 else r_in
            a = rot + i * math.pi / points
            pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
        for i in range(points * 2):
            self.triangle([(cx, cy), pts[i], pts[(i + 1) % (points * 2)]], c)

    def wave(self, x, y, w, amp, period, c, thick=3):
        prev = None
        for xx in range(x, x + w):
            yy = y + int(amp * math.sin(2 * math.pi * (xx - x) / period))
            if prev is not None:
                self.thick_line(prev[0], prev[1], xx, yy, thick, c)
            prev = (xx, yy)

    # ---- text ----
    def glyph(self, x, y, ch, scale, c):
        rows = _G.get(ch, BLANK)
        for r, row in enumerate(rows):
            for col, bit in enumerate(row):
                if bit == '1':
                    self.rect(x + col * scale, y + r * scale, scale, scale, c)

    def text(self, x, y, s, scale, c, align='l'):
        if align == 'c':
            x -= text_width(s, scale) // 2
        elif align == 'r':
            x -= text_width(s, scale)
        for ch in s:
            self.glyph(x, y, ch, scale, c)
            x += 6 * scale

    def wrap(self, s, max_w, scale):
        """Word-wrap s into lines fitting max_w px at scale; returns lines."""
        words, lines, cur = s.split(' '), [], ''
        for wd in words:
            trial = wd if not cur else cur + ' ' + wd
            if text_width(trial, scale) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, scale, c, max_w, lh=None, align='l'):
        lh = lh or 7 * scale + 6
        for i, ln in enumerate(self.wrap(s, max_w, scale)):
            self.text(x, y + i * lh, ln, scale, c, align=align)
        return len(self.wrap(s, max_w, scale))


# ---------------------------------------------------------------- scenes
def scene_flags(cv, x, y, w, h):
    """Two flags on poles (China + North Korea) over a Beijing skyline."""
    # skyline silhouette
    cv.rect(x, y + h - 26, w, 26, DARK)
    for bx, bw, bh in ((8, 46, 34), (66, 30, 52), (108, 54, 26), (176, 30, 44),
                       (218, 44, 30), (274, 34, 58), (320, 44, 24)):
        cv.rect(x + bx, y + h - 26 - bh, bw, bh, (38, 62, 96))
        cv.triangle([(x + bx, y + h - 26 - bh), (x + bx + bw, y + h - 26 - bh),
                     (x + bx + bw // 2, y + h - 46 - bh)], (38, 62, 96))
    # flag poles
    cv.vline(x + 96, y + 8, 108, GOLD)
    cv.vline(x + w - 96, y + 8, 108, GOLD)
    # China flag (red, yellow stars)
    cv.rect(x + 100, y + 10, 108, 66, (222, 41, 16))
    cv.star(x + 124, y + 32, 12, 5, YELLOW)
    for sx, sy in ((150, 22), (160, 32), (160, 44), (150, 52)):
        cv.star(x + sx, y + sy, 5, 2, YELLOW)
    # North Korea flag (blue/white/red/white/blue + star disc)
    fx = x + w - 208
    cv.rect(fx, y + 10, 108, 66, (36, 68, 160))
    cv.rect(fx, y + 18, 108, 8, WHITE)
    cv.rect(fx, y + 26, 108, 34, (200, 30, 30))
    cv.rect(fx, y + 60, 108, 8, WHITE)
    cv.circle(fx + 54, y + 43, 15, WHITE)
    cv.star(fx + 54, y + 43, 12, 5, RED)
    # "BEIJING" label under the flags, clear of the skyline
    cv.text(x + w // 2, y + h - 34, "BEIJING", 2, GOLD, align='c')


def scene_kyiv(cv, x, y, w, h):
    """Shopping centre hit: broken tower, blast, smoke."""
    cv.rect(x + 18, y + 52, 84, h - 52, (52, 72, 104))
    cv.rect(x + 116, y + 76, 66, h - 76, (44, 62, 92))
    # broken jagged top
    cv.triangle([(x + 18, y + 52), (x + 48, y + 30), (x + 60, y + 52)], (52, 72, 104))
    cv.triangle([(x + 60, y + 52), (x + 82, y + 36), (x + 102, y + 52)], (52, 72, 104))
    for wy in range(y + 62, y + h - 8, 16):
        for wx in (x + 28, x + 52, x + 76):
            cv.rect(wx, wy, 10, 8, YELLOW)
    for wy in range(y + 86, y + h - 8, 16):
        for wx in (x + 126, x + 150):
            cv.rect(wx, wy, 10, 8, SOFT)
    # blast starburst
    cv.star(x + w - 66, y + 44, 40, 16, ORANGE)
    cv.star(x + w - 66, y + 44, 26, 10, YELLOW)
    cv.star(x + w - 66, y + 44, 13, 5, WHITE)
    # smoke, kept inside the scene
    for sx, sy, sr in ((x + w - 108, y + 26, 10), (x + w - 86, y + 16, 12),
                       (x + w - 62, y + 24, 9)):
        cv.circle(sx, sy, sr, (120, 128, 140))


def scene_chip(cv, x, y, w, h):
    """AI chip with pins and circuit traces."""
    cx, cy = x + w // 2, y + h // 2 + 2
    for px in range(cx - 40, cx + 41, 16):
        cv.vline(px, cy - 54, 10, GOLD)
        cv.vline(px, cy + 44, 10, GOLD)
    for py in range(cy - 32, cy + 33, 16):
        cv.hline(cx - 54, py, 10, GOLD)
        cv.hline(cx + 44, py, 10, GOLD)
    cv.rect(cx - 44, cy - 44, 88, 88, (18, 90, 60))
    cv.rect(cx - 34, cy - 34, 68, 68, (24, 120, 78))
    cv.rect(cx - 24, cy - 24, 48, 48, (16, 70, 48))
    cv.text(cx, cy - 8, "AI", 3, WHITE, align='c')
    # circuit traces out to the edges
    cv.hline(x + 6, cy - 52, 34, SKY)
    cv.hline(x + w - 40, cy + 40, 34, SKY)
    cv.vline(x + 22, cy - 52, 22, SKY)
    cv.circle(x + 6, cy - 52, 4, SKY)
    cv.circle(x + w - 6, cy + 40, 4, SKY)


def scene_nobel(cv, x, y, w, h):
    """Gold Nobel medal on a ribbon."""
    cx, cy = x + w // 2, y + h // 2 + 16
    cv.triangle([(cx - 52, y + 6), (cx - 8, y + 6), (cx - 16, cy - 34)], (180, 40, 50))
    cv.triangle([(cx + 52, y + 6), (cx + 8, y + 6), (cx + 16, cy - 34)], (40, 80, 170))
    cv.circle(cx, cy, 46, GOLD)
    cv.ring(cx, cy, 38, 3, (160, 110, 20))
    cv.text(cx, cy - 12, "N", 5, (120, 80, 10), align='c')
    cv.star(cx - 58, cy, 7, 3, GOLD)
    cv.star(cx + 58, cy, 7, 3, GOLD)


def scene_plane(cv, x, y, w, h):
    """Plane flying home over a house and a Venezuelan flag."""
    # sky + sun
    cv.circle(x + w - 34, y + 24, 16, YELLOW)
    # plane (high, clear of the house)
    px, py = x + 30, y + 12
    cv.triangle([(px, py + 8), (px + 150, py + 8), (px + 168, py + 16)], (220, 225, 235))
    cv.triangle([(px + 150, py + 8), (px + 168, py + 16), (px + 150, py + 22)], (220, 225, 235))
    cv.triangle([(px + 70, py + 8), (px + 96, py - 8), (px + 110, py + 8)], (200, 208, 220))
    cv.triangle([(px + 120, py + 8), (px + 140, py - 6), (px + 148, py + 8)], (200, 208, 220))
    for wx in range(px + 30, px + 130, 16):
        cv.rect(wx, py + 11, 8, 5, SKY)
    # motion lines
    for my in (py + 30, py + 38):
        cv.hline(x + 8, my, 60, SOFT)
    # house
    hx, hy = x + 30, y + h - 44
    cv.rect(hx, hy, 84, 52, (150, 90, 50))
    cv.triangle([(hx - 10, hy), (hx + 94, hy), (hx + 42, hy - 30)], RED)
    cv.rect(hx + 34, hy + 24, 18, 28, DARK)
    # Venezuelan flag: yellow/blue/red stripes
    fx, fy = x + w - 96, y + h - 58
    cv.vline(fx, fy, 58, GOLD)
    cv.rect(fx + 2, fy, 58, 16, YELLOW)
    cv.rect(fx + 2, fy + 16, 58, 16, (40, 90, 200))
    cv.rect(fx + 2, fy + 32, 58, 16, RED)


def scene_intercept(cv, x, y, w, h):
    """Missile intercepted over Riyadh: shield arc, burst, falling debris."""
    cx, cy = x + w // 2, y + h - 14
    cv.ring(cx, cy, 92, 4, SKY)
    cv.ring(cx, cy, 76, 3, (140, 200, 240))
    # incoming missile (top left, heading down-right)
    cv.thick_line(x + 26, y + 10, x + 96, y + 52, 5, (220, 225, 235))
    cv.triangle([(x + 96, y + 52), (x + 78, y + 46), (x + 92, y + 68)], RED)
    cv.star(x + 26, y + 10, 12, 5, ORANGE)
    # interceptor (bottom right, heading up-left)
    cv.thick_line(x + w - 30, y + h - 30, x + w - 96, y + 62, 5, WHITE)
    cv.triangle([(x + w - 96, y + 62), (x + w - 78, y + 66), (x + w - 94, y + 80)], SKY)
    # intercept burst
    bx, by = x + w // 2 + 8, y + 58
    cv.star(bx, by, 34, 14, ORANGE)
    cv.star(bx, by, 20, 8, YELLOW)
    cv.star(bx, by, 9, 4, WHITE)
    # debris
    for dx, dy in ((bx - 44, by + 26), (bx + 40, by + 30), (bx + 8, by + 44)):
        cv.circle(dx, dy, 4, (150, 160, 175))


def scene_sun(cv, x, y, w, h):
    """Record El Nino: blazing sun, heat waves, rising thermometer."""
    cx, cy = x + 78, y + h // 2 - 6
    for i in range(12):
        a = i * math.pi / 6
        cv.thick_line(cx + int(44 * math.cos(a)), cy + int(44 * math.sin(a)),
                      cx + int(62 * math.cos(a)), cy + int(62 * math.sin(a)), 4, YELLOW)
    cv.circle(cx, cy, 40, YELLOW)
    cv.circle(cx, cy, 30, ORANGE)
    cv.circle(cx - 10, cy - 8, 5, DARK)
    cv.circle(cx + 10, cy - 8, 5, DARK)
    cv.line(cx - 10, cy + 12, cx + 10, cy + 12, DARK)
    # heat waves
    for wy in (y + 22, y + 52, y + 82):
        cv.wave(x + w - 132, wy, 110, 6, 36, ORANGE, thick=3)
    # thermometer
    tx = x + w - 34
    cv.rect(tx - 8, y + 18, 16, 78, WHITE)
    cv.circle(tx, y + 100, 16, RED)
    cv.rect(tx - 4, y + 52, 8, 46, RED)
    cv.circle(tx, y + 100, 9, (255, 90, 70))


# ---------------------------------------------------------------- layout
STORIES = [
    # (accent, title, (body line 1, body line 2), scene)
    (ORANGE, "KYIV HIT AGAIN",
     ("4 KILLED IN MALL", "24+ IN UKRAINE"), scene_kyiv),
    (GREEN, "SENATE GRILLS NVIDIA CHIEF",
     ("HUANG PRESSED ON", "CHIPS TO CHINA"), scene_chip),
    (GOLD, "NOBEL PANEL CHIEF OUSTED",
     ("TRUMP CHEERS", "1ST IN 125 YEARS"), scene_nobel),
    (SKY, "GONZALEZ COMES HOME",
     ("VENEZUELA LEADER", "BACK FROM EXILE"), scene_plane),
    (RED, "MISSILE AT RIYADH DOWN",
     ("INTERCEPTED", "4 INJURED"), scene_intercept),
    (YELLOW, "STRONGEST EL NINO ON RECORD",
     ("HEAT TO KEEP", "RISING INTO 2027"), scene_sun),
]

STRIP = [
    ("3,000+", "BILLIONAIRES"),
    ("EU: META", "SCAM ADS"),
    ("INDIA PASSES", "WOMEN'S BILL"),
    ("GUKESH DRAWS", "GAME 7"),
    ("QUAKE 5.5", "IN TURKEY"),
    ("UAE QUITS", "SUDAN GROUP"),
]


def draw(cv):
    cv.rect(0, 0, W, H, INK)

    # ---- header ----
    cv.rect(0, 0, W, 104, (16, 32, 56))
    cv.text(W // 2, 16, "4 DECEMBER 2026", 6, GOLD, align='c')
    cv.text(W // 2, 68, "THE WORLD IN ONE DAY", 3, SOFT, align='c')
    cv.rect(0, 104, W, 4, GOLD)

    # ---- lead story: Xi meets Kim ----
    lx, ly, lw, lh = 20, 116, 984, 252
    cv.rect(lx, ly, lw, lh, PANEL)
    cv.rect(lx, ly, lw, 6, GOLD)
    scene_flags(cv, lx + 12, ly + 14, 380, 220)
    tx = lx + 412
    cv.text(tx, ly + 22, "LEAD", 3, GOLD)
    cv.text(tx, ly + 52, "KIM MEETS XI", 5, WHITE)
    cv.text(tx, ly + 96, "IN BEIJING", 5, WHITE)
    cv.para(tx, ly + 148, "KIM JONG UN ENDS HIS FIRST STATE VISIT TO CHINA.",
            3, SOFT, 540)
    cv.text(tx, ly + 214, "BEIJING AND PYONGYANG DEEPEN TIES", 2, GOLD)

    # ---- six story panels, 3 x 2 ----
    pw, ph, gap = 317, 244, 16
    for i, (accent, title, body, scene) in enumerate(STORIES):
        px = 20 + (i % 3) * (pw + gap)
        py = 380 + (i // 3) * (ph + 12)
        cv.rect(px, py, pw, ph, PANEL2 if i % 2 else PANEL)
        cv.rect(px, py, pw, 6, accent)
        scene(cv, px + 8, py + 12, pw - 16, 96)
        ty = py + 116
        n = cv.para(px + 14, ty, title, 3, WHITE, pw - 28, lh=28)
        by = ty + n * 28 + 8
        for j, ln in enumerate(body):
            cv.text(px + 14, by + j * 28, ln, 3, SOFT)

    # ---- bottom strip: six more stories ----
    sx, sy, sw, sh = 20, 892, 984, 120
    cv.rect(sx, sy, sw, sh, (16, 32, 56))
    cv.rect(sx, sy, sw, 4, GOLD)
    cv.text(sx + 12, sy + 14, "ALSO TODAY", 2, GOLD)
    cw = (sw - 5 * 6) // 6
    for i, (l1, l2) in enumerate(STRIP):
        cx = sx + i * (cw + 6)
        cv.text(cx + 8, sy + 48, l1, 2, WHITE)
        cv.text(cx + 8, sy + 68, l2, 2, SOFT)


def chunk(kind, data):
    out = struct.pack(">I", len(data)) + kind + data
    return out + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)


def encode_png(cv):
    raw = bytearray()
    for yy in range(cv.h):
        raw.append(0)  # filter: none
        raw += cv.px[yy * cv.w * 3:(yy + 1) * cv.w * 3]
    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    return png


def main():
    cv = Canvas(W, H, INK)
    draw(cv)
    png = encode_png(cv)
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    with open(path, "wb") as f:
        f.write(png)
    print(f"wrote {path}: {len(png)} bytes, {W}x{H}, "
          f"sha256={hashlib.sha256(png).hexdigest()}")


if __name__ == "__main__":
    main()
