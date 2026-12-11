"""Interior pages: one function per illustrated page.

Page space: 612 x 792 pt (8.5 x 11 in trim), y down.  Every illustrated
page is a recto (odd page), so the binding edge is on the left.
"""
import math

from .art import (INTERIOR, Pen, book, broom, cloud, letter, nimbo, person, rubber_duck, squeegee, wrench)
from .doc import IN, MID, OUT, TRIM_H, TRIM_W, guide_rect, text
from .geom import (Path, add, circle, ellipse, lerp, mul, norm, perp, poly, rect, rot, rrect, smooth, sub,
                   wavy_blob, sample_smooth, resample, arc_pts, quad)

# Live area (inside the trim): wider margin on the binding (left) edge.
BIND, OUTER, TOP, BOTTOM = 0.75 * 72, 0.5 * 72, 0.5 * 72, 0.5 * 72
LIVE = (BIND, TOP, TRIM_W - OUTER, TRIM_H - BOTTOM)  # x0, y0, x1, y1
CX = (LIVE[0] + LIVE[2]) / 2.0
CAPTION_Y = 668
FLOOR = 600

# Captions, exactly as supplied, broken into lines for early readers.
COPY = {
    1: ["Nimbo Tries to Help"],
    3: ["Nimbo wanted to find his place", "in the human world.", "‘I know!’ he said. ‘I’ll get a job!’"],
    5: ["The car needed one new wheel.", "Nimbo took off all four."],
    7: ["Nimbo pressed COPY.", "Then he pressed it with all four hands."],
    9: ["Madam, we’ve arrived!", "Wait. This is a cow field."],
    11: ["Nimbo cleaned three little circles.", "The rest of the window", "was still a bubble bath."],
    13: ["Pancakes for one.", "Egg in a cup for two."],
    15: ["Nimbo made a little dough.", "The dough had other plans."],
    17: ["The lighthouse was supposed to guide boats.", "It sent them a giant duck."],
    19: ["One container, coming up!", "QUACK, QUACK, QUACK."],
    21: ["Nimbo dried the dog.", "The dog doubled in size."],
    23: ["They asked for a round hedge.", "Nimbo got carried away."],
    25: ["Nimbo put the books in order.", "House, house, castle."],
    27: ["Nimbo delivered every letter.", "To the same house."],
    29: ["Everyone helped tidy up.", "Nimbo handed out four brushes at once.", "‘Got any more?’"],
    31: ["What job should Nimbo try next?", "Draw Nimbo’s next job.", "What goes wrong this time?"],
}

JOBS = {5: "Mechanic", 7: "Office worker", 9: "Taxi driver", 11: "Window cleaner", 13: "Waiter", 15: "Cook",
        17: "Lighthouse keeper", 19: "Crane operator", 21: "Dog groomer", 23: "Gardener", 25: "Librarian",
        27: "Mail carrier"}


def caption(lines, y=CAPTION_Y, size=24, leading=31):
    return text(CX, y, lines, role="body", size=size, leading=leading, name="Caption")


def label(x, y, s, size=14, role="displaybold", name="Label"):
    return text(x, y, s, role=role, size=size, name=name)


def floor_line(pen, y=FLOOR, x0=LIVE[0] + 6, x1=LIVE[2] - 6):
    pen.stroke(Path().move((x0, y)).line((x1, y)), MID)


def tire(pen, c, r):
    pen.fill(circle(c, r), "W", OUT)
    pen.fill(circle(c, r * 0.6), "W", MID)
    pen.fill(circle(c, r * 0.2), "W", IN + 0.4)
    for k in range(5):
        a = -math.pi / 2 + k * 2 * math.pi / 5
        pen.fill(circle(add(c, (math.cos(a) * r * 0.38, math.sin(a) * r * 0.38)), r * 0.06), "W", IN)


def grass(pen, x, y, s=1.0):
    pen.stroke(smooth([(x - 8 * s, y), (x - 6 * s, y - 10 * s), (x - 9 * s, y - 18 * s)], closed=False), IN)
    pen.stroke(smooth([(x, y), (x + 1 * s, y - 14 * s), (x - 1 * s, y - 24 * s)], closed=False), IN)
    pen.stroke(smooth([(x + 8 * s, y), (x + 7 * s, y - 10 * s), (x + 11 * s, y - 17 * s)], closed=False), IN)


def star(pen, c, r):
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        rr = r if k % 2 == 0 else r * 0.5
        pts.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    pen.fill(smooth(pts, tension=0.25), "W", IN + 0.6)


def sheet(pen, c, ang, w=44, h=56, lines=2):
    loc = lambda p: add(c, rot(p, ang))
    pen.fill(rrect(-w / 2, -h / 2, w, h, 3).map(loc), "W", MID)
    for k in range(lines):
        y = -h / 2 + 14 + k * 10
        pen.stroke(Path().move((-w / 2 + 8, y)).line((w / 2 - 8 - (k % 2) * 10, y)).map(loc), IN - 0.4)


# =====================================================================
# Page 1 - Title page
# =====================================================================

def p01(ab):
    ab.add("Type", text(CX, 150, ["Nimbo", "Tries to Help"], role="displaybold", size=60, leading=66,
                        name="Title"))
    arms = [{"hand": (-148, 262), "type": "wave", "bend": 14},
            {"hand": (156, 262), "type": "wave", "bend": -14},
            {"hand": (-176, 156), "type": "wave", "bend": -10},
            {"hand": (182, 156), "type": "wave", "bend": 10}]
    items, _ = nimbo(CX + 6, 610, 1.05, arms=arms, expr="happy", look=(0.1, 0.2))
    ab.add("Artwork", items)


# =====================================================================
# Page 3 - Opening: the job board
# =====================================================================

def icon_wrench(pen, c):
    wrench(c, 62, -0.7, pen, w=10)


def icon_hat(pen, c):
    pen.fill(wavy_blob(add(c, (0, -8)), 24, 15, 5, 0.18), "W", MID)
    pen.fill(rrect(c[0] - 18, c[1] + 2, 36, 14, 3), "W", MID)


def icon_car(pen, c):
    x, y = c
    body = smooth([(x - 34, y + 10), (x - 34, y - 2), (x - 18, y - 6), (x - 10, y - 20), (x + 12, y - 20),
                   (x + 22, y - 6), (x + 34, y - 2), (x + 34, y + 10)], tension=0.4)
    pen.fill(body, "W", MID)
    pen.fill(circle((x - 18, y + 11), 8), "W", MID)
    pen.fill(circle((x + 18, y + 11), 8), "W", MID)


def icon_cup(pen, c):
    x, y = c
    pen.fill(Path().move((x - 18, y - 12)).line((x + 18, y - 12)).curve((x + 18, y + 8), (x + 10, y + 16),
                                                                       (x, y + 16))
             .curve((x - 10, y + 16), (x - 18, y + 8), (x - 18, y - 12)).close(), "W", MID)
    pen.stroke(smooth([(x + 18, y - 6), (x + 28, y - 4), (x + 26, y + 6), (x + 15, y + 6)], closed=False), MID)


def icon_flower(pen, c):
    x, y = c
    pen.stroke(Path().move((x, y + 22)).line((x, y)), MID)
    for k in range(5):
        a = k * 2 * math.pi / 5 - math.pi / 2
        pen.fill(circle((x + 9 * math.cos(a), y - 6 + 9 * math.sin(a)), 7), "W", IN + 0.4)
    pen.fill(circle((x, y - 6), 6), "W", IN + 0.4)


def p03(ab):
    pen = Pen()
    floor_line(pen)
    # board on two legs
    bx, by, bw, bh = 66, 128, 290, 290
    for lx in (bx + 40, bx + bw - 40):
        pen.fill(rrect(lx - 8, by + bh - 20, 16, FLOOR - (by + bh) + 20, 4), "W", MID + 0.6)
    pen.fill(rrect(bx - 10, by - 10, bw + 20, bh + 20, 12), "W", OUT)
    pen.fill(rrect(bx + 4, by + 4, bw - 8, bh - 8, 6), "W", MID)
    # header strip
    pen.fill(rrect(bx + 80, by - 30, bw - 160, 44, 10), "W", OUT)
    icons = [icon_wrench, icon_hat, icon_car, icon_cup, lambda p, c: letter(c, 52, 34, 0, p),
             icon_flower]
    for k, fn in enumerate(icons):
        col, row = k % 3, k // 3
        cx = bx + 55 + col * 90
        cy = by + 90 + row * 120
        ang = (-0.06, 0.05, -0.03, 0.04, -0.05, 0.06)[k]
        card = rrect(-36, -44, 72, 88, 6).map(lambda p: add((cx, cy), rot(p, ang)))
        pen.fill(card, "W", MID + 0.4)
        pen.fill(circle(add((cx, cy), rot((0, -36), ang)), 5), "W", IN)
        fn(pen, (cx, cy + 6))
    ab.add("Type", label(bx + bw / 2, by + 1, "JOBS", 24))
    arms = [{"hand": (-178, 236), "type": "point", "bend": 16},
            {"hand": (150, 252), "type": "wave", "bend": -14},
            {"hand": (-146, 52), "type": "paw", "bend": -8},
            {"hand": (140, 44), "type": "paw", "bend": 8}]
    items, _ = nimbo(458, FLOOR, 0.84, arms=arms, expr="happy", look=(-0.8, 0.45))
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[3]))


