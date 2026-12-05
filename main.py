#!/usr/bin/env python3
"""news-image-20261205: Saturday 5 December 2026 world news in one image.

Draws a 1024x1024 PNG with pure stdlib (no network, no third-party libs).
Hero: Bitcoin crashes below $50,000. Supporting: Bolton jailed 6 months,
Trump backs Nvidia chief Huang, Gukesh survives in chess Game 9.
Deterministic: the same bytes on every run.
"""
import hashlib
import os
import struct
import zlib

W, H = 1024, 1024

NAVY = (10, 14, 39)
NAVY2 = (17, 23, 56)
GOLD = (247, 147, 26)
GOLD_DARK = (199, 116, 20)
GOLD_PALE = (255, 196, 110)
RED = (229, 72, 77)
WHITE = (255, 255, 255)
GREY = (185, 192, 216)
GREY_DARK = (126, 134, 166)
BOARD_DARK = (34, 48, 94)

# 5x7 bitmap font: each glyph is 7 rows of 5 bits.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "10101", "01010"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ";": ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    "$": ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    "%": ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "&": ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    "+": ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
}


class Img:
    def __init__(self, w, h, bg):
        self.w = w
        self.h = h
        self.buf = bytearray(w * h * 3)
        self.rect(0, 0, w, h, bg)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def rect(self, x, y, w, h, color):
        x0 = max(0, x)
        y0 = max(0, y)
        x1 = min(self.w, x + w)
        y1 = min(self.h, y + h)
        for yy in range(y0, y1):
            base = (yy * self.w + x0) * 3
            for xx in range(x0, x1):
                i = base + (xx - x0) * 3
                self.buf[i], self.buf[i + 1], self.buf[i + 2] = color

    def outline(self, x, y, w, h, color, t=3):
        self.rect(x, y, w, t, color)
        self.rect(x, y + h - t, w, t, color)
        self.rect(x, y, t, h, color)
        self.rect(x + w - t, y, t, h, color)

    def line(self, x0, y0, x1, y1, color, w=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        half = w // 2
        while True:
            self.rect(x - half, y - half, w, w, color)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def circle_fill(self, cx, cy, r, color):
        for dy in range(-r, r + 1):
            half = int((r * r - dy * dy) ** 0.5)
            self.rect(cx - half, cy + dy, half * 2 + 1, 1, color)

    def circle_ring(self, cx, cy, r, color, t=6):
        for dy in range(-r - t, r + t + 1):
            for dx in range(-r - t, r + t + 1):
                d = (dx * dx + dy * dy) ** 0.5
                if abs(d - r) <= t / 2:
                    self.px(cx + dx, cy + dy, color)

    def triangle(self, p1, p2, p3, color):
        xs = [p1[0], p2[0], p3[0]]
        ys = [p1[1], p2[1], p3[1]]
        for yy in range(min(ys), max(ys) + 1):
            xs_at = []
            for a, b in ((p1, p2), (p2, p3), (p3, p1)):
                if a[1] == b[1]:
                    continue
                if min(a[1], b[1]) <= yy < max(a[1], b[1]):
                    t = (yy - a[1]) / (b[1] - a[1])
                    xs_at.append(a[0] + t * (b[0] - a[0]))
            if len(xs_at) >= 2:
                self.rect(int(min(xs_at)), yy, int(max(xs_at)) - int(min(xs_at)) + 1, 1, color)


def text_w(s, sc):
    return len(s) * 6 * sc - sc if s else 0


def draw_text(img, x, y, s, sc, color, align="left"):
    # The bitmap font holds capitals only; render everything in caps.
    s = s.upper()
    if align == "center":
        x -= text_w(s, sc) // 2
    cx = x
    for ch in s:
        glyph = FONT.get(ch, FONT[" "])
        for row_i, row in enumerate(glyph):
            for col_i, bit in enumerate(row):
                if bit == "1":
                    img.rect(cx + col_i * sc, y + row_i * sc, sc, sc, color)
        cx += 6 * sc


def wrap(s, sc, max_w):
    lines, cur = [], ""
    for word in s.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, sc) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_bitcoin(img, cx, cy, r):
    img.circle_fill(cx, cy, r, GOLD)
    img.circle_ring(cx, cy, r - 7, GOLD_DARK, 8)
    # White B with two vertical strokes: the Bitcoin symbol.
    sc = 15
    bx = cx - (5 * sc) // 2
    by = cy - (7 * sc) // 2
    draw_text(img, bx, by, "B", sc, WHITE)
    for bar_x in (cx - 22, cx + 10):
        for yy in range(by - 18, by + 7 * sc + 18):
            dy = yy - cy
            half = int(((r - 8) ** 2 - dy * dy) ** 0.5) if abs(dy) < r - 8 else 0
            x0 = max(bar_x, cx - half)
            x1 = min(bar_x + 12, cx + half)
            if x1 > x0:
                img.rect(x0, yy, x1 - x0, 1, WHITE)


