"""Bezier path primitives shared by the SVG writer and the Illustrator data writer.

A Path is a list of sub-paths.  Each sub-path is a list of anchors
``[anchor, in_handle, out_handle]`` (points are (x, y) tuples in page
points, y pointing down) plus a ``closed`` flag.  This is the same model
Illustrator uses for PathPoint (anchor / leftDirection / rightDirection),
so the ExtendScript builder can recreate every curve exactly.
"""
import math

KAPPA = 0.5522847498


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def mul(a, k):
    return (a[0] * k, a[1] * k)


def lerp(a, b, t):
    return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)


def length(a):
    return math.hypot(a[0], a[1])


def norm(a):
    l = length(a) or 1.0
    return (a[0] / l, a[1] / l)


def perp(a):
    return (-a[1], a[0])


def rot(p, ang, c=(0, 0)):
    s, co = math.sin(ang), math.cos(ang)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * co - y * s, c[1] + x * s + y * co)


class Path:
    def __init__(self):
        self.subs = []

    # -- construction -------------------------------------------------
    def move(self, p):
        self.subs.append({"pts": [[p, p, p]], "closed": False})
        return self

    def line(self, p):
        self.subs[-1]["pts"].append([p, p, p])
        return self

    def curve(self, c1, c2, p):
        pts = self.subs[-1]["pts"]
        pts[-1][2] = c1
        pts.append([p, c2, p])
        return self

    def close(self):
        s = self.subs[-1]
        pts = s["pts"]
        if len(pts) > 1 and length(sub(pts[0][0], pts[-1][0])) < 1e-6:
            pts[0][1] = pts[-1][1]
            pts.pop()
        s["closed"] = True
        return self

    def extend(self, other):
        self.subs.extend(other.subs)
        return self

    # -- transforms ---------------------------------------------------
    def map(self, fn):
        out = Path()
        for s in self.subs:
            out.subs.append({"pts": [[fn(a), fn(i), fn(o)] for a, i, o in s["pts"]],
                             "closed": s["closed"]})
        return out

    def reversed(self):
        out = Path()
        for s in self.subs:
            out.subs.append({"pts": [[a, o, i] for a, i, o in reversed(s["pts"])],
                             "closed": s["closed"]})
        return out

    # -- output -------------------------------------------------------
    def svg_d(self):
        f = lambda p: "%.2f %.2f" % p
        parts = []
        for s in self.subs:
            pts = s["pts"]
            parts.append("M" + f(pts[0][0]))
            n = len(pts)
            segs = n if s["closed"] else n - 1
            for k in range(segs):
                a, b = pts[k], pts[(k + 1) % n]
                if a[2] == a[0] and b[1] == b[0]:
                    parts.append("L" + f(b[0]))
                else:
                    parts.append("C%s %s %s" % (f(a[2]), f(b[1]), f(b[0])))
            if s["closed"]:
                parts.append("Z")
        return "".join(parts)

    def tight_bbox(self, steps=12):
        """Bounding box of the drawn curve (samples each segment)."""
        xs, ys = [], []
        for s in self.subs:
            pts = s["pts"]
            n = len(pts)
            segs = n if s["closed"] else n - 1
            xs.append(pts[0][0][0])
            ys.append(pts[0][0][1])
            for k in range(segs):
                a, b = pts[k], pts[(k + 1) % n]
                p0, c1, c2, p1 = a[0], a[2], b[1], b[0]
                for i in range(1, steps + 1):
                    t = i / float(steps)
                    mt = 1 - t
                    xs.append(mt ** 3 * p0[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p1[0])
                    ys.append(mt ** 3 * p0[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p1[1])
        return min(xs), min(ys), max(xs), max(ys)

    def bbox(self):
        xs, ys = [], []
        for s in self.subs:
            for a, i, o in s["pts"]:
                for p in (a, i, o):
                    xs.append(p[0])
                    ys.append(p[1])
        return min(xs), min(ys), max(xs), max(ys)


# ---------------------------------------------------------------------
# shape builders
# ---------------------------------------------------------------------

def smooth(points, closed=True, tension=1.0):
    """Catmull-Rom spline through points, returned as cubic Beziers."""
    pts = list(points)
    n = len(pts)
    p = Path().move(pts[0])
    rng = n if closed else n - 1
    for i in range(rng):
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else pts[(i + 1) % n]
        c1 = add(p1, mul(sub(p2, p0), tension / 6.0))
        c2 = sub(p2, mul(sub(p3, p1), tension / 6.0))
        p.curve(c1, c2, p2)
    if closed:
        p.close()
    return p


def ellipse(c, rx, ry=None, ang=0.0):
    ry = rx if ry is None else ry
    k = KAPPA
    cx, cy = c
    raw = [
        ((rx, 0), (rx, -ry * k), (rx, ry * k)),
        ((0, ry), (rx * k, ry), (-rx * k, ry)),
        ((-rx, 0), (-rx, ry * k), (-rx, -ry * k)),
        ((0, -ry), (-rx * k, -ry), (rx * k, -ry)),
    ]
    p = Path()
    s = {"pts": [], "closed": True}
    for a, i, o in raw:
        s["pts"].append([add(c, rot(a, ang)), add(c, rot(i, ang)), add(c, rot(o, ang))])
    p.subs.append(s)
    return p


def circle(c, r):
    return ellipse(c, r, r)


def rect(x, y, w, h):
    return Path().move((x, y)).line((x + w, y)).line((x + w, y + h)).line((x, y + h)).close()


def rrect(x, y, w, h, r):
    r = min(r, w / 2.0, h / 2.0)
    k = r * (1 - KAPPA)
    p = Path().move((x + r, y))
    p.line((x + w - r, y))
    p.curve((x + w - k, y), (x + w, y + k), (x + w, y + r))
    p.line((x + w, y + h - r))
    p.curve((x + w, y + h - k), (x + w - k, y + h), (x + w - r, y + h))
    p.line((x + r, y + h))
    p.curve((x + k, y + h), (x, y + h - k), (x, y + h - r))
    p.line((x, y + r))
    p.curve((x, y + k), (x + k, y), (x + r, y))
    return p.close()


def poly(points, closed=True):
    p = Path().move(points[0])
    for q in points[1:]:
        p.line(q)
    if closed:
        p.close()
    return p


def arc_pts(c, r, a0, a1, n=12, ry=None):
    ry = r if ry is None else ry
    return [(c[0] + r * math.cos(a0 + (a1 - a0) * i / n),
             c[1] + ry * math.sin(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def quad(p0, c, p1):
    """Open quadratic curve as a cubic."""
    c1 = lerp(p0, c, 2 / 3.0)
    c2 = lerp(p1, c, 2 / 3.0)
    return Path().move(p0).curve(c1, c2, p1)


def tube(center, widths, cap_start=False, cap_end=True):
    """Outline of a thick stroke along a polyline ``center``.

    widths: list of full widths, one per centre point.  Returns a point list
    (side A, end cap, side B reversed) suitable for ``smooth``.  The start is
    left open unless cap_start is set, which suits limbs that emerge from a
    body drawn behind them.
    """
    n = len(center)
    left, right = [], []
    for i in range(n):
        a = center[max(i - 1, 0)]
        b = center[min(i + 1, n - 1)]
        nrm = perp(norm(sub(b, a)))
        h = widths[i] / 2.0
        left.append(add(center[i], mul(nrm, h)))
        right.append(sub(center[i], mul(nrm, h)))
    pts = list(left)
    if cap_end:
        d = norm(sub(center[-1], center[-2]))
        h = widths[-1] / 2.0
        nrm = perp(d)
        for k in range(1, 6):
            t = math.pi * k / 6.0
            pts.append(add(center[-1], add(mul(nrm, h * math.cos(t)), mul(d, h * math.sin(t)))))
    pts += list(reversed(right))
    if cap_start:
        d = norm(sub(center[0], center[1]))
        h = widths[0] / 2.0
        nrm = perp(d)
        for k in range(1, 6):
            t = math.pi * k / 6.0
            pts.append(add(center[0], add(mul(nrm, -h * math.cos(t)), mul(d, h * math.sin(t)))))
    return pts


def sample_smooth(points, closed=True, per=8):
    """Densely sample a Catmull-Rom spline (used to place bumps on contours)."""
    pts = list(points)
    n = len(pts)
    out = []
    rng = n if closed else n - 1
    for i in range(rng):
        p0 = pts[(i - 1) % n] if (closed or i > 0) else pts[i]
        p1 = pts[i]
        p2 = pts[(i + 1) % n]
        p3 = pts[(i + 2) % n] if (closed or i + 2 < n) else pts[(i + 1) % n]
        c1 = add(p1, mul(sub(p2, p0), 1 / 6.0))
        c2 = sub(p2, mul(sub(p3, p1), 1 / 6.0))
        for k in range(per):
            t = k / float(per)
            mt = 1 - t
            out.append((mt ** 3 * p1[0] + 3 * mt * mt * t * c1[0] + 3 * mt * t * t * c2[0] + t ** 3 * p2[0],
                        mt ** 3 * p1[1] + 3 * mt * mt * t * c1[1] + 3 * mt * t * t * c2[1] + t ** 3 * p2[1]))
    if not closed:
        out.append(pts[-1])
    return out


def resample(poly_pts, spacing):
    """Points every ``spacing`` along an open polyline."""
    out = [poly_pts[0]]
    acc = 0.0
    for a, b in zip(poly_pts, poly_pts[1:]):
        seg = length(sub(b, a))
        while acc + seg >= spacing:
            t = (spacing - acc) / seg
            a = lerp(a, b, t)
            out.append(a)
            seg = length(sub(b, a))
            acc = 0.0
        acc += seg
    return out


def wavy_blob(c, rx, ry, bumps, depth, phase=0.0, ang=0.0):
    """Cloud / bush outline: scalloped ellipse with rounded bumps."""
    p = Path()
    ring = []
    for i in range(bumps):
        t0 = phase + 2 * math.pi * i / bumps
        t1 = phase + 2 * math.pi * (i + 1) / bumps
        a = (rx * math.cos(t0), ry * math.sin(t0))
        b = (rx * math.cos(t1), ry * math.sin(t1))
        tm = (t0 + t1) / 2
        out = (math.cos(tm) * (1 + depth), math.sin(tm) * (1 + depth))
        mid = (rx * out[0], ry * out[1])
        ring.append((a, mid, b))
    a0 = add(c, rot(ring[0][0], ang))
    p.move(a0)
    for a, mid, b in ring:
        A, M, B = add(c, rot(a, ang)), add(c, rot(mid, ang)), add(c, rot(b, ang))
        # bulge: control points pushed outwards
        c1 = lerp(A, M, 0.85)
        c1 = add(c1, mul(sub(M, lerp(A, B, 0.5)), 0.35))
        c2 = lerp(B, M, 0.85)
        c2 = add(c2, mul(sub(M, lerp(A, B, 0.5)), 0.35))
        p.curve(c1, c2, B)
    return p.close()
