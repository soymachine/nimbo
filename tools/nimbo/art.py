"""Character and prop drawing: Nimbo, people, and recurring props.

Everything is built from editable Bezier paths.  Shapes are drawn back to
front with white fills, so overlaps read as clean line art and every area
is a closed region a child can colour.
"""
import math

from .doc import IN, MID, OUT, SWATCHES, shape
from .geom import (Path, add, circle, ellipse, lerp, mul, norm, perp, poly, rot, rrect,
                   sample_smooth, smooth, sub, tube, wavy_blob, length)

INTERIOR = {"line": "K", "pupil": "K", "shine": "W"}

COVER = {
    "line": "INK", "pupil": "INK", "shine": "W",
    "body": "TEAL", "belly": "TEAL_LT", "spike": "CORAL", "feet": "TEAL", "tuft": "TEAL",
    "eye": "W", "mouth": "INK", "teeth": "W", "tongue": "CORAL_LT", "palm": "TEAL",
    "hat": "W", "hat2": "CORAL", "cap": "CORAL", "tie": "CORAL", "apron": "W",
    "steel": "STEEL", "steel_dk": "STEEL_DK", "paper": "CREAM", "handle": "CORAL",
    "rubber": "INK", "wood": "WOOD", "skin": "CORAL_LT", "sweat": "BLUE_LT",
    "stamp": "CORAL", "brush": "MUSTARD", "accent": "YELLOW", "dark": "INK",
}


class Pen:
    """Collects items in paint order (first = bottom) using a palette."""

    def __init__(self, pal=INTERIOR, k=1.0):
        self.items = []
        self.pal = pal
        self.k = k

    def col(self, role):
        if role is None:
            return None
        if role in self.pal:
            return self.pal[role]
        if role == "K":
            return self.pal["line"]
        if role in SWATCHES and role != "W":
            return role
        return "W"

    def fill(self, path, role="body", sw=OUT):
        self.items.append(shape(path, fill=self.col(role), stroke=self.pal["line"], sw=sw * self.k))
        return self

    def stroke(self, path, sw=IN):
        self.items.append(shape(path, fill=None, stroke=self.pal["line"], sw=sw * self.k))
        return self

    def solid(self, path, role="pupil"):
        self.items.append(shape(path, fill=self.pal.get(role, role), stroke=None, sw=0))
        return self

    def extend(self, items):
        self.items.extend(items)
        return self


class Xf:
    """Local (y-up, origin between the feet) -> page (y-down) transform."""

    def __init__(self, x, y, s=1.0, flip=False, ang=0.0):
        self.x, self.y, self.s = x, y, s
        self.f = -1 if flip else 1
        self.ang = ang

    def p(self, pt):
        px, py = pt[0] * self.f * self.s, -pt[1] * self.s
        if self.ang:
            px, py = rot((px, py), self.ang)
        return (self.x + px, self.y + py)

    def path(self, path):
        return path.map(self.p)

    def v(self, d):
        """Transform a direction vector."""
        a = self.p((0, 0))
        b = self.p(d)
        return norm(sub(b, a))


# ---------------------------------------------------------------------
# Nimbo
# ---------------------------------------------------------------------

BODY = [(0, 24), (62, 20), (97, 44), (109, 92), (103, 146), (85, 194), (52, 229), (2, 244),
        (-50, 230), (-84, 194), (-102, 146), (-109, 92), (-97, 44), (-62, 16)]
SHOULDERS = [(-92, 152), (96, 152), (-100, 98), (104, 98)]
FX = 8  # face offset toward the facing side (3/4 view)

# Default arm pose: relaxed, hands at sides.
POSE_IDLE = [
    {"hand": (-160, 182), "bend": 10, "type": "paw"},
    {"hand": (166, 182), "bend": -10, "type": "paw"},
    {"hand": (-150, 50), "bend": -8, "type": "paw"},
    {"hand": (156, 50), "bend": 8, "type": "paw"},
]