# =====================================================================
# Page 5 - Mechanic
# =====================================================================

def car_side(pen, x0, y0, w, h, wheels=True, occupants=None, rear=(0.17, 0.39), front=(0.43, 0.64)):
    """Simple side-view car facing right.  (x0, y0): bottom-left of the body.

    occupants(pen) is called after the windows and before the lower body, so
    anyone sitting inside is tucked behind the doors.  Returns wheel centres."""
    x1 = x0 + w
    wr = h * 0.3
    wa, wb = x0 + w * 0.2, x1 - w * 0.2
    yb = y0
    yt = y0 - h * 0.48     # beltline
    roof = y0 - h
    # cabin (above the beltline)
    cab = Path().move((x0 + w * 0.1, yt + 4))
    cab.curve((x0 + w * 0.14, roof + 6), (x0 + w * 0.2, roof), (x0 + w * 0.3, roof))
    cab.line((x0 + w * 0.5, roof))
    cab.curve((x0 + w * 0.6, roof), (x0 + w * 0.66, roof + 8), (x0 + w * 0.74, yt + 4)).close()
    pen.fill(cab, "W", OUT)
    wy0, wy1 = roof + 12, yt + 2
    pen.fill(smooth([(x0 + w * rear[0], wy1), (x0 + w * (rear[0] + 0.05), wy0), (x0 + w * rear[1], wy0),
                     (x0 + w * rear[1], wy1)], tension=0.2), "W", MID)
    pen.fill(smooth([(x0 + w * front[0], wy1), (x0 + w * front[0], wy0), (x0 + w * (front[1] - 0.08), wy0),
                     (x0 + w * front[1], wy1)], tension=0.2), "W", MID)
    if occupants:
        occupants(pen)
    body = Path().move((x0 + 6, yb))
    body.line((wa - wr - 6, yb))
    body.curve((wa - wr - 6, yb - wr * 1.4), (wa + wr + 6, yb - wr * 1.4), (wa + wr + 6, yb))
    body.line((wb - wr - 6, yb))
    body.curve((wb - wr - 6, yb - wr * 1.4), (wb + wr + 6, yb - wr * 1.4), (wb + wr + 6, yb))
    body.line((x1 - 4, yb))
    body.curve((x1 + 4, yb), (x1 + 6, yt + 16), (x1 - 4, yt + 12))
    body.curve((x1 - 30, yt), (x0 + w * 0.8, yt - 2), (x0 + w * 0.7, yt - 2))
    body.line((x0 + w * 0.12, yt - 2))
    body.curve((x0 + 10, yt), (x0, yt + 6), (x0, yt + 22))
    body.line((x0, yb - 10))
    body.curve((x0, yb - 2), (x0 + 2, yb), (x0 + 6, yb))
    pen.fill(body.close(), "W", OUT)
    pen.stroke(Path().move((x0 + w * 0.41, yt + 2)).line((x0 + w * 0.41, yb - wr * 0.3)), IN)
    pen.fill(rrect(x0 + w * 0.45, yt + 12, 22, 7, 3.5), "W", IN)
    pen.fill(rrect(x0 + w * 0.2, yt + 12, 22, 7, 3.5), "W", IN)
    pen.fill(ellipse((x1 - 8, yt + 22), 7, 9), "W", IN + 0.4)
    pen.fill(rrect(x0 - 2, yt + 16, 10, 16, 4), "W", IN + 0.4)
    centers = [(wa, yb), (wb, yb)]
    if wheels:
        for c in centers:
            tire(pen, c, wr)
    return centers, wr


def p05(ab):
    pen = Pen()
    floor_line(pen)
    # two-post lift on the right
    lx0, lx1 = 338, 562
    for px in (lx0, lx1):
        pen.fill(rrect(px - 13, 196, 26, FLOOR - 196, 6), "W", OUT)
        pen.fill(rrect(px - 22, FLOOR - 14, 44, 14, 4), "W", MID)
    pen.fill(rrect(lx0 - 16, 186, lx1 - lx0 + 32, 16, 6), "W", MID + 0.6)
    for px, d in ((lx0, 1), (lx1, -1)):
        pen.fill(rrect(min(px, px + d * 60) - 2, 384, 64, 11, 5), "W", MID)
        pen.fill(rrect(px - 15, 376, 30, 24, 5), "W", MID + 0.4)
    centers, wr = car_side(pen, lx0 + 4, 380, lx1 - lx0 - 8, 128, wheels=False)
    for c in centers:
        pen.fill(circle((c[0], c[1] - 5), wr * 0.55), "W", MID)
        pen.fill(circle((c[0], c[1] - 5), wr * 0.18), "W", IN)
    # the four old wheels, standing neatly in a row
    r = 27
    for x in (lx0 + 30, lx0 + 86, lx0 + 142, lx0 + 198):
        tire(pen, (x, FLOOR - r), r)
    new_c = (40, 84)

    def new_wheel(xf, hp, d):
        p = Pen()
        tire(p, xf.p(new_c), 44 * 0.88)
        return p.items

    def hold_wrench(xf, hp, d):
        p = Pen()
        wrench(xf.p(add(hp, (4, 30))), 92, -1.75, p, w=13)
        return p.items

    arms = [{"hand": (-118, 270), "type": "paw", "bend": 14},
            {"hand": (168, 244), "type": "grip", "bend": -14},
            {"hand": (-30, 72), "type": "grip", "behind": False, "bend": 10, "dir": (1, 0.2)},
            {"hand": (116, 76), "type": "grip", "behind": False, "bend": -6, "dir": (-1, 0.2)}]
    items, _ = nimbo(200, FLOOR, 0.88, arms=arms, expr="oops", hat="cap", look=(0.8, 0.3),
                     props={1: hold_wrench, 2: new_wheel}, sweat=True)
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[5]))


# =====================================================================
# Page 7 - Office worker
# =====================================================================

def p07(ab):
    pen = Pen()
    floor_line(pen)
    # copier
    x0, x1, top = 66, 236, 360
    pen.fill(rrect(x0, top + 26, x1 - x0, FLOOR - top - 26, 10), "W", OUT)
    pen.fill(rrect(x0 - 6, top, x1 - x0 + 12, 30, 8), "W", OUT)
    pen.fill(rrect(x0 + 18, top + 70, x1 - x0 - 36, 28, 6), "W", MID)       # paper drawer
    pen.fill(rrect(x0 + 18, top + 120, x1 - x0 - 36, 28, 6), "W", MID)
    pen.fill(rrect(x0 + 60, top + 79, 50, 10, 5), "W", IN)
    pen.fill(rrect(x0 + 60, top + 129, 50, 10, 5), "W", IN)
    pen.fill(rrect(x0 + 18, FLOOR - 34, x1 - x0 - 36, 20, 6), "W", MID)
    # control panel with big COPY button
    panel = smooth([(x1 - 30, top + 4), (x1 + 40, top + 18), (x1 + 44, top + 54), (x1 - 30, top + 54)],
                   tension=0.25)
    pen.fill(panel, "W", OUT)
    pen.fill(ellipse((x1 + 14, top + 34), 22, 14), "W", MID + 0.4)
    # output tray on the left and the river of paper
    pen.fill(poly([(x0 - 4, top + 40), (x0 - 40, top + 54), (x0 - 40, top + 62), (x0 - 2, top + 56)]), "W", MID)
    stream = sample_smooth([(x0 - 24, top + 44), (80, 300), (150, 190), (280, 120), (420, 110), (520, 170),
                            (556, 290), (540, 420), (520, 520)], closed=False, per=12)
    pts = resample(stream, 38)
    for i, p in enumerate(pts[1:-1]):
        nxt = pts[min(i + 2, len(pts) - 1)]
        ang = math.atan2(nxt[1] - p[1], nxt[0] - p[0]) + (0.25 if i % 2 else -0.2)
        sheet(pen, p, ang, 40, 52)
    # pile on the floor
    for c, a in (((470, 586), 0.2), ((520, 590), -0.35), ((548, 578), 0.5), ((300, 592), -0.15)):
        sheet(pen, c, a + math.pi / 2, 40, 52, 1)
    # Nimbo: all four hands piled on the button (two arms reach round from behind)
    bp = (x1 + 14, top + 34)
    s = 0.9
    nx = 398
    loc = lambda p: ((nx - p[0]) / s, (FLOOR - p[1]) / s)  # page -> local (flipped)
    h0 = loc((bp[0] + 6, bp[1] - 30))
    h1 = loc((bp[0] - 4, bp[1] - 8))
    h2 = loc((bp[0] + 16, bp[1] + 26))
    h3 = loc((bp[0] + 4, bp[1] + 8))
    arms = [{"hand": h0, "type": "flat", "behind": True, "bend": 40, "dir": (0.5, -1)},
            {"hand": h1, "type": "flat", "behind": False, "bend": -10, "dir": (0.6, -1)},
            {"hand": h2, "type": "flat", "behind": True, "bend": -30, "dir": (0.7, -0.7)},
            {"hand": h3, "type": "flat", "behind": False, "bend": -10, "dir": (0.7, -1)}]

    def head_sheet(xf):
        p = Pen()
        sheet(p, xf.p((10, 262)), 0.28, 46, 58)
        return p.items

    items, _ = nimbo(nx, FLOOR, s, flip=True, arms=arms, expr="oops", wear=("tie",), look=(0.9, -0.2),
                     extra_front=head_sheet)
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", label((x0 + x1) / 2, top + 54, "COPY", 18))
    ab.add("Type", caption(COPY[7]))


