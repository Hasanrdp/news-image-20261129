#!/usr/bin/env python3
"""The World Today, second edition -- Sunday 29 November 2026.

A broadsheet front page summing up the world's news of Sunday
29 November 2026: 48 dated stories from 13 regions, three big leads
with their own drawn scenes, a strip of 14 small drawn scenes, and a
world map with pins on the places in the news.

Every fact in the page was reported on 29 November 2026 (in some time
zone) by a wire service or a national broadcaster: Spain's right-wing
election win, Taiwan's nuclear referendum, a 7.4 quake off Alaska, two
more tankers mined in the Strait of Hormuz, and 44 more.

Pure Python 3 standard library. No fonts on disk, no image files, no
network. The program draws the whole page from code -- a 5x7 bitmap
font stored as bit masks, a small vector canvas, and a hand-rolled PNG
encoder -- then writes one PNG. Running it twice writes byte-identical
output; the program checks its own output against a pinned SHA-256 and
byte count before it reports success.

Usage: mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import hashlib
import os
import struct
import sys
import zlib

PAGE_W = 1024
PAGE_H = 1024

# Pinned self-check: filled in after the first run, then verified on
# every run before the program prints success.
PIN_SHA = "f3484890a9ef9257d91636cdd05b8b9549d9ec176771ea318c49abc4af5318b3"
PIN_BYTES = 46783

# Newsprint palette.
PAPER = (248, 243, 230)
INK = (24, 24, 24)
CRIMSON = (178, 38, 28)
NAVY = (30, 76, 120)
MIDNIGHT = (22, 46, 82)
LEAF = (45, 108, 60)
RUST = (196, 100, 20)
GRAPE = (102, 60, 138)
LAGOON = (16, 120, 118)
OCHRE = (166, 122, 20)
STONE = (94, 94, 94)
RULE = (212, 206, 190)
OCEAN = (138, 176, 204)
SHORE = (172, 204, 226)
GROUND = (220, 206, 166)
SNOW = (255, 255, 255)
COAL = (0, 0, 0)
AMBER = (230, 194, 62)
WINE = (120, 22, 16)

# 5x7 bitmap font, one row per integer: bit 4 is the leftmost pixel,
# bit 0 the rightmost. Lowercase letters fall back to uppercase.
GLYPHS = {
    'A': [0x0E, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'B': [0x1E, 0x11, 0x11, 0x1E, 0x11, 0x11, 0x1E],
    'C': [0x0E, 0x11, 0x10, 0x10, 0x10, 0x11, 0x0E],
    'D': [0x1E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x1E],
    'E': [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x1F],
    'F': [0x1F, 0x10, 0x10, 0x1E, 0x10, 0x10, 0x10],
    'G': [0x0E, 0x11, 0x10, 0x17, 0x11, 0x11, 0x0F],
    'H': [0x11, 0x11, 0x11, 0x1F, 0x11, 0x11, 0x11],
    'I': [0x0E, 0x04, 0x04, 0x04, 0x04, 0x04, 0x0E],
    'J': [0x07, 0x02, 0x02, 0x02, 0x02, 0x12, 0x0C],
    'K': [0x11, 0x12, 0x14, 0x18, 0x14, 0x12, 0x11],
    'L': [0x10, 0x10, 0x10, 0x10, 0x10, 0x10, 0x1F],
    'M': [0x11, 0x1B, 0x15, 0x15, 0x11, 0x11, 0x11],
    'N': [0x11, 0x19, 0x15, 0x13, 0x11, 0x11, 0x11],
    'O': [0x0E, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    'P': [0x1E, 0x11, 0x11, 0x1E, 0x10, 0x10, 0x10],
    'Q': [0x0E, 0x11, 0x11, 0x11, 0x15, 0x12, 0x0D],
    'R': [0x1E, 0x11, 0x11, 0x1E, 0x14, 0x12, 0x11],
    'S': [0x0F, 0x10, 0x10, 0x0E, 0x01, 0x01, 0x1E],
    'T': [0x1F, 0x04, 0x04, 0x04, 0x04, 0x04, 0x04],
    'U': [0x11, 0x11, 0x11, 0x11, 0x11, 0x11, 0x0E],
    'V': [0x11, 0x11, 0x11, 0x11, 0x11, 0x0A, 0x04],
    'W': [0x11, 0x11, 0x11, 0x15, 0x15, 0x15, 0x0A],
    'X': [0x11, 0x11, 0x0A, 0x04, 0x0A, 0x11, 0x11],
    'Y': [0x11, 0x11, 0x0A, 0x04, 0x04, 0x04, 0x04],
    'Z': [0x1F, 0x01, 0x02, 0x04, 0x08, 0x10, 0x1F],
    '0': [0x0E, 0x11, 0x13, 0x15, 0x19, 0x11, 0x0E],
    '1': [0x04, 0x0C, 0x04, 0x04, 0x04, 0x04, 0x0E],
    '2': [0x0E, 0x11, 0x01, 0x06, 0x08, 0x10, 0x1F],
    '3': [0x1F, 0x02, 0x04, 0x02, 0x01, 0x11, 0x0E],
    '4': [0x02, 0x06, 0x0A, 0x12, 0x1F, 0x02, 0x02],
    '5': [0x1F, 0x10, 0x1E, 0x01, 0x01, 0x11, 0x0E],
    '6': [0x06, 0x08, 0x10, 0x1E, 0x11, 0x11, 0x0E],
    '7': [0x1F, 0x01, 0x02, 0x04, 0x08, 0x08, 0x08],
    '8': [0x0E, 0x11, 0x11, 0x0E, 0x11, 0x11, 0x0E],
    '9': [0x0E, 0x11, 0x11, 0x0F, 0x01, 0x02, 0x0C],
    ' ': [0x00, 0x00, 0x00, 0x00, 0x00, 0x00, 0x00],
    '.': [0x00, 0x00, 0x00, 0x00, 0x00, 0x0C, 0x0C],
    ',': [0x00, 0x00, 0x00, 0x00, 0x0C, 0x04, 0x08],
    '-': [0x00, 0x00, 0x00, 0x0E, 0x00, 0x00, 0x00],
    "'": [0x04, 0x04, 0x08, 0x00, 0x00, 0x00, 0x00],
    ':': [0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x0C, 0x00],
    ';': [0x00, 0x0C, 0x0C, 0x00, 0x0C, 0x04, 0x08],
    '%': [0x19, 0x1A, 0x02, 0x04, 0x08, 0x0B, 0x13],
    '$': [0x04, 0x0F, 0x14, 0x0E, 0x05, 0x1E, 0x04],
    '+': [0x00, 0x04, 0x04, 0x1F, 0x04, 0x04, 0x00],
    '/': [0x01, 0x02, 0x02, 0x04, 0x08, 0x08, 0x10],
    '(': [0x02, 0x04, 0x08, 0x08, 0x08, 0x04, 0x02],
    ')': [0x08, 0x04, 0x02, 0x02, 0x02, 0x04, 0x08],
    '!': [0x04, 0x04, 0x04, 0x04, 0x04, 0x00, 0x04],
    '?': [0x0E, 0x11, 0x01, 0x06, 0x04, 0x00, 0x04],
    '&': [0x0C, 0x12, 0x14, 0x08, 0x15, 0x12, 0x0D],
    '=': [0x00, 0x00, 0x1F, 0x00, 0x1F, 0x00, 0x00],
    '*': [0x00, 0x15, 0x0E, 0x1F, 0x0E, 0x15, 0x00],
    '#': [0x0A, 0x0A, 0x1F, 0x0A, 0x1F, 0x0A, 0x0A],
}


def glyph_rows(ch):
    """Bitmap rows for one character; unknown characters are blank."""
    return GLYPHS.get(ch.upper(), GLYPHS[' '] if ch == ' ' else [0] * 7)


def text_width(s, scale=1):
    return len(s) * 6 * scale - scale


class Sheet:
    """A flat RGB canvas with a few vector helpers."""

    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(bg * (w * h))

    def put(self, x, y, rgb):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i:i + 3] = bytes(rgb)

    def fill(self, x, y, w, h, rgb):
        x0, y0 = max(0, x), max(0, y)
        x1, y1 = min(self.w, x + w), min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            self.buf[base:(base + (x1 - x0) * 3)] = bytes(rgb) * (x1 - x0)

    def hline(self, x, y, w, rgb, thick=1):
        self.fill(x, y, w, thick, rgb)

    def vline(self, x, y, h, rgb, thick=1):
        self.fill(x, y, thick, h, rgb)

    def seg(self, x0, y0, x1, y1, rgb):
        """Bresenham line segment."""
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, rgb)
            if x0 == x1 and y0 == y1:
                return
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def disc(self, cx, cy, r, rgb):
        for yy in range(cy - r, cy + r + 1):
            for xx in range(cx - r, cx + r + 1):
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                    self.put(xx, yy, rgb)

    def ring(self, cx, cy, r, rgb):
        for a in range(360):
            import math
            x = cx + int(r * math.cos(math.radians(a)))
            y = cy + int(r * math.sin(math.radians(a)))
            self.put(x, y, rgb)

    def glyph(self, x, y, ch, scale, rgb):
        rows = glyph_rows(ch)
        for r, bits in enumerate(rows):
            for c in range(5):
                if bits & (1 << (4 - c)):
                    self.fill(x + c * scale, y + r * scale, scale, scale, rgb)

    def text(self, x, y, s, scale=1, rgb=INK):
        cx = x
        for ch in s:
            self.glyph(cx, y, ch, scale, rgb)
            cx += 6 * scale
        return cx - x

    def text_c(self, cx, y, s, scale=1, rgb=INK):
        self.text(cx - text_width(s, scale) // 2, y, s, scale, rgb)

    def wrap(self, s, maxch):
        """Greedy word wrap to at most maxch characters a line."""
        lines, cur = [], ""
        for word in s.split(" "):
            trial = word if not cur else cur + " " + word
            if len(trial) <= maxch:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = word
        if cur:
            lines.append(cur)
        return lines

    def para(self, x, y, s, maxch, scale=1, rgb=INK, gap=1):
        lines = self.wrap(s, maxch)
        for i, ln in enumerate(lines):
            self.text(x, y + i * (7 * scale + gap), ln, scale, rgb)
        return len(lines) * (7 * scale + gap) - gap


def chunk(tag, payload):
    return struct.pack(">I", len(payload)) + tag + payload + struct.pack(
        ">I", zlib.crc32(tag + payload) & 0xFFFFFFFF)


def encode_png(sheet):
    raw = bytearray()
    for yy in range(sheet.h):
        raw.append(0)
        raw.extend(sheet.buf[yy * sheet.w * 3:(yy + 1) * sheet.w * 3])
    ihdr = struct.pack(">IIBBBBB", sheet.w, sheet.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n"
            + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


# ---------------------------------------------------------------- scenes

def draw_scene(sh, kind, x, y, w, h, ink=INK):
    """Draw one small pictogram inside the box (x, y, w, h)."""
    cx, cy = x + w // 2, y + h // 2
    if kind == "ballot":
        sh.fill(x + 8, y + h - 18, w - 16, 16, NAVY)
        sh.fill(x + 8, y + h - 20, w - 16, 2, SNOW)
        sh.fill(cx - 7, y + 4, 14, 16, SNOW)
        sh.seg(cx - 5, y + 12, cx - 1, y + 16, CRIMSON)
        sh.seg(cx - 1, y + 16, cx + 6, y + 6, CRIMSON)
        sh.fill(cx - 14, y + h - 26, 28, 2, ink)
    elif kind == "tower":
        sh.seg(x + 14, y + h - 6, x + 22, y + 8, ink)
        sh.seg(x + w - 14, y + h - 6, x + w - 22, y + 8, ink)
        sh.hline(x + 20, y + 8, w - 40, ink, 2)
        sh.seg(x + 20, y + 10, x + 16, y + 2, STONE)
        sh.seg(x + w - 20, y + 10, x + w - 16, y + 2, STONE)
        sh.fill(x + 10, y + h - 6, w - 20, 4, LEAF)
    elif kind == "derrick":
        sh.seg(x + 8, y + h - 4, cx, y + 4, ink)
        sh.seg(x + w - 8, y + h - 4, cx, y + 4, ink)
        sh.seg(x + 14, y + h - 4, x + w - 14, y + h - 4, ink)
        sh.seg(cx, y + 4, cx + 16, y + 12, ink)
        sh.disc(cx + 18, y + 12, 2, RUST)
        sh.fill(x + 6, y + h - 4, w - 12, 4, RUST)
    elif kind == "tanker":
        sh.fill(x + 6, y + h - 18, w - 12, 10, CRIMSON)
        sh.fill(x + w - 22, y + h - 28, 12, 10, NAVY)
        sh.seg(x + 10, y + h - 30, x + 16, y + h - 38, WINE)
        sh.disc(x + 16, y + h - 40, 3, AMBER)
        sh.seg(x + 4, y + h - 4, x + w - 4, y + h - 4, NAVY)
        sh.seg(x + 8, y + h - 8, x + w - 8, y + h - 8, NAVY)
    elif kind == "drone":
        sh.fill(cx - 10, cy - 4, 20, 8, ink)
        sh.disc(cx - 16, cy - 8, 3, STONE)
        sh.disc(cx + 16, cy - 8, 3, STONE)
        sh.seg(cx - 22, cy - 8, cx - 10, cy - 8, ink)
        sh.seg(cx + 10, cy - 8, cx + 22, cy - 8, ink)
        sh.seg(cx - 6, cy + 4, cx - 10, cy + 12, ink)
        sh.seg(cx + 6, cy + 4, cx + 10, cy + 12, ink)
        sh.disc(cx, cy, 2, CRIMSON)
    elif kind == "flood":
        sh.fill(cx - 14, cy - 6, 28, 16, NAVY)
        sh.seg(cx - 18, cy - 6, cx, cy - 16, CRIMSON)
        sh.seg(cx + 18, cy - 6, cx, cy - 16, CRIMSON)
        sh.seg(x + 4, y + h - 8, x + 16, y + h - 12, LAGOON)
        sh.seg(x + 16, y + h - 12, x + 28, y + h - 8, LAGOON)
        sh.seg(x + 28, y + h - 8, x + 40, y + h - 12, LAGOON)
        sh.seg(x + 40, y + h - 12, x + w - 4, y + h - 8, LAGOON)
    elif kind == "parliament":
        sh.fill(x + 8, y + 10, w - 16, 4, ink)
        for px in (x + 12, x + 24, cx - 2, x + w - 28, x + w - 16):
            sh.fill(px, y + 14, 4, h - 22, ink)
        sh.fill(x + 8, y + h - 10, w - 16, 4, ink)
        sh.seg(x + 6, y + 10, cx, y + 2, ink)
        sh.seg(x + w - 6, y + 10, cx, y + 2, ink)
    elif kind == "burst":
        for dx, dy in ((-1, -1), (0, -1), (1, -1), (-1, 0), (1, 0),
                       (-1, 1), (0, 1), (1, 1)):
            sh.seg(cx, cy, cx + dx * 20, cy + dy * 14, AMBER)
        sh.disc(cx, cy, 5, CRIMSON)
        sh.disc(cx, cy, 2, AMBER)
    elif kind == "school":
        sh.fill(cx - 14, cy - 2, 28, 14, OCHRE)
        sh.seg(cx - 18, cy - 2, cx, cy - 12, WINE)
        sh.seg(cx + 18, cy - 2, cx, cy - 12, WINE)
        sh.vline(cx + 16, y + 2, 12, ink)
        sh.fill(cx + 16, y + 2, 10, 6, CRIMSON)
        sh.fill(cx - 3, cy + 4, 6, 8, SNOW)
    elif kind == "handshake":
        sh.fill(x + 4, cy - 8, 16, 10, NAVY)
        sh.fill(x + w - 20, cy - 8, 16, 10, LEAF)
        sh.seg(x + 20, cy - 6, cx - 4, cy + 2, ink)
        sh.seg(x + 20, cy + 4, cx - 4, cy - 4, ink)
        sh.seg(x + w - 20, cy - 6, cx + 4, cy + 2, ink)
        sh.seg(x + w - 20, cy + 4, cx + 4, cy - 4, ink)
        sh.disc(cx, cy, 4, CRIMSON)
    elif kind == "bag":
        sh.fill(cx - 12, cy - 6, 24, 18, CRIMSON)
        sh.seg(cx - 8, cy - 6, cx - 8, cy - 14, ink)
        sh.seg(cx + 8, cy - 6, cx + 8, cy - 14, ink)
        sh.seg(cx - 8, cy - 14, cx + 8, cy - 14, ink)
        sh.text(cx - 3, cy + 1, "$", 1, SNOW)
    elif kind == "quake":
        sh.seg(x + 4, y + h - 6, x + w - 4, y + h - 6, ink)
        sh.seg(cx - 8, y + h - 6, cx - 2, y + h - 16, CRIMSON)
        sh.seg(cx - 2, y + h - 16, cx + 4, y + h - 10, CRIMSON)
        sh.seg(cx + 4, y + h - 10, cx + 10, y + h - 18, CRIMSON)
        sh.fill(x + 10, y + 8, 12, 18, NAVY)
        sh.fill(x + w - 24, y + 12, 12, 14, NAVY)
        sh.seg(x + 10, y + 8, x + 22, y + 4, NAVY)
    elif kind == "rocket":
        sh.seg(cx, y + 2, cx - 7, y + 16, ink)
        sh.seg(cx, y + 2, cx + 7, y + 16, ink)
        sh.fill(cx - 7, y + 16, 14, 16, NAVY)
        sh.seg(cx - 7, y + 32, cx - 13, y + 40, CRIMSON)
        sh.seg(cx + 7, y + 32, cx + 13, y + 40, CRIMSON)
        sh.seg(cx - 3, y + 32, cx, y + 42, AMBER)
        sh.seg(cx + 3, y + 32, cx, y + 42, AMBER)
        sh.disc(cx, y + 22, 3, SNOW)
    elif kind == "racecar":
        sh.fill(x + 8, cy - 2, w - 16, 8, CRIMSON)
        sh.fill(cx - 8, cy - 10, 16, 8, NAVY)
        sh.disc(x + 16, cy + 8, 5, ink)
        sh.disc(x + w - 16, cy + 8, 5, ink)
        sh.disc(x + 16, cy + 8, 2, SNOW)
        sh.disc(x + w - 16, cy + 8, 2, SNOW)
        sh.seg(x + 4, cy + 14, x + w - 4, cy + 14, ink)
    else:
        sh.fill(x + 4, y + 4, w - 8, h - 8, RULE)


# ---------------------------------------------------------------- map

LAND_BLOCKS = [
    (-168, -140, 60, 72), (-140, -95, 55, 70), (-95, -55, 45, 62),
    (-125, -100, 30, 49), (-100, -67, 25, 45), (-105, -77, 8, 30),
    (-58, -20, 60, 84),
    (-78, -50, 0, 12), (-75, -40, -25, 0), (-72, -55, -55, -25),
    (-10, 10, 36, 51), (5, 25, 45, 58), (5, 30, 58, 70), (20, 40, 45, 60),
    (-10, 35, 20, 37), (-18, 5, 5, 20), (10, 50, -10, 20),
    (12, 35, -35, -10), (43, 50, -25, -12),
    (30, 180, 50, 75), (45, 90, 35, 55), (35, 60, 12, 40),
    (68, 88, 8, 35), (80, 122, 20, 50), (95, 105, 5, 28),
    (95, 141, -10, 5), (130, 145, 31, 45),
    (113, 130, -35, -12), (130, 154, -40, -10), (166, 178, -47, -34),
]

PINS = [
    (-3.7, 40.4, "MADRID", "r"), (121.5, 25.0, "TAIPEI", "r"),
    (-149.9, 61.2, "ALEUTIANS", "r"), (-118.2, 34.0, "LOS ANGELES", "r"),
    (-78.5, -0.2, "QUITO", "r"), (-87.2, 14.1, "TEGUCIGALPA", "r"),
    (-0.1, 51.5, "LONDON", "r"), (30.5, 50.4, "KYIV", "r"),
    (56.5, 26.6, "HORMUZ", "r"), (32.6, 0.3, "KAMPALA", "r"),
    (149.1, -35.3, "CANBERRA", "b"), (172.6, -43.5, "CHRISTCHURCH", "l"),
    (106.8, -6.2, "JAKARTA", "r"),
]


def draw_map(sh, x, y, w, h):
    sh.fill(x, y, w, h, SHORE)
    for lon0, lon1, lat0, lat1 in LAND_BLOCKS:
        px0 = x + int((lon0 + 180) / 360 * w)
        px1 = x + int((lon1 + 180) / 360 * w)
        py0 = y + int((90 - lat1) / 180 * h)
        py1 = y + int((90 - lat0) / 180 * h)
        sh.fill(px0, py0, px1 - px0, py1 - py0, GROUND)
    sh.fill(x, y, w, 1, NAVY)
    sh.fill(x, y + h - 1, w, 1, NAVY)
    for lon, lat, name, side in PINS:
        px = x + int((lon + 180) / 360 * w)
        py = y + int((90 - lat) / 180 * h)
        sh.disc(px, py, 4, CRIMSON)
        sh.disc(px, py, 2, SNOW)
        if side == "l":
            lx = max(x + 2, px - 6 - len(name) * 6)
            ly = py - 3
        elif side == "b":
            lx = min(max(x + 2, px - len(name) * 3), x + w - len(name) * 6)
            ly = py + 6
        else:
            lx = min(max(x + 2, px + 6), x + w - len(name) * 6)
            ly = py - 3
        sh.text(lx, ly, name, 1, MIDNIGHT)

# ---------------------------------------------------------------- content

# (region, headline) -- every headline in my own words, each fact as
# reported on Sunday 29 November 2026. Column order is the reading
# order: column 1 holds the first 16, column 2 the next 16, and
# column 3 the last 16.
STORIES = [
    # -- North America --
    ("NORTH AMERICA", "Alaska rocked by a 7.4 quake off the Aleutians; a tsunami warning is issued, then lifted within two hours, with no wave and no damage."),
    ("NORTH AMERICA", "A 5.0 quake rattles Los Angeles, the strongest in southern California in over a decade, followed by more than 100 aftershocks."),
    ("NORTH AMERICA", "Hackers breach the US Air Force's flagship Cloud One computing platform, disrupting sensitive military systems, Reuters reports."),
    ("NORTH AMERICA", "The US Supreme Court hears a fight over a seaplane seized by the government in a dispute that began with beer."),
    ("NORTH AMERICA", "Mike Love, Beach Boys co-founder and singer, dies at 85."),
    # -- Latin America --
    ("LATIN AMERICA", "El Nino floods and landslides kill 34 in Ecuador, with Peru also hit, as record rains swamp the Andes coast."),
    ("LATIN AMERICA", "A bus plunges into a ravine in Honduras after hitting a pickup, killing 9 and injuring 28 on the road to La Esperanza."),
    ("LATIN AMERICA", "UN rapporteur Francesca Albanese arrives in Mexico after Costa Rica barred her from entering the country."),
    # -- Western Europe --
    ("WESTERN EUROPE", "Spain turns right: the PP wins 132 seats and Vox 52, a 186-seat bloc, as Sanchez concedes on a 79.6% turnout, the highest since 1982."),
    ("WESTERN EUROPE", "Swiss voters back easing arms export rules for 36 partners, 54.3% in favour, while keeping the ban on sales to Ukraine."),
    ("WESTERN EUROPE", "A deliberate cyberattack knocks Britain's benefit services offline; the DWP says regular payments still go out."),
    ("WESTERN EUROPE", "France beat South Africa 40-34 at Twickenham to win the first Nations Championship rugby title."),
    # -- Eastern Europe --
    ("EASTERN EUROPE", "Zelenskyy offers a ceasefire on the current front line, calling it a very big compromise; Trump calls the offer progress."),
    ("EASTERN EUROPE", "Russia says it shot down 1,246 Ukrainian drones overnight, one of the biggest air barrages of the war."),
    ("EASTERN EUROPE", "Russia strikes a Philip Morris plant in Kharkiv it says made ammunition; a missile wounds 11, two of them children, and 2 die in Vinnytsia."),
    ("EASTERN EUROPE", "A student-led protest against the government turns violent in Albania."),
    # -- Middle East --
    ("MIDDLE EAST", "Two more tankers are hit by mines and burn in the Strait of Hormuz, the Revolutionary Guard says, as the waterway stays tense."),
    ("MIDDLE EAST", "Drone debris kills two Italians in Kuwait after an interception over the Gulf."),
    ("MIDDLE EAST", "Netanyahu offers rival Gadi Eisenkot a rotating premiership; the talks end without a deal."),
    ("MIDDLE EAST", "Israel's cabinet approves a first pilot deployment of the international stabilisation force into Gaza."),
    ("MIDDLE EAST", "Yemen's Houthis claim a strike on Jeddah port as Pakistan sends troops to Saudi Arabia under their defence pact."),
    ("MIDDLE EAST", "Iran's rial sinks to a record low near 3 million to the dollar as inflation climbs and US sanctions bite."),
    # -- North Africa --
    ("NORTH AFRICA", "More than 24 million Algerians are called to vote in local elections, with over 160,000 candidates standing."),
    # -- Sub-Saharan Africa --
    ("SUB-SAHARAN AFRICA", "Uganda starts Africa's first trial of an mRNA Ebola vaccine, 224 volunteers aged 1 to 65, with Moderna, in Entebbe."),
    ("SUB-SAHARAN AFRICA", "The Ebola outbreak centred on Congo passes 12,000 cases and 5,900 deaths, the second largest on record."),
    ("SUB-SAHARAN AFRICA", "Gunmen kill 14 people and burn more than 50 homes in a village in Nigeria's Niger State."),
    ("SUB-SAHARAN AFRICA", "Herman Mashaba is elected mayor of Johannesburg in an ANC power-sharing deal, the city's seventh mayor since 2021."),
    # -- South Asia --
    ("SOUTH ASIA", "A blast goes off beside a school in Kunar province, Afghanistan."),
    ("SOUTH ASIA", "Two people are killed in violence in Bangladesh ahead of Sheikh Hasina's return."),
    ("SOUTH ASIA", "Bangladesh cricket great Mushfiqur Rahim announces his retirement from the game."),
    # -- East Asia --
    ("EAST ASIA", "Taiwan's nuclear referendum passes with 62% yes, 7.43m to 4.56m, ending the nuclear-free policy; the KMT wins 11 of 22 local posts."),
    ("EAST ASIA", "China's Shenzhou-23 undocks from the Tiangong station, bringing Pakistan's first astronaut home after about five days."),
    ("EAST ASIA", "Seoul says it has intelligence that North Korea's Kim Jong Un could soon visit China at Xi Jinping's invitation."),
    ("EAST ASIA", "Residents in Japan fight back against data centres being built metres from their homes."),
    # -- Southeast Asia --
    ("SOUTHEAST ASIA", "Myanmar airstrikes hit a wedding in Moe Bye, killing about 21 people, five of them children, in three days of strikes."),
    ("SOUTHEAST ASIA", "Indonesia's Prabowo claims a group tied to ex-police chief Listyo sought to kill him in a treason plot."),
    ("SOUTHEAST ASIA", "The Philippines challenges a Chinese vessel over an illegal survey off its northern coast."),
    ("SOUTHEAST ASIA", "More than 400 tourists are stranded in Tanay, Rizal, as a swollen river cuts the road after heavy rain."),
    # -- Oceania --
    ("OCEANIA", "Labor loses Victoria after 12 years in government in Australia's state election."),
    ("OCEANIA", "New Zealand lead India by 243 runs at stumps on day three in Christchurch: NZ 356 and 133 for 3, India 246, Jurel 88."),
    # -- Business --
    ("BUSINESS", "OPEC+ meets to set 2027 oil quotas, with targets likely held for the first quarter and Brent at $95.44."),
    ("BUSINESS", "Black Friday online sales top $13bn in the United States."),
    ("BUSINESS", "Canada unveils a $10bn Asia pivot as China reopens its market to Canadian canola; the TSX posts its best week in three years."),
    ("BUSINESS", "Trump proposes fresh Section 301 tariffs on 14 economies after the Supreme Court struck down his earlier duties."),
    # -- Science and sport --
    ("SCIENCE & SPORT", "Kimi Antonelli wins the Qatar Grand Prix, his tenth win of the season, as Mercedes take a 1-2 and Verstappen seals second in the title."),
    ("SCIENCE & SPORT", "Arsenal draw 2-2 with Manchester City in the Premier League's Sunday headline game at the Emirates."),
    ("SCIENCE & SPORT", "The FCC clears SpaceX's Starmind plan for up to a million data-centre satellites in orbit."),
    ("SCIENCE & SPORT", "England beat Australia by 7 runs in the fourth T20 in Australia, 181 for 7 against 174 for 7."),
]

LEADS = [
    ("SPAIN DECIDES", "Spain turns right",
     "The PP wins 132 seats and Vox 52, a 186-seat right-wing bloc, as Sanchez concedes on a 79.6% turnout.",
     "ballot"),
    ("TAIWAN VOTES", "Taiwan goes nuclear",
     "The referendum passes 62% to 38%, 7.43m yes to 4.56m no, ending the nuclear-free policy.",
     "tower"),
    ("ALASKA SHAKES", "7.4 quake off Alaska",
     "A tsunami warning sounds across the Aleutians, then is lifted within two hours. No wave, no damage.",
     "quake"),
]

REGION_COLOURS = {
    "NORTH AMERICA": NAVY,
    "LATIN AMERICA": LEAF,
    "WESTERN EUROPE": CRIMSON,
    "EASTERN EUROPE": GRAPE,
    "MIDDLE EAST": RUST,
    "NORTH AFRICA": OCHRE,
    "SUB-SAHARAN AFRICA": LAGOON,
    "SOUTH ASIA": WINE,
    "EAST ASIA": MIDNIGHT,
    "SOUTHEAST ASIA": LEAF,
    "OCEANIA": NAVY,
    "BUSINESS": OCHRE,
    "SCIENCE & SPORT": CRIMSON,
}

SCENE_STRIP = [
    ("ballot", "SPAIN VOTES"), ("tower", "TAIWAN ATOM"),
    ("derrick", "OPEC+ OIL"), ("tanker", "HORMUZ MINES"),
    ("drone", "DRONE WAR"), ("flood", "ECUADOR FLOOD"),
    ("parliament", "VICTORIA"), ("burst", "MYANMAR HIT"),
    ("school", "KUNAR BLAST"), ("handshake", "CEASEFIRE"),
    ("bag", "BLACK FRIDAY"), ("quake", "ALASKA 7.4"),
    ("rocket", "SHENZHOU-23"), ("racecar", "QATAR GP"),
]

# ---------------------------------------------------------------- layout

MARGIN = 22
CONTENT_W = PAGE_W - 2 * MARGIN


def draw_masthead(sh, y):
    sh.hline(MARGIN, y, CONTENT_W, INK, 2)
    sh.text_c(PAGE_W // 2, y + 8, "THE WORLD TODAY", 5, INK)
    sh.text(MARGIN, y + 56, "48 STORIES - 13 REGIONS", 1, CRIMSON)
    sh.text_c(PAGE_W // 2, y + 52, "SUNDAY 29 NOVEMBER 2026", 2, INK)
    right = "ONE DAY, ONE PAGE"
    sh.text(PAGE_W - MARGIN - text_width(right, 1), y + 56, right, 1, CRIMSON)
    sh.hline(MARGIN, y + 72, CONTENT_W, INK, 3)
    sh.hline(MARGIN, y + 77, CONTENT_W, INK, 1)
    return y + 84


def draw_leads(sh, y):
    box_w = (CONTENT_W - 20) // 3
    box_h = 148
    for i, (kicker, title, deck, scene) in enumerate(LEADS):
        x = MARGIN + i * (box_w + 10)
        sh.fill(x, y, box_w, 1, INK)
        sh.fill(x, y + box_h - 1, box_w, 1, INK)
        sh.fill(x, y, 1, box_h, INK)
        sh.fill(x + box_w - 1, y, 1, box_h, INK)
        sh.text(x + 10, y + 8, kicker, 1, CRIMSON)
        ty = y + 22
        for ln in sh.wrap(title, 24):
            sh.text(x + 10, ty, ln, 2, INK)
            ty += 15
        dy = y + 58
        for ln in sh.wrap(deck, 50):
            sh.text(x + 10, dy, ln, 1, INK)
            dy += 8
        draw_scene(sh, scene, x + box_w - 108, y + box_h - 66, 96, 58)
    return y + box_h + 8


def draw_grid(sh, y):
    col_w = (CONTENT_W - 28) // 3
    cols = [STORIES[0:16], STORIES[16:32], STORIES[32:48]]
    bottom = y
    for ci, col in enumerate(cols):
        x = MARGIN + ci * (col_w + 14)
        cy = y
        seen = None
        for region, headline in col:
            if region != seen:
                seen = region
                sh.fill(x, cy + 1, 10, 7, REGION_COLOURS[region])
                sh.text(x + 14, cy, region, 1, REGION_COLOURS[region])
                cy += 12
            used = sh.para(x, cy, headline, 52, 1, INK, gap=1)
            cy += used + 3
        bottom = max(bottom, cy)
    return bottom + 4


def draw_scene_strip(sh, y):
    sh.text(MARGIN, y, "THE DAY IN PICTURES", 1, CRIMSON)
    sh.hline(MARGIN, y + 10, CONTENT_W, INK, 1)
    cell = CONTENT_W // len(SCENE_STRIP)
    iy = y + 16
    for i, (kind, caption) in enumerate(SCENE_STRIP):
        x = MARGIN + i * cell
        draw_scene(sh, kind, x + 3, iy, cell - 6, 44)
        sh.text_c(x + cell // 2, iy + 48, caption, 1, INK)
    return iy + 58


def draw_map_block(sh, y):
    sh.text(MARGIN, y, "WHERE IT HAPPENED - 13 PLACES IN TODAY'S NEWS", 1, CRIMSON)
    sh.hline(MARGIN, y + 10, CONTENT_W, INK, 1)
    draw_map(sh, MARGIN, y + 16, CONTENT_W, 140)
    return y + 16 + 140 + 8


def draw_footer(sh, y):
    sh.hline(MARGIN, y, CONTENT_W, INK, 2)
    sh.text(MARGIN, y + 8,
            "DATE CHECK: EVERY STORY ABOVE HAPPENED, OR WAS FIRST REPORTED, "
            "ON SUNDAY 29 NOVEMBER 2026.", 1, INK)
    sh.text(MARGIN, y + 18,
            "SOURCES: REUTERS, AP, BLOOMBERG, CNA, GUARDIAN, TAIWAN NEWS, "
            "USGS AND NATIONAL BROADCASTERS. DRAWN FROM CODE - NO PHOTOGRAPHS.",
            1, STONE)
    return y + 30


def build():
    sh = Sheet(PAGE_W, PAGE_H, PAPER)
    y = draw_masthead(sh, 14)
    y = draw_leads(sh, y + 6)
    sh.hline(MARGIN, y, CONTENT_W, INK, 1)
    y = draw_grid(sh, y + 8)
    y = draw_scene_strip(sh, y + 6)
    y = draw_map_block(sh, y + 6)
    y = draw_footer(sh, y + 4)
    if y > PAGE_H - 8:
        raise SystemExit("layout overflow: bottom y=%d" % y)
    return sh


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "out")
    os.makedirs(outdir, exist_ok=True)
    path = os.path.join(outdir, "entry.png")
    data = encode_png(build())
    with open(path, "wb") as fh:
        fh.write(data)
    digest = hashlib.sha256(data).hexdigest()
    print("wrote %s: %d bytes, sha256 %s" % (path, len(data), digest))
    if PIN_BYTES == 0:
        print("PIN ME: update PIN_SHA and PIN_BYTES, then re-run.")
        return 0
    if digest != PIN_SHA or len(data) != PIN_BYTES:
        print("SELF-CHECK FAILED: expected sha256 %s %d bytes" % (PIN_SHA, PIN_BYTES))
        return 1
    print("self-check OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
