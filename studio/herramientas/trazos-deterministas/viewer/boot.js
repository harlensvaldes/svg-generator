/* Loads EditorDocument and the shared modules in order. Inside the repository
   the real studio/static file is used; a distributed package falls back to
   its pinned copy. Classic scripts, so the viewer also opens from file://. */
(function () {
  'use strict';
  const sources = [
    ['../../../static/editor-document.js', '../vendor/editor-document.js'],
    ['../src/canonical.js'], ['../src/project.js'], ['../src/geometry.js'], ['../src/inversions.js'], ['../src/integrity.js'],
    ['../src/inspector.js'], ['../src/render.js'], ['../src/capture.js'], ['../src/diagnostics.js'], ['../src/deletion.js'], ['../src/merge.js'], ['../src/index.js'], ['../src/diagnostic-panel.js'], ['viewer.js'],
  ];
  function load(options, done, fail) {
    const [src, ...rest] = options, script = document.createElement('script');
    script.src = src;
    script.onload = () => done(src);
    script.onerror = () => { script.remove(); if (rest.length) load(rest, done, fail); else fail(src); };
    document.head.append(script);
  }
  (function next(index) {
    if (index === sources.length) return;
    load(sources[index], src => { if (index === 0) globalThis.TrazosEditorDocumentSource = src; next(index + 1); },
      src => { document.getElementById('status').textContent = `No se pudo cargar ${src}. Abre el visor desde la carpeta del módulo.`; });
  })(0);
})();
