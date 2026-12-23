#!/usr/bin/env python3
"""The Cat Clearly Did Not Knock Over That Mug.

One original wordless cartoon drawn with PIL: an orange tabby sits bolt
upright and serenely innocent beside a mug lying on its side, coffee
spilled across the table in a trail of paw prints that leads straight
back to one coffee-stained paw. A small halo hovers over the cat's head;
the cat is looking anywhere but at the mug.

Writes /output/entry.png (1024x1024). Deterministic fixed geometry,
rendered at 2x and downscaled for smooth edges.
"""
import math
import os

from PIL import Image, ImageDraw

S = 2
W = H = 1024

INK = (52, 38, 34)
WALL = (252, 232, 200)
WALL_D = (240, 212, 168)
TEAL = (72, 150, 150)
TEAL_D = (50, 118, 122)
WOOD = (198, 138, 84)
WOOD_D = (162, 104, 58)
WOOD_L = (222, 168, 110)
CREAM = (255, 246, 226)
CAT = (244, 166, 84)
CAT_D = (208, 122, 52)
CAT_L = (255, 226, 182)
PINK = (250, 150, 160)
NOSE = (232, 110, 128)
COFFEE = (110, 64, 36)
COFFEE_D = (84, 46, 24)
COFFEE_L = (150, 96, 54)
MUG = (72, 150, 150)
MUG_D = (50, 118, 122)
RED = (222, 84, 84)
GREEN = (96, 184, 110)
GREEN_D = (64, 148, 84)
GOLD = (250, 198, 64)
WHITE = (255, 255, 255)
SKY = (176, 220, 244)


def b(x0, y0, x1, y1):
    return [x0 * S, y0 * S, x1 * S, y1 * S]


def pts(seq):
    return [(x * S, y * S) for x, y in seq]


class Pen:
    def __init__(self, d):
        self.d = d

    def ell(self, x0, y0, x1, y1, fill, outline=INK, w=5):
        self.d.ellipse(b(x0, y0, x1, y1), fill=fill,
                       outline=outline, width=w * S if outline else 1)

    def rrect(self, x0, y0, x1, y1, r, fill, outline=INK, w=5):
        self.d.rounded_rectangle(b(x0, y0, x1, y1), radius=r * S, fill=fill,
                                 outline=outline, width=w * S if outline else 1)

    def rect(self, x0, y0, x1, y1, fill, outline=None, w=4):
        self.d.rectangle(b(x0, y0, x1, y1), fill=fill,
                         outline=outline, width=w * S if outline else 1)

    def poly(self, seq, fill, outline=INK, w=5):
        self.d.polygon(pts(seq), fill=fill)
        if outline:
            self.d.line(pts(seq + [seq[0]]), fill=outline, width=w * S, joint="curve")

    def line(self, seq, fill=INK, w=6):
        self.d.line(pts(seq), fill=fill, width=w * S, joint="curve")
        for x, y in (seq[0], seq[-1]):
            r = w / 2
            self.d.ellipse(b(x - r, y - r, x + r, y + r), fill=fill)

    def arc(self, x0, y0, x1, y1, a0, a1, fill=INK, w=6):
        self.d.arc(b(x0, y0, x1, y1), a0, a1, fill=fill, width=w * S)

    def pieslice(self, x0, y0, x1, y1, a0, a1, fill, outline=INK, w=5):
        self.d.pieslice(b(x0, y0, x1, y1), a0, a1, fill=fill,
                        outline=outline, width=w * S if outline else 1)

    def wave(self, x0, y0, x1, y1, amp, waves, fill, w=7, phase=0.0):
        seq = []
        for i in range(41):
            t = i / 40
            x = x0 + (x1 - x0) * t + amp * math.sin(phase + t * waves * 2 * math.pi)
            y = y0 + (y1 - y0) * t
            seq.append((x, y))
        self.line(seq, fill, w)


