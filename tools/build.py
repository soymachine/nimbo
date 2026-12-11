#!/usr/bin/env python3
"""Build the Nimbo Book 1 project.

Writes:
  illustrator/data/*.jsxinc    page data for the Illustrator build scripts
  output/svg/...               one SVG per artboard (opens in Illustrator, layers kept)
  output/proof/*.pdf           vector review proofs (interior + covers)
  output/preview/*.png         contact sheet and cover thumbnails

Usage: python3 tools/build.py [--no-render]
"""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from nimbo import cover, pages  # noqa: E402
from nimbo.doc import BLEED, TRIM_H, TRIM_W, Document, font_css, jsx_data, svg_artboard, write  # noqa: E402

INTERIOR_NAME = "Nimbo_Book1_Interior"
COVER_NAME = "Nimbo_Book1_Cover"

PAGE_TITLES = {1: "Title page", 3: "Opening", 29: "Ending", 31: "Drawing activity"}
PAGE_TITLES.update(pages.JOBS)


def build_interior():
    doc = Document(INTERIOR_NAME, ["Type", "Artwork", "Guides"],
                   {"Guides": {"printable": False, "locked": True}})
    for n in range(1, 33):
        title = PAGE_TITLES.get(n, "Blank (reverse of p%d)" % (n - 1))
        ab = doc.artboard("%02d %s" % (n, title))
        if n in pages.ILLUSTRATED:
            pages.ILLUSTRATED[n](ab)
            if n not in (1, 31):
                sc = pages.fit_artwork(ab)
                if sc < 0.999:
                    print("  page %d picture scaled to %.0f%% to fit the live area" % (n, sc * 100))
            if n != 1:
                ab.add("Type", pages.page_number(n))
        pages.guides(ab, n)
    return doc


def build_cover():
    layers = [cover.CALLOUT_LAYER, "Type", "Artwork", "Background", "Guides"]
    doc = Document(COVER_NAME, layers, {
        cover.CALLOUT_LAYER: {"visible": False, "printable": False},
        "Guides": {"printable": False, "locked": True},
        "Background": {"locked": True},
    })
    cover.front(doc.artboard("Front Cover"))
    cover.back(doc.artboard("Back Cover"))
    return doc


def item_bbox(it):
    x0, y0, x1, y1 = it["path"].tight_bbox()
    h = (it.get("sw") or 0) / 2.0 if it.get("stroke") else 0
    return x0 - h, y0 - h, x1 + h, y1 + h


def check_interior(doc):
    """Artwork must stay inside the live area (trim minus margins, binding side wider)."""
    problems = []
    lx0, ly0, lx1, ly1 = pages.LIVE
    tol = 2.0
    for n, ab in enumerate(doc.artboards, 1):
        xs = [item_bbox(it) for it in ab.layers["Artwork"] if it["kind"] == "path"]
        if not xs:
            continue
        x0 = min(b[0] for b in xs)
        y0 = min(b[1] for b in xs)
        x1 = max(b[2] for b in xs)
        y1 = max(b[3] for b in xs)
        bad = []
        if x0 < lx0 - tol:
            bad.append("left %.1f" % (x0 - lx0))
        if x1 > lx1 + tol:
            bad.append("right +%.1f" % (x1 - lx1))
        if y0 < ly0 - tol:
            bad.append("top %.1f" % (y0 - ly0))
        if y1 > ly1 + tol:
            bad.append("bottom +%.1f" % (y1 - ly1))
        if bad:
            problems.append("page %d: %s" % (n, ", ".join(bad)))
        colors = set()
        for it in ab.layers["Artwork"] + ab.layers["Type"]:
            colors.add(it.get("fill"))
            colors.add(it.get("stroke"))
        extra = colors - {"K", "W", None}
        if extra:
            problems.append("page %d: non-B/W colours %s" % (n, sorted(extra)))
    return problems