def _hand(pen, xf, pos, d, kind, palm_role):
    """Draw a hand at local pos, pointing along local direction d."""
    d = norm(d)
    n = perp(d)
    ang = math.atan2(d[1], d[0])
    P = xf.path
    if kind in ("paw", "grip"):
        pen.fill(P(ellipse(pos, 21, 18, ang)), palm_role, MID + 0.6)
        for side in (-1, 1):
            a = add(pos, add(mul(d, 19), mul(n, 6.5 * side)))
            b = add(pos, add(mul(d, 9), mul(n, 6.0 * side)))
            pen.stroke(P(Path().move(a).line(b)), IN)
    elif kind == "wave":
        for off in (-0.95, -0.32, 0.32, 0.95):
            fd = rot(d, off * 0.75)
            c = add(pos, mul(fd, 21))
            pen.fill(P(ellipse(c, 10, 6.8, math.atan2(fd[1], fd[0]))), palm_role, MID)
        pen.fill(P(circle(pos, 17.5)), palm_role, MID + 0.6)
    elif kind == "thumb":
        up = (0, 1)
        tc = add(pos, (4 * (1 if d[0] >= 0 else -1), 22))
        pen.fill(P(ellipse(tc, 7, 13)), palm_role, MID)
        pen.fill(P(ellipse(pos, 19, 17)), palm_role, MID + 0.6)
        for k in (-5, 4):
            a = add(pos, (-8 * (1 if d[0] >= 0 else -1), k))
            b = add(pos, (6 * (1 if d[0] >= 0 else -1), k))
            pen.stroke(P(Path().move(a).line(b)), IN)
    elif kind == "point":
        tip = add(pos, mul(d, 30))
        pen.fill(P(ellipse(lerp(pos, tip, 0.6), 14, 6.5, ang)), palm_role, MID)
        pen.fill(P(ellipse(pos, 19, 17, ang)), palm_role, MID + 0.6)
    elif kind == "flat":  # palm pressing down / pushing
        pen.fill(P(ellipse(pos, 23, 15, ang)), palm_role, MID + 0.6)
        for side in (-1, 0, 1):
            a = add(pos, add(mul(d, 21), mul(n, 7 * side)))
            b = add(pos, add(mul(d, 12), mul(n, 7 * side)))
            pen.stroke(P(Path().move(a).line(b)), IN)