def room(p):
    p.rect(0, 0, W, 700, WALL)
    for i in range(8):  # faint wallpaper dots
        for j in range(5):
            x, y = 70 + i * 128, 70 + j * 128
            p.ell(x - 6, y - 6, x + 6, y + 6, WALL_D, outline=None)
    # window, top-left, morning outside, curtains
    p.rrect(56, 56, 352, 392, 16, SKY, w=8)
    p.ell(252, 92, 326, 166, GOLD, w=5)
    for x, y, rx in [(130, 150, 62), (210, 250, 74), (120, 320, 52)]:
        p.ell(x - rx, y - 24, x + rx, y + 24, WHITE, outline=None)
    p.line([(204, 56), (204, 392)], TEAL_D, 10)
    p.line([(56, 224), (352, 224)], TEAL_D, 10)
    p.poly([(56, 56), (128, 56), (104, 392), (56, 392)], RED, w=6)
    p.poly([(352, 56), (280, 56), (304, 392), (352, 392)], RED, w=6)
    p.rect(40, 392, 368, 416, WOOD, INK, 5)
    # plant on the sill
    p.poly([(150, 392), (162, 348), (216, 348), (228, 392)], TEAL, w=5)
    for dx, dy, r in [(-34, -52, 26), (0, -72, 30), (34, -52, 26), (-16, -34, 22), (18, -34, 22)]:
        p.ell(189 + dx - r, 348 + dy - r * 0.7, 189 + dx + r, 348 + dy + r * 0.7,
              GREEN if dx else GREEN_D, w=4)
    # framed fish picture, top-right: the cat's alibi portrait
    p.rrect(700, 64, 956, 320, 12, WOOD_D, w=8)
    p.rrect(724, 88, 932, 296, 8, CREAM, w=4)
    p.ell(762, 158, 884, 238, TEAL, w=5)
    p.poly([(876, 198), (922, 158), (922, 238)], TEAL_D, w=5)
    p.ell(788, 182, 808, 202, INK, outline=None)
    p.arc(822, 172, 872, 224, 250, 110, TEAL_D, 6)
    for x, y in [(760, 128), (790, 112), (900, 262)]:
        p.ell(x - 11, y - 11, x + 11, y + 11, None, SKY, 5)
    # table: top surface with plank seams, front edge
    p.rect(0, 700, W, H, WOOD)
    p.rect(0, 700, W, 736, WOOD_L)
    p.line([(0, 700), (W, 700)], INK, 7)
    p.line([(0, 736), (W, 736)], WOOD_D, 5)
    for y in (806, 888, 964):
        p.line([(0, y), (W, y)], WOOD_D, 4)
    for x, y in [(120, 772), (880, 850), (300, 928), (700, 768)]:
        p.arc(x - 34, y - 12, x + 34, y + 12, 10, 170, WOOD_D, 4)


def spill(p):
    # coffee puddle spreading from the mug mouth toward the cat
    p.poly([(566, 856), (660, 812), (838, 812), (936, 850), (962, 902),
            (884, 948), (700, 962), (584, 930), (552, 892)], COFFEE, w=5)
    p.poly([(592, 872), (672, 842), (752, 862), (716, 912), (622, 916)],
           COFFEE_L, outline=None)
    # splash droplets flung outward
    for x, y, r in [(580, 806, 13), (548, 858, 10), (972, 812, 12),
                    (946, 756, 9), (640, 968, 11), (852, 972, 9)]:
        p.ell(x - r, y - r * 0.75, x + r, y + r * 0.75, COFFEE, w=3)
    # saucer, abandoned upright, and a spoon flung aside
    p.ell(806, 946, 968, 992, CREAM, w=6)
    p.ell(842, 958, 932, 984, WALL_D, outline=None)
    p.line([(84, 978), (212, 952)], (170, 178, 192), 13)
    p.ell(204, 928, 274, 972, (196, 204, 216), w=5)


def mug_on_side(img):
    """Draw the mug upright on its own layer, tip it over, paste it."""
    layer = Image.new("RGBA", (420 * S, 420 * S), (0, 0, 0, 0))
    q = Pen(ImageDraw.Draw(layer))
    # handle
    q.arc(202, 148, 348, 292, 270, 90, MUG_D, 30)
    # body with a plain heart patch, no lettering
    q.poly([(84, 96), (300, 96), (282, 340), (102, 340)], MUG, w=8)
    q.poly([(84, 96), (300, 96), (296, 156), (88, 156)], MUG_D, outline=None)
    cx, cy, r = 192, 232, 42
    q.ell(cx - r, cy - r * 0.8, cx, cy + r * 0.25, RED, w=4)
    q.ell(cx, cy - r * 0.8, cx + r, cy + r * 0.25, RED, w=4)
    q.poly([(cx - r * 0.92, cy - r * 0.05), (cx + r * 0.92, cy - r * 0.05),
            (cx, cy + r)], RED, outline=None)
    q.line([(cx - r * 0.92, cy - r * 0.02), (cx, cy + r),
            (cx + r * 0.92, cy - r * 0.02)], INK, 4)
    # open mouth, coffee still sloshing at the rim
    q.ell(78, 66, 306, 128, CREAM, w=8)
    q.ell(98, 78, 286, 116, COFFEE, outline=None)
    q.ell(140, 84, 220, 104, COFFEE_L, outline=None)
    # tip it counterclockwise: mouth toward the cat (left), handle up
    tipped = layer.rotate(96, resample=Image.BICUBIC, expand=True)
    img.paste(tipped, (596 * S, 560 * S), tipped)


