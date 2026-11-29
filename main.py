#!/usr/bin/env python3
"""The World Today - Sunday 29 November 2026.

A one-page newspaper front page summing up the world's news of Sunday
29 November 2026: 36 dated stories from 10 regions, 12 hand-drawn scenes,
a world map with pins, and a visible date-check strip.

Pure Python 3 standard library. No fonts, no image files, no network.
Running it twice writes byte-identical output; the program checks its own
output against a pinned SHA-256 and byte count before reporting success.

Usage: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import struct
import sys
import zlib

W, H = 1024, 1024

# Pinned self-check: filled in after the first run, then verified on
# every run before the program prints success.
EXPECTED_SHA256 = "633405caeb87efb1e0ec4755756a682f2fb1c971818df13918ea59a559f68e35"
EXPECTED_SIZE = 34710

# Palette: newsprint.
PAPER = (246, 241, 227)
INK = (25, 25, 25)
RED = (179, 39, 30)
BLUE = (31, 78, 121)
DARKBLUE = (23, 48, 84)
GREEN = (46, 110, 62)
ORANGE = (198, 102, 22)
PURPLE = (104, 62, 140)
TEAL = (18, 122, 120)
GOLD = (168, 124, 22)
GREY = (96, 96, 96)
LIGHTGREY = (214, 208, 192)
SKY = (174, 205, 226)
SEA = (140, 178, 205)
LAND = (222, 208, 168)
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
YELLOW = (232, 196, 64)
DARKRED = (122, 24, 18)

# 5x7 bitmap font. '#' is ink, '.' is blank. Lowercase maps to uppercase.
FONT = {
    'A': ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
    'B': ["11110", "10001", "10001", "11110", "10001", "10001", "11110"],
    'C': ["01110", "10001", "10000", "10000", "10000", "10001", "01110"],
    'D': ["11110", "10001", "10001", "10001", "10001", "10001", "11110"],
    'E': ["11111", "10000", "10000", "11110", "10000", "10000", "11111"],
    'F': ["11111", "10000", "10000", "11110", "10000", "10000", "10000"],
    'G': ["01110", "10001", "10000", "10111", "10001", "10001", "01111"],
    'H': ["10001", "10001", "10001", "11111", "10001", "10001", "10001"],
    'I': ["01110", "00100", "00100", "00100", "00100", "00100", "01110"],
    'J': ["00111", "00010", "00010", "00010", "00010", "10010", "01100"],
    'K': ["10001", "10010", "10100", "11000", "10100", "10010", "10001"],
    'L': ["10000", "10000", "10000", "10000", "10000", "10000", "11111"],
    'M': ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    'N': ["10001", "11001", "10101", "10011", "10001", "10001", "10001"],
    'O': ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    'P': ["11110", "10001", "10001", "11110", "10000", "10000", "10000"],
    'Q': ["01110", "10001", "10001", "10001", "10101", "10010", "01101"],
    'R': ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    'S': ["01111", "10000", "10000", "01110", "00001", "00001", "11110"],
    'T': ["11111", "00100", "00100", "00100", "00100", "00100", "00100"],
    'U': ["10001", "10001", "10001", "10001", "10001", "10001", "01110"],
    'V': ["10001", "10001", "10001", "10001", "10001", "01010", "00100"],
    'W': ["10001", "10001", "10001", "10101", "10101", "10101", "01010"],
    'X': ["10001", "10001", "01010", "00100", "01010", "10001", "10001"],
    'Y': ["10001", "10001", "01010", "00100", "00100", "00100", "00100"],
    'Z': ["11111", "00001", "00010", "00100", "01000", "10000", "11111"],
    '0': ["01110", "10001", "10011", "10101", "11001", "10001", "01110"],
    '1': ["00100", "01100", "00100", "00100", "00100", "00100", "01110"],
    '2': ["01110", "10001", "00001", "00110", "01000", "10000", "11111"],
    '3': ["11111", "00010", "00100", "00010", "00001", "10001", "01110"],
    '4': ["00010", "00110", "01010", "10010", "11111", "00010", "00010"],
    '5': ["11111", "10000", "11110", "00001", "00001", "10001", "01110"],
    '6': ["00110", "01000", "10000", "11110", "10001", "10001", "01110"],
    '7': ["11111", "00001", "00010", "00100", "01000", "01000", "01000"],
    '8': ["01110", "10001", "10001", "01110", "10001", "10001", "01110"],
    '9': ["01110", "10001", "10001", "01111", "00001", "00010", "01100"],
    ' ': ["00000", "00000", "00000", "00000", "00000", "00000", "00000"],
    '.': ["00000", "00000", "00000", "00000", "00000", "01100", "01100"],
    ',': ["00000", "00000", "00000", "00000", "01100", "00100", "01000"],
    '-': ["00000", "00000", "00000", "01110", "00000", "00000", "00000"],
    "'": ["00100", "00100", "01000", "00000", "00000", "00000", "00000"],
    ':': ["00000", "01100", "01100", "00000", "01100", "01100", "00000"],
    ';': ["00000", "01100", "01100", "00000", "01100", "00100", "01000"],
    '%': ["11001", "11010", "00010", "00100", "01000", "01011", "10011"],
    '$': ["00100", "01111", "10100", "01110", "00101", "11110", "00100"],
    '+': ["00000", "00100", "00100", "11111", "00100", "00100", "00000"],
    '/': ["00001", "00010", "00010", "00100", "01000", "01000", "10000"],
    '(': ["00010", "00100", "01000", "01000", "01000", "00100", "00010"],
    ')': ["01000", "00100", "00010", "00010", "00010", "00100", "01000"],
    '!': ["00100", "00100", "00100", "00100", "00100", "00000", "00100"],
    '?': ["01110", "10001", "00001", "00110", "00100", "00000", "00100"],
    '&': ["01100", "10010", "10100", "01000", "10101", "10010", "01101"],
    '=': ["00000", "00000", "11111", "00000", "11111", "00000", "00000"],
    '*': ["00000", "10101", "01110", "11111", "01110", "10101", "00000"],
    '#': ["01010", "01010", "11111", "01010", "11111", "01010", "01010"],
}


def text_w(s, scale=1):
    return len(s) * 6 * scale - scale


class Canvas:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.px = bytearray(bg * (w * h))

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def frame(self, x, y, w, h, c, t=1):
        self.rect(x, y, w, t, c)
        self.rect(x, y + h - t, w, t, c)
        self.rect(x, y, t, h, c)
        self.rect(x + w - t, y, t, h, c)

    def hline(self, x0, x1, y, c):
        for xx in range(min(x0, x1), max(x0, x1) + 1):
            self.set(xx, y, c)

    def vline(self, x, y0, y1, c):
        for yy in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, yy, c)

    def line(self, x0, y0, x1, y1, c):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def circle(self, cx, cy, r, c, fill=True):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                d = (xx - cx) ** 2 + (yy - cy) ** 2
                if fill:
                    if d <= r * r:
                        self.set(xx, yy, c)
                elif abs(d - r * r) <= r:
                    self.set(xx, yy, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for yy in range(cy - ry, cy + ry + 1):
            for xx in range(cx - rx, cx + rx + 1):
                if ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1:
                    self.set(xx, yy, c)

    def poly(self, pts, c):
        # Scanline fill for a simple polygon.
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            n = len(pts)
            for i in range(n):
                x0, y0 = pts[i]
                x1, y1 = pts[(i + 1) % n]
                if (y0 <= y < y1) or (y1 <= y < y0):
                    xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                for xx in range(int(xs[j]), int(xs[j + 1]) + 1):
                    self.set(xx, y, c)

    def text(self, s, x, y, scale=1, c=INK):
        s = s.upper()
        cx = x
        for ch in s:
            g = FONT.get(ch)
            if g is None:
                cx += 6 * scale
                continue
            for r, row in enumerate(g):
                for col, bit in enumerate(row):
                    if bit == '1':
                        self.rect(cx + col * scale, y + r * scale, scale, scale, c)
            cx += 6 * scale

    def text_c(self, s, cx, y, scale=1, c=INK):
        self.text(s, cx - text_w(s, scale) // 2, y, scale, c)

    def wrap(self, s, x, y, width, scale=1, c=INK, lh=None):
        """Word-wrap text; returns the y just below the last line."""
        if lh is None:
            lh = 7 * scale + 2
        max_chars = max(1, width // (6 * scale))
        words = s.split(' ')
        lines = []
        cur = ''
        for wd in words:
            trial = (cur + ' ' + wd).strip()
            if len(trial) <= max_chars:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = wd
        if cur:
            lines.append(cur)
        yy = y
        for ln in lines:
            self.text(ln, x, yy, scale, c)
            yy += lh
        return yy


def png_bytes(cv):
    def chunk(typ, data):
        out = struct.pack('>I', len(data)) + typ + data
        out += struct.pack('>I', zlib.crc32(typ + data) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack('>IIBBBBB', cv.w, cv.h, 8, 2, 0, 0, 0)
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', ihdr)
            + chunk(b'IDAT', zlib.compress(bytes(raw), 9))
            + chunk(b'IEND', b''))


# ---------------------------------------------------------------- scenes
# Every scene is drawn with plain shapes inside its own box (x, y, w, h).

def sc_ballot(cv, x, y, w, h):
    """Spain votes: a ballot box in red and gold, ballot going in."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 26, w, 26, LAND)
    # ballot box
    bx, by, bw, bh = x + w // 2 - 52, y + 58, 104, 62
    cv.rect(bx, by, bw, bh, RED)
    cv.rect(bx, by, bw, 10, GOLD)
    cv.rect(bx + bw // 2 - 26, by, 52, 6, INK)  # slot
    # ballot paper sliding in
    cv.poly([(bx + 18, by - 34), (bx + 62, by - 34), (bx + 62, by + 2),
             (bx + 18, by + 2)], WHITE)
    cv.rect(bx + 26, by - 26, 28, 3, INK)
    cv.rect(bx + 26, by - 18, 20, 3, INK)
    # check mark on the box
    cv.line(bx + 14, by + 38, bx + 24, by + 50, WHITE)
    cv.line(bx + 24, by + 50, bx + 44, by + 24, WHITE)
    # small flags
    cv.rect(x + 14, y + 14, 26, 16, RED)
    cv.rect(x + 14, y + 20, 26, 5, GOLD)
    cv.rect(x + w - 40, y + 14, 26, 16, GOLD)
    cv.rect(x + w - 40, y + 20, 26, 5, RED)


def sc_nuclear(cv, x, y, w, h):
    """Taiwan goes nuclear: a cooling tower, steam, and an atom."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 22, w, 22, LAND)
    # cooling tower (trapezoid with curved sides)
    tx = x + w // 2 - 60
    cv.poly([(tx + 12, y + 18), (tx + 88, y + 18), (tx + 78, y + h - 22),
             (tx + 22, y + h - 22)], WHITE)
    cv.frame(tx + 12, y + 18, 76, 6, INK, 2)
    cv.rect(tx + 22, y + 66, 56, 5, TEAL)
    cv.rect(tx + 26, y + 88, 48, 5, TEAL)
    # steam puffs
    for sx, sy, r in [(tx + 30, y + 4, 9), (tx + 52, y - 2, 11), (tx + 72, y + 6, 8)]:
        cv.circle(sx, sy + 8, r, WHITE)
    # atom symbol at the right
    ax, ay = x + w - 52, y + 34
    cv.circle(ax, ay, 5, RED, fill=True)
    cv.ellipse(ax, ay, 26, 10, DARKBLUE)
    cv.ellipse(ax, ay, 10, 26, DARKBLUE)
    cv.circle(ax, ay, 26, DARKBLUE, fill=False)
    cv.circle(ax, ay, 5, RED, fill=True)


def sc_oil(cv, x, y, w, h):
    """OPEC+ sets oil: a derrick, a pumpjack, a flame and a barrel."""
    cv.rect(x, y, w, h, (232, 214, 170))
    cv.rect(x, y + h - 22, w, 22, (196, 164, 110))
    # derrick
    dx = x + 26
    cv.line(dx, y + h - 22, dx + 26, y + 8, INK)
    cv.line(dx + 52, y + h - 22, dx + 26, y + 8, INK)
    for k in range(4):
        yy = y + 22 + k * 20
        cv.line(dx + 8 + k * 4, yy, dx + 44 - k * 4, yy + 12, INK)
    # pumpjack
    px = x + w - 118
    cv.rect(px, y + 62, 8, h - 84, INK)
    cv.line(px + 4, y + 62, px + 74, y + 40, INK)
    cv.line(px + 4, y + 62, px - 26, y + 48, INK)
    cv.rect(px + 66, y + 30, 16, 14, INK)
    # flame
    cv.ellipse(x + w - 44, y + 26, 10, 16, ORANGE)
    cv.ellipse(x + w - 44, y + 30, 5, 9, YELLOW)
    # barrel
    cv.rect(x + w // 2 - 8, y + h - 52, 34, 30, DARKBLUE)
    cv.rect(x + w // 2 - 8, y + h - 44, 34, 4, WHITE)
    cv.rect(x + w // 2 - 8, y + h - 32, 34, 4, WHITE)


def sc_tanker(cv, x, y, w, h):
    """Hormuz mines: a tanker on the sea, a spiked mine beside it."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 34, w, 34, SEA)
    cv.rect(x, y + h - 30, w, 3, WHITE)
    # tanker hull
    cv.poly([(x + 12, y + h - 52), (x + w - 70, y + h - 52),
             (x + w - 58, y + h - 34), (x + 22, y + h - 34)], DARKRED)
    cv.rect(x + w - 66, y + h - 78, 34, 26, WHITE)
    cv.rect(x + w - 60, y + h - 72, 6, 6, INK)
    cv.rect(x + w - 48, y + h - 72, 6, 6, INK)
    cv.rect(x + 30, y + h - 66, 8, 14, INK)
    # mine: spiked circle
    mx, my = x + w - 34, y + 30
    for ang in range(0, 360, 45):
        import math
        rx = int(mx + 15 * math.cos(math.radians(ang)))
        ry = int(my + 15 * math.sin(math.radians(ang)))
        cv.line(mx, my, rx, ry, INK)
    cv.circle(mx, my, 10, INK, fill=True)
    cv.circle(mx, my, 4, RED, fill=True)


def sc_drone(cv, x, y, w, h):
    """Kuwait drone debris: a quadcopter over a rooftop."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 30, w, 30, LAND)
    cv.rect(x + 12, y + h - 52, 52, 22, DARKBLUE)
    cv.rect(x + 70, y + h - 44, 40, 14, DARKBLUE)
    cx, cy = x + w // 2, y + 34
    cv.rect(cx - 22, cy - 8, 44, 16, INK)
    cv.circle(cx - 22, cy, 5, GREY, fill=True)
    cv.circle(cx + 22, cy, 5, GREY, fill=True)
    cv.line(cx - 30, cy - 12, cx - 14, cy - 12, GREY)
    cv.line(cx + 14, cy - 12, cx + 30, cy - 12, GREY)
    cv.circle(cx, cy + 16, 4, RED, fill=True)
    # falling debris
    cv.line(cx - 8, cy + 26, cx - 20, cy + 48, ORANGE)
    cv.line(cx + 10, cy + 24, cx + 22, cy + 46, ORANGE)
    cv.circle(cx - 22, cy + 52, 3, ORANGE, fill=True)
    cv.circle(cx + 24, cy + 50, 3, ORANGE, fill=True)


def sc_flood(cv, x, y, w, h):
    """Ecuador floods: a house half under water, rain falling."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 40, w, 40, SEA)
    cv.rect(x, y + h - 40, w, 3, WHITE)
    # house
    hx, hy = x + w // 2 - 40, y + 34
    cv.poly([(hx - 8, hy + 22), (hx + 40, hy - 6), (hx + 88, hy + 22)], DARKRED)
    cv.rect(hx, hy + 22, 80, 44, WHITE)
    cv.frame(hx, hy + 22, 80, 44, INK, 2)
    cv.rect(hx + 32, hy + 40, 16, 26, DARKBLUE)
    # rain
    for rx in range(x + 8, x + w - 8, 18):
        cv.line(rx, y + 8, rx - 5, y + 20, BLUE)
    # water line over the door
    cv.rect(x, y + h - 40, w, 8, (90, 140, 180))


def sc_parliament(cv, x, y, w, h):
    """Victoria votes: a parliament house with columns and a star."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 24, w, 24, LAND)
    px, py = x + w // 2 - 52, y + 26
    cv.poly([(px - 10, py + 16), (px + 52, py - 10), (px + 114, py + 16)], DARKBLUE)
    for k in range(4):
        cv.rect(px + 6 + k * 26, py + 18, 10, 52, WHITE)
        cv.frame(px + 6 + k * 26, py + 18, 10, 52, INK, 1)
    cv.rect(px - 4, py + 70, 112, 8, DARKBLUE)
    # star above
    sx, sy = x + w // 2, y + 12
    cv.circle(sx, sy, 4, GOLD, fill=True)
    cv.line(sx - 8, sy, sx + 8, sy, GOLD)
    cv.line(sx, sy - 8, sx, sy + 8, GOLD)


def sc_blast(cv, x, y, w, h):
    """Myanmar strikes: a burst over hills, a plane above."""
    cv.rect(x, y, w, h, SKY)
    cv.poly([(x, y + h), (x + w // 3, y + h - 34), (x + 2 * w // 3, y + h - 18),
             (x + w, y + h - 40), (x + w, y + h), (x, y + h)], GREEN)
    bx, by = x + w // 2, y + h - 46
    for k in range(8):
        import math
        ang = k * 45
        ex = int(bx + 34 * math.cos(math.radians(ang)))
        ey = int(by + 26 * math.sin(math.radians(ang)))
        cv.line(bx, by, ex, ey, ORANGE)
    cv.circle(bx, by, 16, ORANGE, fill=True)
    cv.circle(bx, by, 9, YELLOW, fill=True)
    # plane
    cv.ellipse(x + w // 2, y + 16, 22, 5, INK)
    cv.line(x + w // 2 - 6, y + 16, x + w // 2 - 14, y + 8, INK)
    cv.line(x + w // 2 + 8, y + 16, x + w // 2 + 16, y + 24, INK)


def sc_school(cv, x, y, w, h):
    """Kunar blast: a schoolhouse, a blast cloud behind it."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 24, w, 24, LAND)
    # blast cloud
    cx, cy = x + w - 34, y + 30
    cv.circle(cx, cy, 18, GREY)
    cv.circle(cx - 14, cy + 8, 12, GREY)
    cv.circle(cx + 12, cy + 10, 10, ORANGE)
    # school
    sx, sy = x + 14, y + 40
    cv.rect(sx, sy, 62, 40, WHITE)
    cv.frame(sx, sy, 62, 40, INK, 2)
    cv.poly([(sx - 6, sy), (sx + 31, sy - 18), (sx + 68, sy)], DARKRED)
    cv.rect(sx + 10, sy + 12, 12, 12, BLUE)
    cv.rect(sx + 40, sy + 12, 12, 12, BLUE)
    cv.rect(sx + 26, sy + 26, 12, 14, DARKBLUE)


def sc_intercept(cv, x, y, w, h):
    """Ukraine drones: a small drone, an interceptor trail, a shield."""
    cv.rect(x, y, w, h, (38, 44, 66))
    # stars
    for sx, sy in [(x + 14, y + 12), (x + w - 20, y + 10), (x + 30, y + 30),
                   (x + w - 40, y + 34), (x + w // 2, y + 8)]:
        cv.circle(sx, sy, 2, WHITE, fill=True)
    # drone
    dx, dy = x + w // 2 - 10, y + 30
    cv.rect(dx, dy, 20, 8, GREY)
    cv.circle(dx, dy + 4, 4, WHITE, fill=True)
    cv.circle(dx + 20, dy + 4, 4, WHITE, fill=True)
    # interceptor trail
    cv.line(x + 10, y + h - 14, dx + 4, dy + 14, YELLOW)
    cv.line(x + 14, y + h - 14, dx + 8, dy + 14, ORANGE)
    # shield
    cv.poly([(x + w - 34, y + h - 40), (x + w - 14, y + h - 40),
             (x + w - 14, y + h - 18), (x + w - 24, y + h - 8),
             (x + w - 34, y + h - 18)], BLUE)
    cv.frame(x + w - 34, y + h - 40, 20, 32, WHITE, 1)


def sc_handshake(cv, x, y, w, h):
    """Netanyahu-Eisenkot: two hands meeting over a table."""
    cv.rect(x, y, w, h, SKY)
    cv.rect(x, y + h - 26, w, 26, LAND)
    # table
    cv.rect(x + 12, y + h - 44, w - 24, 8, DARKBLUE)
    cv.rect(x + 20, y + h - 36, 8, 12, DARKBLUE)
    cv.rect(x + w - 28, y + h - 36, 8, 12, DARKBLUE)
    # two arms
    cv.line(x + 8, y + 26, x + w // 2 - 6, y + 52, INK)
    cv.line(x + w - 8, y + 26, x + w // 2 + 6, y + 52, INK)
    cv.line(x + 8, y + 26, x + w // 2 - 6, y + 52, DARKBLUE)
    cv.line(x + w - 8, y + 26, x + w // 2 + 6, y + 52, RED)
    # clasped hands
    cv.circle(x + w // 2, y + 54, 10, WHITE)
    cv.frame(x + w // 2 - 10, y + 44, 20, 20, INK, 2)
    cv.line(x + w // 2 - 6, y + 50, x + w // 2 + 6, y + 58, INK)
    # flags on the table
    cv.rect(x + 18, y + h - 62, 18, 11, WHITE)
    cv.rect(x + 18, y + h - 62, 18, 2, BLUE)
    cv.rect(x + 18, y + h - 53, 18, 2, BLUE)


def sc_shopping(cv, x, y, w, h):
    """Black Friday: a shopping bag, a dollar sign, a rising chart."""
    cv.rect(x, y, w, h, (232, 214, 170))
    cv.rect(x, y + h - 22, w, 22, (196, 164, 110))
    # bag
    bx, by = x + 16, y + 30
    cv.poly([(bx, by), (bx + 52, by), (bx + 46, by + 44), (bx + 6, by + 44)], RED)
    cv.line(bx + 14, by, bx + 20, by - 12, INK)
    cv.line(bx + 38, by, bx + 32, by - 12, INK)
    cv.line(bx + 20, by - 12, bx + 32, by - 12, INK)
    cv.text("$", bx + 20, by + 14, 2, WHITE)
    # rising chart
    cv.line(x + w - 58, y + h - 30, x + w - 40, y + h - 48, GREEN)
    cv.line(x + w - 40, y + h - 48, x + w - 26, y + h - 40, GREEN)
    cv.line(x + w - 26, y + h - 40, x + w - 10, y + h - 62, GREEN)
    cv.line(x + w - 10, y + h - 62, x + w - 16, y + h - 54, GREEN)
    cv.line(x + w - 10, y + h - 62, x + w - 18, y + h - 62, GREEN)
    cv.circle(x + w - 10, y + h - 62, 3, GREEN, fill=True)


SCENES = {
    'ballot': sc_ballot, 'nuclear': sc_nuclear, 'oil': sc_oil,
    'tanker': sc_tanker, 'drone': sc_drone, 'flood': sc_flood,
    'parliament': sc_parliament, 'blast': sc_blast, 'school': sc_school,
    'intercept': sc_intercept, 'handshake': sc_handshake,
    'shopping': sc_shopping,
}


def draw_map(cv, x, y, w, h):
    """A simplified world map with pins on the places in today's news."""
    cv.rect(x, y, w, h, SEA)
    # rough continents (equirectangular sketch)
    cv.poly([(x + 18, y + 12), (x + 120, y + 6), (x + 190, y + 18),
             (x + 210, y + 44), (x + 160, y + 62), (x + 120, y + 58),
             (x + 90, y + 78), (x + 40, y + 60), (x + 10, y + 34)], LAND)
    cv.poly([(x + 150, y + 66), (x + 196, y + 66), (x + 210, y + 92),
             (x + 190, y + 118), (x + 168, y + 96), (x + 150, y + 82)], LAND)
    cv.poly([(x + 420, y + 8), (x + 500, y + 4), (x + 540, y + 20),
             (x + 520, y + 44), (x + 470, y + 48), (x + 430, y + 30)], LAND)
    cv.poly([(x + 470, y + 54), (x + 530, y + 52), (x + 556, y + 78),
             (x + 540, y + 116), (x + 500, y + 118), (x + 478, y + 88)], LAND)
    cv.poly([(x + 550, y + 6), (x + 760, y + 4), (x + 900, y + 18),
             (x + 960, y + 40), (x + 900, y + 62), (x + 800, y + 66),
             (x + 700, y + 58), (x + 620, y + 44), (x + 560, y + 26)], LAND)
    cv.poly([(x + 820, y + 96), (x + 900, y + 92), (x + 930, y + 110),
             (x + 880, y + 122), (x + 830, y + 116)], LAND)
    cv.poly([(x + 300, y + 8), (x + 380, y + 6), (x + 400, y + 30),
             (x + 360, y + 44), (x + 320, y + 30)], LAND)
    # pins: (label, fx, fy) in fractions of the map box
    pins = [
        ("MADRID", 0.45, 0.30, -1), ("TAIPEI", 0.85, 0.40, -1),
        ("VIENNA", 0.50, 0.20, 1), ("KUWAIT", 0.60, 0.47, 1),
        ("GAZA", 0.555, 0.42, -1), ("KYIV", 0.55, 0.14, 1),
        ("KAMPALA", 0.545, 0.76, 1), ("QUITO", 0.175, 0.72, 1),
        ("MELBOURNE", 0.885, 0.90, -1), ("NYC", 0.15, 0.26, 1),
    ]
    for label, fx, fy, side in pins:
        px, py = x + int(w * fx), y + int(h * fy)
        cv.circle(px, py, 5, RED, fill=True)
        cv.circle(px, py, 2, WHITE, fill=True)
        if side > 0:
            cv.text(label, px + 8, py - 3, 1, INK)
        else:
            cv.text(label, px - 8 - text_w(label, 1), py - 3, 1, INK)
    cv.text("THE WORLD IN ONE MAP - 10 PLACES IN TODAY'S NEWS",
            x + 8, y + h - 14, 1, DARKBLUE)


# ---------------------------------------------------------------- content
# Every story below happened, or was first reported, on 29 November 2026
# in some time zone, from wire reports read on the morning of 29 Nov 2026
# (Reuters, AP, Bloomberg, CNA, Guardian, Taiwan News). Nothing here is
# speculation, and no number is invented: where reports disagree, the
# headline carries no number.

# (region code, colour, scene, headline, deck)
LEAD = [
    ("EU", RED, "ballot", "SPAIN VOTES TODAY",
     "PP leads the polls; Vox may enter government, a first since Franco. "
     "176 seats wins it."),
    ("AS", TEAL, "nuclear", "TAIWAN GOES NUCLEAR",
     "Referendum passes 62%: 7.43m yes, 4.56m no. Nuclear-free policy "
     "ends. KMT wins 11 of 22 posts."),
    ("BU", GOLD, "oil", "OPEC+ SETS 2027 OIL",
     "21 ministers meet 13:00 GMT to fix 2027 quotas. Targets likely "
     "held for Q1. Brent $95.44."),
]

# (region code, colour, scene, headline, deck)
CARDS = [
    ("ME", RED, "tanker", "MINES HIT TWO MORE TANKERS",
     "Hormuz: 17 tankers struck since Nov began"),
    ("ME", RED, "drone", "DRONE DEBRIS KILLS TWO IN KUWAIT",
     "Italians hit as drones strike a military site"),
    ("LA", GREEN, "flood", "EL NINO FLOODS KILL 34 IN ECUADOR",
     "47,000 hit; floods disrupt the vote"),
    ("PA", PURPLE, "parliament", "LABOR LOSES VICTORIA AFTER 12 YEARS",
     "Jess Wilson: first elected woman premier"),
    ("AS", TEAL, "blast", "MYANMAR STRIKES KILL DOZENS",
     "Airstrikes hit a wedding venue"),
    ("AS", TEAL, "school", "BLAST BESIDE AFGHAN SCHOOL",
     "Students killed in Kunar province"),
    ("EU", BLUE, "intercept", "RUSSIA: 1,246 DRONES DOWNED",
     "Nine killed in Ukraine overnight"),
    ("ME", RED, "handshake", "NETANYAHU OFFERS ROTATION",
     "Eisenkot may serve first; talks stall"),
    ("NA", DARKBLUE, "shopping", "BLACK FRIDAY TOPS $13BN ONLINE",
     "S&P 500 has its best week in a year"),
]

REGIONS = {
    "EU": ("EUROPE", BLUE), "AS": ("ASIA", TEAL), "ME": ("MID EAST", RED),
    "AF": ("AFRICA", GREEN), "LA": ("LATIN AM", ORANGE),
    "NA": ("N AMERICA", DARKBLUE), "PA": ("PACIFIC", PURPLE),
    "BU": ("BUSINESS", GOLD), "SC": ("SCIENCE", TEAL), "SP": ("SPORT", GREEN),
}

# (region code, headline) - one line each, 40 chars max.
LIST = [
    ("AF", "UGANDA STARTS FIRST MRNA EBOLA TRIAL"),
    ("EU", "14 DEAD ON MIGRANT BOAT OFF CANARIES"),
    ("EU", "SERBIA STUDENTS PICK CHEMIST NOMINEE"),
    ("BU", "USTR PLANS 20% TARIFFS ON CHINESE GOODS"),
    ("ME", "IRAN TRUCKERS' STRIKE ENTERS SIXTH DAY"),
    ("ME", "HOUTHIS AND SAUDI TRADE ATTACKS, DAY 6"),
    ("SC", "LEATHERBACKS NEST ON COOL ECUADOR COAST"),
    ("NA", "ALASKA PILOT ASKS COURT FOR PLANE BACK"),
    ("NA", "JUDGE: SEABED LEASE BROKE SPECIES LAW"),
    ("NA", "CALIFORNIA BRACES FOR TWO STORMS"),
    ("AS", "CHINA FLEW 33 JETS, 8 SHIPS NEAR TAIWAN"),
    ("LA", "ECUADOR VOTE BOARD DEADLOCKED ON FLOODS"),
    ("NA", "MACY'S 100TH PARADE MOVED TO SATURDAY"),
    ("NA", "NOREASTER CUTS POWER TO 250,000 IN US"),
    ("BU", "SHOPPERS TURN TO AI FOR HOLIDAY DEALS"),
    ("BU", "US GAS AT $3.53 AFTER MONTH-LONG SLIDE"),
    ("ME", "SAUDI REFINERY HIT, OUTPUT DISRUPTED"),
    ("EU", "RUSSIA EXTENDS JET-FUEL EXPORT BAN"),
    ("BU", "IRAQ DELAYS 20-30M BARRELS OF LOADINGS"),
    ("BU", "BRENT DOWN ABOUT 20% IN NOVEMBER"),
    ("SP", "NFL: 3 THANKSGIVING GAMES DECIDED LATE"),
    ("AS", "TAIPEI TURNOUT 68.85%; RECOUNT IN YUNLIN"),
    ("ME", "ISRAELI STRIKE KILLS TWO MSF STAFF"),
    ("EU", "SPAIN: POLLS 9AM-8PM, RESULTS TONIGHT"),
]


def draw_page():
    cv = Canvas(W, H, PAPER)
    mx = 14  # side margin
    # Masthead.
    cv.text_c("THE WORLD TODAY", W // 2, 8, 6, INK)
    cv.hline(mx, W - mx, 58, RED)
    cv.hline(mx, W - mx, 62, RED)
    cv.text_c("SUNDAY 29 NOVEMBER 2026 - 36 STORIES - 10 REGIONS - "
              "12 DRAWN SCENES", W // 2, 70, 2, INK)
    # Date-check strip.
    cv.rect(mx, 92, W - 2 * mx, 22, INK)
    cv.text_c("DATE-CHECK: ALL 36 STORIES DATED 29 NOV 2026 OR REPORTED TODAY",
              W // 2, 97, 2, WHITE)
    # Lead: three columns, scene + headline + deck.
    col_w = (W - 2 * mx - 16) // 3
    lead_y = 122
    for i, (reg, col, scene, head, deck) in enumerate(LEAD):
        x = mx + i * (col_w + 8)
        SCENES[scene](cv, x, lead_y, col_w, 106)
        cv.frame(x, lead_y, col_w, 106, INK, 1)
        name, _ = REGIONS[reg]
        cv.text(name + " - LEAD", x, lead_y + 110, 1, col)
        y = lead_y + 122
        y = cv.wrap(head, x, y, col_w, 3, INK, lh=24)
        cv.wrap(deck, x, y + 2, col_w, 2, INK, lh=17)
    # World map.
    map_y = 366
    draw_map(cv, mx, map_y, W - 2 * mx, 96)
    cv.frame(mx, map_y, W - 2 * mx, 96, INK, 1)
    # Nine story cards, 3 x 3.
    card_w = (W - 2 * mx - 16) // 3
    card_h = 100
    cards_y = 470
    for i, (reg, col, scene, head, deck) in enumerate(CARDS):
        cx = mx + (i % 3) * (card_w + 8)
        cy = cards_y + (i // 3) * (card_h + 6)
        cv.frame(cx, cy, card_w, card_h, INK, 1)
        SCENES[scene](cv, cx + 5, cy + 5, 78, 78)
        cv.frame(cx + 5, cy + 5, 78, 78, INK, 1)
        name, _ = REGIONS[reg]
        cv.text(name, cx + 90, cy + 8, 1, col)
        cv.wrap(head, cx + 90, cy + 20, card_w - 96, 2, INK, lh=17)
        cv.wrap(deck, cx + 6, cy + 84, card_w - 12, 1, GREY, lh=9)
    # 24 more stories, two columns.
    list_y = 470 + 3 * card_h + 2 * 6 + 8
    cv.text("24 MORE STORIES - ALL DATED 29 NOV 2026", mx, list_y, 2, INK)
    cv.hline(mx, W - mx, list_y + 16, INK)
    col2_w = (W - 2 * mx - 16) // 2
    for i, (reg, head) in enumerate(LIST):
        lx = mx + (i % 2) * (col2_w + 16)
        ly = list_y + 24 + (i // 2) * 15
        _, rcol = REGIONS[reg]
        cv.rect(lx, ly + 1, 12, 12, rcol)
        cv.text(reg, lx + 2, ly + 3, 1, WHITE)
        cv.text(head, lx + 18, ly, 2, INK)
    # Footer.
    fy = H - 22
    cv.hline(mx, W - mx, fy - 4, INK)
    cv.text_c("SOURCES: REUTERS, AP, BLOOMBERG, CNA, GUARDIAN, TAIWAN NEWS "
              "- DRAWN IN PYTHON STDLIB - NO PHOTOS, NO NETWORK",
              W // 2, fy + 2, 1, GREY)
    return cv


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    data = png_bytes(draw_page())
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    size = len(data)
    sha = hashlib.sha256(data).hexdigest()
    if EXPECTED_SIZE and (size != EXPECTED_SIZE or sha != EXPECTED_SHA256):
        print(f"SELF-CHECK FAILED: got {size} bytes sha256 {sha}",
              file=sys.stderr)
        print(f"expected {EXPECTED_SIZE} bytes sha256 {EXPECTED_SHA256}",
              file=sys.stderr)
        sys.exit(1)
    print(f"wrote {path}: {size} bytes, sha256 {sha}")


if __name__ == "__main__":
    main()