# =====================================================================
# Page 9 - Taxi driver
# =====================================================================

def cow(pen, x, y, s=1.0, head_at=None, neck_to=None):
    """Side-view cow standing at ground (x, y), facing right.

    head_at: draw the head there; neck_to: stretch the neck toward a head drawn elsewhere."""
    S = lambda p: (x + p[0] * s, y + p[1] * s)
    P = lambda path: path.map(S)
    for lx in (-58, 30):
        pen.fill(P(rrect(lx + 10, -70, 20, 70, 8)), "W", MID)
    end = neck_to or head_at or S((98, -170))
    nb = S((50, -132))
    neck = smooth([add(nb, (-22 * s, -26 * s)), add(lerp(nb, end, 0.5), (-4 * s, -30 * s)), add(end, (-6 * s, -24 * s)),
                   add(end, (6 * s, 22 * s)), add(lerp(nb, end, 0.5), (6 * s, 28 * s)), add(nb, (12 * s, 34 * s))],
                  tension=0.7)
    pen.fill(neck, "W", OUT)
    pen.fill(P(smooth([(-78, -150), (-20, -158), (48, -150), (72, -118), (66, -76), (20, -66), (-50, -66),
                       (-84, -84)], tension=0.7)), "W", OUT)
    for lx in (-70, 18):
        pen.fill(P(rrect(lx, -76, 22, 76, 8)), "W", MID + 0.6)
        pen.fill(P(rrect(lx - 2, -14, 26, 14, 5)), "W", MID)
    pen.fill(P(smooth([(-50, -146), (-22, -150), (-14, -126), (-36, -112), (-56, -124)], tension=0.8)), "W", IN + 0.4)
    pen.fill(P(smooth([(12, -104), (34, -110), (40, -88), (18, -82)], tension=0.8)), "W", IN + 0.4)
    pen.stroke(P(smooth([(-82, -140), (-100, -120), (-102, -92)], closed=False)), MID)
    pen.fill(P(ellipse((-103, -86), 6, 9)), "W", IN)
    if head_at:
        cow_head(pen, head_at, s * 0.9)


def cow_head(pen, c, s=1.0):
    x, y = c
    S = lambda p: (x + p[0] * s, y + p[1] * s)
    P = lambda path: path.map(S)
    pen.fill(P(ellipse((-24, -32), 9, 15, -0.9)), "W", MID)   # horn
    pen.fill(P(ellipse((-36, -14), 20, 9, 0.35)), "W", MID)   # ear
    pen.fill(P(smooth([(-26, -28), (6, -34), (34, -20), (44, 8), (30, 26), (-6, 26), (-24, 8)], tension=0.8)),
             "W", OUT)
    pen.fill(P(smooth([(16, -8), (44, -6), (54, 10), (44, 28), (14, 30), (6, 12)], tension=0.8)), "W", MID + 0.4)
    pen.solid(P(ellipse((36, 6), 3, 4.5)), "pupil")
    pen.solid(P(ellipse((46, 10), 3, 4.5)), "pupil")
    pen.solid(P(ellipse((6, -10), 4.2, 5.2)), "pupil")
    pen.stroke(P(smooth([(0, -20), (8, -22), (14, -19)], closed=False)), IN)


def p09(ab):
    pen = Pen()
    road = 600
    pen.stroke(smooth([(LIVE[0] + 4, 262), (180, 244), (360, 258), (572, 238)], closed=False), MID)
    for fx in range(80, 571, 82):
        pen.fill(rrect(fx - 7, 284, 14, 130, 4), "W", MID)
    for fy in (306, 352):
        pen.fill(rrect(LIVE[0] + 4, fy, LIVE[2] - LIVE[0] - 8, 10, 4), "W", MID)
    for gx, gy in ((556, 420), (92, 410)):
        grass(pen, gx, gy)
    pen.stroke(Path().move((LIVE[0] + 4, road + 18)).line((LIVE[2] - 4, road + 18)), MID)
    tx0, tw, th = 146, 400, 214
    road_line = road + 18
    road = road_line - th * 0.3          # car body bottom sits a wheel-radius above the road
    pen.fill(rrect(tx0 + tw * 0.32, road - th - 24, 76, 28, 8), "W", MID + 0.6)   # roof sign
    yt = road - th * 0.48
    sx = tx0 + tw * 0.355

    def passenger(p):
        items, _ = person(sx, yt - 4, 0.62, hair="bun", glasses=True, expr="o",
                          look=(-1, 0), arms=[(-30, 30), (30, 30)], legs=False)
        p.extend(items)
        p.fill(rrect(sx - 28, yt - 14, 56, 34, 6), "W", MID)       # suitcase hugged on her lap
        p.fill(rrect(sx - 10, yt - 22, 20, 10, 4), "W", IN + 0.4)

    car_side(pen, tx0, road, tw, th, occupants=passenger, rear=(0.15, 0.43), front=(0.46, 0.66))
    # a cow outside, looking in through the open window
    cow(pen, 128, road_line - 2, 0.86, head_at=(tx0 + tw * 0.2, yt - 26))
    arms = [{"hand": (-126, 268), "type": "wave", "bend": 14},
            {"hand": (156, 240), "type": "wave", "bend": -12},
            {"hand": (-142, 60), "type": "paw", "bend": -8},
            {"hand": (148, 62), "type": "paw", "bend": 8}]
    items, _ = nimbo(486, road_line + 14, 0.6, arms=arms, expr="happy", hat="taxi", look=(-0.8, 0.1))
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", label(tx0 + tw * 0.32 + 38, road - th - 4, "TAXI", 16))
    ab.add("Type", caption(COPY[9]))


# =====================================================================
# Page 11 - Skyscraper window cleaner
# =====================================================================

