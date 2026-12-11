// Nimbo Book 1 - build the editable front and back covers (separate document from the interior).
// In Illustrator: File > Scripts > Other Script... and pick this file.
// Output: ../ai/Nimbo_Book1_Cover.ai
// The layer "Verify paper claim before release" is hidden and non-printing.  Turn it on only
// after the printed paper has been checked against the claim.
#target illustrator
#include "lib/nimbo_builder.jsxinc"
#include "data/cover_data.jsxinc"

(function () {
    var here = new File($.fileName).parent;
    var outDir = new Folder(here.parent.fsName + "/ai");
    if (!outDir.exists) outDir.create();
    var started = new Date().getTime();
    app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
    // 0.125 in (9 pt) bleed on all sides; the background art already extends into it
    var doc = NB.build(NIMBO_DOC, { columns: 2, gap: 144, globalSwatches: true, bleed: 9 });
    var file = new File(outDir.fsName + "/" + NIMBO_DOC.name + ".ai");
    NB.save(doc, file);
    app.userInteractionLevel = UserInteractionLevel.DISPLAYALERTS;
    NB.report("Covers (front + back)", file, started);
})();
