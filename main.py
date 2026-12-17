#!/usr/bin/env python3
"""Night Shift Operator: retro-futuristic mission patch.

Stdlib-only procedural illustration. Draws a bold circular mission patch
(cream robot operator, orange sun disc, crescent moon, arc lettering)
at 2x supersample, box-downsamples to 1024x1024 and writes entry.png
with a hand-rolled PNG encoder (struct + zlib). Deterministic.
"""
import math
import os
import struct
import zlib

SS = 2
W = 1024 * SS
H = 1024 * SS

# Mid-century palette: deep navy, cream, burnt orange, signal red, teal.
NAVY_DARK = (13, 20, 48)
NAVY = (22, 38, 92)
NAVY_RAY = (30, 52, 116)
CREAM = (246, 231, 199)
ORANGE = (232, 93, 38)
RED = (196, 48, 44)
TEAL = (45, 150, 150)
GOLD = (242, 178, 62)

canvas = bytearray(W * H * 3)


def S(v):
    return v * SS


def fill_all(color):
    row = bytes(color) * W
    for y in range(H):
        canvas[y * W * 3:(y + 1) * W * 3] = row


def span(y, x0, x1, color):
    if y < 0 or y >= H:
        return
    x0 = max(0, int(math.ceil(x0)))
    x1 = min(W - 1, int(math.floor(x1)))
    if x1 < x0:
        return
    i = (y * W + x0) * 3
    canvas[i:i + (x1 - x0 + 1) * 3] = bytes(color) * (x1 - x0 + 1)


def fill_circle(cx, cy, r, color):
    cx, cy, r = S(cx), S(cy), S(r)
    for y in range(int(cy - r), int(cy + r) + 1):
        dy = y - cy
        if abs(dy) > r:
            continue
        dx = math.sqrt(r * r - dy * dy)
        span(y, cx - dx, cx + dx, color)


def fill_rect(x0, y0, x1, y1, color):
    for y in range(int(S(y0)), int(S(y1)) + 1):
        span(y, S(x0), S(x1), color)


def fill_rrect(x0, y0, x1, y1, r, color):
    fill_rect(x0 + r, y0, x1 - r, y1, color)
    fill_rect(x0, y0 + r, x1, y1 - r, color)
    for cx, cy in ((x0 + r, y0 + r), (x1 - r, y0 + r),
                    (x0 + r, y1 - r), (x1 - r, y1 - r)):
        fill_circle(cx, cy, r, color)


def fill_polygon(points, color, clip=None):
    """Scanline polygon fill; optional circular clip (cx, cy, r) in design units."""
    pts = [(S(x), S(y)) for x, y in points]
    ys = [p[1] for p in pts]
    for y in range(int(min(ys)), int(max(ys)) + 1):
        xs = []
        n = len(pts)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            if (y0 <= y < y1) or (y1 <= y < y0):
                xs.append(x0 + (y - y0) * (x1 - x0) / (y1 - y0))
        xs.sort()
        lo, hi = None, None
        if clip is not None:
            ccx, ccy, cr = S(clip[0]), S(clip[1]), S(clip[2])
            dy = y - ccy
            if abs(dy) > cr:
                continue
            dx = math.sqrt(cr * cr - dy * dy)
            lo, hi = ccx - dx, ccx + dx
        for i in range(0, len(xs) - 1, 2):
            a, b = xs[i], xs[i + 1]
            if lo is not None:
                a, b = max(a, lo), min(b, hi)
            span(y, a, b, color)


def thick_line(p0, p1, width, color):
    """Thick segment as a quad with round caps (design units)."""
    (x0, y0), (x1, y1) = p0, p1
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / length * width / 2, dx / length * width / 2
    fill_polygon([(x0 + nx, y0 + ny), (x1 + nx, y1 + ny),
                  (x1 - nx, y1 - ny), (x0 - nx, y0 - ny)], color)
    fill_circle(x0, y0, width / 2, color)
    fill_circle(x1, y1, width / 2, color)


def thick_polyline(points, width, color):
    for a, b in zip(points, points[1:]):
        thick_line(a, b, width, color)


def star4(cx, cy, r, color, waist=0.22):
    pts = []
    for i in range(8):
        ang = -math.pi / 2 + i * math.pi / 4
        rad = r if i % 2 == 0 else r * waist
        pts.append((cx + rad * math.cos(ang), cy + rad * math.sin(ang)))
    fill_polygon(pts, color)


