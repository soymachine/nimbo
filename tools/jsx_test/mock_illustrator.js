// Minimal mock of the Illustrator scripting DOM, enough to execute the Nimbo build scripts in Node
// and catch runtime errors (typos, undefined colours/fonts, bad coordinates) without Illustrator.
'use strict';
const stats = { paths: 0, points: 0, compounds: 0, texts: 0, guides: 0, groups: 0, spots: 0 };
function num(v, what) {
  if (typeof v !== 'number' || !isFinite(v)) throw new Error('bad number for ' + what + ': ' + v);
}
function pt(p, what) {
  if (!Array.isArray(p) || p.length !== 2) throw new Error('bad point for ' + what);
  num(p[0], what); num(p[1], what);
}
function coll(factory) {
  const arr = [];
  arr.add = function () { const o = factory.apply(null, arguments); arr.push(o); return o; };
  arr.getByName = function (n) { const o = arr.find(x => x.name === n); if (!o) throw new Error('No such element ' + n); return o; };
  return arr;
}
function colorCheck(c, what) {
  if (!c || !(c instanceof CMYKColor || c instanceof SpotColor)) throw new Error('bad colour for ' + what + ': ' + c);
}
class CMYKColor { constructor() { this.cyan = 0; this.magenta = 0; this.yellow = 0; this.black = 0; } }
class SpotColor { constructor() { this.spot = null; this.tint = 100; } }
class PathPoint {
  constructor(a) { this.anchor = a; this._l = a; this._r = a; this.pointType = null; }
  set leftDirection(v) { pt(v, 'leftDirection'); this._l = v; } get leftDirection() { return this._l; }
  set rightDirection(v) { pt(v, 'rightDirection'); this._r = v; } get rightDirection() { return this._r; }
}
class PathItem {
  constructor() { stats.paths++; this.pathPoints = []; this.closed = false; this.filled = true; this.stroked = true; this.name = ''; this.guides = false; }
  setEntirePath(a) { a.forEach(p => pt(p, 'anchor')); this.pathPoints = a.map(p => new PathPoint(p)); stats.points += a.length; }
  set fillColor(c) { colorCheck(c, 'fill'); this._f = c; } get fillColor() { return this._f; }
  set strokeColor(c) { colorCheck(c, 'stroke'); this._s = c; } get strokeColor() { return this._s; }
  set strokeWidth(v) { num(v, 'strokeWidth'); if (v <= 0) throw new Error('stroke width <= 0'); this._w = v; } get strokeWidth() { return this._w; }
  set guides(v) { if (v) stats.guides++; this._g = v; } get guides() { return this._g; }
  duplicate() { return new PathItem(); } translate(dx, dy) { num(dx, 'dx'); num(dy, 'dy'); }
}
class CompoundPathItem { constructor() { stats.compounds++; this.pathItems = coll(() => new PathItem()); this.name = ''; } }
class CharAttrs {
  set textFont(f) { if (!f || !f.name) throw new Error('bad font'); this._f = f; } get textFont() { return this._f; }
  set fillColor(c) { colorCheck(c, 'text fill'); } set strokeColor(c) { colorCheck(c, 'text stroke'); }
  set size(v) { num(v, 'size'); } set leading(v) { num(v, 'leading'); } set tracking(v) { num(v, 'tracking'); }
  set strokeWeight(v) { num(v, 'strokeWeight'); }
}
class TextFrame {
  constructor(anchor) {
    pt(anchor, 'text anchor'); stats.texts++;
    const ca = new CharAttrs();
    this.textRange = { characterAttributes: ca, paragraphAttributes: {}, paragraphs: [] };
    this._contents = '';
  }
  set contents(s) { if (typeof s !== 'string' || !s.length) throw new Error('empty text'); this._contents = s;
    this.textRange.paragraphs = s.split('\r').map(() => ({ paragraphAttributes: {} })); }
  get contents() { return this._contents; }
  rotate(a) { num(a, 'rotate'); }
}
function container() {
  return {
    pathItems: Object.assign(coll(() => new PathItem()), { rectangle(t, l, w, h) { [t, l, w, h].forEach(v => num(v, 'rect')); return new PathItem(); } }),
    compoundPathItems: coll(() => new CompoundPathItem()),
    textFrames: Object.assign([], { pointText(a) { return new TextFrame(a); } }),
    groupItems: coll(() => { stats.groups++; const g = container(); g.name = ''; g.duplicate = () => { const d = container(); d.name = ''; d.translate = (x, y) => { num(x, 'dx'); num(y, 'dy'); }; return d; }; return g; }),
  };
}
class Layer { constructor() { Object.assign(this, container()); this.name = 'Layer'; this.visible = true; this.printable = true; this.locked = false; }
  remove() { const i = this._doc.layers.indexOf(this); this._doc.layers.splice(i, 1); } }