def p11(ab):
    pen = Pen()
    base = 622
    for x, w, h in ((440, 46, 120), (482, 40, 170), (518, 50, 100), (562, 14, 140)):
        pen.fill(rect(x, base - h, w, h), "W", MID)
    for x, w, h in ((482, 40, 170),):
        for k in range(3):
            pen.fill(rect(x + 10, base - h + 18 + k * 34, 20, 16), "W", IN)
    # building facade
    fx0, fx1 = LIVE[0], 436
    pen.fill(rect(fx0, LIVE[1] + 4, fx1 - fx0, base - LIVE[1] - 4), "W", OUT)
    wx0, wy0, wx1, wy1 = 80, 64, 410, 420
    pen.fill(rrect(wx0 - 10, wy0 - 10, wx1 - wx0 + 20, wy1 - wy0 + 20, 6), "W", OUT)
    pen.fill(rect(wx0, wy0, wx1 - wx0, wy1 - wy0), "W", MID)
    # office worker inside, staring up at the face in the foam
    items, _ = person(152, 376, 0.74, hair="curly", expr="o", look=(0.7, -1), arms=[(-30, 60), (36, -30)],
                      legs=False, tie=True, shirt="collar")
    pen.extend(items)
    pen.fill(rect(wx0, 392, wx1 - wx0, wy1 - 392), "W", MID)   # window sill
    foam = wavy_blob((262, 176), 156, 102, 13, 0.11, phase=0.15)
    for c, r in (((270, 140), 38), ((196, 178), 30), ((344, 178), 30)):
        foam.extend(circle(c, r).reversed())
    pen.items.append({"kind": "path", "path": foam, "fill": "W", "stroke": "K", "sw": MID + 0.6,
                      "evenodd": True, "name": "Foam"})
    for c, r in (((380, 300), 10), ((398, 326), 6), ((226, 300), 8), ((100, 76), 7)):
        pen.fill(circle(c, r), "W", IN + 0.4)
    # cleaning platform hanging on cables
    py = 556
    for cx_ in (140, 420):
        pen.stroke(Path().move((cx_, LIVE[1] + 4)).line((cx_, py - 70)), MID)
    pen.fill(rrect(120, py - 76, 320, 12, 6), "W", MID + 0.6)
    for rx in (128, 432):
        pen.fill(rrect(rx - 5, py - 70, 10, 72, 4), "W", MID)

    def hold_squeegee(xf, hp, d):
        p = Pen()
        squeegee(xf.p(add(hp, (0, 10))), 0.5, p, 110)
        return p.items

    def bucket(xf, hp, d):
        p = Pen()
        c = xf.p(add(hp, (0, -34)))
        p.fill(wavy_blob((c[0], c[1] - 20), 24, 9, 6, 0.3), "W", IN + 0.4)
        p.fill(Path().move((c[0] - 22, c[1] - 18)).line((c[0] + 22, c[1] - 18)).line((c[0] + 17, c[1] + 22))
               .line((c[0] - 17, c[1] + 22)).close(), "W", MID + 0.4)
        p.stroke(smooth([(c[0] - 21, c[1] - 16), (c[0], c[1] - 46), (c[0] + 21, c[1] - 16)], closed=False), IN)
        return p.items

    arms = [{"hand": (-120, 256), "type": "wave", "bend": 12},
            {"hand": (172, 268), "type": "grip", "bend": -12},
            {"hand": (-156, 80), "type": "grip", "bend": -8},
            {"hand": (150, 96), "type": "paw", "bend": 8}]
    items, _ = nimbo(318, py + 2, 0.7, flip=True, arms=arms, expr="oops", hat="hard", look=(0.6, 0.7),
                     props={1: hold_squeegee, 2: bucket})
    pen.extend(items)
    pen.fill(rrect(110, py, 340, 18, 6), "W", OUT)                    # deck
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[11]))


# =====================================================================
# Page 13 - Waiter
# =====================================================================

def p13(ab):
    pen = Pen()
    floor_line(pen)
    ty = 420
    # customers sit behind the table
    a_items, _ = person(84, 330, 0.9, hair="short", expr="o", look=(1, -1), arms=[(-30, 80), (40, 80)],
                        legs=False, shirt="collar")
    b_items, _ = person(304, 330, 0.9, hair="long", expr="grin", look=(0.2, 1), arms=[(-40, 80), (34, 80)],
                        legs=False)
    pen.extend(a_items)
    pen.extend(b_items)
    # table with a scalloped cloth
    pen.fill(rrect(LIVE[0] + 4, ty, 350, 16, 6), "W", OUT)
    cloth = Path().move((LIVE[0] + 10, ty + 16)).line((LIVE[0] + 348, ty + 16))
    xs = [LIVE[0] + 348 - k * 338 / 7.0 for k in range(8)]
    cloth.line((xs[0], ty + 92))
    for a_, b_ in zip(xs, xs[1:]):
        m = (a_ + b_) / 2
        cloth.curve((a_ - 4, ty + 106), (b_ + 4, ty + 106), (b_, ty + 92))
    cloth.close()
    pen.fill(cloth, "W", OUT)
    for x in (LIVE[0] + 30, LIVE[0] + 330):
        pen.fill(rrect(x - 7, ty + 100, 14, FLOOR - ty - 100, 4), "W", MID)
    # towering pancakes for one
    px = 196
    pen.fill(ellipse((px, ty - 6), 78, 10), "W", MID + 0.4)
    y = ty - 12
    for k in range(11):
        off = (0, 3, -2, 4, 0, -4, 2, 5, -1, 3, 0)[k]
        pen.fill(rrect(px - 62 + off, y - 22, 124, 22, 11), "W", MID + 0.4)
        y -= 21
    pen.fill(rrect(px - 14, y - 12, 28, 16, 4), "W", MID)               # butter
    pen.fill(smooth([(px - 50, y + 2), (px - 54, y + 30), (px - 44, y + 34), (px - 40, y + 10)], tension=0.6),
             "W", IN + 0.4)
    # egg in a teacup for two
    cx_ = 330
    pen.fill(ellipse((cx_, ty - 4), 44, 8), "W", MID)
    cup = Path().move((cx_ - 34, ty - 58)).line((cx_ + 34, ty - 58)).curve((cx_ + 34, ty - 24), (cx_ + 18, ty - 10),
                                                                         (cx_, ty - 10))
    cup.curve((cx_ - 18, ty - 10), (cx_ - 34, ty - 24), (cx_ - 34, ty - 58)).close()
    pen.stroke(smooth([(cx_ + 32, ty - 48), (cx_ + 50, ty - 46), (cx_ + 48, ty - 28), (cx_ + 26, ty - 24)],
                      closed=False), MID + 0.6)
    pen.fill(wavy_blob((cx_ + 2, ty - 62), 46, 16, 7, 0.16), "W", MID)  # egg white flopping over
    pen.fill(cup, "W", OUT)
    pen.fill(circle((cx_ + 6, ty - 70), 13), "W", MID)                   # yolk
    # Nimbo the waiter with a towel and an empty tray
    def tray(xf, hp, d):
        p = Pen()
        c = xf.p(add(hp, (0, 14)))
        p.fill(ellipse(c, 44, 8), "W", MID + 0.6)
        return p.items

    def towel(xf, hp, d):
        p = Pen()
        c = xf.p(add(hp, (0, -18)))
        p.fill(rrect(c[0] - 16, c[1] - 14, 32, 52, 5), "W", MID)
        p.stroke(Path().move((c[0] - 12, c[1] + 30)).line((c[0] + 12, c[1] + 30)), IN)
        return p.items

    arms = [{"hand": (-104, 262), "type": "flat", "bend": 12, "dir": (0, 1)},
            {"hand": (162, 214), "type": "paw", "bend": -12},
            {"hand": (-150, 70), "type": "paw", "bend": -8},
            {"hand": (154, 80), "type": "grip", "bend": 8}]
    items, _ = nimbo(458, FLOOR, 0.8, flip=True, arms=arms, expr="oops", wear=("bow",), look=(0.9, 0.2),
                     props={0: tray, 3: towel}, sweat=True)
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[13]))


# =====================================================================
# Page 15 - Cook
# =====================================================================

def p15(ab):
    pen = Pen()
    floor_line(pen)
    ct = 446
    dough = wavy_blob((186, ct - 168), 112, 136, 9, 0.06, phase=-0.3)
    pen.fill(dough, "W", OUT)
    for a_ in (((132, ct - 230), (150, ct - 240), (170, ct - 232)), ((210, ct - 170), (230, ct - 180), (248, ct - 170)),
               ((128, ct - 130), (146, ct - 138), (164, ct - 130)), ((200, ct - 260), (214, ct - 268), (228, ct - 262))):
        pen.stroke(smooth(list(a_), closed=False), IN)
    hc = (190, ct - 318)
    pen.fill(wavy_blob(add(hc, (-8, -36)), 48, 30, 6, 0.16, phase=0.3, ang=-0.2), "W", OUT)
    pen.fill(rrect(-40, -16, 80, 28, 6).map(lambda p: add(hc, rot(p, -0.2))), "W", OUT)
    pen.fill(rrect(LIVE[0] + 4, ct, 290, 18, 6), "W", OUT)
    pen.fill(rect(LIVE[0] + 12, ct + 18, 274, FLOOR - ct - 18), "W", OUT)
    for dx in (0, 136):
        pen.fill(rrect(LIVE[0] + 24 + dx, ct + 34, 114, FLOOR - ct - 50, 6), "W", MID)
    pen.fill(circle((LIVE[0] + 124, ct + 86), 5), "W", IN)
    pen.fill(circle((LIVE[0] + 172, ct + 86), 5), "W", IN)
    bowl = Path().move((92, ct - 64)).line((290, ct - 64)).curve((290, ct - 10), (242, ct), (191, ct))
    bowl.curve((140, ct), (92, ct - 10), (92, ct - 64)).close()
    pen.fill(bowl, "W", OUT)
    pen.fill(rrect(84, ct - 72, 214, 14, 7), "W", MID + 0.6)
    for c, r in (((330, 170), 9), ((80, 200), 7), ((316, 130), 6)):
        pen.fill(wavy_blob(c, r, r, 5, 0.3), "W", IN)
    s = 0.92
    nx = 432
    gy = FLOOR - 70
    pen.fill(rrect(nx - 80, gy, 160, 16, 6), "W", OUT)                    # step stool
    for lx in (nx - 64, nx + 50):
        pen.fill(rrect(lx, gy + 16, 14, FLOOR - gy - 16, 4), "W", MID)
    pen.stroke(Path().move((nx - 56, gy + 46)).line((nx + 56, gy + 46)), MID)
    to_local = lambda p: ((nx - p[0]) / s, (gy - p[1]) / s)
    hands = [to_local(p) for p in ((300, ct - 216), (310, ct - 150), (304, ct - 90))]
    arms = [{"hand": hands[0], "type": "flat", "behind": True, "bend": 24, "dir": (1, 0.25)},
            {"hand": hands[1], "type": "flat", "bend": -8, "dir": (1, 0.05)},
            {"hand": hands[2], "type": "flat", "behind": True, "bend": -16, "dir": (1, -0.1)},
            {"hand": (148, 44), "type": "paw", "bend": 8}]
    items, _ = nimbo(nx, gy, s, flip=True, arms=arms, expr="oops", wear=("apron",), look=(0.7, 0.8),
                     sweat=True)
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[15]))