def nimbo(x, y, s=1.0, flip=False, arms=None, expr="happy", look=(0.25, 0.1), hat=None, wear=(),
          props=None, pal=INTERIOR, tail=True, sweat=False, tilt=0.0, extra_front=None):
    """Draw Nimbo.  (x, y) is the page point on the ground between his feet.

    arms: four dicts (upper-tail-side, upper-front, lower-tail-side,
    lower-front) with keys hand (local x, y), bend, type, behind, dir.
    props: {arm_index: fn(xf, hand_local, dir_local) -> list of items}
    drawn under that hand.
    Returns (items, hands) where hands holds page positions of each hand.
    """
    k = max(0.62, min(1.0, 0.5 + 0.5 * s))
    pen = Pen(pal, k)
    xf = Xf(x, y, s, flip, tilt)
    P = xf.path
    arms = arms or POSE_IDLE
    arms = [dict(POSE_IDLE[i], **a) for i, a in enumerate(arms)]
    props = props or {}

    # --- tail --------------------------------------------------------
    if tail:
        tc = [(-72, 52), (-112, 40), (-146, 56), (-163, 90), (-162, 128), (-148, 156), (-126, 166)]
        tw = [50, 45, 40, 35, 30, 25, 21]
        curl = (-150, 112)
        for i in range(1, len(tc)):
            a, b = tc[i - 1], tc[i]
            nrm = perp(norm(sub(b, a)))
            o1 = add(tc[i], mul(nrm, tw[i] / 2))
            o2 = sub(tc[i], mul(nrm, tw[i] / 2))
            ul = (-0.6, 1.0)
            outer, sign = (o1, 1) if (nrm[0] * ul[0] + nrm[1] * ul[1]) > 0 else (o2, -1)
            r = 13 - i * 0.9
            c = add(outer, mul(nrm, sign * r * 0.35))
            pen.fill(P(circle(c, r)), "spike", MID + 0.6)
        pen.fill(P(smooth(tube(tc, tw, cap_end=True), closed=False)), "body", OUT)

    # --- back scallops + head tuft (behind body) -----------------------
    dense = sample_smooth(BODY, True, 10)
    cen = (0, 128)
    last = None
    for p in dense:
        a = math.degrees(math.atan2(p[1] - cen[1], p[0] - cen[0])) % 360
        if 108 <= a <= 205 and (last is None or length(sub(p, last)) > 25):
            d = norm(sub(p, cen))
            pen.fill(P(circle(add(p, mul(d, 4)), 14.5)), "spike", MID + 0.6)
            last = p
    if not hat:
        for c, rx, ry, a in (((FX - 22, 244), 10, 17, 0.5), ((FX + 22, 244), 10, 17, -0.5),
                             ((FX, 252), 11, 20, 0.0)):
            pen.fill(P(ellipse(c, rx, ry, a)), "tuft", MID + 0.6)

    hands = {}

    def draw_arm(i):
        a = arms[i]
        sh = SHOULDERS[i]
        hp = a["hand"]
        d = a.get("dir") or norm(sub(hp, sh))
        mid = lerp(sh, sub(hp, mul(d, 6)), 0.5)
        elbow = add(mid, mul(perp(norm(sub(hp, sh))), a.get("bend", 0)))
        wrist = sub(hp, mul(d, 10))
        center = [sh, lerp(sh, elbow, 0.6), elbow, lerp(elbow, wrist, 0.5), wrist]
        if i in props:
            pen.extend(props[i](xf, hp, d))
        pen.fill(P(smooth(tube(center, [38, 35, 33, 31, 30], cap_end=True), closed=False)), "body", OUT)
        _hand(pen, xf, hp, d, a.get("type", "paw"), "palm")
        hands[i] = xf.p(hp)

    for i in range(4):
        if arms[i].get("behind", True):
            draw_arm(i)

    # --- body ---------------------------------------------------------
    pen.fill(P(smooth(BODY)), "body", OUT)
    if "apron" not in wear:
        pen.fill(P(ellipse((FX - 2, 58), 60, 40)), "belly", MID)

    # --- feet ---------------------------------------------------------
    for fx_, sgn in ((-50, -1), (54, 1)):
        pts = [(fx_ - 40, 6), (fx_ - 38, 26), (fx_ - 18, 42), (fx_ + 12, 42), (fx_ + 36, 28), (fx_ + 42, 8),
               (fx_ + 22, -2), (fx_ - 20, -2)]
        pen.fill(P(smooth(pts)), "feet", OUT)
        for tx in (-12, 12):
            pen.stroke(P(Path().move((fx_ + tx, -1)).line((fx_ + tx * 1.05, 10))), IN)

    # --- clothing -----------------------------------------------------
    if "apron" in wear:
        ap = [(FX - 50, 104), (FX + 54, 104), (FX + 62, 48), (FX + 56, 12), (FX - 52, 12), (FX - 58, 48)]
        pen.fill(P(smooth(ap, tension=0.35)), "apron", MID + 0.6)
        pen.fill(P(rrect(FX - 22, 34, 46, 30, 8)), "apron", IN + 0.4)
    if "vest" in wear:
        for sx in (-1, 1):
            pts = [(FX + sx * 18, 104), (FX + sx * 62, 108), (FX + sx * 92, 60), (FX + sx * 80, 26),
                   (FX + sx * 30, 22)]
            pen.fill(P(smooth(pts, tension=0.4)), "cap", MID + 0.6)
        pen.stroke(P(Path().move((FX - 70, 70)).line((FX - 40, 64))), IN)
        pen.stroke(P(Path().move((FX + 44, 64)).line((FX + 74, 70))), IN)

    # --- face ---------------------------------------------------------
    eyes = [((FX, 190), 19.5), ((FX - 43, 171), 15.5), ((FX + 44, 171), 15.5)]
    lx, ly = look
    for c, r in eyes:
        pen.fill(P(circle(c, r)), "eye", MID + 0.4)
        pc = add(c, (lx * r * 0.42, ly * r * 0.42))
        pr = r * 0.5
        pen.solid(P(circle(pc, pr)), "pupil")
        pen.solid(P(circle(add(pc, (-pr * 0.32, pr * 0.36)), pr * 0.32)), "shine")
    # brows
    if expr in ("oops", "worried"):
        brows = [((FX - 54, 194), (FX - 32, 199)), ((FX + 34, 199), (FX + 56, 194))]
    elif expr == "surprised":
        brows = [((FX - 54, 197), (FX - 32, 199)), ((FX + 34, 199), (FX + 56, 197))]
    else:
        brows = [((FX - 53, 193), (FX - 33, 193)), ((FX + 35, 193), (FX + 55, 193))]
    for a, b in brows:
        m = add(lerp(a, b, 0.5), (0, 5))
        pen.stroke(P(smooth([a, m, b], closed=False)), MID)

    # mouth
    if expr in ("happy", "proud"):
        L, R = (FX - 42, 149), (FX + 46, 149)
        mouth = Path().move(L).curve((FX - 16, 139), (FX + 20, 139), R)
        mouth.curve((FX + 46, 98), (FX - 42, 98), L).close()
        teeth_y = 141.5
        tongue = "arch"
    elif expr in ("oops", "worried"):
        L, R = (FX - 42, 140), (FX + 46, 142)
        mouth = Path().move(L).curve((FX - 14, 134), (FX + 18, 138), R)
        mouth.curve((FX + 36, 118), (FX - 32, 116), L).close()
        teeth_y = 136.5
        tongue = None
    else:  # surprised: round open mouth
        mouth = ellipse((FX + 2, 128), 19, 21)
        teeth_y = 145
        tongue = None
    pen.fill(P(mouth), "mouth", MID + 0.4)
    if tongue:
        # tongue: an arch whose ends sit on the mouth's lower curve
        seg = mouth.subs[0]["pts"]
        b0, c1, c2, b1 = seg[1][0], seg[1][2], seg[0][1], seg[0][0]

        def at(t):
            mt = 1 - t
            return (mt ** 3 * b0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * b1[0],
                    mt ** 3 * b0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * b1[1])
        e1, e2 = at(0.3), at(0.72)
        tg = Path().move(e1).curve(add(e1, (2, 14)), add(e2, (-2, 14)), e2)
        pen.fill(P(tg), "tongue", IN)
    tw_ = 8.0 if expr != "surprised" else 5.0
    for tx in ((-17, 19) if expr != "surprised" else (-4, 8)):
        x0 = FX + tx
        tp = Path().move((x0 - tw_, teeth_y + 2)).line((x0 - tw_, teeth_y - 7))
        tp.curve((x0 - tw_, teeth_y - 13), (x0 + tw_, teeth_y - 13), (x0 + tw_, teeth_y - 7))
        tp.line((x0 + tw_, teeth_y + 2))
        pen.fill(P(tp), "teeth", IN + 0.2)
    if expr != "surprised":
        pen.stroke(P(mouth.subs and Path().move(mouth.subs[0]["pts"][0][0]).curve(
            mouth.subs[0]["pts"][0][2], mouth.subs[0]["pts"][1][1], mouth.subs[0]["pts"][1][0])), MID + 0.4)

    if "tie" in wear:
        pen.fill(P(poly([(FX - 9, 104), (FX + 9, 104), (FX + 6, 94), (FX - 6, 94)])), "tie", MID)
        pen.fill(P(smooth([(FX - 6, 94), (FX - 13, 46), (FX, 32), (FX + 13, 46), (FX + 6, 94)], closed=True,
                          tension=0.5)), "tie", MID)
    if "bow" in wear:
        for sx in (-1, 1):
            pen.fill(P(smooth([(FX, 100), (FX + sx * 24, 112), (FX + sx * 26, 90)], tension=0.6)), "tie", MID)
        pen.fill(P(circle((FX, 100), 7)), "tie", MID)

    # --- hats ---------------------------------------------------------
    if hat == "chef":
        pen.fill(P(wavy_blob((FX, 282), 52, 34, 6, 0.16, phase=0.3)), "hat", OUT)
        pen.fill(P(rrect(FX - 42, 222, 86, 30, 6)), "hat", OUT)
    elif hat in ("cap", "mail", "taxi"):
        dome = Path().move((FX - 58, 228)).curve((FX - 58, 282), (FX + 60, 282), (FX + 60, 228)).close()
        pen.fill(P(dome), "cap", OUT)
        pen.fill(P(smooth([(FX + 26, 236), (FX + 66, 246), (FX + 106, 236), (FX + 100, 222), (FX + 62, 224),
                           (FX + 28, 226)], tension=0.7)), "cap", MID + 0.6)
        pen.stroke(P(Path().move((FX + 2, 270)).line((FX + 2, 254))), IN)
        if hat in ("mail", "taxi"):
            pen.fill(P(rrect(FX - 16, 234, 36, 18, 5)), "hat", IN + 0.4)
    elif hat == "hard":
        dome = Path().move((FX - 62, 230)).curve((FX - 62, 296), (FX + 66, 296), (FX + 66, 230)).close()
        pen.fill(P(dome), "accent", OUT)
        pen.fill(P(Path().move((FX - 8, 280)).line((FX - 8, 232)).line((FX + 14, 232)).line((FX + 14, 280))
                   .close()), "accent", IN + 0.4)
        pen.fill(P(rrect(FX - 80, 222, 164, 14, 7)), "accent", MID + 0.6)
    elif hat == "straw":
        pen.fill(P(ellipse((FX, 236), 98, 20)), "wood", OUT)
        crown = Path().move((FX - 52, 240)).curve((FX - 54, 298), (FX + 56, 298), (FX + 54, 240)).close()
        pen.fill(P(crown), "wood", OUT)
        pen.fill(P(Path().move((FX - 53, 244)).curve((FX - 20, 238), (FX + 20, 238), (FX + 54, 244))
                   .line((FX + 54.5, 258)).curve((FX + 20, 252), (FX - 20, 252), (FX - 53.5, 258)).close()),
                 "hat2", IN + 0.4)
    elif hat == "sou":
        pen.fill(P(smooth([(FX - 96, 214), (FX - 60, 236), (FX + 64, 236), (FX + 102, 214), (FX + 90, 204),
                           (FX + 40, 222), (FX - 36, 222), (FX - 86, 204)], tension=0.8)), "accent", OUT)
        crown = Path().move((FX - 56, 230)).curve((FX - 54, 290), (FX + 58, 290), (FX + 58, 230)).close()
        pen.fill(P(crown), "accent", OUT)

    if sweat:
        drop = smooth([(126, 232), (118, 214), (126, 206), (134, 214)], tension=0.9)
        pen.fill(P(drop), "sweat", MID)

    for i in range(4):
        if not arms[i].get("behind", True):
            draw_arm(i)

    if extra_front:
        pen.extend(extra_front(xf))
    return pen.items, hands


