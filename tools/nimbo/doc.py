"""Document model: artboards -> layers -> items, plus SVG and ExtendScript-data writers."""
import json
import os

from .geom import Path, rect

PT = 72.0
TRIM_W, TRIM_H = 8.5 * PT, 11 * PT
BLEED = 0.125 * PT

# Line weights (points).  Outer contours are bold, interior lines lighter.
OUT = 4.6
MID = 3.4
IN = 2.4

# Colour swatches: name -> (CMYK %, RGB hex).  The interior uses only K and W.
SWATCHES = {
    "K": ((0, 0, 0, 100), "#000000"),
    "W": ((0, 0, 0, 0), "#ffffff"),
    # cover palette
    "INK": ((75, 68, 50, 70), "#23263a"),
    "TEAL": ((72, 0, 36, 0), "#2bb5ac"),
    "TEAL_LT": ((38, 0, 20, 0), "#9fe0d8"),
    "TEAL_DK": ((85, 22, 50, 6), "#178a83"),
    "YELLOW": ((0, 14, 80, 0), "#ffd447"),
    "YELLOW_LT": ((0, 5, 45, 0), "#ffe99a"),
    "CORAL": ((0, 66, 60, 0), "#ff6f5e"),
    "CORAL_LT": ((0, 38, 30, 0), "#ffa89a"),
    "PINK": ((0, 45, 25, 0), "#ff9fae"),
    "CREAM": ((0, 3, 12, 0), "#fff6e3"),
    "STEEL": ((40, 25, 20, 0), "#a3b2be"),
    "STEEL_DK": ((60, 45, 35, 10), "#6d7b88"),
    "WOOD": ((10, 45, 75, 5), "#d98c4a"),
    "BLUE_LT": ((30, 5, 0, 0), "#b6e3f7"),
    "MUSTARD": ((5, 30, 90, 0), "#f2b524"),
}

FONTS = {
    # role: (CSS family, CSS weight, Illustrator PostScript candidates)
    "display": ("Fredoka", 600, ["Fredoka-SemiBold", "Fredoka-Bold", "ArialRoundedMTBold", "MyriadPro-Bold",
                                 "Arial-BoldMT"]),
    "displaybold": ("Fredoka", 700, ["Fredoka-Bold", "Fredoka-SemiBold", "ArialRoundedMTBold", "MyriadPro-Bold",
                                     "Arial-BoldMT"]),
    "body": ("Andika", 400, ["Andika-Regular", "Andika", "MyriadPro-Regular", "ArialMT"]),
    "bodybold": ("Andika", 700, ["Andika-Bold", "Andika-Regular", "MyriadPro-Bold", "Arial-BoldMT"]),
}


def shape(path, fill="W", stroke="K", sw=OUT, evenodd=False, name=None):
    return {"kind": "path", "path": path, "fill": fill, "stroke": stroke, "sw": sw,
            "evenodd": evenodd, "name": name}


def line(path, sw=IN, stroke="K"):
    return shape(path, fill=None, stroke=stroke, sw=sw)


def solid(path, color="K"):
    return shape(path, fill=color, stroke=None, sw=0)


def text(x, y, lines, role="body", size=24, leading=None, align="center", fill="K",
         stroke=None, sw=0, tracking=0, name=None):
    if isinstance(lines, str):
        lines = [lines]
    return {"kind": "text", "x": x, "y": y, "lines": lines, "role": role, "size": size,
            "leading": leading or size * 1.25, "align": align, "fill": fill, "stroke": stroke,
            "sw": sw, "tracking": tracking, "name": name}


def guide_rect(x, y, w, h):
    return {"kind": "guide", "path": rect(x, y, w, h)}


class Artboard:
    def __init__(self, name, w=TRIM_W, h=TRIM_H, layers=("Artwork", "Type", "Guides")):
        self.name = name
        self.w, self.h = w, h
        self.layers = {l: [] for l in layers}
        self.layer_order = list(layers)

    def add(self, layer, items):
        if isinstance(items, dict):
            items = [items]
        self.layers[layer].extend(items)


class Document:
    def __init__(self, name, layers, layer_options=None):
        self.name = name
        self.layer_names = list(layers)          # top-to-bottom in Illustrator's panel order
        self.layer_options = layer_options or {}  # name -> {visible, printable, locked}
        self.artboards = []

    def artboard(self, name, w=TRIM_W, h=TRIM_H):
        ab = Artboard(name, w, h, self.layer_names)
        self.artboards.append(ab)
        return ab


# ---------------------------------------------------------------------
# SVG writer (previews; also opens in Illustrator with layers as <g id>)
# ---------------------------------------------------------------------

def _col(c):
    return SWATCHES[c][1] if c else "none"