# =====================================================================
# Page 17 - Lighthouse keeper (dusk)
# =====================================================================

def duck_silhouette(c, s, flip=False):
    f = -1 if flip else 1
    S = lambda p: (c[0] + p[0] * s * f, c[1] + p[1] * s)
    body = smooth([(-60, 10), (-66, -26), (-40, -20), (-6, -18), (10, -40), (8, -66), (30, -84), (56, -76),
                   (64, -58), (84, -54), (84, -44), (62, -40), (54, -24), (58, 0), (40, 24), (-30, 28)],
                  tension=0.75)
    return body.map(S)


def p17(ab):
    pen = Pen()
    lhx = 180
    # moon and stars at dusk
    moon = Path().move((548, 54)).curve((516, 60), (500, 100), (526, 124))
    moon.curve((498, 116), (488, 72), (548, 54)).close()
    pen.fill(moon, "W", MID)
    for c, r in (((372, 64), 9), ((446, 46), 7), ((96, 70), 8), ((300, 40), 6)):
        star(pen, c, r)
    # light beam to the cloud
    lamp = (238, 270)
    pen.stroke(Path().move((278, 250)).line((360, 150)), MID)
    pen.stroke(Path().move((278, 300)).line((380, 318)), MID)
    # cloud with a giant duck shadow
    cl = wavy_blob((462, 228), 118, 98, 11, 0.12, phase=0.1)
    pen.fill(cl, "W", OUT)
    pen.fill(duck_silhouette((450, 262), 1.05), "W", MID + 0.6)
    pen.fill(circle((484, 186), 6), "W", IN)
    # sea, rocks and a puzzled little boat
    for y, x0, x1 in ((560, 320, 576), (594, 300, 576), (628, 330, 560)):
        pts = []
        for k in range(9):
            pts.append((x0 + (x1 - x0) * k / 8.0, y + (6 if k % 2 else -6)))
        pen.stroke(smooth(pts, closed=False), IN + 0.4)
    boat = Path().move((420, 540)).line((500, 540)).curve((494, 556), (484, 562), (470, 562)).line((444, 562))
    boat.curve((432, 562), (424, 554), (420, 540)).close()
    pen.fill(poly([(462, 536), (462, 476), (496, 532)]), "W", MID)
    pen.fill(boat, "W", MID + 0.6)
    # tower
    top_y, bot_y = 352, 600
    tw0, tw1 = 74, 104
    tower = poly([(lhx - tw0, top_y), (lhx + tw0, top_y), (lhx + tw1, bot_y), (lhx - tw1, bot_y)])
    pen.fill(tower, "W", OUT)
    for y0_, y1_ in ((400, 440), (500, 540)):
        w0 = tw0 + (tw1 - tw0) * (y0_ - top_y) / (bot_y - top_y)
        w1 = tw0 + (tw1 - tw0) * (y1_ - top_y) / (bot_y - top_y)
        pen.fill(poly([(lhx - w0, y0_), (lhx + w0, y0_), (lhx + w1, y1_), (lhx - w1, y1_)]), "W", MID)
    pen.fill(Path().move((lhx - 20, bot_y)).line((lhx - 20, 566)).curve((lhx - 20, 548), (lhx + 20, 548),
                                                                       (lhx + 20, 566)).line((lhx + 20, bot_y)).close(),
             "W", MID)
    pen.fill(rrect(lhx - 12, 456, 24, 30, 12), "W", MID)
    for c, rx, ry in (((86, 604), 44, 22), ((150, 616), 52, 18), ((262, 606), 50, 22), ((320, 618), 30, 14)):
        pen.fill(ellipse(c, rx, ry), "W", MID + 0.6)
    # lantern room
    rx0, rx1, ry0, ry1 = lhx - 96, lhx + 96, 196, 340
    pen.fill(Path().move((rx0 - 6, ry0)).curve((rx0 + 10, 120), (rx1 - 10, 120), (rx1 + 6, ry0)).close(), "W", OUT)
    pen.fill(circle((lhx, 128), 12), "W", MID)
    pen.fill(rect(rx0, ry0, rx1 - rx0, ry1 - ry0), "W", OUT)
    # lamp housing under the tea towel (right side of the room)
    pen.fill(rrect(lamp[0] - 26, 300, 52, 40, 6), "W", MID)
    pen.fill(ellipse(lamp, 28, 32), "W", MID)
    towel = smooth([(lamp[0] - 34, 246), (lamp[0] + 34, 244), (lamp[0] + 40, 294), (lamp[0] + 26, 300),
                    (lamp[0] + 8, 292), (lamp[0] - 10, 300), (lamp[0] - 30, 296), (lamp[0] - 40, 290)], tension=0.6)
    pen.fill(towel, "W", MID + 0.6)
    pen.fill(duck_silhouette((lamp[0] + 2, 284), 0.3), "W", IN + 0.4)
    # Nimbo inside, holding a teacup
    def teacup(xf, hp, d):
        p = Pen()
        c = xf.p(add(hp, (0, 20)))
        p.fill(Path().move((c[0] - 14, c[1] - 8)).line((c[0] + 14, c[1] - 8)).curve((c[0] + 14, c[1] + 6),
               (c[0] + 6, c[1] + 12), (c[0], c[1] + 12)).curve((c[0] - 6, c[1] + 12), (c[0] - 14, c[1] + 6),
               (c[0] - 14, c[1] - 8)).close(), "W", MID)
        return p.items

    arms = [{"hand": (-150, 230), "type": "paw", "bend": 10},
            {"hand": (168, 230), "type": "point", "bend": -10},
            {"hand": (-146, 70), "type": "grip", "bend": -8},
            {"hand": (148, 68), "type": "paw", "bend": 8}]
    items, _ = nimbo(lhx - 34, ry1, 0.48, arms=arms, expr="oops", look=(0.9, 0.4), props={2: teacup},
                     hat="sou")
    pen.extend(items)
    # glazing bars and the gallery railing
    for gx in (rx0 + 4, rx1 - 4):
        pen.stroke(Path().move((gx, ry0)).line((gx, ry1)), MID)
    pen.fill(rrect(rx0 - 22, ry1, rx1 - rx0 + 44, 14, 5), "W", OUT)
    pen.fill(rrect(rx0 - 16, ry1 - 30, rx1 - rx0 + 32, 8, 4), "W", MID)
    for gx in (rx0 - 12, rx1 + 12):
        pen.fill(rrect(gx - 4, ry1 - 30, 8, 30, 3), "W", MID)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[17]))


# =====================================================================
# Page 19 - Harbor crane operator (wide view)
# =====================================================================

