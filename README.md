# Nimbo · Book 1 — *Nimbo Tries to Help*

**Funny Jobs to Color**. This is an English coloring book for ages 5–8, set up as an editable Adobe Illustrator project.

Nimbo is a kind, four-armed monster with three eyes. He tries twelve human jobs and makes a harmless mess at every one. At the end, everyone helps him tidy up, and he finds the job that suits him: handing out four brushes at once.

## What's here

| Path | What it is |
|---|---|
| `illustrator/Build Interior.jsx` | Builds `ai/Nimbo_Book1_Interior.ai`: one CMYK document with **32 artboards**, numbered in reading order, at an 8.5 × 11 in portrait trim. |
| `illustrator/Build Cover.jsx` | Builds `ai/Nimbo_Book1_Cover.ai`: a separate CMYK document with **Front Cover** and **Back Cover** artboards and 0.125 in bleed. |
| `illustrator/Assemble Cover Wrap.jsx` | Run this when the printer's template arrives. It asks for the spine width and bleed, then adds a **Full Wrap** artboard (back + spine + front). |
| `illustrator/lib/`, `illustrator/data/` | The builder library and the generated page data (vector paths, text, layers). |
| `output/svg/` | One SVG per artboard. Each opens directly in Illustrator with its layers and live text intact. |
| `output/proof/` | Vector PDF proofs for review: the interior (32 pp) and the covers (front, back, and front with the callout shown). |
| `output/preview/` | The interior contact sheet, cover PNGs and a 160 px cover thumbnail. |
| `fonts/` | Fredoka SemiBold/Bold (display) and Andika Regular/Bold (captions). All are under the SIL Open Font License, which is included. |
| `tools/` | The Python generator that is the single source for all of the above (`tools/build.py`). |

## Making the .ai files

1. Install the four fonts in `fonts/` (Fredoka-SemiBold, Fredoka-Bold, Andika-Regular, Andika-Bold).
2. In Illustrator, choose **File › Scripts › Other Script…** and run `illustrator/Build Interior.jsx`. Then run `illustrator/Build Cover.jsx`.
3. Both files are saved into a new `ai/` folder. If a font is missing, the closing message names it.

Each build takes a short while, because every curve is created as a native, editable Illustrator path.

## How the documents are organised

**Interior (`Nimbo_Book1_Interior.ai`)**
- Artboards are named `01 Title page` through `32 Blank (reverse of p31)`. Every even page is blank, so each illustrated page has a blank reverse.
- Layers, top to bottom:
  - **Type**: live point text for captions, folios, the title and the in-picture labels (JOBS, COPY, TAXI, MAIL).
  - **Artwork**: grouped per page.
  - **Guides**: live-area guides. This layer is locked and non-printing.
- Colour is black and white only: K 100 outlines and white fills, held in the global swatches *Nimbo Black* and *Nimbo White*. The build checks that no other colour appears on an interior page.
- Live area: 0.75 in on the binding (left) edge and 0.5 in on the other three edges. All illustrated pages are rectos. Every picture is kept inside this area and above the caption.
- Line weights: about 4.6 pt for bold outer contours, 3.4 pt for mid-weight lines and 2.4 pt for interior detail. All caps and joins are rounded, and solid black is used only for pupils and noses.

**Cover (`Nimbo_Book1_Cover.ai`)**
- Layers, top to bottom:
  - **Verify paper claim before release**: holds the callout "Thick pages help reduce bleed-through". It is **hidden and non-printing** by default. Turn it on only after checking that the printed paper supports the claim.
  - **Type**: live text for the series label, title, subtitle and back-cover copy.
  - **Artwork**
  - **Background**: locked. It runs into the bleed.
  - **Guides**: non-printing. It holds the safe area plus placeholder boxes for the barcode (2 × 1.2 in) and the publisher information.
- Colours are global process swatches (*Nimbo Teal*, *Nimbo Yellow*, *Nimbo Coral*, *Nimbo Ink*, …), so a single swatch edit recolours the whole cover.

**Full wrap.** Once the printer's template is available, open the cover document and run `Assemble Cover Wrap.jsx`. It adds a wrap artboard containing copies of the back and front art, a spine panel and spine guides. Then set Document Setup bleed to match the template and check every edge against it.

## Page map

| Page | Content |
|---|---|
| 1 | Title page: Nimbo waving with all four hands |
| 3 | Opening: the job board |
| 5 | Mechanic: four wheels in a row, the car still on the lift, Nimbo holding the one new wheel |
| 7 | Office worker: an arch of copies, all four hands on COPY, a sheet on his head |
| 9 | Taxi driver: side view in a cow field, the cow nose-to-nose with the passenger through the window |
| 11 | Window cleaner: a three-eyed face wiped into the foam on a high-rise window, simple skyline |
| 13 | Waiter: a pancake tower for one, an egg in a teacup for two |
| 15 | Cook: the dough lifts the chef's hat, four hands hold it down |
| 17 | Lighthouse keeper: dusk, a tea towel over the lamp, a giant duck on the cloud |
| 19 | Crane operator: wide harbour view, a net of rubber ducks over a clear dock |
| 21 | Dog groomer: one huge fluff cloud with a nose and four paws |
| 23 | Gardener: a leafy Nimbo topiary, four thumbs up |
| 25 | Librarian: book houses, a book castle, a child peeking through an open-book doorway |
| 27 | Mail carrier: every letter piled at one mailbox, a letter perched on the flag |
| 29 | Ending: four people reach for four brushes |
| 31 | Drawing activity: a large open frame, with a small Nimbo looking up |

## Regenerating and editing

You can edit in Illustrator directly. To change the art systematically (character, poses, layouts, copy), edit `tools/nimbo/*.py` and rebuild:

```bash
pip install fonttools   # only needed if you regenerate the static Fredoka fonts
python3 tools/build.py  # data, SVGs, PDF proofs and previews (uses Node + Playwright for rendering)
```

`tools/jsx_test/run_jsx.js` runs the three Illustrator scripts in Node against a mock of Illustrator's scripting API. It also parses them as ECMAScript 3, catching errors before they reach Illustrator:

```bash
node tools/jsx_test/run_jsx.js "illustrator/Build Interior.jsx" "illustrator/Build Cover.jsx" "illustrator/Assemble Cover Wrap.jsx"
```

## Notes for review

- **Character reference.** The attached reference image shows a single monster with two eyes, two arms, horns and a spiral tail. It is not the four-armed character from the right side of the character sheet. Nimbo here follows the written spec: exactly three eyes, four arms, two big rounded feet, a wide smile with two blunt teeth, a scalloped back and a thick tail with rounded spikes. From the reference image he takes the friendly line style, the rounded body, the belly patch, the head tuft and the toe lines. If you have the actual sheet, check Nimbo against it.
- The `.ai` files have to be produced by running the scripts in Illustrator. This repository was built without Illustrator, so the scripts were checked against the mock described above, not against Illustrator itself.
- The paper claim on the cover stays hidden until it has been verified.