def cat(p):
    # tail curled neatly around the front, tip twitching up at the side
    p.line([(300, 880), (208, 924), (178, 838), (214, 762)], CAT, 54)
    for x, y in [(212, 888), (192, 828)]:
        p.line([(x - 24, y + 8), (x + 22, y - 10)], CAT_D, 15)
    # haunches + upright pear body, sitting very, very properly
    p.ell(238, 742, 470, 946, CAT, w=7)
    p.ell(392, 742, 606, 946, CAT, w=7)
    p.ell(272, 500, 574, 918, CAT, w=8)
    p.ell(346, 592, 504, 884, CAT_L, outline=None)
    # front legs straight down, paws together like a choirboy;
    # the right paw is stained with coffee. Evidence.
    p.line([(386, 720), (382, 892)], CAT, 62)
    p.line([(468, 720), (474, 892)], CAT, 62)
    p.ell(330, 866, 428, 940, CAT_L, w=7)
    p.ell(426, 866, 524, 940, CAT_L, w=7)
    p.ell(448, 884, 524, 940, COFFEE, outline=None)
    p.arc(426, 866, 524, 940, 0, 180, INK, 6)
    for x in (362, 392, 458, 488):
        p.arc(x - 14, 878, x + 14, 914, 300, 70, INK, 4)
    # collar with a bell: a respectable cat, clearly
    p.arc(330, 478, 520, 610, 25, 155, RED, 28)
    p.ell(404, 562, 448, 606, GOLD, w=5)
    p.line([(414, 588), (438, 588)], INK, 5)
    p.ell(420, 576, 432, 588, INK, outline=None)
    # ears, alert and blameless
    p.poly([(292, 372), (272, 196), (412, 288)], CAT, w=7)
    p.poly([(452, 288), (578, 196), (562, 376)], CAT, w=7)
    p.poly([(306, 340), (296, 244), (378, 300)], PINK, outline=None)
    p.poly([(472, 300), (550, 244), (544, 344)], PINK, outline=None)
    # head, tilted a fraction: who, me?
    p.ell(264, 258, 592, 572, CAT, w=8)
    # forehead tabby stripes
    for x, tilt in [(386, -8), (428, 0), (470, 8)]:
        p.line([(x + tilt, 282), (x, 336)], CAT_D, 14)
    for x, y in [(292, 420), (564, 420)]:
        p.line([(x, y), (x + (26 if x < 428 else -26), y + 12)], CAT_D, 12)
    # muzzle
    p.ell(356, 430, 504, 546, CAT_L, w=5)
    p.poly([(410, 452), (450, 452), (430, 478)], NOSE, w=4)
    # tiny virtuous mouth
    p.arc(392, 462, 432, 506, 20, 160, INK, 6)
    p.arc(428, 462, 468, 506, 20, 160, INK, 6)
    # huge innocent eyes, pupils slid sideways away from the mug
    for cx in (356, 500):
        p.ell(cx - 46, 352, cx + 46, 446, WHITE, w=6)
        p.ell(cx - 34, 372, cx + 6, 430, (84, 160, 96), w=4)
        p.ell(cx - 26, 386, cx - 4, 420, INK, outline=None)
        p.ell(cx - 30, 378, cx - 14, 394, WHITE, outline=None)
    # raised brows: the picture of surprise
    p.arc(310, 316, 402, 366, 205, 335, CAT_D, 9)
    p.arc(454, 316, 546, 366, 205, 335, CAT_D, 9)
    # whiskers, perfectly symmetrical, as if nothing happened
    for dy, tilt in [(-16, -14), (0, 0), (16, 14)]:
        p.line([(348, 472 + dy), (232, 462 + dy + tilt)], INK, 4)
        p.line([(512, 472 + dy), (628, 462 + dy + tilt)], INK, 4)
    p.ell(292, 452, 356, 494, PINK, outline=None)
    p.ell(500, 452, 564, 494, PINK, outline=None)
    # the halo, slightly crooked
    p.ell(336, 150, 524, 206, None, GOLD, 15)
    p.ell(336, 150, 524, 206, None, INK, 3)


def draw():
    img = Image.new("RGB", (W * S, H * S), WALL)
    p = Pen(ImageDraw.Draw(img))
    room(p)
    cat(p)
    spill(p)
    mug_on_side(img)
    # paw prints in coffee, leading from the puddle back to the stained paw
    p = Pen(ImageDraw.Draw(img))
    for cx, cy in [(604, 952), (540, 976)]:
        p.ell(cx - 24, cy - 16, cx + 24, cy + 19, COFFEE_D, outline=None)
        for dx in (-29, -10, 10, 29):
            p.ell(cx + dx - 10, cy - 42, cx + dx + 10, cy - 20, COFFEE_D, outline=None)
    # steam curling up off the spill and the mug mouth
    p.wave(652, 806, 638, 718, 14, 1.6, (186, 178, 170), 10)
    p.wave(912, 660, 926, 574, 14, 1.6, (186, 178, 170), 10, phase=2.0)
    # a few coffee drips still falling from the mug rim
    for x, y, r in [(640, 842, 10), (618, 800, 8)]:
        p.ell(x - r, y - r * 1.3, x + r, y + r * 1.3, COFFEE, w=3)
    return img.resize((W, H), Image.LANCZOS)


def main():
    out = os.environ.get("ENTRY_OUT", "/output/entry.png")
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    draw().save(out, "PNG", optimize=True)
    print(out)


if __name__ == "__main__":
    main()