def container(pen, x, y, w, h):
    pen.fill(rect(x, y, w, h), "W", OUT)
    n = int(w // 22)
    for k in range(1, n):
        xx = x + k * w / float(n)
        pen.stroke(Path().move((xx, y + 7)).line((xx, y + h - 7)), IN)


def p19(ab):
    pen = Pen()
    dock = 522
    pen.stroke(Path().move((LIVE[0] + 4, 410)).line((LIVE[2] - 4, 410)), MID)
    pen.fill(rect(500, 380, 26, 18), "W", IN + 0.6)
    pen.fill(Path().move((470, 396)).line((566, 396)).line((556, 408)).line((480, 408)).close(), "W", MID)
    for y in (446, 484):
        pen.stroke(smooth([(LIVE[0] + 30, y), (120, y - 5), (190, y + 4), (250, y - 3)], closed=False), IN)
    pen.fill(rect(LIVE[0], dock, LIVE[2] - LIVE[0], 98), "W", OUT)
    pen.stroke(Path().move((LIVE[0], dock + 18)).line((LIVE[2], dock + 18)), IN)
    container(pen, 62, 432, 104, 90)
    container(pen, 70, 342, 96, 90)
    container(pen, 170, 432, 90, 90)
    # crane legs, cross-beam, machinery house and boom
    for lx in (290, 400):
        pen.fill(poly([(lx - 10, 236), (lx + 10, 236), (lx + 18, dock), (lx - 18, dock)]), "W", OUT)
    pen.fill(rect(286, 360, 118, 12), "W", MID)
    bx0, bx1, by0, by1 = 250, LIVE[2] - 4, 196, 222
    pen.fill(rect(bx0, by0, bx1 - bx0, by1 - by0), "W", MID + 0.6)
    k, x = 0, bx0
    while x + 28 <= bx1:
        pen.stroke(Path().move((x, by1 if k % 2 == 0 else by0)).line((x + 28, by0 if k % 2 == 0 else by1)), IN)
        x += 28
        k += 1
    pen.fill(rrect(268, 150, 156, 48, 8), "W", OUT)
    pen.fill(poly([(300, 150), (330, 96), (360, 150)]), "W", MID)
    # cab below the boom with Nimbo at the controls
    cx0, cy0, cx1, cy1 = 290, 222, 412, 330
    pen.fill(rrect(cx0, cy0, cx1 - cx0, cy1 - cy0, 10), "W", OUT)
    pen.fill(rrect(cx0 + 10, cy0 + 10, cx1 - cx0 - 20, cy1 - cy0 - 40, 6), "W", MID)
    arms = [{"hand": (-150, 236), "type": "wave", "bend": 10},
            {"hand": (168, 226), "type": "point", "bend": -10},
            {"hand": (-120, 120), "type": "grip", "bend": -8},
            {"hand": (150, 130), "type": "grip", "bend": 8}]
    items, _ = nimbo(351, cy1 + 22, 0.38, arms=arms, expr="oops", hat="hard", look=(0.9, -0.3), tail=False)
    pen.extend(items)
    pen.fill(rrect(cx0 + 6, cy1 - 32, cx1 - cx0 - 12, 28, 5), "W", MID)
    for lx in (322, 380):
        pen.fill(rrect(lx - 3, cy1 - 52, 6, 22, 3), "W", IN)
        pen.fill(circle((lx, cy1 - 54), 6), "W", IN)
    # trolley, cable and a net full of rubber ducks
    tx = 496
    pen.fill(rrect(tx - 20, by1, 40, 14, 4), "W", MID)
    pen.stroke(Path().move((tx, by1 + 14)).line((tx, 266)), MID)
    pen.fill(smooth([(tx - 10, 266), (tx + 10, 266), (tx + 8, 290), (tx - 8, 290)], tension=0.4), "W", MID)
    for dx, dy, fl in ((-36, 308, 0), (2, 300, 1), (38, 310, 1)):
        rubber_duck((tx + dx, dy), 0.62, flip=bool(fl), pen=pen)
    net = smooth([(tx - 8, 292), (tx + 8, 292), (tx + 62, 336), (tx + 64, 388), (tx, 418), (tx - 64, 388),
                  (tx - 62, 336)], tension=0.8)
    pen.fill(net, "W", OUT)
    for dx, dy, fl in ((-30, 356, 1), (20, 348, 0), (-4, 390, 0), (40, 382, 1)):
        rubber_duck((tx + dx, dy), 0.62, flip=bool(fl), pen=pen)
    for a_, b_ in (((tx - 52, 334), (tx + 40, 404)), ((tx + 52, 334), (tx - 40, 404))):
        pen.stroke(Path().move(a_).line(b_), IN)
    # escaping ducks: one falling, the rest bobbing off across the harbour
    rubber_duck((tx + 70, 448), 0.58, pen=pen, ang=0.6)
    for k, (dx, dy) in enumerate(((140, 470), (200, 452), (250, 482))):
        rubber_duck((dx + 300, dy), 0.5, flip=k % 2 == 0, pen=pen)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[19]))


# =====================================================================
# Page 21 - Dog groomer
# =====================================================================

def p21(ab):
    pen = Pen()
    floor_line(pen)
    tt = 470
    for lx in (86, 270):
        pen.fill(rrect(lx - 8, tt + 10, 16, FLOOR - tt - 10, 4), "W", MID)
    pen.stroke(Path().move((86, 560)).line((270, 560)), MID)
    for c, r in (((70, 130), 14), ((318, 110), 12), ((340, 176), 9), ((56, 210), 8)):
        pen.fill(wavy_blob(c, r, r, 6, 0.25), "W", IN + 0.4)
    for px in (116, 156, 212, 252):
        pen.fill(ellipse((px, tt - 6), 16, 12), "W", MID)
        for t in (-5, 5):
            pen.stroke(Path().move((px + t, tt + 2)).line((px + t, tt - 4)), IN)
    fluff = wavy_blob((184, 318), 146, 140, 16, 0.12, phase=0.2)
    pen.fill(fluff, "W", OUT)
    for a_ in (((110, 262), (120, 252), (132, 264)), ((230, 222), (242, 212), (254, 224)),
               ((140, 384), (150, 374), (162, 386)), ((250, 346), (262, 336), (274, 348))):
        pen.stroke(smooth(list(a_), closed=False), IN)
    pen.fill(ellipse((188, 352), 20, 14), "K", MID)
    pen.solid(ellipse((182, 347), 5, 3.5), "W")
    pen.fill(smooth([(184, 186), (162, 170), (158, 198)], tension=0.6), "W", MID)
    pen.fill(smooth([(184, 186), (208, 168), (212, 198)], tension=0.6), "W", MID)
    pen.fill(circle((185, 186), 7), "W", MID)
    pen.fill(rrect(50, tt - 8, 272, 18, 7), "W", OUT)

    def dryer(xf, hp, d):
        p = Pen()
        c = xf.p(hp)
        p.fill(rrect(c[0] - 8, c[1] - 6, 18, 44, 7), "W", MID)
        p.fill(Path().move((c[0] - 36, c[1] - 30)).line((c[0] + 12, c[1] - 30)).curve((c[0] + 28, c[1] - 30),
               (c[0] + 28, c[1] + 2), (c[0] + 12, c[1] + 2)).line((c[0] - 36, c[1] - 2)).close(), "W", MID + 0.6)
        p.fill(rrect(c[0] - 48, c[1] - 30, 14, 30, 5), "W", MID)
        for k in (0, 1, 2):
            yy = c[1] - 24 + k * 10
            p.stroke(Path().move((c[0] - 56, yy)).line((c[0] - 74, yy - 4 + k * 4)), IN)
        return p.items

    s = 0.94
    nx = 438
    to_local = lambda p: ((nx - p[0]) / s, (FLOOR - p[1]) / s)
    arms = [{"hand": to_local((326, 352)), "type": "flat", "behind": True, "bend": 16, "dir": (1, -0.1)},
            {"hand": to_local((332, 412)), "type": "flat", "bend": -10, "dir": (1, 0.1)},
            {"hand": (-150, 60), "type": "paw", "bend": -8},
            {"hand": to_local((364, 470)), "type": "grip", "bend": -6, "dir": (1, 0.2)}]
    items, _ = nimbo(nx, FLOOR, s, flip=True, arms=arms, expr="oops", wear=("apron",), look=(0.9, 0.3),
                     props={3: dryer})
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[21]))


# =====================================================================
# Page 23 - Gardener
# =====================================================================

def leafy(pen, c, rx, ry, bumps=10, ang=0.0, sw=OUT, depth=0.14):
    pen.fill(wavy_blob(c, rx, ry, bumps, depth, phase=0.1, ang=ang), "W", sw)


