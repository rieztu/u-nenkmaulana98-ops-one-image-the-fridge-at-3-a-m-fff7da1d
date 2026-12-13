#!/usr/bin/env python3
"""One Image: The Fridge at 3 A.M.

A single deterministic PNG drawn with only the Python standard library:
the leftovers hold a secret meeting around a round table, the milk carton
stands guard with a fork, and the cake (one bite missing) pretends nothing
happened. No text, one joke, readable at thumbnail size.
"""
import math
import os
import struct
import zlib

W, H = 960, 720
PIX = bytearray(W * H * 3)


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIX[i:i + 3] = bytes(c)


def rect(x0, y0, x1, y1, c):
    for y in range(max(0, y0), min(H, y1)):
        for x in range(max(0, x0), min(W, x1)):
            put(x, y, c)


def ellipse(cx, cy, rx, ry, c):
    for y in range(cy - ry, cy + ry + 1):
        for x in range(cx - rx, cx + rx + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1:
                put(x, y, c)


def circle(cx, cy, r, c):
    ellipse(cx, cy, r, r, c)


def tri(p, q, r, c):
    x0, x1 = min(p[0], q[0], r[0]), max(p[0], q[0], r[0])
    y0, y1 = min(p[1], q[1], r[1]), max(p[1], q[1], r[1])
    d = (q[1] - r[1]) * (p[0] - r[0]) + (r[0] - q[0]) * (p[1] - r[1])
    if d == 0:
        return
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            a = ((q[1] - r[1]) * (x - r[0]) + (r[0] - q[0]) * (y - r[1])) / d
            b = ((r[1] - p[1]) * (x - r[0]) + (p[0] - r[0]) * (y - r[1])) / d
            if a >= 0 and b >= 0 and a + b <= 1:
                put(x, y, c)


def poly(pts, c):
    for i in range(1, len(pts) - 1):
        tri(pts[0], pts[i], pts[i + 1], c)


def line(x0, y0, x1, y1, c, w=5):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        circle(x, y, w // 2, c)


def eyes(cx, cy, gap=16, r=11, look=(0, 0), lid=0):
    for dx in (-gap, gap):
        circle(cx + dx, cy, r, (255, 255, 255))
        circle(cx + dx + look[0], cy + look[1], max(3, r // 2), (25, 25, 35))
        if lid:
            rect(cx + dx - r, cy - r, cx + dx + r, cy - r + lid, (40, 45, 60))


def mouth(cx, cy, kind="o"):
    if kind == "o":
        ellipse(cx, cy, 7, 9, (90, 35, 35))
    elif kind == "smile":
        for a in range(20, 161, 4):
            t = math.radians(a)
            circle(cx + round(14 * math.cos(t)), cy + round(9 * math.sin(t)) - 4, 3, (60, 35, 35))
    elif kind == "flat":
        line(cx - 12, cy, cx + 12, cy, (60, 35, 35), 5)
    elif kind == "grin":
        ellipse(cx, cy, 15, 8, (255, 255, 255))
        rect(cx - 15, cy - 8, cx + 15, cy - 3, (90, 35, 35))


# --- night kitchen + glowing fridge -------------------------------------
rect(0, 0, W, H, (13, 18, 34))
for i in range(40):  # faint stars / kitchen specks, fixed pattern
    put((i * 173) % W, (i * 97) % 120, (70, 85, 120))
rect(95, 30, 865, 690, (176, 190, 200))          # fridge body
rect(115, 50, 845, 670, (225, 238, 240))          # door seal
for y in range(70, 650):                          # interior glow gradient
    t = (y - 70) / 580
    rect(140, y, 820, y + 1, (int(205 - 45 * t), int(235 - 35 * t), int(238 - 25 * t)))
poly([(140, 70), (820, 70), (700, 650), (260, 650)], (222, 243, 240))
circle(480, 92, 26, (255, 244, 170))              # fridge bulb
circle(480, 92, 15, (255, 252, 215))

# clock showing 3:00, top right inside
circle(745, 135, 42, (255, 255, 255))
circle(745, 135, 42, (255, 255, 255))
for a in range(0, 360, 30):
    t = math.radians(a)
    circle(745 + round(34 * math.cos(t)), 135 + round(34 * math.sin(t)), 3, (60, 70, 90))
line(745, 135, 745, 108, (35, 40, 55), 6)         # minute hand up
line(745, 135, 768, 135, (35, 40, 55), 7)         # hour hand at 3
circle(745, 135, 6, (200, 60, 60))

# shelves
for sy in (262, 648):
    rect(140, sy, 820, sy + 12, (150, 180, 190))
    rect(140, sy, 820, sy + 4, (240, 250, 250))

# --- top shelf: cake pretending it was never touched ---------------------
ellipse(285, 262, 118, 16, (190, 205, 215))       # plate
rect(190, 178, 380, 258, (245, 205, 220))         # cake body
rect(190, 178, 380, 205, (255, 240, 248))         # frosting top
for x in range(200, 375, 28):                     # frosting drips
    ellipse(x, 208, 11, 14, (255, 240, 248))
circle(380, 185, 42, (222, 243, 240))             # the missing bite
circle(352, 168, 30, (222, 243, 240))
circle(238, 168, 17, (220, 45, 70))               # cherry
line(238, 155, 252, 138, (90, 60, 40), 4)
eyes(268, 228, 18, 12, look=(6, -3))              # shifty sideways look
mouth(268, 248, "flat")
for x, y in ((398, 250), (420, 256), (442, 250)):  # crumb trail away
    circle(x, y, 5, (235, 200, 215))

# sleeping jars, top shelf right of cake
for jx, body, lidc in ((520, (235, 120, 90), (200, 60, 60)),
                       (600, (150, 205, 120), (70, 140, 80))):
    rect(jx - 32, 185, jx + 32, 262, body)
    rect(jx - 36, 168, jx + 36, 188, lidc)
    line(jx - 20, 222, jx - 6, 222, (50, 45, 55), 5)   # closed eyes
    line(jx + 6, 222, jx + 20, 222, (50, 45, 55), 5)
    mouth(jx, 240, "o")

# --- the meeting: leftovers around a round table -------------------------
ellipse(455, 612, 235, 34, (120, 160, 175))       # floor shadow
# characters behind the table first
# pizza slice (left, chairing the meeting, pointing)
tri((238, 330), (330, 330), (284, 470), (250, 195, 95))
rect(232, 312, 336, 338, (215, 140, 70))          # crust
for x, y in ((262, 352), (306, 352), (284, 438)):
    circle(x, y, 13, (205, 60, 55))
eyes(284, 382, 16, 11, look=(5, 2))
mouth(284, 405, "o")
line(322, 420, 392, 462, (215, 140, 70), 10)      # pointing arm

# broccoli (back centre, taking notes)
rect(442, 430, 468, 492, (120, 180, 95))
for x, y, r in ((420, 408, 34), (455, 385, 40), (492, 408, 34), (455, 420, 36)):
    circle(x, y, r, (55, 155, 80))
eyes(455, 412, 15, 10, look=(-4, 3))
mouth(455, 434, "smile")
rect(492, 462, 540, 500, (255, 255, 250))         # notebook
line(500, 474, 532, 474, (150, 160, 180), 3)
line(500, 486, 532, 486, (150, 160, 180), 3)

# fried egg (right of broccoli)
ellipse(600, 440, 58, 66, (255, 255, 252))
circle(600, 452, 30, (250, 180, 45))
eyes(600, 438, 14, 10, look=(0, 4))
mouth(600, 472, "o")

# round table
ellipse(455, 545, 205, 62, (140, 95, 60))
ellipse(455, 532, 205, 62, (185, 130, 80))
ellipse(455, 528, 175, 50, (205, 155, 100))
rect(440, 580, 470, 632, (120, 80, 50))
# papers + tiny lamp on the table
poly([(350, 515), (425, 505), (435, 535), (360, 545)], (255, 255, 248))
poly([(490, 508), (560, 518), (550, 545), (482, 535)], (255, 255, 248))
line(368, 522, 418, 515, (160, 170, 190), 3)
line(500, 522, 545, 528, (160, 170, 190), 3)
line(455, 562, 455, 512, (90, 90, 100), 7)
poly([(418, 514), (492, 514), (472, 472), (438, 472)], (255, 200, 85))
ellipse(455, 518, 40, 10, (255, 232, 160))
ellipse(455, 565, 26, 8, (90, 90, 100))

# cheese wedge (front left, grinning)
tri((205, 620), (330, 620), (330, 520), (250, 205, 70))
for x, y, r in ((300, 585, 15), (272, 605, 11), (312, 548, 10)):
    circle(x, y, r, (225, 170, 45))
eyes(292, 572, 15, 10, look=(6, -2))
mouth(292, 594, "grin")

# chicken drumstick (front right)
ellipse(620, 575, 52, 62, (190, 110, 60))
ellipse(605, 552, 34, 40, (215, 140, 80))
line(648, 622, 682, 652, (250, 245, 235), 16)
circle(688, 652, 14, (250, 245, 235))
circle(672, 664, 13, (250, 245, 235))
eyes(618, 562, 15, 10, look=(-5, 0))
mouth(618, 585, "smile")

# --- milk carton standing guard at the door ------------------------------
mx = 735
poly([(mx - 52, 648), (mx + 52, 648), (mx + 52, 470), (mx - 52, 470)], (250, 250, 252))
poly([(mx - 52, 470), (mx + 52, 470), (mx, 405)], (235, 90, 90))   # gable roof
rect(mx - 52, 545, mx + 52, 600, (90, 150, 225))                    # blue band
ellipse(mx, 572, 26, 20, (255, 255, 255))
eyes(mx, 505, 17, 12, look=(7, 0))                                  # watching the door
mouth(mx, 528, "flat")
line(mx - 52, 560, mx - 88, 520, (210, 215, 225), 11)               # arm out: halt
circle(mx - 92, 516, 13, (250, 250, 252))
line(mx + 58, 648, mx + 58, 430, (170, 180, 195), 7)                # fork spear shaft
for dx in (-12, 0, 12):
    line(mx + 58 + dx, 430, mx + 58 + dx, 392, (200, 210, 225), 6)
line(mx + 44, 430, mx + 72, 430, (200, 210, 225), 6)

# --- caught-in-the-act details -------------------------------------------
# frosting smear on the cake's cheek: the bite was definitely not it
ellipse(318, 240, 16, 8, (255, 240, 248))
ellipse(332, 232, 9, 6, (255, 240, 248))
# sleep bubbles drifting up from the jars
for bx, by, br in ((548, 150, 7), (566, 128, 10), (628, 148, 7), (646, 124, 11)):
    circle(bx, by, br, (240, 250, 252))
    circle(bx, by, max(2, br - 3), (205, 232, 236))
# pizza's other arm bangs a tiny gavel: order, order
line(246, 425, 196, 468, (215, 140, 70), 10)
line(196, 468, 176, 500, (120, 80, 50), 8)
rect(150, 492, 196, 514, (150, 100, 60))
# milk guard wears a colander helmet on the gable peak
ellipse(mx, 402, 38, 20, (185, 198, 210))
for hx in (-22, -8, 6, 20):
    circle(mx + hx, 396, 4, (120, 135, 150))
line(mx - 38, 408, mx + 38, 408, (140, 155, 170), 6)
# cold mist curling along the fridge floor
for fx, fr in ((220, 42), (330, 55), (470, 48), (610, 52), (730, 40)):
    ellipse(fx, 642, fr, 13, (235, 248, 250))

# door edge + handle on the right, light spilling out
rect(820, 70, 845, 650, (200, 215, 222))
rect(826, 300, 838, 430, (140, 160, 175))


def png_bytes():
    raw = b"".join(b"\x00" + bytes(PIX[y * W * 3:(y + 1) * W * 3]) for y in range(H))

    def chunk(tag, data):
        return (struct.pack(">I", len(data)) + tag + data
                + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))

    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(raw, 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(png_bytes())
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