# ---------------------------------------------------------------------
# People
# ---------------------------------------------------------------------

def person(x, y, s=1.0, hair="short", expr="smile", look=(0, 0), arms=None, seated=False, legs=True,
           shirt="tee", glasses=False, tie=False, flip=False, pal=INTERIOR, child=False, body_h=None):
    """A simple friendly human, drawn front-on.  (x, y): page point at the neck base.

    arms: list of two hand targets relative to the neck in local units
    (x right, y down).  Returns (items, hands)."""
    k = max(0.62, min(1.0, 0.5 + 0.5 * s))
    pen = Pen(pal, k)
    f = -1 if flip else 1
    S = lambda p: (x + p[0] * s * f, y + p[1] * s)
    P = lambda path: path.map(S)
    hr = 34 if not child else 36
    head_c = (0, -hr - 6)
    bh = body_h or (92 if not child else 70)
    arms = arms or [(-52, 70), (52, 70)]

    # back hair
    if hair == "bun":
        pen.fill(P(circle((0, -2 * hr - 8), 16)), "hair", MID)
    if hair == "pigtails":
        for sx in (-1, 1):
            pen.fill(P(ellipse((sx * (hr + 10), -hr + 2), 12, 18, sx * 0.4)), "hair", MID)
    if hair == "long":
        pen.fill(P(smooth([(-hr - 4, -hr), (-hr + 2, -2 * hr - 4), (hr - 2, -2 * hr - 4), (hr + 4, -hr),
                           (hr + 6, 14), (-hr - 6, 14)], tension=0.7)), "hair", MID)

    # legs
    if legs and not seated:
        for sx in (-1, 1):
            pen.fill(P(rrect(sx * 18 - 13, bh - 10, 26, 62 if not child else 46, 10)), "pants", MID)
            ly = bh + (52 if not child else 36)
            pen.fill(P(ellipse((sx * 22, ly), 20, 11)), "shoe", MID)

    # torso
    w0, w1 = (40, 48) if not child else (32, 38)
    torso = smooth([(-w0, 4), (0, -2), (w0, 4), (w1, bh * 0.55), (w1 - 2, bh), (-(w1 - 2), bh),
                    (-w1, bh * 0.55)], tension=0.55)
    # arms behind torso edges, hands drawn later on top
    hands = []
    arm_items = Pen(pal, k)
    for i, h in enumerate(arms):
        sx = -1 if i == 0 else 1
        sh = (sx * (w0 - 6), 14)
        mid = lerp(sh, h, 0.5)
        mid = add(mid, (sx * 8, 0))
        arm_items.fill(P(smooth(tube([sh, mid, h], [24, 22, 20], cap_end=True), closed=False)), "shirt", MID + 0.6)
        arm_items.fill(P(circle(h, 11)), "skin", MID)
        hands.append(S(h))
    pen.fill(P(torso), "shirt", OUT)
    if shirt == "collar":
        for sx in (-1, 1):
            pen.fill(P(poly([(0, 2), (sx * 18, -2), (sx * 14, 14)])), "shirt", IN + 0.4)
    if tie:
        pen.fill(P(smooth([(-5, 6), (-9, 44), (0, 56), (9, 44), (5, 6)], tension=0.5)), "tie", MID)
    if shirt == "dress":
        pen.stroke(P(Path().move((-w1 + 4, bh * 0.55)).curve((-10, bh * 0.62), (10, bh * 0.62), (w1 - 4, bh * 0.55))), IN)

    # head
    pen.fill(P(circle(head_c, hr)), "skin", OUT)
    for sx in (-1, 1):
        pen.fill(P(ellipse((sx * hr, head_c[1] + 2), 7, 10)), "skin", MID)
    hc = head_c
    if hair == "short":
        pen.fill(P(smooth([(-hr - 2, hc[1] - 2), (-hr + 4, hc[1] - hr + 6), (-4, hc[1] - hr - 6),
                           (hr - 2, hc[1] - hr + 6), (hr + 2, hc[1] - 2), (hr - 8, hc[1] - 14),
                           (6, hc[1] - 18), (-14, hc[1] - 12)], tension=0.8)), "hair", MID + 0.6)
    elif hair in ("bun", "long", "pigtails"):
        pen.fill(P(smooth([(-hr - 1, hc[1] + 4), (-hr + 6, hc[1] - hr + 4), (0, hc[1] - hr - 4),
                           (hr - 6, hc[1] - hr + 4), (hr + 1, hc[1] + 4), (hr - 10, hc[1] - 14),
                           (2, hc[1] - 20), (-hr + 10, hc[1] - 14)], tension=0.8)), "hair", MID + 0.6)
    elif hair == "curly":
        pen.fill(P(wavy_blob((0, hc[1] - 16), hr + 4, hr * 0.62, 9, 0.18)), "hair", MID + 0.6)
    elif hair == "cap":
        pen.fill(P(Path().move((-hr - 2, hc[1] - 6)).curve((-hr, hc[1] - hr - 18), (hr, hc[1] - hr - 18),
                                                           (hr + 2, hc[1] - 6)).close()), "cap", MID + 0.6)
        pen.fill(P(smooth([(hr - 6, hc[1] - 8), (hr + 24, hc[1] - 6), (hr + 30, hc[1]), (hr - 4, hc[1])],
                          tension=0.6)), "cap", MID)
    elif hair == "bald":
        pen.stroke(P(smooth([(-hr + 6, hc[1] - 18), (-hr + 2, hc[1] - 4)], closed=False)), IN)

    # face
    ex = 12
    ey = hc[1] + 2
    lx, ly = look
    for sx in (-1, 1):
        if expr == "o":
            pen.fill(P(circle((sx * ex, ey), 6)), "W", IN)
            pen.solid(P(circle((sx * ex + lx * 2.5, ey + ly * 2.5), 3)), "pupil")
        else:
            pen.solid(P(ellipse((sx * ex + lx * 2, ey + ly * 2), 3.6, 4.6)), "pupil")
    if glasses:
        for sx in (-1, 1):
            pen.stroke(P(circle((sx * ex, ey), 10)), IN + 0.4)
        pen.stroke(P(Path().move((-2, ey)).line((2, ey))), IN)
    if expr == "o":
        for sx in (-1, 1):
            pen.stroke(P(smooth([(sx * ex - 6, ey - 13), (sx * ex, ey - 16), (sx * ex + 6, ey - 13)], closed=False)), IN)
        pen.fill(P(ellipse((0, ey + 18), 6, 7.5)), "mouth", IN + 0.4)
    elif expr == "grin":
        m = Path().move((-12, ey + 13)).curve((-6, ey + 15), (6, ey + 15), (12, ey + 13))
        m.curve((10, ey + 27), (-10, ey + 27), (-12, ey + 13)).close()
        pen.fill(P(m), "mouth", IN + 0.4)
    else:
        pen.stroke(P(smooth([(-10, ey + 14), (0, ey + 20), (10, ey + 14)], closed=False)), MID)
    pen.stroke(P(smooth([(-1, ey + 6), (2, ey + 9), (-1, ey + 10)], closed=False)), IN)

    pen.extend(arm_items.items)
    return pen.items, hands