class Document {
  constructor(w, h) {
    this.name = 'Untitled';
    this.artboards = coll(rect => { rect.forEach(v => num(v, 'artboard')); if (!(rect[1] > rect[3] && rect[2] > rect[0])) throw new Error('bad artboard rect'); return { artboardRect: rect, name: '' }; });
    this.artboards.add([0, h, w, 0]);
    this.artboards.setActiveArtboardIndex = i => { if (i >= this.artboards.length) throw new Error('bad ab index'); };
    this.layers = coll(() => { const l = new Layer(); l._doc = this; return l; });
    // Illustrator puts a new layer at the top of the stack (index 0)
    this.layers.add = () => { const l = new Layer(); l._doc = this; this.layers.unshift(l); return l; };
    const l0 = new Layer(); l0._doc = this; this.layers.push(l0);
    this.spots = coll(() => { stats.spots++; return { name: '', color: null, colorType: null }; });
    this.swatches = coll(() => ({}));
    this.swatches.getByName = n => { const s = this.spots.find(x => x.name === n); if (!s) throw new Error('no swatch ' + n); return { color: Object.assign(new SpotColor(), { spot: s }) }; };
    this.saved = null;
  }
  saveAs(f, o) { if (!(o instanceof IllustratorSaveOptions)) throw new Error('bad save options'); this.saved = f.fsName; }
}
const FONTS = ['Fredoka-Bold', 'Fredoka-SemiBold', 'Andika-Regular', 'Andika-Bold', 'MyriadPro-Regular'];
const app = {
  documents: Object.assign([], {
    add(cs, w, h) { const d = new Document(w, h); app.documents.push(d); app.activeDocument = d; return d; },
    addDocument(type, preset) { if (!(preset instanceof DocumentPreset)) throw new Error('bad preset'); num(preset.width, 'w'); num(preset.height, 'h');
      if (preset.documentBleedOffsetRect) preset.documentBleedOffsetRect.forEach(v => num(v, 'bleed'));
      return app.documents.add(preset.colorMode, preset.width, preset.height); },
  }),
  textFonts: Object.assign(FONTS.map(n => ({ name: n })), { getByName(n) { const f = FONTS.indexOf(n); if (f < 0) throw new Error('no font'); return { name: n }; } }),
  userInteractionLevel: 0,
};
class DocumentPreset {}
class IllustratorSaveOptions {}
class FsObj { constructor(p) { this.fsName = String(p); this.exists = true; } get parent() { return new Folder(this.fsName.replace(/\/[^/]*$/, '')); } create() { this.exists = true; } }
class File extends FsObj {}
class Folder extends FsObj {}
const enums = {
  DocumentColorSpace: { CMYK: 'CMYK', RGB: 'RGB' }, RulerUnits: { Inches: 'in', Points: 'pt' },
  DocumentPresetType: { Print: 'print' }, ColorModel: { PROCESS: 'process', SPOT: 'spot' },
  PointType: { SMOOTH: 'smooth', CORNER: 'corner' }, StrokeCap: { ROUNDENDCAP: 'round' }, StrokeJoin: { ROUNDENDJOIN: 'round' },
  Justification: { LEFT: 'l', CENTER: 'c', RIGHT: 'r' }, UserInteractionLevel: { DONTDISPLAYALERTS: 0, DISPLAYALERTS: 1 },
  ElementPlacement: { PLACEATBEGINNING: 'begin' },
};
module.exports = { app, stats, CMYKColor, SpotColor, DocumentPreset, IllustratorSaveOptions, File, Folder, enums };
