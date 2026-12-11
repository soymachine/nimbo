"""Front and back covers (full colour), built as separate artboards in the cover document."""
import math

from .art import COVER, Pen, letter, nimbo, squeegee, wrench, broom
from .doc import BLEED, IN, MID, OUT, TRIM_H, TRIM_W, guide_rect, shape, text
from .geom import Path, add, circle, ellipse, poly, rect, rot, rrect, smooth, wavy_blob

CX = TRIM_W / 2.0
SERIES = "Nimbo · Book 1"
TITLE = "Nimbo Tries to Help"
SUBTITLE = "Funny Jobs to Color"
CALLOUT = "Thick pages help reduce bleed-through"
CALLOUT_LAYER = "Verify paper claim before release"
BACK_COPY = ("Nimbo wants to help. He can fix a car, drive a taxi, or cook dinner. At least, he thinks he can. "
             "Color twelve funny jobs and draw one more for Nimbo to try!")
BACK_LINES = ["Nimbo wants to help.", "He can fix a car, drive a taxi,", "or cook dinner.",
              "At least, he thinks he can.", "Color twelve funny jobs", "and draw one more for Nimbo to try!"]

assert " ".join(BACK_LINES) == BACK_COPY


def background(ab, color="YELLOW"):
    bg = Pen(COVER)
    bg.items.append(shape(rect(-BLEED, -BLEED, TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED), fill=color, stroke=None,
                          sw=0, name="Background (bleed)"))
    return bg


def motion_arc(pen, pts, sw=2.6):
    pen.items.append(shape(smooth(pts, closed=False), fill=None, stroke="CORAL", sw=sw))


def chef_hat(pen, c, ang=0.0, s=1.0):
    pen.fill(wavy_blob(add(c, rot((0, -34 * s), ang)), 50 * s, 32 * s, 6, 0.16, phase=0.3, ang=ang), "hat", OUT)
    pen.fill(rrect(-40 * s, -14 * s, 80 * s, 28 * s, 6 * s).map(lambda p: add(c, rot(p, ang))), "hat", OUT)


def front(ab):
    bg = background(ab, "YELLOW")
    # soft sunburst behind Nimbo
    for k in range(12):
        a0 = k * math.pi / 6
        a1 = a0 + math.pi / 12
        c = (CX, 560)
        R = 520
        bg.items.append(shape(poly([c, add(c, (R * math.cos(a0), R * math.sin(a0))),
                                    add(c, (R * math.cos(a1), R * math.sin(a1)))]),
                              fill="YELLOW_LT", stroke=None, sw=0))
    bg.items.append(shape(circle((CX, 560), 210), fill="YELLOW_LT", stroke=None, sw=0))
    ab.add("Background", bg.items)

    art = Pen(COVER)
    # Nimbo juggling: wrench, chef's hat, letter, squeegee.  The letter is slipping.
    motion_arc(art, [(130, 420), (180, 330), (306, 300), (430, 330), (486, 410)])
    motion_arc(art, [(92, 600), (76, 500), (112, 430)], 2.4)
    motion_arc(art, [(510, 470), (538, 540), (524, 600)], 2.2)
    wrench((136, 404), 120, -0.9, art, w=17)
    chef_hat(art, (486, 400), 0.35, 1.05)
    squeegee((536, 528), 0.9, art, 120)
    # the slipping letter, tumbling away from a reaching hand

    arms = [{"hand": (-150, 240), "type": "wave", "bend": 14},
            {"hand": (150, 232), "type": "wave", "bend": -14},
            {"hand": (-176, 110), "type": "wave", "bend": -10},
            {"hand": (180, 120), "type": "paw", "bend": 10}]
    items, _ = nimbo(CX + 10, 760, 1.28, arms=arms, expr="oops", look=(-0.8, -0.6), pal=COVER)
    art.extend(items)
    # the slipping letter, tumbling out of reach in front of everything
    letter((86, 716), 80, 52, -0.5, art)
    for a, b in (((52, 650), (60, 628)), ((88, 644), (92, 620)), ((124, 654), (120, 632))):
        art.items.append(shape(Path().move(a).line(b), fill=None, stroke="INK", sw=3))
    ab.add("Artwork", art.items)

    # type: series label above the title, subtitle below it
    pill = Pen(COVER)
    pill.items.append(shape(rrect(CX - 98, 40, 196, 40, 20), fill="TEAL_DK", stroke=None, sw=0, name="Series pill"))
    pill.items.append(shape(rrect(CX - 156, 288, 312, 50, 25), fill="CORAL", stroke="INK", sw=3.5,
                            name="Subtitle band"))
    ab.add("Artwork", pill.items)
    ab.add("Type", text(CX, 67, SERIES, role="displaybold", size=20, fill="W", name="Series label", tracking=40))
    ab.add("Type", text(CX, 186, "Nimbo", role="displaybold", size=124, fill="CORAL", stroke="INK", sw=4,
                        name="Title line 1"))
    ab.add("Type", text(CX, 262, "Tries to Help", role="displaybold", size=64, fill="TEAL", stroke="INK", sw=3,
                        name="Title line 2"))
    ab.add("Type", text(CX, 322, SUBTITLE, role="displaybold", size=28, fill="W", name="Subtitle"))

    # callout on its own layer (hidden + non-printing until the paper is verified)
    cp = Pen(COVER)
    burst = []
    for k in range(28):
        a = k * math.pi / 14
        r = 74 if k % 2 == 0 else 64
        burst.append((518 + r * math.cos(a), 688 + r * math.sin(a)))
    cp.items.append(shape(smooth(burst, tension=0.4), fill="W", stroke="INK", sw=3.5, name="Callout burst"))
    ab.add(CALLOUT_LAYER, cp.items)
    ab.add(CALLOUT_LAYER, text(518, 672, ["Thick pages", "help reduce", "bleed-through"], role="displaybold",
                               size=15, leading=18, fill="INK", name="Callout text"))
    ab.add("Guides", guide_rect(0.375 * 72, 0.375 * 72, TRIM_W - 0.75 * 72, TRIM_H - 0.75 * 72))


