/* Read-only inventory of a snapshot: every stroke with its real identifier,
   organisation and derived geometry, plus zone, group and sequence summaries. */
(function (root, factory) {
  const node = typeof module === 'object' && module.exports;
  const api = node ? factory(require('./canonical.js'), require('./geometry.js')) : factory(root.TrazosDeterministas.canonical, root.TrazosDeterministas.geometry);
  if (node) module.exports = api; else root.TrazosDeterministas.inspector = api;
})(globalThis, (canonical, geometryApi) => {
  'use strict';
  const KNOWN = ['id', 'd', 'width', 'color', 'outer', 'zone', 'zonePinned', 'pass', 'passPinned', 'exterior'];
  const DEFAULTED = ['zone', 'zonePinned', 'pass', 'passPinned', 'exterior'];
  const PASSES = ['main', 'detail', 'micro'];
  const PROVENANCE = {
    exacta: 'Leída literalmente del documento: id, posición, d, width, color, outer, exterior, zona, pasada, fijaciones, pertenencias y dimensiones del lienzo.',
    calculada: 'Determinista a partir del documento: extremos, cierre, comandos, longitud, cajas, resúmenes de zona y grupo, saltos de la secuencia y huellas. La longitud de curvas y arcos elípticos usa cuadratura adaptativa.',
    aproximada: 'Basada en muestreo: anclas de etiquetas y marcas de dirección de las vistas.',
    dependienteDelRenderizador: 'Medida por el navegador del Studio activo (getTotalLength y getPointAtLength); solo existe en capturas vivas y puede variar entre navegadores.',
  };
  const contiguous = positions => positions.length > 0 && positions.at(-1) - positions[0] + 1 === positions.length;
  const round = value => Math.round(value * 1e6) / 1e6;

  function bind(E, integrity) {
    const G = geometryApi.bind(E);

    function extraction(snapshot, strokes) {
      const encoded = snapshot.editor?.sourceStrokes;
      if (!encoded) return {available: false, note: 'El snapshot no incluye los trazos originales del motor (sourceStrokes).'};
      const source = integrity.embeddedStrokes(encoded);
      if (!source) return {available: true, supported: false, note: 'sourceStrokes no se pudo leer con el analizador restringido.'};
      const byId = new Map(strokes.map(s => [s.id, s])), sourceIds = source.strokes.map(s => s.id), known = new Set(sourceIds);
      const identical = [], reversed = [], different = [], appearance = [];
      for (const s of source.strokes) {
        const now = byId.get(s.id); if (!now) continue;
        if (now.d === s.d) identical.push(s.id);
        else (integrity.diagnose(s.d, now.d).code === 'INVERSION_NO_REGISTRADA' ? reversed : different).push(s.id);
        if (now.width !== s.width || now.color !== s.color || now.outer !== s.outer) appearance.push(s.id);
      }
      return {
        available: true, supported: true, paths: source.strokes.length,
        missingInDocument: sourceIds.filter(id => !byId.has(id)), absentFromSource: strokes.filter(s => !known.has(s.id)).map(s => s.id),
        geometry: {identical: identical.length, reversed, different}, appearanceDifferent: appearance,
        sameSequence: sourceIds.length === strokes.length && sourceIds.every((id, i) => id === strokes[i].id),
        sequence: sourceIds,
        note: 'Comparación por identificador con el SVG que entregó el motor. «reversed» son trazos cuyo texto coincide con invertir el original; no acredita cuándo ni cómo se invirtieron.',
      };
    }

    function inspect(snapshot) {
      if (!snapshot.status.complete) throw new Error(`El snapshot no está completo: ${snapshot.status.problems.map(p => p.message).join(' ')}`);
      const raw = snapshot.document, issues = [];
      let validated = null, validationError = null;
      try { validated = E.validate(raw); } catch (error) { validationError = error.message; }
      // When validation fails the lists may hold anything: only well-formed entries are read.
      const isRecord = value => value !== null && typeof value === 'object' && !Array.isArray(value);
      const doc = validated || raw, zones = (Array.isArray(doc.zones) ? doc.zones : []).filter(z => isRecord(z) && typeof z.id === 'string');
      const groups = (Array.isArray(doc.groups) ? doc.groups : []).filter(isRecord).map(g => validated ? g : {...g, members: Array.isArray(g.members) ? g.members.filter(id => typeof id === 'string') : []});
      const zoneAt = new Map(zones.map((z, i) => [z.id, i])), memberships = new Map();
      for (const g of groups) for (const id of g.members) { if (!memberships.has(id)) memberships.set(id, []); memberships.get(id).push(g.id); }
      const measured = snapshot.renderer ? new Map(snapshot.renderer.geometry.map(g => [g.id, g])) : null;
      let pen = null, ink = 0, travel = 0;
      const jumps = [];
      const strokes = doc.strokes.map((s, index) => {
        const source = raw.strokes[index] || {};
        const record = {
          id: s.id, index, position: index + 1, d: s.d, width: s.width, color: s.color, outer: s.outer ?? false, exterior: s.exterior ?? false,
          zone: s.zone ?? null, zoneName: s.zone != null && zoneAt.has(s.zone) ? zones[zoneAt.get(s.zone)].name : null, zonePinned: s.zonePinned ?? false,
          pass: s.pass ?? null, passPinned: s.passPinned ?? false, groups: memberships.get(s.id) || [],
          defaulted: DEFAULTED.filter(key => source[key] === undefined),
          extra: Object.fromEntries(Object.entries(source).filter(([key]) => !KNOWN.includes(key))),
          geometry: null,
        };
        try {
          const g = G.describe(s.d);
          record.geometry = {...g, inkBounds: geometryApi.expand(g.bounds, s.width / 2), jumpFromPrevious: pen ? Math.hypot(g.start[0] - pen.point[0], g.start[1] - pen.point[1]) : null};
          if (pen) { travel += record.geometry.jumpFromPrevious; jumps.push({from: pen.id, to: s.id, distance: record.geometry.jumpFromPrevious}); }
          ink += g.length; pen = {id: s.id, point: g.end};
        } catch { issues.push({code: 'GEOMETRIA_NO_VALIDA', ids: [s.id], message: 'La geometría de este trazo no se puede leer o produce valores no finitos.'}); }
        const m = measured?.get(s.id);
        if (m) record.renderer = {length: m.length, start: m.start, end: m.end, closed: m.closed, points: m.pointCount ?? (Array.isArray(m.points) ? m.points.length : null),
          lengthDifference: record.geometry ? m.length - record.geometry.length : null};
        return record;
      });
      const positionsOf = ids => ids.map(id => strokes.findIndex(s => s.id === id)).filter(i => i >= 0).sort((a, b) => a - b);
      const boundsOf = list => geometryApi.union(list.filter(s => s.geometry).map(s => s.geometry.bounds));
      const passCount = list => Object.fromEntries(PASSES.map(pass => [pass, list.filter(s => s.pass === pass).length]));
      const zoneSummary = zones.map((z, index) => {
        const members = strokes.filter(s => s.zone === z.id), positions = members.map(s => s.index);
        return {id: z.id, name: z.name, manual: z.manual ?? null, index, count: members.length, members: members.map(s => s.id), passes: passCount(members),
          pinned: members.filter(s => s.zonePinned).length, bounds: boundsOf(members), storedBounds: z.bounds ?? null, hasPath: Boolean(z.path),
          firstPosition: positions.length ? positions[0] + 1 : null, lastPosition: positions.length ? positions.at(-1) + 1 : null, contiguous: contiguous(positions)};
      });
      const groupSummary = groups.map((g, index) => {
        const positions = positionsOf(g.members || []);
        return {id: g.id, name: g.name, index, count: (g.members || []).length, members: g.members || [], contiguous: contiguous(positions),
          zones: [...new Set(positions.map(i => strokes[i].zone))], bounds: boundsOf(positions.map(i => strokes[i]))};
      });
      const unzoned = strokes.filter(s => s.zone === null), emptyZones = zoneSummary.filter(z => !z.count).map(z => z.id), emptyGroups = groupSummary.filter(g => !g.count).map(g => g.id);
      if (emptyZones.length) issues.push({code: 'ZONAS_VACIAS', ids: emptyZones, message: 'Zonas sin trazos.'});
      if (emptyGroups.length) issues.push({code: 'GRUPOS_VACIOS', ids: emptyGroups, message: 'Grupos sin trazos.'});
      if (validationError) issues.push({code: 'DOCUMENTO_NO_VALIDO', ids: [], message: `EditorDocument.validate rechaza el documento: ${validationError}`});
      const diagonal = Math.hypot(raw.width, raw.height), manual = doc.manualOrder;
      const validatedFingerprint = validated ? canonical.fingerprint(validated) : null;
      jumps.sort((a, b) => b.distance - a.distance || (a.from < b.from ? -1 : 1));
      return {
        kind: 'trazos-inventario', schema: 1, tool: canonical.TOOL,
        snapshot: {fingerprint: snapshot.fingerprint, validatedFingerprint, defaultsApplied: validated ? validatedFingerprint.value !== snapshot.fingerprint.value : null,
          source: snapshot.source, stale: snapshot.status.stale, problems: snapshot.status.problems},
        validation: {ok: Boolean(validated), error: validationError},
        canvas: {width: raw.width, height: raw.height, diagonal},
        order: {policy: doc.orderPolicy ?? null, stale: doc.orderStale ?? null,
          manualOrder: manual == null ? 'ausente' : (Array.isArray(manual) && manual.length === strokes.length && manual.every((id, i) => id === strokes[i].id)) ? 'igual a la secuencia' : 'distinto de la secuencia'},
        counts: {strokes: strokes.length, zones: zones.length, groups: groups.length, closed: strokes.filter(s => s.geometry?.closed).length, unzoned: unzoned.length,
          emptyZones: emptyZones.length, emptyGroups: emptyGroups.length, pinnedZone: strokes.filter(s => s.zonePinned).length, pinnedPass: strokes.filter(s => s.passPinned).length},
        passes: passCount(strokes),
        zones: zoneSummary, unzoned: unzoned.map(s => s.id), groups: groupSummary,
        collections: {exterior: strokes.filter(s => s.exterior || s.outer).map(s => s.id), micro: strokes.filter(s => s.pass === 'micro').map(s => s.id)},
        sequence: {inkLength: ink, travel, travelPerDiagonal: travel / diagonal, largestJumps: jumps.slice(0, 10).map(j => ({...j, perDiagonal: j.distance / diagonal})),
          note: 'Distancias entre el final de un trazo y el inicio del siguiente. Son medidas auxiliares: no describen el movimiento visible de la mano ni certifican naturalidad.'},
        extraction: extraction(snapshot, strokes),
        renderer: snapshot.renderer ? {userAgent: snapshot.renderer.userAgent,
          maxLengthDifference: Math.max(0, ...strokes.map(s => Math.abs(s.renderer?.lengthDifference ?? 0)))} : null,
        provenance: PROVENANCE, issues, strokes,
      };
    }

    // Zones and groups are named by identifier or by their exact name.
    function resolve(wanted, list, label) {
      return wanted.map(text => {
        const exact = list.filter(item => item.id === text), named = exact.length ? exact : list.filter(item => item.name === text);
        if (named.length !== 1) throw new Error(`${named.length ? 'Hay varias' : 'No existe ninguna'} ${label} «${text}». Disponibles: ${list.map(item => `${item.id} (${item.name})`).join(', ') || 'ninguna'}.`);
        return named[0].id;
      });
    }
    // Identifiers in sequence order that satisfy every given criterion.
    function select(inventory, query = {}) {
      const all = inventory.strokes;
      let ids = null;
      if (query.ids) ids = new Set(query.ids.map(text => {
        if (all.some(s => s.id === text)) return text;
        const tail = all.filter(s => s.id.endsWith(`-${text}`) || s.id.endsWith(`-${String(text).padStart(4, '0')}`));
        if (tail.length !== 1) throw new Error(`El identificador «${text}» ${tail.length ? 'es ambiguo' : 'no existe'} en este documento.`);
        return tail[0].id;
      }));
      const zones = query.zones ? new Set(resolve(query.zones, inventory.zones, 'zona')) : null;
      const groups = query.groups ? new Set(resolve(query.groups, inventory.groups, 'grupo')) : null;
      const passes = query.passes ? new Set(query.passes) : null;
      if (passes) for (const pass of passes) if (!PASSES.includes(pass)) throw new Error(`La pasada «${pass}» no existe. Disponibles: ${PASSES.join(', ')}.`);
      return all.filter(s => (!ids || ids.has(s.id)) && (!zones || zones.has(s.zone)) && (!query.unzoned || s.zone === null)
        && (!groups || s.groups.some(id => groups.has(id))) && (!passes || passes.has(s.pass))
        && (query.pinned === undefined || (s.zonePinned || s.passPinned) === query.pinned)).map(s => s.id);
    }

    function csv(inventory) {
      const cell = value => { const text = value == null ? '' : String(value); return /[",\n]/.test(text) ? `"${text.replace(/"/g, '""')}"` : text; };
      const header = ['position', 'id', 'zone', 'zoneName', 'pass', 'passPinned', 'zonePinned', 'groups', 'width', 'color', 'outer', 'exterior', 'closed', 'length', 'startX', 'startY', 'endX', 'endY', 'minX', 'minY', 'maxX', 'maxY', 'jumpFromPrevious'];
      const rows = inventory.strokes.map(s => { const g = s.geometry; return [s.position, s.id, s.zone, s.zoneName, s.pass, s.passPinned, s.zonePinned, s.groups.join(' '), s.width, s.color, s.outer, s.exterior,
        g?.closed, g ? round(g.length) : '', g?.start[0], g?.start[1], g?.end[0], g?.end[1], ...(g ? g.bounds.map(round) : ['', '', '', '']), g?.jumpFromPrevious == null ? '' : round(g.jumpFromPrevious)].map(cell).join(','); });
      return [header.join(','), ...rows].join('\n') + '\n';
    }
    return {inspect, select, csv, geometry: G};
  }
  return {bind, PROVENANCE, PASSES};
});