def _svg_item(it, out):
    k = it["kind"]
    if k == "path":
        attrs = ['d="%s"' % it["path"].svg_d(), 'fill="%s"' % _col(it["fill"])]
        if it["stroke"]:
            attrs.append('stroke="%s" stroke-width="%.2f" stroke-linecap="round" stroke-linejoin="round"'
                         % (_col(it["stroke"]), it["sw"]))
        if it["evenodd"]:
            attrs.append('fill-rule="evenodd"')
        out.append("<path %s/>" % " ".join(attrs))
    elif k == "guide":
        out.append('<path d="%s" fill="none" stroke="#00b7ff" stroke-width="0.75" stroke-dasharray="4 3"/>'
                   % it["path"].svg_d())
    elif k == "text":
        fam, wt, _ = FONTS[it["role"]]
        anchor = {"center": "middle", "left": "start", "right": "end"}[it["align"]]
        st = ""
        if it["stroke"]:
            st = ' stroke="%s" stroke-width="%.2f" stroke-linejoin="round"' % (_col(it["stroke"]), it["sw"])
        ls = ' letter-spacing="%.2f"' % (it["tracking"] / 1000.0 * it["size"]) if it["tracking"] else ""
        spans = []
        for i, ln in enumerate(it["lines"]):
            spans.append('<tspan x="%.2f" y="%.2f">%s</tspan>' % (
                it["x"], it["y"] + i * it["leading"], _esc(ln)))
        out.append('<text font-family="%s" font-weight="%d" font-size="%.2f" text-anchor="%s" fill="%s"%s%s>%s</text>'
                   % (fam, wt, it["size"], anchor, _col(it["fill"]), st, ls, "".join(spans)))


def _esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def font_css(fonts_rel, wrap=None):
    css = ("@font-face{font-family:Fredoka;src:url(%s/Fredoka-SemiBold.ttf);font-weight:600}"
           "@font-face{font-family:Fredoka;src:url(%s/Fredoka-Bold.ttf);font-weight:700}"
           "@font-face{font-family:Andika;src:url(%s/Andika-Regular.ttf);font-weight:400}"
           "@font-face{font-family:Andika;src:url(%s/Andika-Bold.ttf);font-weight:700}") % ((fonts_rel,) * 4)
    return "<%s>%s</%s>" % (wrap, css, wrap) if wrap else css


def svg_artboard(ab, fonts_rel="../fonts", show_guides=False, hidden_layers=(), extra_margin=0):
    m = extra_margin
    out = ['<svg xmlns="http://www.w3.org/2000/svg" width="%.2f" height="%.2f" viewBox="%.2f %.2f %.2f %.2f">'
           % (ab.w + 2 * m, ab.h + 2 * m, -m, -m, ab.w + 2 * m, ab.h + 2 * m)]
    out.append("<title>%s</title>" % _esc(ab.name))
    out.append(font_css(fonts_rel, "style"))
    if not m:
        out.append('<rect x="0" y="0" width="%.2f" height="%.2f" fill="#ffffff"/>' % (ab.w, ab.h))
    # Illustrator stacks the first layer on top; SVG paints later groups on top.
    for lname in reversed(ab.layer_order):
        if lname == "Guides" and not show_guides:
            continue
        if lname in hidden_layers:
            continue
        lid = lname.replace(" ", "_").replace(".", "")
        out.append('<g id="%s">' % lid)
        for it in ab.layers[lname]:
            _svg_item(it, out)
        out.append("</g>")
    out.append("</svg>")
    return "\n".join(out)


# ---------------------------------------------------------------------
# ExtendScript data writer
# ---------------------------------------------------------------------

def _r(v):
    return round(v, 2)


def _js_item(it):
    k = it["kind"]
    if k in ("path", "guide"):
        subs = []
        for s in it["path"].subs:
            subs.append({"c": 1 if s["closed"] else 0,
                         "p": [[_r(a[0]), _r(a[1]), _r(i[0]), _r(i[1]), _r(o[0]), _r(o[1])]
                               for a, i, o in s["pts"]]})
        d = {"k": "g" if k == "guide" else "p", "s": subs}
        if k == "path":
            d.update({"f": it["fill"], "st": it["stroke"], "w": _r(it["sw"]), "eo": 1 if it["evenodd"] else 0})
            if it.get("name"):
                d["n"] = it["name"]
        return d
    if k == "text":
        return {"k": "t", "x": _r(it["x"]), "y": _r(it["y"]), "l": it["lines"], "fn": FONTS[it["role"]][2],
                "sz": it["size"], "ld": _r(it["leading"]), "al": it["align"], "f": it["fill"],
                "st": it["stroke"], "w": it["sw"], "tr": it["tracking"], "n": it.get("name")}
    raise ValueError(k)


def jsx_data(doc, var):
    data = {
        "name": doc.name,
        "layers": doc.layer_names,
        "layerOptions": doc.layer_options,
        "swatches": {k: v[0] for k, v in SWATCHES.items()},
        "artboards": [],
    }
    for ab in doc.artboards:
        data["artboards"].append({
            "name": ab.name, "w": ab.w, "h": ab.h,
            "layers": {l: [_js_item(it) for it in ab.layers[l]] for l in ab.layer_order},
        })
    body = json.dumps(data, separators=(",", ":"), ensure_ascii=True)
    return "// Generated by tools/build.py - do not edit by hand.\nvar %s = %s;\n" % (var, body)


def write(path, content):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