def back(ab):
    bg = background(ab, "YELLOW")
    bg.items.append(shape(rrect(70, 70, TRIM_W - 140, 250, 28), fill="CREAM", stroke="INK", sw=3.5,
                          name="Copy panel"))
    ab.add("Background", bg.items)
    ab.add("Type", text(CX, 128, BACK_LINES, role="body", size=21, leading=30, fill="INK", name="Back copy"))

    art = Pen(COVER)

    def tool_wrench(xf, hp, d):
        p = Pen(COVER)
        wrench(xf.p(add(hp, (0, 34))), 96, -1.4, p, w=14)
        return p.items

    def tool_spatula(xf, hp, d):
        p = Pen(COVER)
        c = xf.p(hp)
        p.fill(rrect(-6, -60, 12, 70, 6).map(lambda q: add(c, rot(q, 0.25))), "handle", MID + 0.6)
        p.fill(rrect(-22, -112, 44, 56, 10).map(lambda q: add(c, rot(q, 0.25))), "steel", MID + 0.6)
        return p.items

    def tool_squeegee(xf, hp, d):
        p = Pen(COVER)
        squeegee(xf.p(add(hp, (0, 10))), -0.3, p, 100)
        return p.items

    def tool_brush(xf, hp, d):
        p = Pen(COVER)
        c = xf.p(hp)
        loc = lambda q: add(c, rot(q, 0.35))
        p.fill(rrect(-5, -10, 10, 60, 5).map(loc), "wood", MID)
        p.fill(rrect(-11, -26, 22, 18, 4).map(loc), "steel", MID)
        p.fill(Path().move((-11, -26)).line((11, -26)).curve((12, -44), (4, -56), (0, -60))
               .curve((-4, -56), (-12, -44), (-11, -26)).close().map(loc), "CORAL", MID)
        return p.items

    arms = [{"hand": (-146, 246), "type": "grip", "bend": 12},
            {"hand": (150, 246), "type": "grip", "bend": -12},
            {"hand": (-170, 100), "type": "grip", "bend": -8},
            {"hand": (176, 100), "type": "grip", "bend": 8}]
    items, _ = nimbo(CX + 6, 668, 0.86, arms=arms, expr="happy", look=(0.1, 0.3), pal=COVER,
                     props={0: tool_wrench, 1: tool_spatula, 2: tool_squeegee, 3: tool_brush})
    art.extend(items)
    ab.add("Artwork", art.items)
    # production guides: safe area, barcode box and publisher info area (non-printing)
    ab.add("Guides", guide_rect(0.375 * 72, 0.375 * 72, TRIM_W - 0.75 * 72, TRIM_H - 0.75 * 72))
    ab.add("Guides", guide_rect(TRIM_W - 0.375 * 72 - 2.0 * 72, TRIM_H - 0.375 * 72 - 1.2 * 72, 2.0 * 72, 1.2 * 72))
    ab.add("Guides", guide_rect(0.375 * 72 + 18, TRIM_H - 0.375 * 72 - 1.2 * 72, 3.0 * 72, 1.2 * 72))
    ab.add("Guides", text(TRIM_W - 0.375 * 72 - 72, TRIM_H - 0.375 * 72 - 0.6 * 72 + 4, "BARCODE AREA 2 × 1.2 in",
                          role="body", size=9, fill="CORAL", name="Barcode note"))
    ab.add("Guides", text(0.375 * 72 + 18 + 108, TRIM_H - 0.375 * 72 - 0.6 * 72 + 4, "PUBLISHER INFO AREA",
                          role="body", size=9, fill="CORAL", name="Publisher note"))
