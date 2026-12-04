/* Entry point: binds the modules to the EditorDocument it is given, so that
   there is a single path grammar, validator and reversal in use. */
(function (root, factory) {
  const node = typeof module === 'object' && module.exports;
  const parts = node ? {
    merge: require('./merge.js'), deletion: require('./deletion.js'), diagnostics: require('./diagnostics.js'), canonical: require('./canonical.js'), project: require('./project.js'), geometry: require('./geometry.js'), inversions: require('./inversions.js'),
    integrity: require('./integrity.js'), inspector: require('./inspector.js'), render: require('./render.js'), capture: require('./capture.js'),
  } : root.TrazosDeterministas;
  const api = factory(parts);
  if (node) module.exports = api; else root.TrazosDeterministas.create = api.create;
})(globalThis, parts => {
  'use strict';
  const REQUIRED = ['validate', 'pathSegments', 'normalizePath', 'reversePath'];

  // editorIdentity says whether this EditorDocument is the pinned version;
  // without it the validator cannot vouch for the checks that depend on it.
  function create(EditorDocument, editorIdentity = null) {
    if (!EditorDocument || REQUIRED.some(name => typeof EditorDocument[name] !== 'function')) throw new Error('Se necesita EditorDocument de TrazoStudio.');
    const inversions = parts.inversions.bind(EditorDocument);
    const integrity = parts.integrity.bind(EditorDocument, inversions, editorIdentity);
    const inspector = parts.inspector.bind(EditorDocument, integrity);
    const kit = {
      tool: parts.canonical.TOOL, editorDocument: editorIdentity,
      canonical: parts.canonical, project: parts.project, capture: parts.capture,
      diagnostics: parts.diagnostics.bind(EditorDocument, inspector.geometry, parts.canonical), geometry: inspector.geometry, inspector, integrity, inversions,
      render: parts.render.bind(inspector.geometry.walker),
    };
    kit.deletion = parts.deletion.bind(EditorDocument, kit);
    kit.merge = parts.merge.bind(EditorDocument, kit);
    return kit;
  }
  return {create, tool: parts.canonical.TOOL};
});
