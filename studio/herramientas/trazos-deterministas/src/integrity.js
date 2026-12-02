/* D0/Df comparison: one verdict per rule, content compared field by field.
   PASS needs evidence; missing evidence is INDETERMINADO, never PASS. */
(function (root, factory) {
  const node = typeof module === 'object' && module.exports;
  const api = node ? factory(require('./canonical.js'), require('./project.js')) : factory(root.TrazosDeterministas.canonical, root.TrazosDeterministas.project);
  if (node) module.exports = api; else root.TrazosDeterministas.integrity = api;
})(globalThis, (canonical, projectApi) => {
  'use strict';
  const PASS = 'PASS', FAIL = 'FAIL', UNKNOWN = 'INDETERMINADO';
  // Everything a reorganisation may write. Any other field must stay equal.
  const ORGANISATIONAL_DOCUMENT = ['strokes', 'groups', 'zones', 'manualOrder', 'orderPolicy', 'orderStale', 'zoneGrid'];
  const CANVAS = ['version', 'width', 'height'];
  const ORGANISATIONAL_STROKE = ['id', 'd', 'zone', 'zonePinned', 'pass', 'passPinned', 'exterior'];
  const PASSES = ['main', 'detail', 'micro'], POLICIES = ['manual', 'objects', 'passes'];
  const isObject = value => value !== null && typeof value === 'object' && !Array.isArray(value);
  const duplicates = list => { const seen = new Set(), twice = new Set(); for (const item of list) (seen.has(item) ? twice : seen).add(item); return [...twice]; };
  const same = (a, b) => (a === undefined || b === undefined) ? a === b : canonical.equal(a, b);
  const worst = statuses => statuses.includes(FAIL) ? FAIL : statuses.includes(UNKNOWN) ? UNKNOWN : PASS;

  function bind(E, inversions, editorIdentity = null) {
    const valid = document => { try { return E.validate(document); } catch { return null; } };

    // Diagnosis of a geometry difference. It explains a FAIL; it never excuses it.
    function diagnose(before, after) {
      const reversal = steps => {
        try { let chain = before; for (let step = 1; step <= steps.at(-1); step++) { chain = E.reversePath(chain); if (steps.includes(step) && chain === after) return step; } } catch { /* reversePath does not support this path */ }
        return 0;
      };
      // One exact reversal first: a degenerate path can reverse into a text
      // that is also a rewriting of itself.
      if (reversal([1])) return {code: 'INVERSION_NO_REGISTRADA', reversals: 1};
      try { if (E.normalizePath(before) === E.normalizePath(after)) return {code: 'ESCRITURA_DISTINTA'}; } catch { return {code: 'GEOMETRIA_NO_VALIDA'}; }
      const repeated = reversal([2, 3]);
      if (repeated) return {code: 'INVERSION_NO_REGISTRADA', reversals: repeated};
      const a = E.pathSegments(before), b = E.pathSegments(after);
      if (a.segments.length === b.segments.length && a.segments.every((s, i) => s.command === b.segments[i].command)) {
        const dx = b.start[0] - a.start[0], dy = b.start[1] - a.start[1], near = (x, y) => Math.abs(x - y) <= 1e-9;
        const moved = a.segments.every((s, i) => {
          const t = b.segments[i];
          if (s.command === 'A') return s.values.slice(0, 5).every((v, k) => v === t.values[k]) && near(t.values[5] - s.values[5], dx) && near(t.values[6] - s.values[6], dy);
          return s.values.every((v, k) => near(t.values[k] - v, k % 2 ? dy : dx));
        });
        if (moved && (dx || dy)) return {code: 'TRASLACION', offset: [dx, dy]};
      }
      return {code: 'GEOMETRIA_MODIFICADA'};
    }

    // Mirror of recordFromSvg in studio-editor.js: how Studio turns the stroke
    // SVG into records. Used only to compare, never to build a document.
    // `raw` is the path text as written; `unexpected` lists anything Studio's
    // own serialiser would not have produced (other attributes, another fill)
    // or would never have left out: the defaults recordFromSvg applies are not
    // what a renderer does (a path without `stroke` is not drawn at all).
    const PATH_ATTRIBUTES = ['id', 'd', 'fill', 'stroke', 'stroke-width', 'stroke-linecap', 'stroke-linejoin', 'data-outline'];
    const FIXED = {fill: 'none', 'stroke-linecap': 'round', 'stroke-linejoin': 'round'}, EXPLICIT = ['id', 'stroke', 'stroke-width'];
    const ROOT_FIXED = {xmlns: 'http://www.w3.org/2000/svg', version: '1.1'};
    const SVG_NUMBER = /^[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?$/;
    function embeddedStrokes(encoded) {
      let parsed;
      try { parsed = projectApi.svgPaths(projectApi.decodeBase64(encoded)); } catch { return null; }
      if (!parsed.supported) return null;
      try {
        return {root: parsed.root, strokes: parsed.paths.map((p, i) => ({
          id: p.id || `stroke-${String(i + 1).padStart(4, '0')}`, d: E.normalizePath(p.d), raw: p.d, width: Number(p['stroke-width']),
          color: p.stroke || '#000000', outer: p['data-outline'] === 'outer',
          unexpected: [...Object.keys(p).filter(name => !PATH_ATTRIBUTES.includes(name)), ...Object.keys(FIXED).filter(name => p[name] !== FIXED[name]), ...EXPLICIT.filter(name => !p[name]),
            ...('data-outline' in p && p['data-outline'] !== 'outer' ? ['data-outline'] : []),
            ...(!SVG_NUMBER.test(p['stroke-width'] ?? '') ? ['stroke-width'] : [])]}))};
      } catch { return null; }
    }

    // Bounded evidence checks, separate from equality and from reopening a
    // .trazo in Studio. Missing/unsupported evidence is not a proven defect;
    // a present value contradicting the supported representation is.
    function contextEvidence(context, document) {
      const sections = new Map(context.sections.map(s => [s.id, s.value])), issues = [];
      const issue = (section, status, dimension, detail) => issues.push({section, status, dimension, detail});
      const missing = (id, value) => {
        if (value == null || value === '') { issue(id, UNKNOWN, 'suficiencia', 'Evidencia ausente o vacía.'); return true; }
        return false;
      };
      const object = (id, value) => {
        if (missing(id, value)) return false;
        if (!isObject(value)) { issue(id, FAIL, 'estructura', 'Se requiere un objeto.'); return false; }
        return true;
      };
      const binary = (id, value) => {
        if (missing(id, value)) return null;
        if (typeof value !== 'string') { issue(id, FAIL, 'estructura', 'Se requiere base64 en texto.'); return null; }
        try {
          const bytes = atob(value);
          if (!bytes.length) { issue(id, UNKNOWN, 'suficiencia', 'Base64 sin contenido.'); return null; }
          return bytes;
        } catch { issue(id, FAIL, 'estructura', 'Base64 no válido.'); return null; }
      };
      for (const [id, value, supported] of [['formato.version', sections.get('formato')?.version, 1], ['editor.version', sections.get('editor.version'), 1]]) {
        if (!missing(id, value) && value !== supported) issue(id, UNKNOWN, 'version', 'Versión no reconocida; no se interpreta como la versión vigente.');
      }
      const source = sections.get('fuente');
      if (object('fuente', source)) {
        for (const key of ['name', 'type']) if (!missing(`fuente.${key}`, source[key])) {
          if (typeof source[key] !== 'string' || (key === 'name' && source[key].length > 255) || (key === 'type' && !['image/png', 'image/jpeg'].includes(source[key])))
            issue(`fuente.${key}`, FAIL, 'estructura', 'Metadato de imagen no admitido por Studio.');
        }
        const bytes = binary('fuente.data', source.data);
        if (bytes && bytes.length > 12 * 1024 * 1024) issue('fuente.data', FAIL, 'estructura', 'Supera el límite de 12 MiB de Studio.');
      }
      object('opciones', sections.get('opciones'));
      const result = sections.get('resultado');
      if (object('resultado', result)) {
        if (result.width !== document.width || result.height !== document.height) issue('resultado', FAIL, 'coherencia', 'Dimensiones de las capas distintas del documento.');
        object('resultado.files', result.files);
        binary('resultado.zip', result.zip);
      }
      const count = sections.get('resultado.paths');
      if (!missing('resultado.paths', count) && (!Number.isInteger(count) || count < 0))
        issue('resultado.paths', FAIL, 'estructura', 'El recuento debe ser un entero no negativo.');
      const mask = sections.get('editor.maskApplied');
      if (!missing('editor.maskApplied', mask)) {
        try { E.validate({...E.create(document.width, document.height), maskEdits: mask}); }
        catch { issue('editor.maskApplied', FAIL, 'estructura', 'Máscara aplicada no válida para EditorDocument.'); }
      }
      const options = sections.get('editor.appliedOptions');
      // Studio legitimately starts with ''; it is not missing evidence here.
      if (options == null) missing('editor.appliedOptions', options);
      else if (typeof options !== 'string' || options.length > 10000) issue('editor.appliedOptions', FAIL, 'estructura', 'Ajustes aplicados no válidos para Studio.');
      const original = sections.get('editor.sourceStrokes');
      if (binary('editor.sourceStrokes', original) !== null) {
        try {
          const parsed = projectApi.svgPaths(projectApi.decodeBase64(original));
          if (!parsed.supported) issue('editor.sourceStrokes', UNKNOWN, 'suficiencia', 'SVG no legible con el lector restringido; no se acredita su contenido.');
          else {
            const root = parsed.root;
            if (root.xmlns !== ROOT_FIXED.xmlns || root.viewBox !== `0 0 ${document.width} ${document.height}` || Object.keys(root).some(k => !['xmlns', 'version', 'width', 'height', 'viewBox'].includes(k)))
              throw new Error('Raíz o coordenadas SVG no válidas.');
            for (const p of parsed.paths) {
              E.pathSegments(p.d);
              if (p.fill !== 'none' || !/^(none|#[0-9a-fA-F]{6})$/.test(p.stroke ?? '') || !SVG_NUMBER.test(p['stroke-width'] ?? '') || !Number.isFinite(Number(p['stroke-width'])) || Number(p['stroke-width']) <= 0 ||
                Object.keys(p).some(k => ![...PATH_ATTRIBUTES, 'fill-rule'].includes(k)) ||
                ['stroke-linecap', 'stroke-linejoin'].some(k => k in p && p[k] !== 'round') || ('fill-rule' in p && p['fill-rule'] !== 'evenodd')) throw new Error('Atributos de trazo no válidos.');
            }
          }
        } catch { issue('editor.sourceStrokes', FAIL, 'estructura', 'Contenido de trazos originales no válido.'); }
      }
      const svg = sections.get('resultado.trazos-svg');
      if (object('resultado.trazos-svg', svg)) {
        const types = ['mime', 'type'].filter(k => k in svg);
        if (!types.length) issue('resultado.trazos-svg', UNKNOWN, 'suficiencia', 'No se declara el tipo de contenido.');
        for (const key of types) if (svg[key] !== 'image/svg+xml') issue(`resultado.trazos-svg.${key}`, FAIL, 'estructura', 'El contenido derivado debe declararse image/svg+xml.');
        if (binary('resultado.trazos-svg.data', svg.data) !== null) {
          const parsed = embeddedStrokes(svg.data);
          if (!parsed) issue('resultado.trazos-svg.data', UNKNOWN, 'suficiencia', 'SVG no legible con el lector restringido.');
          else if (parsed.strokes.some(s => s.unexpected.length) || Object.entries(ROOT_FIXED).some(([k, v]) => parsed.root[k] !== v))
            issue('resultado.trazos-svg.data', FAIL, 'estructura', 'Atributos obligatorios SVG ausentes o no válidos.');
        }
      }
      return issues;
    }

    function compare(d0, df, options = {}) {
      const rules = [], observations = [];
      const rule = (id, scope, title, status, detail, extra = {}) => rules.push({id, scope, title, status, detail, affected: [], ...extra});
      const finish = () => {
        const verdict = worst(rules.map(r => r.status)), documentVerdict = worst(rules.filter(r => r.scope !== 'proyecto').map(r => r.status));
        return {
          kind: 'trazos-validacion', schema: 1, tool: canonical.TOOL,
          d0: {fingerprint: d0.fingerprint, source: d0.source}, df: {fingerprint: df.fingerprint, source: df.source},
          verdict, documentVerdict,
          summary: {PASS: rules.filter(r => r.status === PASS).length, FAIL: rules.filter(r => r.status === FAIL).length, INDETERMINADO: rules.filter(r => r.status === UNKNOWN).length},
          rules, observations,
        };
      };

      rule('herramienta.editor-document', 'herramienta', 'EditorDocument es la versión fijada',
        editorIdentity?.matches === true ? PASS : UNKNOWN,
        editorIdentity?.matches === true ? `Coincide con la huella fijada (${editorIdentity.origin}).`
          : editorIdentity ? 'EditorDocument no coincide con la huella fijada; las comprobaciones que dependen de él no quedan acreditadas.'
            : 'No se pudo comprobar la identidad de EditorDocument en este entorno.',
        {evidence: editorIdentity});

      const problems = [...d0.status.problems.map(p => ({side: 'D0', ...p})), ...df.status.problems.map(p => ({side: 'Df', ...p}))];
      const expected = options.expected || {}, mismatched = [];
      if (expected.d0 && d0.fingerprint?.value !== expected.d0) mismatched.push('D0');
      if (expected.df && df.fingerprint?.value !== expected.df) mismatched.push('Df');
      const usable = d0.status.complete && df.status.complete;
      // A snapshot must still be what its fingerprint says it was.
      const tampered = usable ? [['D0', d0], ['Df', df]].filter(([, s]) => { try { return canonical.fingerprint(s.document).value !== s.fingerprint?.value; } catch { return true; } }).map(([side]) => side) : [];
      const fresh = usable && !d0.status.stale && !df.status.stale && !mismatched.length && !tampered.length;
      rule('snapshot.vigencia', 'documento', 'Snapshots completos y vigentes', fresh ? PASS : UNKNOWN,
        !usable ? 'Faltan datos para comparar los documentos.'
          : tampered.length ? `El contenido de ${tampered.join(' y ')} ya no corresponde a su huella: el snapshot se modificó después de leerse.`
            : mismatched.length ? `La huella de ${mismatched.join(' y ')} no es la registrada: el snapshot corresponde a otro estado.`
              : fresh ? 'Ambos snapshots están completos y su huella corresponde a lo capturado.' : 'Al menos un snapshot quedó obsoleto durante su captura.',
        {cause: !usable ? 'DATOS_INSUFICIENTES' : fresh ? null : 'SNAPSHOT_OBSOLETO', evidence: problems});
      const TITLES = {
        'estructura.documentos': 'Documentos válidos para EditorDocument', 'identidad.ids-unicos': 'Identificadores únicos',
        'identidad.conjunto': 'Mismo conjunto de identificadores', 'identidad.cardinalidad': 'Misma cardinalidad',
        'geometria.por-id': 'Geometría conservada por identificador', 'inversiones.registro': 'Inversiones explícitas verificadas',
        'apariencia.atributos': 'Grosor, color y atributos gráficos conservados', 'lienzo.dimensiones': 'Dimensiones y coordenadas conservadas',
        'secuencia.permutacion': 'Secuencia: permutación completa', 'referencias.zonas': 'Referencias de zonas válidas',
        'referencias.grupos': 'Referencias de grupos válidas', 'clasificacion.pasadas-fijaciones': 'Pasadas y fijaciones válidas',
        'orden.estado-final': 'Estado final del orden', 'documento.campos-protegidos': 'Campos no organizativos del documento conservados',
        'contexto.evidencia': 'Evidencia de proyecto reconocida, estructurada y suficiente',
        'contexto.protegido': 'Contexto protegido del proyecto conservado', 'contexto.trazos-derivados': 'SVG de trazos del proyecto coherente con el documento',
      };
      if (!usable) {
        for (const [id, title] of Object.entries(TITLES)) rule(id, id.startsWith('contexto.') ? 'proyecto' : 'documento', title, UNKNOWN, 'No evaluable: faltan datos de los documentos.', {cause: 'DATOS_INSUFICIENTES'});
        return finish();
      }

      const A = d0.document, B = df.document, validA = valid(A), validB = valid(B);
      rule('estructura.documentos', 'documento', TITLES['estructura.documentos'],
        !validB ? FAIL : !validA ? UNKNOWN : PASS,
        !validB ? 'EditorDocument.validate rechaza el documento final.' : !validA ? 'EditorDocument.validate rechaza D0: no sirve como referencia.' : 'EditorDocument.validate acepta ambos documentos.');

      const idsA = A.strokes.map(s => s.id), idsB = B.strokes.map(s => s.id), dupA = duplicates(idsA), dupB = duplicates(idsB);
      rule('identidad.ids-unicos', 'documento', TITLES['identidad.ids-unicos'], dupB.length ? FAIL : dupA.length ? UNKNOWN : PASS,
        dupB.length ? `${dupB.length} identificadores repetidos en el documento final.` : dupA.length ? `${dupA.length} identificadores repetidos en D0.` : `${idsB.length} identificadores, todos distintos.`,
        {affected: dupB.length ? dupB : dupA});
      const setA = new Set(idsA), setB = new Set(idsB), lost = [...setA].filter(id => !setB.has(id)), foreign = [...setB].filter(id => !setA.has(id));
      rule('identidad.conjunto', 'documento', TITLES['identidad.conjunto'], lost.length || foreign.length ? FAIL : PASS,
        lost.length || foreign.length ? `${lost.length} identificadores de D0 ausentes y ${foreign.length} que no existían en D0.` : 'El documento final contiene exactamente los identificadores de D0.',
        {affected: [...lost, ...foreign], evidence: {lost, foreign}});
      rule('identidad.cardinalidad', 'documento', TITLES['identidad.cardinalidad'], idsA.length === idsB.length ? PASS : FAIL, `D0: ${idsA.length} trazos · Df: ${idsB.length} trazos.`);

      const byA = new Map(), byB = new Map();
      for (const s of A.strokes) if (!byA.has(s.id)) byA.set(s.id, s);
      for (const s of B.strokes) if (!byB.has(s.id)) byB.set(s.id, s);
      const common = [...byA.keys()].filter(id => byB.has(id));

      // Geometry and reversals.
      const log = options.inversions || null;
      let replay = null, logStale = false;
      if (log) { replay = inversions.replay(A, log); logStale = log.d0Fingerprint !== d0.fingerprint.value; }
      const changed = [], unregistered = [], logMismatch = [];
      for (const id of common) {
        const before = byA.get(id).d, after = byB.get(id).d, declared = replay && !logStale && replay.expected.has(id);
        const wanted = declared ? replay.expected.get(id) : before;
        if (after === wanted) continue;
        if (declared) { logMismatch.push(id); continue; }
        const diagnosis = diagnose(before, after);
        (diagnosis.code === 'INVERSION_NO_REGISTRADA' ? unregistered : changed).push({id, ...diagnosis});
      }
      const reversed = replay && !logStale ? replay.touched.filter(id => byB.has(id) && byA.get(id).d !== byB.get(id).d).length : 0;
      rule('geometria.por-id', 'documento', TITLES['geometria.por-id'],
        changed.length || logMismatch.length ? FAIL : unregistered.length ? UNKNOWN : PASS,
        changed.length || logMismatch.length ? `${changed.length + logMismatch.length} trazos con geometría distinta de la esperada.`
          : unregistered.length ? `${unregistered.length} trazos coinciden con una inversión, pero no hay registro válido que la acredite.`
            : `El texto «d» de ${common.length} trazos coincide con D0${reversed ? `, salvo ${reversed} inversiones registradas y reproducidas` : ''}.`,
        {affected: [...changed.map(c => c.id), ...logMismatch, ...unregistered.map(c => c.id)], cause: changed.length || logMismatch.length ? null : unregistered.length ? 'INVERSION_NO_REGISTRADA' : null,
          evidence: {changed: changed.slice(0, 50), unregistered: unregistered.slice(0, 50), logMismatch: logMismatch.slice(0, 50)}});
      if (!log) rule('inversiones.registro', 'documento', TITLES['inversiones.registro'], unregistered.length ? UNKNOWN : PASS,
        unregistered.length ? 'Hay trazos invertidos sin registro de eventos.' : 'No se declararon inversiones y ninguna geometría difiere de D0.',
        {affected: unregistered.map(c => c.id), cause: unregistered.length ? 'INVERSION_NO_REGISTRADA' : null});
      else rule('inversiones.registro', 'documento', TITLES['inversiones.registro'],
        logStale ? UNKNOWN : replay.problems.length || logMismatch.length ? FAIL : PASS,
        logStale ? 'El registro de inversiones pertenece a otro D0: no acredita este documento.'
          : replay.problems.length ? `${replay.problems.length} eventos del registro no se pueden reproducir.`
            : logMismatch.length ? `${logMismatch.length} trazos no coinciden con el resultado de reproducir el registro.`
              : `${log.events.length} eventos reproducidos con EditorDocument.reversePath sobre ${replay.touched.length} trazos; el resultado coincide exactamente.`,
        {affected: logStale ? [] : [...new Set([...replay.problems.flatMap(p => p.ids), ...logMismatch])], cause: logStale ? 'SNAPSHOT_OBSOLETO' : null, evidence: {problems: replay.problems, touched: replay.touched}});

      // Appearance: every stroke field that is not organisational.
      const altered = [];
      for (const id of common) {
        const a = byA.get(id), b = byB.get(id), fields = [...new Set([...Object.keys(a), ...Object.keys(b)])].filter(k => !ORGANISATIONAL_STROKE.includes(k) && !same(a[k], b[k]));
        if (fields.length) altered.push({id, fields, before: Object.fromEntries(fields.map(k => [k, a[k] ?? null])), after: Object.fromEntries(fields.map(k => [k, b[k] ?? null]))});
      }
      rule('apariencia.atributos', 'documento', TITLES['apariencia.atributos'], altered.length ? FAIL : PASS,
        altered.length ? `${altered.length} trazos con atributos gráficos distintos (${[...new Set(altered.flatMap(x => x.fields))].join(', ')}).` : 'Grosor, color, «outer» y cualquier otro atributo no organizativo coinciden por identificador.',
        {affected: altered.map(x => x.id), evidence: altered.slice(0, 50)});

      const canvas = CANVAS.filter(k => !same(A[k], B[k]));
      rule('lienzo.dimensiones', 'documento', TITLES['lienzo.dimensiones'], canvas.length ? FAIL : PASS,
        canvas.length ? `Cambian: ${canvas.map(k => `${k} ${JSON.stringify(A[k])} → ${JSON.stringify(B[k])}`).join('; ')}.` : `${B.width} × ${B.height} px, versión de documento ${B.version}; el origen y las unidades son los del lienzo.`);

      const permutation = !dupB.length && !lost.length && !foreign.length && idsA.length === idsB.length;
      const manual = B.manualOrder, manualOk = manual == null || (Array.isArray(manual) && manual.length === setB.size && new Set(manual).size === manual.length && manual.every(id => setB.has(id)));
      rule('secuencia.permutacion', 'documento', TITLES['secuencia.permutacion'], permutation && manualOk ? PASS : FAIL,
        `strokes[]: ${permutation ? 'permutación completa de D0' : 'no es una permutación de D0'}; manualOrder: ${manual == null ? 'ausente' : manualOk ? 'permutación completa' : 'incompleto o con identificadores no válidos'}.`,
        {affected: manualOk || !Array.isArray(manual) ? [] : [...new Set([...manual.filter(id => !setB.has(id)), ...duplicates(manual), ...[...setB].filter(id => !manual.includes(id))])]});

      // Reference rules read the validated final document when there is one,
      // so that absent optional fields take EditorDocument's own defaults.
      // When validation failed the lists may hold anything: only well-formed
      // entries are traversed and the malformed ones count against the rule.
      const F = validB || B, zoneList = Array.isArray(F.zones) ? F.zones : [], groupList = Array.isArray(F.groups) ? F.groups : [];
      // EditorDocument requires `groups` to be a list; `zones` may be absent.
      const groupShape = g => {
        if (!isObject(g) || !Array.isArray(g.members)) return false;
        try { E.validate({...E.create(B.width, B.height), groups: [{...g, members: []}]}); return true; } catch { return false; }
      };
      const zones = zoneList.filter(z => isObject(z) && typeof z.id === 'string'), groups = groupList.filter(groupShape);
      const malformedZones = zoneList.length - zones.length + (F.zones !== undefined && !Array.isArray(F.zones) ? 1 : 0), malformedGroups = groupList.length - groups.length + (Array.isArray(F.groups) ? 0 : 1);
      const zoneIds = zones.map(z => z.id), zoneSet = new Set(zoneIds), dangling = F.strokes.filter(s => s.zone != null && !zoneSet.has(s.zone)).map(s => s.id), zoneDup = duplicates(zoneIds);
      rule('referencias.zonas', 'documento', TITLES['referencias.zonas'], dangling.length || zoneDup.length || malformedZones ? FAIL : PASS,
        dangling.length || zoneDup.length || malformedZones ? `${dangling.length} trazos apuntan a zonas inexistentes; ${zoneDup.length} identificadores de zona repetidos; ${malformedZones} entradas de zona mal formadas.` : `${zones.length} zonas con identificador único; cada trazo tiene una zona existente o ninguna.`,
        {affected: dangling, evidence: {duplicatedZones: zoneDup, malformedZones}});
      const groupIds = groups.map(g => g.id), groupDup = duplicates(groupIds), badMembers = [];
      for (const g of groups) {
        const members = Array.isArray(g.members) ? g.members : null;
        if (!members) { badMembers.push({group: g.id ?? null, problem: 'sin lista de miembros'}); continue; }
        const unknown = members.filter(id => !setB.has(id)), repeated = duplicates(members);
        if (unknown.length || repeated.length) badMembers.push({group: g.id, unknown, repeated});
      }
      rule('referencias.grupos', 'documento', TITLES['referencias.grupos'], groupDup.length || badMembers.length || malformedGroups ? FAIL : PASS,
        groupDup.length || badMembers.length || malformedGroups ? `${badMembers.length} grupos con miembros no válidos; ${groupDup.length} identificadores de grupo repetidos; ${malformedGroups} entradas de grupo mal formadas.` : `${groups.length} grupos con identificador único y miembros existentes, sin repeticiones internas.`,
        {affected: [...new Set(badMembers.flatMap(b => [...(b.unknown || []), ...(b.repeated || [])]))].filter(id => typeof id === 'string'), evidence: {duplicatedGroups: groupDup, groups: badMembers, malformedGroups}});
      const misclassified = F.strokes.filter(s => !PASSES.includes(s.pass) || typeof s.zonePinned !== 'boolean' || typeof s.passPinned !== 'boolean' || typeof s.exterior !== 'boolean').map(s => s.id);
      rule('clasificacion.pasadas-fijaciones', 'documento', TITLES['clasificacion.pasadas-fijaciones'], misclassified.length ? FAIL : PASS,
        misclassified.length ? `${misclassified.length} trazos con pasada o fijaciones no válidas.` : 'Cada trazo tiene una pasada reconocida y fijaciones booleanas.', {affected: misclassified});

      const policyOk = POLICIES.includes(F.orderPolicy);
      rule('orden.estado-final', 'documento', TITLES['orden.estado-final'], policyOk && F.orderStale === false ? PASS : FAIL,
        !policyOk ? `Política de orden no reconocida: ${JSON.stringify(F.orderPolicy)}.` : F.orderStale === false ? `Política «${F.orderPolicy}» sin orden pendiente.` : `Política «${F.orderPolicy}» con orden pendiente de actualizar: la secuencia no refleja los últimos cambios.`);

      const guarded = [...new Set([...Object.keys(A), ...Object.keys(B)])].filter(k => !ORGANISATIONAL_DOCUMENT.includes(k) && !CANVAS.includes(k)).sort();
      const touched = guarded.filter(k => !same(A[k], B[k]));
      rule('documento.campos-protegidos', 'documento', TITLES['documento.campos-protegidos'], touched.length ? FAIL : PASS,
        touched.length ? `Cambian campos no organizativos: ${touched.join(', ')}.` : `Sin cambios en ${guarded.length ? guarded.join(', ') : 'ningún campo adicional'}.`,
        {evidence: touched.map(k => ({field: k, differences: canonical.differences(A[k], B[k], 5)}))});

      // Project context.
      const contextIssues = [['D0', d0], ['Df', df]].flatMap(([side, shot]) => shot.context
        ? contextEvidence(shot.context, shot.document).map(problem => ({side, ...problem}))
        : [{side, section: 'proyecto', status: UNKNOWN, dimension: 'presencia', detail: 'No hay contexto de proyecto guardado.'}]);
      rule('contexto.evidencia', 'proyecto', TITLES['contexto.evidencia'], worst(contextIssues.map(p => p.status)),
        contextIssues.length ? 'Hay evidencia de proyecto no válida, no reconocida o insuficiente; véanse los motivos por sección.'
          : 'Versiones, fuente, capas, máscara aplicada y trazos originales superan las comprobaciones estructurales acotadas. No acredita reapertura en Studio.',
        {evidence: contextIssues});
      if (d0.context && df.context) {
        const before = new Map(d0.context.sections.map(s => [s.id, s])), broken = [], absent = [];
        for (const section of df.context.sections) {
          const prior = before.get(section.id), equal = same(prior?.value, section.value);
          // Two absences are equal, but they are not evidence that something was preserved.
          if (section.required && section.policy === 'protegido' && !(section.present && prior?.present)) absent.push(section.id);
          if (section.policy === 'protegido' && !equal) broken.push({section: section.id, differences: canonical.differences(prior?.value, section.value, 5)});
          else if (!equal && section.policy !== 'derivado') observations.push({id: `contexto.${section.id}`, note: `La sección «${section.id}» (${section.policy}) cambió; no forma parte del contexto protegido.`});
        }
        rule('contexto.protegido', 'proyecto', TITLES['contexto.protegido'], broken.length ? FAIL : absent.length ? UNKNOWN : PASS,
          broken.length ? `Cambian secciones protegidas: ${broken.map(b => b.section).join(', ')}.`
            : absent.length ? `El proyecto no contiene secciones que deben acreditarse: ${absent.join(', ')}.`
              : 'Fuente, opciones de extracción, capas originales, color, máscara aplicada y sourceStrokes coinciden.',
          {cause: !broken.length && absent.length ? 'DATOS_INSUFICIENTES' : null, evidence: broken.length ? broken : absent});
      } else rule('contexto.protegido', 'proyecto', TITLES['contexto.protegido'], UNKNOWN,
        `Solo se puede comprobar entre dos proyectos .trazo guardados (D0: ${d0.source.container}; Df: ${df.source.container}).`, {cause: 'CONTEXTO_NO_DISPONIBLE'});
      if (df.context) {
        const svg = df.context.sections.find(s => s.id === 'resultado.trazos-svg')?.value, count = df.context.sections.find(s => s.id === 'resultado.paths')?.value;
        const embedded = isObject(svg) && typeof svg.data === 'string' ? embeddedStrokes(svg.data) : null;
        if (!embedded) rule('contexto.trazos-derivados', 'proyecto', TITLES['contexto.trazos-derivados'], UNKNOWN, 'El SVG de trazos del proyecto no se pudo leer con el analizador restringido.', {cause: 'DATOS_INSUFICIENTES'});
        else {
          // The SVG must be what Studio writes for this document: same strokes
          // in the same order, the path text as stored, the canvas as its
          // coordinate system, and nothing that would move or repaint them.
          const wrong = [], root = embedded.root, size = text => /^\d+(\.\d+)?(px)?$/.test(text ?? '') ? parseFloat(text) : NaN;
          for (const key of ['mime', 'type']) if (key in svg && svg[key] !== 'image/svg+xml') wrong.push({problem: 'tipo', field: key, value: svg[key]});
          const strange = [...Object.keys(root).filter(name => !['xmlns', 'version', 'width', 'height', 'viewBox'].includes(name)), ...Object.keys(ROOT_FIXED).filter(name => root[name] !== ROOT_FIXED[name])];
          if (strange.length || size(root.width) !== B.width || size(root.height) !== B.height || root.viewBox !== `0 0 ${B.width} ${B.height}`)
            wrong.push({problem: 'lienzo', width: root.width ?? null, height: root.height ?? null, viewBox: root.viewBox ?? null, unexpected: strange});
          if (embedded.strokes.length !== B.strokes.length || count !== B.strokes.length) wrong.push({problem: 'recuento', svg: embedded.strokes.length, paths: count ?? null, document: B.strokes.length});
          embedded.strokes.forEach((s, i) => {
            const t = B.strokes[i];
            if (!t || s.id !== t.id || s.raw !== t.d || s.width !== t.width || s.color !== t.color || s.outer !== (t.outer === true) || s.unexpected.length)
              wrong.push({index: i, svg: s.id, document: t?.id ?? null, ...(s.unexpected.length ? {unexpected: s.unexpected} : {})});
          });
          rule('contexto.trazos-derivados', 'proyecto', TITLES['contexto.trazos-derivados'], wrong.length ? FAIL : PASS,
            wrong.length ? `El SVG incrustado difiere del documento en ${wrong.length} puntos.` : `El SVG incrustado contiene los ${B.strokes.length} trazos del documento en el mismo orden, con igual geometría, grosor y color, sobre el mismo lienzo.`,
            {affected: [...new Set(wrong.map(w => w.document).filter(Boolean))], evidence: wrong.slice(0, 50)});
        }
      } else rule('contexto.trazos-derivados', 'proyecto', TITLES['contexto.trazos-derivados'], UNKNOWN, 'El documento final no procede de un proyecto .trazo guardado.', {cause: 'CONTEXTO_NO_DISPONIBLE'});

      // A PASS needs evidence that can be trusted. With snapshots that are
      // not current, or identifiers that do not name one stroke each, what
      // looks equal is reported but not accredited. A proven FAIL stays.
      const ambiguous = dupA.length > 0 || dupB.length > 0;
      for (const r of rules) {
        if (r.status !== PASS || r.id === 'herramienta.editor-document' || r.id === 'snapshot.vigencia') continue;
        if (!fresh) Object.assign(r, {status: UNKNOWN, cause: 'SNAPSHOT_OBSOLETO', detail: `No acreditado, porque el snapshot no es vigente. Con el contenido leído: ${r.detail}`});
        else if (ambiguous && ['geometria.por-id', 'inversiones.registro', 'apariencia.atributos'].includes(r.id))
          Object.assign(r, {status: UNKNOWN, cause: 'IDS_AMBIGUOS', detail: `No acreditado, porque hay identificadores repetidos y la comparación por identificador no es unívoca. ${r.detail}`});
      }

      // What changed, for the reader. None of this affects the verdict.
      const before = new Map(), after = new Map();
      idsA.forEach((id, i) => { if (!before.has(id)) before.set(id, i); });
      idsB.forEach((id, i) => { if (!after.has(id)) after.set(id, i); });
      observations.push({id: 'cambios.organizativos', note: 'Resumen de cambios organizativos entre D0 y Df.', evidence: {
        moved: common.filter(id => before.get(id) !== after.get(id)).length,
        zoneChanged: common.filter(id => (byA.get(id).zone ?? null) !== (byB.get(id).zone ?? null)).length,
        passChanged: common.filter(id => byA.get(id).pass !== byB.get(id).pass).length,
        zones: {before: Array.isArray(A.zones) ? A.zones.length : 0, after: zones.length}, groups: {before: Array.isArray(A.groups) ? A.groups.length : 0, after: groups.length},
        orderPolicy: {before: A.orderPolicy ?? null, after: F.orderPolicy ?? null}}});
      const emptyZones = zones.filter(z => !F.strokes.some(s => s.zone === z.id)).map(z => z.id), emptyGroups = groups.filter(g => Array.isArray(g.members) && !g.members.length).map(g => g.id);
      if (emptyZones.length || emptyGroups.length) observations.push({id: 'entidades.vacias', note: 'El documento final contiene zonas o grupos sin trazos.', evidence: {zones: emptyZones, groups: emptyGroups}});
      return finish();
    }
    return {compare, diagnose, embeddedStrokes};
  }
  return {bind, PASS, FAIL, UNKNOWN, ORGANISATIONAL_DOCUMENT, ORGANISATIONAL_STROKE};
});
