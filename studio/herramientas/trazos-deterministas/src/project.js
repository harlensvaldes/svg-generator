/* Reads saved projects, editor envelopes, live captures and bare documents
   into one snapshot shape. Nothing here writes to its input. */
(function (root, factory) {
  const node = typeof module === 'object' && module.exports;
  const api = factory(node ? require('./canonical.js') : root.TrazosDeterministas.canonical);
  if (node) module.exports = api; else root.TrazosDeterministas.project = api;
})(globalThis, canonical => {
  'use strict';
  const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
  const PLAYBACK_OPTIONS = ['show-hand', 'hand-size'];
  const EDITOR_KEYS = ['version', 'document', 'sourceStrokes', 'maskApplied', 'appliedOptions', 'versions', 'title', 'mode'];
  const PROJECT_KEYS = ['format', 'version', 'source', 'options', 'result', 'colorEditor', 'ui', 'editor', 'flatColor'];

  function container(value) {
    if (!isObject(value)) return null;
    if (value.kind === 'trazos-captura') return 'captura';
    if (value.format === 'trazo-studio') return 'proyecto';
    if (isObject(value.document) && Array.isArray(value.versions)) return 'editor';
    if (Array.isArray(value.strokes) && 'width' in value && 'height' in value) return 'documento';
    return null;
  }

  // Project sections outside the editor document and how a reorganisation may treat them.
  //   protegido: must stay equal · derivado: rebuilt from the document
  //   vista / entrega / historial: may change and are only reported
  // `required` sections are the evidence a saved project must carry: when one
  // is absent, equality of two absences proves nothing.
  const REQUIRED = ['fuente', 'opciones', 'resultado', 'resultado.trazos-svg', 'resultado.paths', 'editor.sourceStrokes', 'editor.maskApplied', 'editor.appliedOptions'];
  function context(project) {
    const sections = [];
    const add = (id, policy, value) => sections.push({id, policy, required: REQUIRED.includes(id), present: value != null, value});
    add('formato', 'protegido', {format: project.format, version: project.version});
    add('fuente', 'protegido', project.source);
    if (isObject(project.options)) {
      add('opciones', 'protegido', Object.fromEntries(Object.entries(project.options).filter(([key]) => !PLAYBACK_OPTIONS.includes(key))));
      add('reproduccion', 'vista', Object.fromEntries(Object.entries(project.options).filter(([key]) => PLAYBACK_OPTIONS.includes(key))));
    } else add('opciones', 'protegido', project.options);
    if (isObject(project.result)) {
      const {paths, files, ...rest} = project.result;
      const others = isObject(files) ? Object.fromEntries(Object.entries(files).filter(([key]) => key !== 'trazos.svg')) : files;
      add('resultado', 'protegido', {...rest, files: others});
      add('resultado.trazos-svg', 'derivado', isObject(files) ? files['trazos.svg'] : undefined);
      // Only the SVG payload is derived. Media type and unknown file metadata
      // must not disappear from the conservation check with that payload.
      const strokeFile = isObject(files) ? files['trazos.svg'] : null;
      add('resultado.trazos-metadata', 'protegido', isObject(strokeFile)
        ? Object.fromEntries(Object.entries(strokeFile).filter(([key]) => key !== 'data')) : undefined);
      add('resultado.paths', 'derivado', paths);
    } else add('resultado', 'protegido', project.result);
    add('colorEditor', 'protegido', project.colorEditor);
    add('flatColor', 'protegido', project.flatColor);
    add('ui', 'vista', project.ui);
    const editor = isObject(project.editor) ? project.editor : {};
    add('editor.version', 'protegido', editor.version);
    add('editor.sourceStrokes', 'protegido', editor.sourceStrokes);
    add('editor.maskApplied', 'protegido', editor.maskApplied);
    add('editor.appliedOptions', 'protegido', editor.appliedOptions);
    add('editor.versions', 'historial', editor.versions);
    add('editor.title', 'entrega', editor.title);
    add('editor.mode', 'vista', editor.mode);
    const extra = (object, known) => { const rest = Object.fromEntries(Object.entries(object).filter(([key]) => !known.includes(key))); return Object.keys(rest).length ? rest : undefined; };
    add('editor.otros', 'protegido', extra(editor, EDITOR_KEYS));
    add('otros', 'protegido', extra(project, PROJECT_KEYS));
    return {scope: 'contexto-proyecto', sections};
  }

  function documentProblems(document) {
    const problems = [], missing = [];
    if (!isObject(document)) return [{code: 'DOCUMENTO_AUSENTE', level: 'bloqueante', message: 'No hay documento de trazos.'}];
    for (const key of ['version', 'width', 'height', 'strokes', 'groups', 'maskEdits']) if (document[key] === undefined) missing.push(key);
    if (!Array.isArray(document.strokes)) missing.push('strokes[]');
    else document.strokes.forEach((stroke, index) => {
      if (!isObject(stroke) || typeof stroke.id !== 'string' || typeof stroke.d !== 'string') missing.push(`strokes[${index}]`);
    });
    if (missing.length) problems.push({code: 'DATOS_INCOMPLETOS', level: 'bloqueante', message: 'Faltan datos del documento.', fields: [...new Set(missing)].slice(0, 20)});
    if (document.version !== 2) problems.push({code: 'VERSION_NO_RECONOCIDA', level: 'bloqueante', message: `La versión de documento ${JSON.stringify(document.version)} no es la 2 que este módulo comprueba.`});
    return problems;
  }

  function freeze(value) {
    if (value !== null && typeof value === 'object' && !Object.isFrozen(value)) { Object.freeze(value); for (const item of Object.values(value)) freeze(item); }
    return value;
  }

  function read(input, meta = {}) {
    // The snapshot owns a frozen copy of what it read: later changes to the
    // caller's object cannot alter the evidence it stands for.
    let value = input;
    try { if (isObject(input)) value = JSON.parse(JSON.stringify(input)); } catch { value = null; }
    const kind = container(value), problems = [];
    const snapshot = {
      kind: 'trazos-snapshot', schema: 1, tool: canonical.TOOL,
      source: {type: meta.type || (kind === 'captura' ? 'activo' : 'offline-documento'), container: kind, label: meta.label ?? null, file: meta.file ?? null},
      document: null, fingerprint: null, editor: null, context: null, renderer: null,
      status: {complete: false, stale: false, problems},
    };
    if (!kind) {
      problems.push({code: 'FORMATO_NO_RECONOCIDO', level: 'bloqueante', message: 'La entrada no es un proyecto .trazo, una edición, una captura ni un documento de trazos.'});
      return snapshot;
    }
    let editor = null, document = null;
    if (kind === 'documento') document = value;
    else if (kind === 'editor') editor = value;
    else if (kind === 'proyecto') {
      snapshot.context = context(value);
      if (isObject(value.editor)) editor = value.editor;
      else problems.push({code: 'EDICION_AUSENTE', level: 'bloqueante', message: 'El proyecto no contiene una edición de trazos.'});
    } else {
      editor = isObject(value.editor) ? value.editor : null;
      document = value.documentBefore;
      Object.assign(snapshot.source, {capturedAt: value.capturedAt ?? null, href: value.href ?? null, userAgent: value.userAgent ?? null, attempts: value.attempts ?? null});
      if (typeof value.error === 'string') problems.push({code: 'CAPTURA_FALLIDA', level: 'bloqueante', message: value.error});
      else {
        let same = false;
        try { same = isObject(value.documentAfter) && canonical.equal(value.documentBefore, value.documentAfter); } catch { same = false; }
        if (!same || value.envelopeStable !== true) problems.push({code: 'CAPTURA_OBSOLETA', level: 'obsoleto', message: 'El documento cambió mientras se capturaba; el conjunto no es coherente.'});
      }
    }
    if (editor && kind !== 'captura') document = editor.document;
    if (editor) snapshot.editor = {
      version: editor.version ?? null, title: editor.title ?? null, mode: editor.mode ?? null,
      versions: Array.isArray(editor.versions) ? editor.versions.length : (editor.versionCount ?? null),
      sourceStrokes: typeof editor.sourceStrokes === 'string' ? editor.sourceStrokes : null,
      maskApplied: editor.maskApplied ?? null, appliedOptions: editor.appliedOptions ?? null,
    };
    problems.push(...documentProblems(document));
    if (!problems.some(p => p.level === 'bloqueante')) {
      snapshot.document = document;
      try { snapshot.fingerprint = canonical.fingerprint(document); }
      catch (error) { problems.push({code: 'DATOS_INCOMPLETOS', level: 'bloqueante', message: error.message}); }
    }
    if (kind === 'captura' && snapshot.document) {
      if (Array.isArray(value.geometry)) {
        const wanted = new Set(document.strokes.map(s => s.id)), got = new Set(value.geometry.map(g => g && g.id));
        if (wanted.size === got.size && value.geometry.length === wanted.size && [...wanted].every(id => got.has(id))) snapshot.renderer = {userAgent: value.userAgent ?? null, geometry: value.geometry};
        else problems.push({code: 'GEOMETRIA_INCOMPLETA', level: 'obsoleto', message: 'La geometría del navegador no corresponde a los mismos identificadores que el documento.'});
      } else problems.push({code: 'GEOMETRIA_NO_DISPONIBLE', level: 'aviso', message: value.geometryError || 'El navegador no entregó geometría de los trazos.'});
    }
    snapshot.status.complete = Boolean(snapshot.document) && !problems.some(p => p.level === 'bloqueante');
    snapshot.status.stale = problems.some(p => p.level === 'obsoleto');
    freeze(snapshot.document); freeze(snapshot.editor); freeze(snapshot.context); freeze(snapshot.renderer);
    return snapshot;
  }

  function decodeBase64(text) {
    const binary = atob(text), bytes = new Uint8Array(binary.length);
    for (let i = 0; i < binary.length; i++) bytes[i] = binary.charCodeAt(i);
    return new TextDecoder('utf-8', {fatal: true}).decode(bytes);
  }
  const entities = {amp: '&', lt: '<', gt: '>', quot: '"', apos: "'"};
  const unescapeXml = text => text.replace(/&(amp|lt|gt|quot|apos|#\d+|#x[0-9a-fA-F]+);/g, (all, name) =>
    entities[name] ?? String.fromCodePoint(name[1] === 'x' ? parseInt(name.slice(2), 16) : Number(name.slice(1))));
  function attributes(text) {
    const pattern = /[ \t\r\n]+([A-Za-z_][-A-Za-z0-9_:.]*)[ \t\r\n]*=[ \t\r\n]*"([^"<]*)"/g, attrs = {};
    let match, clean = true;
    while ((match = pattern.exec(text))) { if (match[1] in attrs) clean = false; attrs[match[1]] = unescapeXml(match[2]); }
    if (text.replace(pattern, '').replace(/[ \t\r\n]/g, '') !== '') clean = false;
    return {attrs, clean};
  }

  // Restricted reader for the stroke SVG that Studio and the engine write:
  // one root element containing only <path> elements with double-quoted
  // attributes. Anything else is reported as unsupported instead of guessed.
  function svgPaths(text) {
    if (typeof text !== 'string') return {supported: false, reason: 'No es texto.', root: {}, paths: []};
    const body = text.replace(/^\uFEFF/, '').replace(/^[ \t\r\n]*<\?xml[^>]*\?>/, '').replace(/^[ \t\r\n]+|[ \t\r\n]+$/g, '');
    const open = /^<svg\b([^>]*)>/.exec(body);
    if (!open || !/<\/svg>$/.test(body)) return {supported: false, reason: 'No es un SVG con un único elemento raíz.', root: {}, paths: []};
    const rootAttributes = attributes(open[1]), paths = [];
    let supported = rootAttributes.clean;
    const rest = body.slice(open[0].length, body.length - '</svg>'.length)
      .replace(/<path\b([^>]*?)\/>|<path\b([^>]*)>[ \t\r\n]*<\/path>/g, (all, short, long) => {
        const parsed = attributes(short ?? long); if (!parsed.clean) supported = false; paths.push(parsed.attrs); return '';
      });
    if (rest.replace(/[ \t\r\n]/g, '') !== '') supported = false;
    return {supported, reason: supported ? null : 'El SVG contiene elementos o atributos fuera del subconjunto que escribe Studio.', root: rootAttributes.attrs, paths};
  }

  return {container, context, read, decodeBase64, svgPaths, PLAYBACK_OPTIONS};
});
