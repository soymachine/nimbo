// Nimbo Book 1 - assemble the full cover wrap (back + spine + front) once the printer's
// template is available.  Run with Nimbo_Book1_Cover.ai open and active.
//
// It asks for the spine width and bleed from the printer's template, adds a "Full Wrap"
// artboard, and places copies of the back and front cover art on it, with a spine panel
// and non-printing spine guides.  The original front/back artboards are left untouched.
// Always check the result against the printer's own template (place it on a locked
// layer named "Printer template") before export.
#target illustrator

(function () {
    if (!app.documents.length) { alert("Open Nimbo_Book1_Cover.ai first."); return; }
    var doc = app.activeDocument;
    var front = null, back = null;
    for (var i = 0; i < doc.artboards.length; i++) {
        if (doc.artboards[i].name === "Front Cover") front = i;
        if (doc.artboards[i].name === "Back Cover") back = i;
    }
    if (front === null || back === null) { alert("Artboards 'Front Cover' and 'Back Cover' were not found."); return; }

    var spineIn = parseFloat(prompt("Spine width from the printer's template (inches):", "0.25"));
    if (isNaN(spineIn) || spineIn < 0) return;
    var bleedIn = parseFloat(prompt("Bleed from the printer's template (inches):", "0.125"));
    if (isNaN(bleedIn) || bleedIn < 0) return;
    var spine = spineIn * 72, bleed = bleedIn * 72;

    var fr = doc.artboards[front].artboardRect, br = doc.artboards[back].artboardRect;
    var trimW = fr[2] - fr[0], trimH = fr[1] - fr[3];

    // place the wrap artboard below the existing artboards
    var lowest = 0;
    for (var j = 0; j < doc.artboards.length; j++) lowest = Math.min(lowest, doc.artboards[j].artboardRect[3]);
    var L = br[0], T = lowest - 144;
    var wrapW = trimW * 2 + spine, wrapH = trimH;
    var wrap = doc.artboards.add([L, T, L + wrapW, T - wrapH]);
    wrap.name = "Full Wrap (spine " + spineIn + " in)";

    function layer(name) {
        try { return doc.layers.getByName(name); } catch (e) { return null; }
    }
    function copyPanel(abName, dx, dy) {
        for (var k = 0; k < doc.layers.length; k++) {
            var lay = doc.layers[k];
            var wasLocked = lay.locked, wasVisible = lay.visible;
            lay.locked = false;
            lay.visible = true;
            var groups = lay.groupItems;
            for (var g = groups.length - 1; g >= 0; g--) {
                if (groups[g].name.indexOf(abName + " - ") === 0) {
                    var dup = groups[g].duplicate(lay, ElementPlacement.PLACEATBEGINNING);
                    dup.name = "Wrap: " + groups[g].name;
                    dup.translate(dx, dy);
                }
            }
            lay.locked = wasLocked;
            lay.visible = wasVisible;
        }
    }
    copyPanel("Back Cover", L - br[0], T - br[1]);
    copyPanel("Front Cover", (L + trimW + spine) - fr[0], T - fr[1]);

    // spine panel and guides
    var bgLayer = layer("Background") || doc.layers[doc.layers.length - 1];
    var bgLocked = bgLayer.locked;
    bgLayer.locked = false;
    var sp = bgLayer.pathItems.rectangle(T + bleed, L + trimW - 1, spine + 2, wrapH + 2 * bleed);
    sp.name = "Spine panel";
    sp.stroked = false;
    try { sp.fillColor = doc.swatches.getByName("Nimbo Teal").color; } catch (e1) { sp.filled = true; }
    bgLayer.locked = bgLocked;

    var gLayer = layer("Guides");
    if (gLayer) {
        var gl = gLayer.locked;
        gLayer.locked = false;
        var xs = [L + trimW, L + trimW + spine];
        for (var x = 0; x < xs.length; x++) {
            var ln = gLayer.pathItems.add();
            ln.setEntirePath([[xs[x], T + bleed + 36], [xs[x], T - wrapH - bleed - 36]]);
            ln.guides = true;
        }
        gLayer.locked = gl;
    }

    if (spineIn >= 0.25) {
        var tLayer = layer("Type") || doc.layers[0];
        var tf = tLayer.textFrames.pointText([L + trimW + spine / 2, T - wrapH / 2]);
        tf.contents = "Nimbo Tries to Help";
        try { tf.textRange.characterAttributes.textFont = app.textFonts.getByName("Fredoka-Bold"); } catch (e2) {}
        tf.textRange.characterAttributes.size = Math.min(18, spine * 0.55);
        try { tf.textRange.characterAttributes.fillColor = doc.swatches.getByName("Nimbo White").color; } catch (e3) {}
        tf.textRange.paragraphAttributes.justification = Justification.CENTER;
        tf.rotate(-90);
        tf.name = "Spine title";
    }
    alert("Full wrap added: " + (wrapW / 72).toFixed(3) + " x " + (wrapH / 72).toFixed(3) +
          " in trim, plus " + bleedIn + " in bleed.\nSet File > Document Setup bleed to match the template, " +
          "then check every edge against the printer's template before export.");
})();
