// Execute Nimbo ExtendScript files against the mock DOM: node run_jsx.js script.jsx [more.jsx ...]
// Also parses every script as ECMAScript 3 (ExtendScript's dialect) to catch modern syntax.
'use strict';
const fs = require('fs'), path = require('path'), vm = require('vm');
let acorn = null;
try { acorn = require(process.env.ACORN || 'acorn'); } catch (e) { console.log('(acorn not installed: skipping ES3 syntax check)'); }
const M = require('./mock_illustrator');
function expand(file, seen) {
  const dir = path.dirname(file);
  return fs.readFileSync(file, 'utf8').split('\n').map(line => {
    const m = line.match(/^#include\s+"(.+)"/);
    if (m) return expand(path.join(dir, m[1]), seen);
    if (/^#target/.test(line)) return '';
    return line;
  }).join('\n');
}
const ctx = Object.assign({ console, Math, Date, parseFloat, isNaN, alerts: [], prompts: ['0.3', '0.125'] }, M.enums, {
  app: M.app, CMYKColor: M.CMYKColor, SpotColor: M.SpotColor, DocumentPreset: M.DocumentPreset,
  IllustratorSaveOptions: M.IllustratorSaveOptions, File: M.File, Folder: M.Folder,
});
ctx.alert = msg => { ctx.alerts.push(msg); console.log('[alert] ' + msg.split('\n').join(' | ')); };
ctx.prompt = () => ctx.prompts.shift();
vm.createContext(ctx);
for (const f of process.argv.slice(2)) {
  const src = expand(path.resolve(f));
  if (acorn) acorn.parse(src, { ecmaVersion: 3, allowReserved: true });
  ctx.$ = { fileName: path.resolve(f) };
  vm.runInContext(src, ctx, { filename: f });
  const d = M.app.activeDocument;
  console.log('OK', path.basename(f), '| artboards', d.artboards.length, '| layers', d.layers.map(l => l.name + (l.visible ? '' : ' [hidden]') + (l.printable ? '' : ' [non-printing]') + (l.locked ? ' [locked]' : '')).join(', '));
}
console.log('stats', JSON.stringify(M.stats));