# ---------------------------------------------------------------------
# Props
# ---------------------------------------------------------------------

def wrench(c, length_=110, ang=0.0, pen=None, w=16):
    """Open-ended wrench centred at c, rotated ang (radians, page coords)."""
    pen = pen or Pen()
    h = length_ / 2.0
    pts = []
    loc = lambda p: add(c, rot(p, ang))
    shaft = rrect(-h + 12, -w / 2.0, length_ - 24, w, w / 2.0).map(loc)
    head = Path()
    # jaw: a C shape at +x end
    jaw_pts = [(h - 26, -15), (h - 8, -20), (h + 6, -14), (h + 2, -6), (h - 10, -5), (h - 10, 5), (h + 2, 6),
               (h + 6, 14), (h - 8, 20), (h - 26, 15)]
    head = smooth(jaw_pts, tension=0.5).map(loc)
    ring = circle((-h + 6, 0), 17).map(loc)
    hole = circle((-h + 6, 0), 7).map(loc)
    pen.fill(shaft, "steel", MID + 0.6)
    pen.fill(head, "steel", MID + 0.6)
    pen.fill(ring, "steel", MID + 0.6)
    pen.fill(hole, "W", IN)
    return pen.items


def squeegee(c, ang=0.0, pen=None, length_=100):
    pen = pen or Pen()
    loc = lambda p: add(c, rot(p, ang))
    pen.fill(rrect(-6, -length_ * 0.15, 12, length_ * 0.8, 6).map(loc), "handle", MID + 0.6)
    pen.fill(rrect(-40, -length_ * 0.3, 80, 18, 6).map(loc), "steel", MID + 0.6)
    pen.fill(rrect(-44, -length_ * 0.3 - 9, 88, 10, 4).map(loc), "rubber", MID)
    return pen.items