# --- Hand-drawn stroke font (unit box, y down). Letters needed for the patch.
FONT = {
    "N": [[(0, 1), (0, 0), (1, 1), (1, 0)]],
    "I": [[(0.5, 0), (0.5, 1)], [(0.12, 0), (0.88, 0)], [(0.12, 1), (0.88, 1)]],
    "G": [[(0.98, 0.28), (0.78, 0.04), (0.30, 0), (0.05, 0.22), (0, 0.72),
           (0.22, 0.98), (0.72, 1), (1, 0.80), (1, 0.58), (0.56, 0.58)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
    "T": [[(0, 0), (1, 0)], [(0.5, 0), (0.5, 1)]],
    "S": [[(0.96, 0.18), (0.72, 0.02), (0.30, 0), (0.02, 0.20), (0.04, 0.40),
           (0.30, 0.52), (0.72, 0.58), (0.98, 0.72), (0.96, 0.88),
           (0.68, 1), (0.28, 1), (0.02, 0.84)]],
    "F": [[(0.95, 0), (0, 0), (0, 1)], [(0, 0.48), (0.68, 0.48)]],
    "O": [[(0.28, 0), (0.72, 0), (1, 0.26), (1, 0.74), (0.72, 1),
           (0.28, 1), (0, 0.74), (0, 0.26), (0.28, 0)]],
    "P": [[(0, 1), (0, 0), (0.70, 0), (0.98, 0.18), (0.98, 0.40),
           (0.70, 0.56), (0, 0.56)]],
    "E": [[(0.95, 0), (0, 0), (0, 1), (0.95, 1)], [(0, 0.5), (0.68, 0.5)]],
    "R": [[(0, 1), (0, 0), (0.70, 0), (0.98, 0.18), (0.98, 0.40),
           (0.70, 0.56), (0, 0.56)], [(0.52, 0.56), (1, 1)]],
    "A": [[(0, 1), (0.5, 0), (1, 1)], [(0.24, 0.66), (0.76, 0.66)]],
    " ": [],
}


def arc_text(text, radius, letter_w, letter_h, stroke, color, bottom=False):
    """Lettering along the patch rim; tops point outward on top, inward below."""
    step = (letter_w + 13) / radius
    start = -step * (len(text) - 1) / 2
    for i, ch in enumerate(text):
        theta = start + i * step
        if not bottom:
            cx = 512 + radius * math.sin(theta)
            cy = 512 - radius * math.cos(theta)
            right = (math.cos(theta), math.sin(theta))
            up = (math.sin(theta), -math.cos(theta))
        else:
            cx = 512 + radius * math.sin(theta)
            cy = 512 + radius * math.cos(theta)
            right = (math.cos(theta), -math.sin(theta))
            up = (-math.sin(theta), -math.cos(theta))
        for stroke_pts in FONT[ch]:
            pts = []
            for gx, gy in stroke_pts:
                lx = (gx - 0.5) * letter_w
                ly = (0.5 - gy) * letter_h
                pts.append((cx + right[0] * lx + up[0] * ly,
                            cy + right[1] * lx + up[1] * ly))
            thick_polyline(pts, stroke, color)


def draw():
    fill_all(NAVY_DARK)
    # Faint backdrop stars outside the patch.
    for x, y, r in ((70, 120, 10), (950, 90, 12), (90, 900, 12),
                    (945, 915, 10), (512, 42, 8)):
        star4(x, y, r, (70, 90, 150))

    # Patch body: orange border ring, navy field, sunburst rays.
    fill_circle(512, 512, 478, RED)
    fill_circle(512, 512, 462, ORANGE)
    fill_circle(512, 512, 428, NAVY)
    for i in range(24):
        if i % 2:
            continue
        a0 = i * math.pi / 12
        a1 = a0 + math.pi / 12
        fill_polygon([(512, 512),
                      (512 + 460 * math.cos(a0), 512 + 460 * math.sin(a0)),
                      (512 + 460 * math.cos(a1), 512 + 460 * math.sin(a1))],
                     NAVY_RAY, clip=(512, 512, 428))

    # Stitched seam: cream dashes around the orange border.
    for i in range(72):
        a0 = i * math.pi / 36
        a1 = a0 + math.pi / 72
        thick_line((512 + 445 * math.cos(a0), 512 + 445 * math.sin(a0)),
                   (512 + 445 * math.cos(a1), 512 + 445 * math.sin(a1)),
                   7, CREAM)

    # Arc lettering.
    arc_text("NIGHT SHIFT", 356, 46, 72, 15, CREAM)
    arc_text("OPERATOR", 356, 46, 72, 15, CREAM, bottom=True)
    star4(158, 512, 30, ORANGE)
    star4(866, 512, 30, ORANGE)

    # Orange sun disc behind the operator, with a cream keyline.
    fill_circle(512, 512, 232, CREAM)
    fill_circle(512, 512, 218, ORANGE)
    # Retro horizon stripes across the lower disc.
    for j, yy in enumerate((648, 676, 704)):
        half = math.sqrt(max(0, 218 ** 2 - (yy - 512) ** 2))
        fill_rect(512 - half + 6, yy, 512 + half - 6, yy + 10,
                  RED if j % 2 == 0 else GOLD)

    # Crescent moon, upper right of the disc: a true two-arc polygon so no
    # cut-out disc paints over the rays behind it.
    moon = []
    for i in range(33):  # outer arc, bulging left
        ang = math.radians(-60 - i * 240 / 32)
        moon.append((676 + 54 * math.cos(ang), 350 + 54 * math.sin(ang)))
    for i in range(25):  # inner arc, concave, returning upward
        ang = math.radians(100 + i * 160 / 24)
        moon.append((700 + 46 * math.cos(ang), 350 + 46 * math.sin(ang)))
    fill_polygon(moon, GOLD)
    star4(330, 350, 26, CREAM)
    star4(700, 660, 20, CREAM)
    star4(322, 668, 18, CREAM)

    # --- Robot operator: bold cream silhouette. ---
    # Antenna with a signal star.
    thick_line((512, 372), (512, 310), 14, CREAM)
    star4(512, 282, 42, GOLD)
    fill_circle(512, 282, 12, RED)
    # Ear pods.
    fill_rrect(338, 470, 386, 566, 18, TEAL)
    fill_rrect(638, 470, 686, 566, 18, TEAL)
    fill_circle(362, 518, 13, NAVY_DARK)
    fill_circle(662, 518, 13, NAVY_DARK)
    # Head.
    fill_rrect(376, 366, 648, 640, 64, CREAM)
    # Face screen.
    fill_rrect(412, 410, 612, 596, 48, NAVY_DARK)
    # Eyes: glowing pills, wide awake on the night shift.
    fill_rrect(442, 474, 500, 510, 18, GOLD)
    fill_rrect(524, 474, 582, 510, 18, GOLD)
    fill_circle(471, 492, 10, NAVY_DARK)
    fill_circle(553, 492, 10, NAVY_DARK)
    # Mouth grille.
    for xx in (472, 498, 524, 550):
        thick_line((xx, 548), (xx, 574), 9, TEAL)
    # Cheek lights.
    fill_circle(438, 548, 10, RED)
    fill_circle(586, 548, 10, RED)
    # Neck and shoulders (trapezoid torso).
    fill_rect(484, 640, 540, 668, TEAL)
    fill_polygon([(378, 748), (428, 664), (596, 664), (646, 748)], NAVY_DARK)
    fill_polygon([(378, 748), (428, 664), (466, 664), (438, 748)], TEAL)
    fill_polygon([(586, 748), (558, 664), (596, 664), (646, 748)], TEAL)
    # Chest badge: gold star in a cream ring.
    fill_circle(512, 710, 29, CREAM)
    fill_circle(512, 710, 23, RED)
    star4(512, 710, 16, GOLD)


def downsample():
    out = bytearray(1024 * 1024 * 3)
    for y in range(1024):
        for x in range(1024):
            i = (y * 1024 + x) * 3
            for c in range(3):
                total = 0
                for dy in range(SS):
                    base = ((y * SS + dy) * W + x * SS) * 3 + c
                    for dx in range(SS):
                        total += canvas[base + dx * 3]
                out[i + c] = total // (SS * SS)
    return out


def write_png(path, pixels):
    raw = bytearray()
    stride = 1024 * 3
    for y in range(1024):
        raw.append(0)
        raw += pixels[y * stride:(y + 1) * stride]

    def chunk(kind, data):
        return (struct.pack(">I", len(data)) + kind + data
                + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF))

    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", 1024, 1024, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
           + chunk(b"IEND", b""))
    with open(path, "wb") as fh:
        fh.write(png)


def main():
    draw()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    write_png(os.path.join(out_dir, "entry.png"), downsample())


if __name__ == "__main__":
    main()