def draw_chart(img, pts, color):
    for a, b in zip(pts, pts[1:]):
        img.line(a[0], a[1], b[0], b[1], color, 6)
    for x, y in pts:
        img.circle_fill(x, y, 5, color)
    # Down arrow at the last point, pointing down-right.
    ex, ey = pts[-1]
    img.triangle((ex - 16, ey - 14), (ex + 18, ey + 2), (ex - 2, ey + 20), color)


def icon_jail(img, x, y):
    img.outline(x, y, 64, 64, GOLD, 3)
    for bx in (x + 12, x + 26, x + 40, x + 52):
        img.rect(bx, y + 4, 5, 56, GOLD)


def icon_chip(img, x, y):
    img.outline(x + 8, y + 8, 48, 48, GOLD, 3)
    img.rect(x + 24, y + 24, 16, 16, GOLD)
    for k in range(3):
        py = y + 14 + k * 14
        img.rect(x, py, 8, 5, GOLD)
        img.rect(x + 56, py, 8, 5, GOLD)
        px = x + 14 + k * 14
        img.rect(px, y, 5, 8, GOLD)
        img.rect(px, y + 56, 5, 8, GOLD)


def icon_chess(img, x, y):
    for r in range(8):
        for c in range(8):
            col = WHITE if (r + c) % 2 == 0 else BOARD_DARK
            img.rect(x + c * 8, y + r * 8, 8, 8, col)
    img.outline(x, y, 64, 64, GOLD, 2)


def compose():
    img = Img(W, H, NAVY)

    # Masthead: kicker, weekday, the date in huge type.
    draw_text(img, W // 2, 30, "THE WORLD IN ONE IMAGE", 3, GOLD, "center")
    draw_text(img, W // 2, 62, "SATURDAY", 5, WHITE, "center")
    draw_text(img, W // 2, 108, "5 DECEMBER 2026", 10, WHITE, "center")
    img.rect(62, 192, 900, 4, GOLD)

    # Hero panel.
    img.rect(36, 208, 952, 476, NAVY2)
    draw_bitcoin(img, 272, 436, 152)

    # Hero headline, right of the coin.
    draw_text(img, 478, 252, "CRASHES", 6, RED)
    draw_text(img, 478, 306, "BITCOIN", 12, WHITE)
    draw_text(img, 478, 402, "BELOW", 12, WHITE)
    draw_text(img, 478, 498, "$50,000", 12, GOLD)
    draw_text(img, 478, 606, "FIRST TIME SINCE AUG 2024", 3, GREY)
    draw_text(img, 478, 636, "DOWN 60% FROM RECORD HIGH", 3, GREY)

    # Red falling chart under the coin.
    draw_chart(img, [(84, 612), (164, 604), (244, 626), (324, 612), (404, 648), (452, 660)], RED)

    # Divider.
    img.rect(62, 706, 900, 4, GOLD)

    # Three supporting stories.
    panels = [
        (36, icon_jail, "USA - JUSTICE", ["BOLTON GETS", "6 MONTHS"],
         "Classified-notes case; $2.25m fine."),
        (362, icon_chip, "USA - TECH", ["TRUMP BACKS", "NVIDIA CHIEF"],
         "Senate grilling over China chips; Trump calls him 'Babe Ruth'."),
        (688, icon_chess, "GENEVA - SPORT", ["GUKESH", "SURVIVES"],
         "Game 9 draw in Geneva; Sindarov leads 5.5-3.5."),
    ]
    for x0, icon, kicker, head, sub in panels:
        icon(img, x0, 730)
        draw_text(img, x0, 806, kicker, 2, GOLD)
        draw_text(img, x0, 832, head[0], 4, WHITE)
        draw_text(img, x0, 866, head[1], 4, WHITE)
        lines = wrap(sub, 2, 300)
        for i, ln in enumerate(lines[:3]):
            draw_text(img, x0, 906 + i * 20, ln, 2, GREY)

    # Footer.
    draw_text(img, W // 2, 992, "WORLD NEWS - SATURDAY 5 DECEMBER 2026", 2, GREY_DARK, "center")
    return img


def png_chunk(typ, data):
    out = struct.pack(">I", len(data)) + typ + data
    out += struct.pack(">I", zlib.crc32(typ + data) & 0xFFFFFFFF)
    return out


def write_png(path, img):
    raw = bytearray()
    stride = W * 3
    for y in range(H):
        raw.append(0)
        raw += img.buf[y * stride:(y + 1) * stride]
    data = b"\x89PNG\r\n\x1a\n"
    data += png_chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    data += png_chunk(b"IDAT", zlib.compress(bytes(raw), 6))
    data += png_chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(data)
    return data


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    img = compose()
    data = write_png(os.path.join(out_dir, "entry.png"), img)
    print("wrote entry.png:", len(data), "bytes, sha256:",
          hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    main()