def letter(c, w=64, h=42, ang=0.0, pen=None, stamp=True):
    pen = pen or Pen()
    loc = lambda p: add(c, rot(p, ang))
    pen.fill(rrect(-w / 2, -h / 2, w, h, 4).map(loc), "paper", MID + 0.4)
    pen.stroke(poly([(-w / 2 + 3, -h / 2 + 3), (0, h * 0.08), (w / 2 - 3, -h / 2 + 3)], closed=False).map(loc), IN)
    if stamp:
        pen.fill(rrect(w / 2 - 16, -h / 2 + 5, 10, 12, 2).map(loc), "stamp", IN)
    return pen.items


def rubber_duck(c, s=1.0, flip=False, pen=None, ang=0.0):
    pen = pen or Pen()
    f = -1 if flip else 1
    loc = lambda p: add(c, rot((p[0] * s * f, p[1] * s), ang))
    body = smooth([(-26, 0), (-30, -14), (-20, -12), (-2, -10), (20, -14), (28, -2), (20, 12), (-16, 12)],
                  tension=0.8)
    pen.fill(body.map(loc), "accent", MID)
    pen.fill(circle((10, -24), 13).map(loc), "accent", MID)
    pen.fill(smooth([(20, -26), (34, -24), (34, -18), (21, -18)], tension=0.6).map(loc), "hat2", IN + 0.4)
    pen.solid(circle((13, -27), 2.4).map(loc), "pupil")
    pen.stroke(smooth([(-12, -2), (0, 2), (8, -4)], closed=False).map(loc), IN)
    return pen.items