def p23(ab):
    pen = Pen()
    ground = 596
    pen.stroke(Path().move((LIVE[0] + 4, ground)).line((LIVE[2] - 4, ground)), MID)
    # topiary of Nimbo
    tx, ty = 196, 360
    # leafy arms behind the body
    for (dx, dy, a) in ((-120, -100, -0.7), (120, -100, 0.7), (-126, 10, -0.25), (126, 10, 0.25)):
        leafy(pen, (tx + dx, ty + dy), 52, 24, 8, a, MID + 0.6)
    # tail
    leafy(pen, (tx - 118, ty + 120), 40, 30, 8, 0.0, MID + 0.6)
    leafy(pen, (tx, ty - 10), 112, 150, 18)
    # feet
    leafy(pen, (tx - 52, ty + 150), 44, 26, 8, 0.0, MID + 0.6)
    leafy(pen, (tx + 52, ty + 150), 44, 26, 8, 0.0, MID + 0.6)
    # three clipped eyes and a big leafy grin
    for c, r in (((tx, ty - 92), 20), ((tx - 46, ty - 70), 16), ((tx + 46, ty - 70), 16)):
        pen.fill(circle(c, r), "W", MID)
    grin = Path().move((tx - 52, ty - 26)).curve((tx - 20, ty - 32), (tx + 20, ty - 32), (tx + 52, ty - 26))
    grin.curve((tx + 40, ty + 20), (tx - 40, ty + 20), (tx - 52, ty - 26)).close()
    pen.fill(grin, "W", MID)
    for dx in (-16, 16):
        pen.fill(Path().move((tx + dx - 8, ty - 30)).line((tx + dx - 8, ty - 16)).curve(
            (tx + dx - 8, ty - 10), (tx + dx + 8, ty - 10), (tx + dx + 8, ty - 16)).line((tx + dx + 8, ty - 30)),
            "W", IN)
    # clipped leaves on the ground and the shears
    for c, a in (((100, 588), 0.3), ((150, 592), -0.4), ((300, 590), 0.6), ((340, 586), -0.2)):
        pen.fill(ellipse(c, 10, 5, a), "W", IN + 0.4)
    for a in (-0.25, 0.25):
        loc = lambda p, a=a: add((370, 576), rot(p, a))
        pen.fill(rrect(-50, -4, 54, 8, 4).map(loc), "W", MID)
        pen.fill(rrect(4, -6, 44, 12, 6).map(loc), "W", MID)
    # the real Nimbo, four thumbs up
    arms = [{"hand": (-142, 250), "type": "thumb", "bend": 10},
            {"hand": (150, 250), "type": "thumb", "bend": -10},
            {"hand": (-160, 120), "type": "thumb", "bend": -8},
            {"hand": (164, 120), "type": "thumb", "bend": 8}]
    items, _ = nimbo(458, ground, 0.74, arms=arms, expr="happy", hat="straw", look=(-0.8, 0.3))
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[23]))


# =====================================================================
# Page 25 - Librarian
# =====================================================================

def book_house(pen, x, base, w=96):
    # walls: three stacked books
    y = base
    for k, (dx, h) in enumerate(((0, 30), (4, 26), (-3, 28))):
        book(x + dx, y - h, w, h, pen)
        y -= h
    # roof: an open book, upside down
    roof = Path().move((x - 14, y + 4)).line((x + w / 2, y - 56)).line((x + w + 14, y + 4))
    roof.line((x + w + 4, y + 8)).line((x + w / 2, y - 42)).line((x - 4, y + 8)).close()
    pen.fill(roof, "W", OUT)
    pen.stroke(Path().move((x + w / 2, y - 56)).line((x + w / 2, y - 42)), IN)
    # door = small standing book
    pen.fill(rrect(x + w / 2 - 12, base - 40, 24, 40, 4), "W", MID)


def p25(ab):
    pen = Pen()
    floor_line(pen)
    book_house(pen, 62, FLOOR, 80)
    book_house(pen, 158, FLOOR, 76)
    # castle tower of books
    y = FLOOR
    tx = 252
    sizes = [(84, 28), (78, 24), (82, 26), (76, 24), (80, 28), (74, 24), (78, 26), (72, 24), (76, 26), (70, 24)]
    for k, (w, h) in enumerate(sizes):
        book(tx + (84 - w) / 2 + (k % 2) * 3, y - h, w, h, pen)
        y -= h
    for k in range(4):
        pen.fill(rrect(tx + 6 + k * 19, y - 24, 14, 24, 3), "W", MID)
    pen.stroke(Path().move((tx + 42, y - 24)).line((tx + 42, y - 74)), MID)
    pen.fill(poly([(tx + 42, y - 74), (tx + 80, y - 62), (tx + 42, y - 50)]), "W", MID)
    # doorway: an open book standing like a tent, a child peeking through
    dx, apex, half = tx + 42, 432, 74
    items, _ = person(dx + 2, 572, 0.58, hair="pigtails", expr="grin", look=(1, 0), child=True,
                      arms=[(-20, 30), (20, 30)], legs=False)
    pen.extend(items)
    for sgn in (-1, 1):
        cover = poly([(dx, apex), (dx + sgn * half, FLOOR), (dx + sgn * (half - 16), FLOOR), (dx, apex + 22)])
        pen.fill(cover, "W", OUT)
        for k in (1, 2):
            t = k / 3.0
            a_ = lerp((dx, apex + 22), (dx + sgn * (half - 16), FLOOR), t)
            pen.stroke(Path().move(a_).line(add(a_, (sgn * 9, -4))), IN)
    # tidy the floor line in front of the child
    pen.stroke(Path().move((dx - half, FLOOR)).line((dx + half, FLOOR)), MID)

    def stack(xf, hp, d):
        p = Pen()
        c = xf.p(hp)
        for k in range(3):
            book(c[0] - 34 + k * 3, c[1] - 20 - k * 16, 64, 16, p, spine_lines=False)
        return p.items

    arms = [{"hand": (-150, 236), "type": "point", "bend": 12},
            {"hand": (136, 250), "type": "wave", "bend": -10},
            {"hand": (-30, 70), "type": "grip", "behind": False, "bend": 8, "dir": (1, 0.3)},
            {"hand": (100, 66), "type": "grip", "behind": False, "bend": -6, "dir": (-1, 0.3)}]
    items, _ = nimbo(478, FLOOR, 0.66, arms=arms, expr="proud", look=(-0.8, 0.2), props={2: stack})
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[25]))


# =====================================================================
# Page 27 - Mail carrier
# =====================================================================

def p27(ab):
    pen = Pen()
    ground = 596
    pen.stroke(Path().move((LIVE[0] + 4, ground)).line((LIVE[2] - 4, ground)), MID)
    pen.fill(rect(LIVE[0], 230, 120, ground - 230), "W", OUT)
    pen.fill(poly([(LIVE[0], 230), (LIVE[0] + 140, 230), (LIVE[0] + 140, 216), (LIVE[0], 160)]), "W", OUT)
    pen.fill(rrect(LIVE[0] + 26, 290, 66, 66, 4), "W", MID)
    pen.stroke(Path().move((LIVE[0] + 59, 290)).line((LIVE[0] + 59, 356)), IN)
    pen.stroke(Path().move((LIVE[0] + 26, 323)).line((LIVE[0] + 92, 323)), IN)
    items, _ = person(170, 410, 0.8, hair="cap", expr="o", look=(1, 0.8), arms=[(-48, -26), (48, -26)])
    pen.extend(items)
    mx = 300
    pen.fill(rrect(mx - 9, 306, 18, ground - 306, 4), "W", OUT)
    pen.fill(rrect(mx - 66, 296, 132, 14, 4), "W", MID)
    box = Path().move((mx - 60, 298)).line((mx - 60, 252)).curve((mx - 60, 220), (mx + 60, 220), (mx + 60, 252))
    box.line((mx + 60, 298)).close()
    pen.fill(rrect(mx + 58, 214, 8, 50, 3), "W", MID)
    pen.fill(rect(mx + 58, 202, 34, 20), "W", MID)
    letter((mx + 82, 190), 44, 26, -0.25, pen)
    for c, a in (((mx - 44, 230), -0.6), ((mx - 6, 218), 0.2), ((mx + 30, 226), 0.7)):
        letter(c, 48, 30, a, pen)
    pen.fill(box, "W", OUT)
    pen.fill(ellipse((mx - 60, 262), 10, 34), "W", MID)
    pen.fill(rrect(mx - 140, 544, 56, 46, 4), "W", MID + 0.6)
    pen.stroke(Path().move((mx - 140, 562)).line((mx - 84, 562)), IN)
    pile = [((mx - 76, 584), 0.1), ((mx - 24, 586), -0.15), ((mx + 28, 584), 0.2), ((mx + 76, 586), -0.1),
            ((mx - 50, 562), -0.3), ((mx + 2, 560), 0.25), ((mx + 52, 562), -0.2), ((mx - 24, 536), 0.15),
            ((mx + 26, 534), -0.25), ((mx + 2, 510), 0.05)]
    for c, a in pile:
        letter(c, 54, 34, a, pen)

    def bag(xf, hp, d):
        p = Pen()
        c = xf.p(hp)
        b = Path().move((c[0] - 30, c[1] + 4)).line((c[0] + 30, c[1] + 4)).curve((c[0] + 36, c[1] + 40),
                                                                                 (c[0] + 24, c[1] + 70),
                                                                                 (c[0], c[1] + 70))
        b.curve((c[0] - 24, c[1] + 70), (c[0] - 36, c[1] + 40), (c[0] - 30, c[1] + 4)).close()
        p.fill(b, "W", MID + 0.6)
        p.fill(rrect(c[0] - 34, c[1] - 2, 68, 12, 5), "W", MID)
        return p.items

    arms = [{"hand": (-110, 278), "type": "paw", "bend": 12},
            {"hand": (176, 238), "type": "grip", "bend": -10, "dir": (0, 1)},
            {"hand": (-150, 70), "type": "paw", "bend": -8},
            {"hand": (154, 80), "type": "paw", "bend": 8}]
    items, _ = nimbo(452, ground, 0.72, flip=True, arms=arms, expr="oops", hat="mail", look=(0.9, 0.4),
                     props={1: bag}, sweat=True)
    pen.extend(items)
    ab.add("Artwork", pen.items)
    ab.add("Type", label(mx, 276, "MAIL", 16))
    ab.add("Type", caption(COPY[27]))


