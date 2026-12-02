/* Record and replay of explicit direction reversals.
   A reversal is accepted only when replaying the recorded events on D0 with
   EditorDocument.reversePath yields the final text exactly. */
(function (root, factory) {
  const node = typeof module === 'object' && module.exports;
  const api = factory(node ? require('./canonical.js') : root.TrazosDeterministas.canonical);
  if (node) module.exports = api; else root.TrazosDeterministas.inversions = api;
})(globalThis, canonical => {
  'use strict';
  const ACTIONS = ['invertir', 'deshacer', 'rehacer'];
  const hashes = (ids, lookup) => Object.fromEntries(ids.map(id => [id, canonical.sha256(lookup(id))]));

  function bind(E) {
    function create(fingerprint) {
      return {kind: 'trazos-inversiones', schema: 1, d0Fingerprint: fingerprint?.value ?? fingerprint ?? null, events: []};
    }

    // Replays the log over the strokes of D0 following Studio's history model:
    // one entry per action, undo and redo in strict last-in first-out order,
    // and a new reversal discards whatever could still be redone.
    function replay(document, log) {
      const problems = [], current = new Map(document.strokes.map(s => [s.id, s.d])), touched = new Set(), past = [], future = [];
      const problem = (code, seq, message, ids = []) => problems.push({code, seq, message, ids});
      if (!log || log.kind !== 'trazos-inversiones' || log.schema !== 1 || !Array.isArray(log.events)) {
        problem('REGISTRO_INVALIDO', null, 'El registro de inversiones no tiene el formato esperado.');
        return {problems, expected: new Map(), touched: []};
      }
      let last = 0;
      for (const event of log.events) {
        const seq = event?.seq, ids = Array.isArray(event?.ids) ? event.ids : typeof event?.id === 'string' ? [event.id] : null;
        if (!Number.isInteger(seq) || seq <= last || !ACTIONS.includes(event.action) || !ids || !ids.length || new Set(ids).size !== ids.length) {
          problem('EVENTO_INVALIDO', seq ?? null, 'El evento no tiene secuencia creciente, acción reconocida e identificadores únicos.'); continue;
        }
        last = seq;
        const unknown = ids.filter(id => !current.has(id));
        if (unknown.length) { problem('ID_DESCONOCIDO', seq, 'El evento nombra trazos que no existen en D0.', unknown); continue; }
        const before = new Map(ids.map(id => [id, current.get(id)]));
        if (event.before) { const wrong = ids.filter(id => event.before[id] !== canonical.sha256(before.get(id))); if (wrong.length) problem('HUELLA_ANTERIOR', seq, 'La geometría previa registrada no coincide con la reproducida.', wrong); }
        if (event.action === 'invertir') {
          const after = new Map(), failed = [];
          for (const id of ids) { try { after.set(id, E.reversePath(before.get(id))); } catch { failed.push(id); } }
          if (failed.length) { problem('INVERSION_NO_SOPORTADA', seq, 'EditorDocument.reversePath no admite estos recorridos; la acción no pudo aplicarse.', failed); continue; }
          past.push({ids, before, after}); future.length = 0;
          for (const [id, d] of after) current.set(id, d);
        } else {
          const stack = event.action === 'deshacer' ? past : future, entry = stack.at(-1);
          if (!entry || entry.ids.length !== ids.length || !ids.every(id => entry.ids.includes(id))) {
            problem('ORDEN_DE_HISTORIAL', seq, `No hay una inversión de estos trazos que se pueda ${event.action}.`, ids); continue;
          }
          stack.pop(); (event.action === 'deshacer' ? future : past).push(entry);
          for (const [id, d] of (event.action === 'deshacer' ? entry.before : entry.after)) current.set(id, d);
        }
        if (event.after) { const wrong = ids.filter(id => event.after[id] !== canonical.sha256(current.get(id))); if (wrong.length) problem('HUELLA_POSTERIOR', seq, 'La geometría posterior registrada no coincide con la reproducida.', wrong); }
        ids.forEach(id => touched.add(id));
      }
      return {problems, expected: new Map([...touched].map(id => [id, current.get(id)])), touched: [...touched]};
    }

    // Appends one event after checking it against the two documents observed
    // around the action, so that a wrong record is rejected when it is made.
    function record(log, action, ids, documentBefore, documentAfter) {
      const before = new Map(documentBefore.strokes.map(s => [s.id, s.d])), after = new Map(documentAfter.strokes.map(s => [s.id, s.d]));
      if (!ACTIONS.includes(action) || !ids.length || ids.some(id => !before.has(id) || !after.has(id))) throw new Error('El evento de inversión no es válido.');
      const others = [...before.keys()].filter(id => !ids.includes(id) && before.get(id) !== after.get(id));
      if (others.length) throw new Error(`La acción cambió la geometría de trazos no declarados: ${others.slice(0, 5).join(', ')}.`);
      if (action === 'invertir') for (const id of ids) {
        let reversed = null;
        try { reversed = E.reversePath(before.get(id)); } catch { throw new Error(`EditorDocument.reversePath no admite el recorrido de ${id}.`); }
        if (after.get(id) !== reversed) throw new Error(`El trazo ${id} no coincide con EditorDocument.reversePath.`);
      }
      const event = {seq: (log.events.at(-1)?.seq ?? 0) + 1, action, ids: [...ids], before: hashes(ids, id => before.get(id)), after: hashes(ids, id => after.get(id))};
      // The event must also be a possible next step of the recorded history:
      // an undo or a redo has to return exactly to a state that was recorded.
      const past = [], future = [];
      for (const earlier of log.events) {
        if (!earlier.before || !earlier.after) throw new Error('El registro contiene eventos sin huellas; no se puede comprobar el siguiente.');
        const entry = earlier.action === 'invertir' ? earlier : (earlier.action === 'deshacer' ? past : future).pop();
        if (!entry) throw new Error('El registro existente no es una secuencia posible de inversiones.');
        if (earlier.action === 'invertir') future.length = 0;
        (earlier.action === 'deshacer' ? future : past).push(entry);
      }
      if (action !== 'invertir') {
        const entry = (action === 'deshacer' ? past : future).at(-1), [from, to] = action === 'deshacer' ? ['after', 'before'] : ['before', 'after'];
        if (!entry || entry.ids.length !== ids.length || !ids.every(id => entry.ids.includes(id) && event.before[id] === entry[from][id] && event.after[id] === entry[to][id]))
          throw new Error(`Lo observado no corresponde a ${action} la última inversión registrada de estos trazos.`);
      }
      log.events.push(event);
      return event;
    }
    return {create, replay, record, ACTIONS};
  }
  return {bind, ACTIONS};
});