def book(x, y, w, h, pen=None, spine_lines=True, role="W"):
    pen = pen or Pen()
    pen.fill(rrect(x, y, w, h, 3), role, MID)
    if spine_lines and h > 18:
        pen.stroke(Path().move((x + 5, y + h * 0.25)).line((x + w - 5, y + h * 0.25)), IN)
        pen.stroke(Path().move((x + 5, y + h * 0.75)).line((x + w - 5, y + h * 0.75)), IN)
    return pen.items


def broom(c, ang, pen=None, handle=150, head_w=70):
    """Long-handled push brush; c = grip point, handle runs along ang."""
    pen = pen or Pen()
    loc = lambda p: add(c, rot(p, ang))
    pen.fill(rrect(-handle * 0.25, -5, handle, 10, 5).map(loc), "wood", MID + 0.4)
    hx = handle * 0.75
    bristle = Path().move((hx + 14, -head_w / 2)).line((hx + 34, -head_w / 2 - 2))
    bristle.curve((hx + 40, -head_w / 4), (hx + 40, head_w / 4), (hx + 34, head_w / 2 + 2))
    bristle.line((hx + 14, head_w / 2)).close()
    pen.fill(bristle.map(loc), "brush", MID + 0.4)
    for t in (-0.25, 0.0, 0.25):
        pen.stroke(Path().move((hx + 22, head_w * t)).line((hx + 36, head_w * t * 1.05)).map(loc), IN)
    pen.fill(rrect(hx, -head_w / 2, 16, head_w, 5).map(loc), "wood", MID + 0.6)
    return pen.items


def cloud(c, rx, ry, bumps=7, pen=None, role="W", sw=MID + 0.6, phase=0.2):
    pen = pen or Pen()
    pen.fill(wavy_blob(c, rx, ry, bumps, 0.18, phase=phase), role, sw)
    return pen.items