# =====================================================================
# Page 29 - Ending: everyone helps tidy up
# =====================================================================

def hand_brush(pen, grip, ang):
    """A big scrubbing brush; grip = where Nimbo holds the handle."""
    loc = lambda p: add(grip, rot(p, ang))
    pen.fill(rrect(-10, -7, 56, 14, 7).map(loc), "wood", MID + 0.4)
    head = Path().move((46, -24)).line((86, -24)).line((86, 24)).line((46, 24)).close()
    pen.fill(rrect(44, -26, 22, 52, 6).map(loc), "wood", MID + 0.6)
    pen.fill(Path().move((66, -22)).line((86, -24)).curve((92, -10), (92, 10), (86, 24)).line((66, 22)).close()
             .map(loc), "brush", MID + 0.4)
    for t in (-12, 0, 12):
        pen.stroke(Path().move((70, t)).line((86, t * 1.05)).map(loc), IN)


def p29(ab):
    pen = Pen()
    ground = 596
    pen.stroke(Path().move((LIVE[0] + 4, ground)).line((LIVE[2] - 4, ground)), MID)
    s = 0.76
    nx = CX
    hp = {0: (-150, 262), 1: (156, 262), 2: (-168, 110), 3: (172, 110)}
    pg = {i: (nx + v[0] * s, ground - v[1] * s) for i, v in hp.items()}
    # brushes stand bristles-up in Nimbo's hands; people reach for them from both sides
    people = [  # x, neck y, scale, style, brush index
        (98, 404, 0.74, dict(hair="bun", glasses=True, expr="grin", shirt="dress"), 0),
        (520, 404, 0.74, dict(hair="curly", expr="grin", tie=True, shirt="collar"), 1),
        (138, 486, 0.62, dict(hair="pigtails", expr="grin", child=True), 2),
        (482, 474, 0.7, dict(hair="cap", expr="smile"), 3),
    ]
    for (x, y, sc, kw, i) in people:
        bx, by = pg[i]
        tgt = (bx + (-34 if x < nx else 34), by - 56)
        rel = ((tgt[0] - x) / sc, (tgt[1] - y) / sc)
        arms = [rel, (-48, 70)] if x < nx else [(-48, 70), rel]
        arms = [rel, (44, 70)] if x > nx else [(-44, 70), rel]
        items, _ = person(x, y, sc, look=(1 if x < nx else -1, -0.4), arms=arms, **kw)
        pen.extend(items)

    def brush_for(i):
        def fn(xf, hand, d):
            p = Pen()
            hand_brush(p, xf.p(add(hand, (0, -16))), -math.pi / 2)
            return p.items
        return fn

    arms = [{"hand": hp[i], "type": "grip", "bend": (10, -10, -8, 8)[i], "dir": (0.2 * (1 if i % 2 else -1), 1)}
            for i in range(4)]
    items, _ = nimbo(nx, ground, s, arms=arms, expr="happy", look=(0, 0.3),
                     props={i: brush_for(i) for i in range(4)})
    pen.extend(items)
    rubber_duck((226, 584), 0.55, pen=pen)
    letter((400, 584), 44, 28, 0.2, pen)
    sheet(pen, (440, 588), 1.4, 34, 44, 1)
    ab.add("Artwork", pen.items)
    ab.add("Type", caption(COPY[29]))


# =====================================================================
# Page 31 - Drawing activity
# =====================================================================

def p31(ab):
    pen = Pen()
    ab.add("Type", text(CX, 84, COPY[31][0], role="displaybold", size=30, name="Heading"))
    ab.add("Type", text(CX, 120, COPY[31][1:], role="body", size=20, leading=26, name="Instruction"))
    frame = rrect(LIVE[0] + 8, 166, LIVE[2] - LIVE[0] - 16, 466, 18)
    pen.fill(frame, "W", MID)
    # small Nimbo looking up at the space, pencil in hand
    def pencil(xf, hp, d):
        p = Pen()
        c = xf.p(hp)
        loc = lambda q: add(c, rot(q, -1.1))
        p.fill(rrect(-8, -50, 16, 62, 3).map(loc), "W", MID)
        p.fill(poly([(-8, -50), (8, -50), (0, -68)]).map(loc), "W", MID)
        return p.items

    arms = [{"hand": (-150, 236), "type": "wave", "bend": 10},
            {"hand": (160, 250), "type": "grip", "bend": -10},
            {"hand": (-146, 60), "type": "paw", "bend": -8},
            {"hand": (150, 60), "type": "paw", "bend": 8}]
    items, _ = nimbo(CX + 30, 752, 0.42, arms=arms, expr="happy", look=(0.2, 1), props={1: pencil})
    pen.extend(items)
    ab.add("Artwork", pen.items)


ILLUSTRATED = {1: p01, 3: p03, 5: p05, 7: p07, 9: p09, 11: p11, 13: p13, 15: p15, 17: p17, 19: p19, 21: p21,
               23: p23, 25: p25, 27: p27, 29: p29, 31: p31}


def page_number(n):
    return text(LIVE[2], TRIM_H - 26, str(n), role="body", size=11, align="right", name="Folio")


def guides(ab, n):
    """Trim/live-area guides on the Guides layer (non-printing)."""
    if n % 2:
        x0, x1 = BIND, TRIM_W - OUTER
    else:
        x0, x1 = OUTER, TRIM_W - BIND
    ab.add("Guides", guide_rect(x0, TOP, x1 - x0, TRIM_H - TOP - BOTTOM))


PICTURE_BOX = (LIVE[0], LIVE[1], LIVE[2], 634)   # artwork area above the caption


def _bounds(items):
    bs = []
    for it in items:
        if it["kind"] != "path":
            continue
        x0, y0, x1, y1 = it["path"].tight_bbox()
        h = it["sw"] / 2.0 if it["stroke"] else 0
        bs.append((x0 - h, y0 - h, x1 + h, y1 + h))
    return (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))


def fit_artwork(ab, box=PICTURE_BOX):
    """Uniformly scale/shift a page's picture (and its in-picture labels) into the picture box.

    Line weights are left unchanged so every page keeps the same pen."""
    art = ab.layers["Artwork"]
    if not art:
        return 1.0
    x0, y0, x1, y1 = _bounds(art)
    bx0, by0, bx1, by1 = box
    s = min(1.0, (bx1 - bx0) / (x1 - x0), (by1 - by0) / (y1 - y0))
    w, h = (x1 - x0) * s, (y1 - y0) * s
    # keep the picture where it was if it already fits, else nudge it inside the box
    nx0 = min(max(x0 + (x1 - x0 - w) / 2.0, bx0), bx1 - w)
    ny0 = min(max(y0 + (y1 - y0 - h), by0), by1 - h)  # anchor to the ground line
    if s == 1.0 and abs(nx0 - x0) < 0.01 and abs(ny0 - y0) < 0.01:
        return 1.0
    fn = lambda p: (nx0 + (p[0] - x0) * s, ny0 + (p[1] - y0) * s)
    for it in art:
        if it["kind"] == "path":
            it["path"] = it["path"].map(fn)
    for it in ab.layers["Type"]:
        if it["kind"] == "text" and it.get("name") == "Label":
            it["x"], it["y"] = fn((it["x"], it["y"]))
            it["size"] = round(it["size"] * s, 2)
            it["leading"] = it["leading"] * s
    return s