def main():
    render = "--no-render" not in sys.argv
    out = os.path.join(ROOT, "output")
    interior = build_interior()
    cov = build_cover()

    write(os.path.join(ROOT, "illustrator", "data", "interior_data.jsxinc"), jsx_data(interior, "NIMBO_DOC"))
    write(os.path.join(ROOT, "illustrator", "data", "cover_data.jsxinc"), jsx_data(cov, "NIMBO_DOC"))

    problems = check_interior(interior)
    for p in problems:
        print("WARNING", p)

    svg_int = []
    for n, ab in enumerate(interior.artboards, 1):
        path = os.path.join(out, "svg", "interior", "%s_p%02d.svg" % (INTERIOR_NAME, n))
        write(path, svg_artboard(ab, fonts_rel="../../../fonts"))
        svg_int.append(path)
    svg_cov = []
    for ab, slug in zip(cov.artboards, ("front", "back")):
        path = os.path.join(out, "svg", "cover", "%s_%s.svg" % (COVER_NAME, slug))
        write(path, svg_artboard(ab, fonts_rel="../../../fonts", extra_margin=BLEED,
                                 hidden_layers=(cover.CALLOUT_LAYER,)))
        svg_cov.append(path)
    callout_preview = os.path.join(out, "svg", "cover", "%s_front_with_callout.svg" % COVER_NAME)
    write(callout_preview, svg_artboard(cov.artboards[0], fonts_rel="../../../fonts", extra_margin=BLEED))

    print("Wrote %d interior SVGs, %d cover SVGs, Illustrator data for %d + %d artboards"
          % (len(svg_int), len(svg_cov) + 1, len(interior.artboards), len(cov.artboards)))
    if not render:
        return

    # --- proofs ---------------------------------------------------------
    proof_dir = os.path.join(out, "proof")
    os.makedirs(proof_dir, exist_ok=True)

    def proof(svgs, w_in, h_in, pdf_name):
        body = []
        for p in svgs:
            s = open(p, encoding="utf-8").read()
            s = s.replace("<svg ", '<svg style="width:%.4fin;height:%.4fin;display:block" ' % (w_in, h_in), 1)
            body.append('<div class="pg">%s</div>' % s)
        html = ("<!doctype html><html><head><meta charset='utf-8'><style>%s"
                "@page{size:%.4fin %.4fin;margin:0}body{margin:0}.pg{page-break-after:always;width:%.4fin;"
                "height:%.4fin;overflow:hidden}</style></head><body>%s</body></html>"
                % (font_css("../../fonts"), w_in, h_in, w_in, h_in, "".join(body)))
        hp = os.path.join(proof_dir, pdf_name + ".html")
        write(hp, html)
        subprocess.check_call(["node", os.path.join(HERE, "proof.js"), hp, os.path.join(proof_dir, pdf_name + ".pdf"),
                               "%.4f" % w_in, "%.4f" % h_in])
        os.remove(hp)

    proof(svg_int, 8.5, 11, INTERIOR_NAME + "_proof")
    bw = (TRIM_W + 2 * BLEED) / 72.0
    bh = (TRIM_H + 2 * BLEED) / 72.0
    proof(svg_cov + [callout_preview], bw, bh, COVER_NAME + "_proof")

    # --- previews -------------------------------------------------------
    prev = os.path.join(out, "preview")
    tmp = os.path.join(prev, "_png")
    subprocess.check_call(["node", os.path.join(HERE, "render.js"), tmp, "1"] + svg_int + svg_cov + [callout_preview])
    pngs = [os.path.join(tmp, os.path.basename(p).replace(".svg", ".png")) for p in svg_int]
    subprocess.check_call(["node", os.path.join(HERE, "contact.js"), os.path.join(prev, "interior_contact_sheet.png"),
                           "8", "200"] + pngs)
    subprocess.check_call(["node", os.path.join(HERE, "render.js"), prev, "1.5"] + svg_cov + [callout_preview])
    subprocess.check_call(["node", os.path.join(HERE, "thumb.js"),
                           os.path.join(prev, "%s_front.png" % COVER_NAME),
                           os.path.join(prev, "cover_thumbnail_160px.png"), "160"])
    for f in os.listdir(tmp):
        os.remove(os.path.join(tmp, f))
    os.rmdir(tmp)
    print("Proofs and previews written to", out)


if __name__ == "__main__":
    main()
