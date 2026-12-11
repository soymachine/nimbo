// Nimbo Book 1 - build the interior as one Illustrator document (32 artboards, 8.5 x 11 in).
// In Illustrator: File > Scripts > Other Script... and pick this file.
// Output: ../ai/Nimbo_Book1_Interior.ai (next to this folder).
#target illustrator
#include "lib/nimbo_builder.jsxinc"
#include "data/interior_data.jsxinc"

(function () {
    var here = new File($.fileName).parent;
    var outDir = new Folder(here.parent.fsName + "/ai");
    if (!outDir.exists) outDir.create();
    var started = new Date().getTime();
    app.userInteractionLevel = UserInteractionLevel.DONTDISPLAYALERTS;
    var doc = NB.build(NIMBO_DOC, { columns: 4, gap: 72, globalSwatches: true });
    var file = new File(outDir.fsName + "/" + NIMBO_DOC.name + ".ai");
    NB.save(doc, file);
    app.userInteractionLevel = UserInteractionLevel.DISPLAYALERTS;
    NB.report("Interior (" + NIMBO_DOC.artboards.length + " artboards)", file, started);
})();
