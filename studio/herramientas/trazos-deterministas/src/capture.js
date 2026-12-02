/* Read-only capture of the document that Studio is editing.
   It calls only StudioEditor.serialize() and StudioEditor.geometry(): no
   selection, mode change, analysis, restore or DOM insertion. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else (root.TrazosDeterministas = root.TrazosDeterministas || {}).capture = api;
})(globalThis, () => {
  'use strict';

  // Self-contained and ASCII-only on purpose: script() serialises this
  // function so that it can run inside the Studio page without loading
  // anything there, whatever the encoding of the channel that carries it.
  function collect(studio, env, options) {
    if (!studio || typeof studio.serialize !== 'function' || typeof studio.geometry !== 'function') {
      return {kind: 'trazos-captura', schema: 1, error: 'StudioEditor no est\u00e1 disponible en esta p\u00e1gina.'};
    }
    const retries = options && Number.isInteger(options.retries) ? options.retries : 2;
    const light = e => ({version: e.version, title: e.title, mode: e.mode, sourceStrokes: e.sourceStrokes, maskApplied: e.maskApplied,
      appliedOptions: e.appliedOptions, versionCount: Array.isArray(e.versions) ? e.versions.length : null});
    let result = null;
    for (let attempt = 1; attempt <= retries + 1; attempt++) {
      // The document is read before and after measuring: if it changed in
      // between, ids and geometry may not belong together.
      const before = studio.serialize();
      let geometry = null, geometryError = null;
      try {
        geometry = studio.geometry().map(g => {
          const record = {id: g.id, length: g.length, start: g.start, end: g.end, closed: g.closed, width: g.width, pointCount: g.points.length};
          if (options && options.points) record.points = g.points;
          return record;
        });
      } catch (error) { geometryError = String((error && error.message) || error); }
      const after = studio.serialize();
      const stable = JSON.stringify(before.document) === JSON.stringify(after.document);
      const envelopeStable = JSON.stringify(light(before)) === JSON.stringify(light(after)) && JSON.stringify(before.versions) === JSON.stringify(after.versions);
      result = {kind: 'trazos-captura', schema: 1, capturedAt: env.now, href: env.href, userAgent: env.userAgent, attempts: attempt,
        editor: light(before), documentBefore: before.document, documentAfter: after.document, envelopeStable, geometry, geometryError};
      if (stable && envelopeStable) break;
    }
    return result;
  }

  // Expression to evaluate in the Studio page; it returns the raw capture.
  function script(options = {}) {
    return `(${collect.toString()})(globalThis.StudioEditor,{now:new Date().toISOString(),href:location.href,userAgent:navigator.userAgent},${JSON.stringify(options)})`;
  }
  function fromStudio(studio, options = {}, env = {}) {
    return collect(studio, {now: env.now ?? null, href: env.href ?? null, userAgent: env.userAgent ?? null}, options);
  }
  return {collect, script, fromStudio};
});
