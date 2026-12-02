/* Node-only helpers: locate EditorDocument, check it against the pinned
   hash and read input files. Nothing here writes. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const canonical = require('./canonical.js');
const project = require('./project.js');
const {create} = require('./index.js');

const ROOT = path.join(__dirname, '..');
const LOCK = JSON.parse(fs.readFileSync(path.join(ROOT, 'editor-document.lock.json'), 'utf8'));
// Inside the repository the real file is used. A distributed package carries
// a verbatim copy; both must match the pinned hash.
const CANDIDATES = [
  {origin: 'repositorio', label: LOCK.path, file: path.join(ROOT, '..', '..', 'static', 'editor-document.js')},
  {origin: 'copia-fijada', label: 'vendor/editor-document.js', file: path.join(ROOT, 'vendor', 'editor-document.js')},
];

// Line endings are normalised because Git may check the file out with CRLF.
const sourceHash = file => canonical.sha256(fs.readFileSync(file, 'utf8').replace(/\r\n/g, '\n'));

function editorDocument(explicit) {
  const candidates = explicit ? [{origin: 'indicado', label: path.basename(explicit), file: path.resolve(explicit)}] : CANDIDATES;
  const found = candidates.find(candidate => fs.existsSync(candidate.file));
  if (!found) throw new Error('No se encontró editor-document.js: ni en el repositorio de TrazoStudio ni en la copia fijada del paquete.');
  const sha256Lf = sourceHash(found.file);
  return {module: require(found.file), file: found.file, identity: {origin: found.origin, path: found.label, sha256Lf, pinned: LOCK.sha256Lf, matches: sha256Lf === LOCK.sha256Lf}};
}

function toolkit(options = {}) {
  const {module: editor, identity, file} = editorDocument(options.editorDocument);
  // Files this toolkit reads; kept out of the outputs because they are machine paths.
  return Object.defineProperty(create(editor, identity), 'dependencyFiles', {value: [file, path.join(ROOT, 'editor-document.lock.json')], enumerable: false});
}

function readFile(file, meta = {}) {
  const bytes = fs.readFileSync(file);
  let value;
  try { value = JSON.parse(bytes.toString('utf8')); } catch { throw new Error(`«${path.basename(file)}» no es JSON válido.`); }
  return project.read(value, {label: path.basename(file), file: {name: path.basename(file), bytes: bytes.length, sha256: canonical.sha256(bytes)}, ...meta});
}

module.exports = {ROOT, LOCK, toolkit, readFile, editorDocument, sourceHash};
