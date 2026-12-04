/* Auxiliary viewer: a presentation of the shared inspector. It reads a file
   chosen by the user, builds the inventory once and redraws views from it.
   It writes nothing back and does not talk to Studio. */
(function () {
  'use strict';
  const kit = TrazosDeterministas.create(EditorDocument, null);
  const $ = id => document.getElementById(id);
  const state = {snapshot: null, inventory: null, background: null, selection: new Set(), last: null, frame: null, page: 1, meta: null};
  const PASS_NAMES = TrazosDeterministas.render.PASS_NAMES, ZONE_COLORS = TrazosDeterministas.render.ZONE_COLORS;
  const element = (tag, attributes = {}, text) => { const node = document.createElement(tag); for (const [k, v] of Object.entries(attributes)) node.setAttribute(k, v); if (text != null) node.textContent = text; return node; };
  const checked = container => [...container.querySelectorAll('input:checked')].map(input => input.value);
  const number = value => Math.round(value * 1000) / 1000;

  function checkbox(container, value, text, colour) {
    const label = element('label'), input = element('input', {type: 'checkbox', value});
    label.append(input);
    if (colour) { const swatch = element('span', {class: 'swatch'}); swatch.style.background = colour; label.append(swatch); }
    label.append(document.createTextNode(text)); container.append(label);
  }

  async function open(file) {
    const status = $('status');
    try {
      const snapshot = kit.project.read(JSON.parse(await file.text()), {label: file.name, file: {name: file.name, bytes: file.size}});
      if (!snapshot.status.complete) throw new Error(snapshot.status.problems.map(p => p.message).join(' '));
      const inventory = kit.inspector.inspect(snapshot), source = snapshot.context?.sections.find(s => s.id === 'fuente')?.value;
      // Only documents that EditorDocument accepts are drawn: that validation is what keeps their text safe to insert.
      if (!inventory.validation.ok) throw new Error('EditorDocument rechaza el documento; el visor no dibuja documentos no válidos.');
      Object.assign(state, {snapshot, inventory, selection: new Set(), last: null, frame: null, page: 1,
        background: source && /^image\/(png|jpeg|webp|gif)$/.test(source.type) && typeof source.data === 'string' ? `data:${source.type};base64,${source.data}` : null});
      for (const id of ['zones', 'groups', 'passes']) $(id).replaceChildren();
      inventory.zones.forEach(z => checkbox($('zones'), z.id, `${z.name} (${z.count})`, ZONE_COLORS[z.index % ZONE_COLORS.length]));
      if (inventory.unzoned.length) checkbox($('zones'), '', `Sin zona (${inventory.unzoned.length})`, '#8a8a8a');
      inventory.groups.forEach(g => checkbox($('groups'), g.id, `${g.name} (${g.count})`));
      $('groups-box').hidden = !inventory.groups.length;
      for (const pass of Object.keys(PASS_NAMES)) checkbox($('passes'), pass, `${PASS_NAMES[pass]} (${inventory.passes[pass]})`);
      $('background').disabled = !state.background; $('background').value = 0; $('background-value').textContent = state.background ? '0 %' : 'no disponible';
      $('provenance').replaceChildren(...Object.entries(inventory.provenance).flatMap(([name, text]) => [element('dt', {}, name === 'dependienteDelRenderizador' ? 'dependiente del renderizador' : name), element('dd', {}, text)]));
      status.replaceChildren(element('strong', {}, file.name),
        document.createTextNode(` · ${snapshot.source.type} (${snapshot.source.container}) · ${inventory.counts.strokes} trazos · ${inventory.canvas.width} × ${inventory.canvas.height} px · ${inventory.counts.zones} zonas · ${inventory.counts.groups} grupos · huella `),
        element('code', {title: snapshot.fingerprint.value}, `${snapshot.fingerprint.value.slice(0, 16)}…`),
        document.createTextNode([snapshot.status.stale ? ' · CAPTURA OBSOLETA' : '', inventory.validation.ok ? '' : ' · EditorDocument rechaza el documento',
          ...inventory.issues.map(issue => ` · ${issue.message} (${issue.ids.length})`)].join('')));
      $('workspace').hidden = false;
      draw();
    } catch (error) {
      $('workspace').hidden = true;
      status.textContent = `No se pudo abrir «${file.name}»: ${error instanceof SyntaxError ? 'no es JSON válido.' : error.message}`;
    }
  }

  function query() {
    const zones = checked($('zones')), ids = $('ids').value.split(/[\s,;]+/).filter(Boolean), passes = checked($('passes')), groups = checked($('groups'));
    const real = zones.filter(Boolean), wantsUnzoned = zones.includes('');
    const base = {ids: ids.length ? ids : undefined, passes: passes.length ? passes : undefined, groups: groups.length ? groups : undefined};
    // «Sin zona» combines with named zones as an alternative, not as a condition.
    const found = [];
    if (real.length || !wantsUnzoned) found.push(...kit.inspector.select(state.inventory, {...base, zones: real.length ? real : undefined}));
    if (wantsUnzoned) found.push(...kit.inspector.select(state.inventory, {...base, unzoned: true}));
    return found;
  }
  function choose(add) {
    $('filter-error').textContent = '';
    try { const ids = query(); state.selection = new Set(add ? [...state.selection, ...ids] : ids); state.last = ids.at(-1) ?? state.last; state.page = 1; draw(); }
    catch (error) { $('filter-error').textContent = error.message; }
  }

  function options() {
    const opacity = Number($('background').value) / 100;
    return {
      focus: state.selection.size ? [...state.selection] : null, rest: $('rest').value, colorBy: $('color-by').value,
      labels: $('labels').value, labelText: $('label-text').value, perPage: Math.max(1, Number($('per-page').value) || 40), page: state.page,
      markers: $('markers').value || undefined, route: $('route').checked, thin: $('thin').checked, frame: state.frame || 'canvas',
      background: state.background && opacity > 0 ? {href: state.background, opacity} : null,
      width: Math.max(400, Math.round($('view').clientWidth || 900)),
    };
  }

  const diagnosticPanel=TrazosDiagnosticPanel.attach(document.querySelector('aside[aria-label="Detalle"]'),{kit:()=>kit,inventory:()=>state.inventory,select:ids=>{state.selection=new Set(ids);state.last=ids.at(-1);state.frame='focus';draw();}});
  function draw() {
    diagnosticPanel.refresh();
    if (!state.inventory) return;
    // Render at the size that fits the window, so that labels keep their
    // real pixel size and the whole view is visible without scrolling. The
    // footer wraps differently at each width, hence the few passes.
    const wanted = {...options(), interactive: true};
    let result = kit.render.view(state.inventory, wanted);
    for (let pass = 0; pass < 4; pass++) {
      const available = window.innerHeight - (view.getBoundingClientRect().top + window.scrollY) - 16 - (result.meta.height - result.meta.drawingHeight);
      const fitting = Math.floor(available * result.meta.frame[2] / result.meta.frame[3]);
      if (fitting >= result.meta.width || fitting < 260) break;
      result = kit.render.view(state.inventory, {...wanted, width: fitting});
    }
    state.meta = result.meta; state.page = result.meta.labels.page;
    $('view').innerHTML = result.svg;
    const labels = result.meta.labels;
    $('page').textContent = labels.mode === 'none' ? 'Sin etiquetas' : `Página ${labels.page} de ${labels.pages}${labels.overlapped.length ? ` · ${labels.overlapped.length} solapadas` : ''}`;
    $('previous').disabled = labels.mode === 'none' || labels.page <= 1; $('next').disabled = labels.mode === 'none' || labels.page >= labels.pages;
    $('frame-selection').disabled = !state.selection.size;
    $('selection-count').textContent = state.selection.size ? `${state.selection.size} de ${state.inventory.counts.strokes} trazos seleccionados` : 'Sin selección: se muestra todo el dibujo.';
    detail(); selected();
  }

  function detail() {
    const stroke = state.inventory.strokes.find(s => s.id === state.last), box = $('detail');
    if (!stroke) { box.replaceChildren(element('p', {class: 'muted'}, 'Haz clic en un trazo para ver sus datos.')); return; }
    const g = stroke.geometry, pair = p => `${number(p[0])}, ${number(p[1])}`, table = element('table');
    const rows = [
      ['Identificador', stroke.id, 'exacta'], ['Posición en la secuencia', `${stroke.position} de ${state.inventory.counts.strokes}`, 'exacta'],
      ['Zona', stroke.zone === null ? 'Sin zona' : `${stroke.zoneName} (${stroke.zone})${stroke.zonePinned ? ' · fijada' : ''}`, 'exacta'],
      ['Pasada', `${PASS_NAMES[stroke.pass] || stroke.pass}${stroke.passPinned ? ' · fijada' : ''}`, 'exacta'],
      ['Grupos', stroke.groups.length ? stroke.groups.map(id => state.inventory.groups.find(group => group.id === id)?.name || id).join(', ') : 'Ninguno', 'exacta'],
      ['Grosor', `${stroke.width} px`, 'exacta'], ['Color', stroke.color, 'exacta'], ['Borde exterior', `motor: ${stroke.outer ? 'sí' : 'no'} · análisis: ${stroke.exterior ? 'sí' : 'no'}`, 'exacta'],
    ];
    if (g) rows.push(['Inicio', pair(g.start), 'calculada'], ['Final', pair(g.end), 'calculada'], ['Cerrado', g.closed ? 'Sí' : 'No', 'calculada'],
      ['Longitud', `${number(g.length)} px`, g.lengthMethod === 'cuadratura-adaptativa' ? 'calculada · cuadratura' : 'calculada'],
      ['Caja del eje', `${pair(g.bounds)} → ${pair(g.bounds.slice(2))}`, 'calculada'], ['Caja de la tinta', `${pair(g.inkBounds)} → ${pair(g.inkBounds.slice(2))}`, 'calculada'],
      ['Comandos', Object.entries(g.commands).filter(([, count]) => count).map(([name, count]) => `${name}×${count}`).join(' '), 'calculada'],
      ['Salto desde el anterior', g.jumpFromPrevious == null ? '—' : `${number(g.jumpFromPrevious)} px`, 'calculada']);
    if (stroke.renderer) rows.push(['Longitud del navegador', `${number(stroke.renderer.length)} px (diferencia ${number(stroke.renderer.lengthDifference ?? 0)})`, 'renderizador']);
    if (stroke.defaulted.length) rows.push(['Valores por defecto', stroke.defaulted.join(', '), 'ausentes en el archivo']);
    for (const [name, value, origin] of rows) { const row = element('tr'), cell = element('td', {}, String(value)); cell.append(document.createElement('br'), element('small', {}, origin)); row.append(element('th', {scope: 'row'}, name), cell); table.append(row); }
    box.replaceChildren(table);
  }
  function selected() {
    const ids = state.inventory.strokes.filter(s => state.selection.has(s.id)), list = $('selected');
    list.replaceChildren(...ids.slice(0, 300).map(s => { const button = element('button', {type: 'button', 'aria-current': String(s.id === state.last)}, `${s.position}. ${s.id} · ${s.zoneName ?? 'sin zona'}`); button.addEventListener('click', () => { state.last = s.id; draw(); }); return button; }));
    if (ids.length > 300) list.append(element('p', {class: 'muted'}, `… y ${ids.length - 300} más.`));
    $('copy').disabled = !ids.length;
  }

  // View navigation: all of it changes the frame only.
  function zoom(factor, cx, cy) {
    const [x, y, w, h] = state.meta.frame, canvas = state.inventory.canvas, width = Math.min(canvas.width * 4, Math.max(4, w / factor)), scale = w / width;
    const px = cx ?? x + w / 2, py = cy ?? y + h / 2;
    state.frame = [px - (px - x) / scale, py - (py - y) / scale, width, h / scale]; draw();
  }
  function pointer(event) {
    const svg = $('view').querySelector('svg'), rect = svg.getBoundingClientRect(), k = state.meta.width / rect.width;
    const px = (event.clientX - rect.left) * k, py = (event.clientY - rect.top) * k;
    return py > state.meta.drawingHeight ? null : [state.meta.frame[0] + px * state.meta.unitPerPixel, state.meta.frame[1] + py * state.meta.unitPerPixel];
  }
  let drag = null;
  const view = $('view');
  view.addEventListener('wheel', event => { if (!state.meta) return; event.preventDefault(); const p = pointer(event); if (p) zoom(event.deltaY < 0 ? 1.25 : 0.8, p[0], p[1]); }, {passive: false});
  view.addEventListener('pointerdown', event => { if (!state.meta || event.button !== 0) return; drag = {x: event.clientX, y: event.clientY, frame: [...state.meta.frame], moved: false, target: event.target}; view.setPointerCapture(event.pointerId); });
  view.addEventListener('pointermove', event => {
    if (!drag) return;
    const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
    if (!drag.moved && Math.hypot(dx, dy) < 4) return;
    drag.moved = true; view.classList.add('dragging');
    const k = state.meta.width / view.querySelector('svg').getBoundingClientRect().width * state.meta.unitPerPixel;
    state.frame = [drag.frame[0] - dx * k, drag.frame[1] - dy * k, drag.frame[2], drag.frame[3]]; draw();
  });
  view.addEventListener('pointerup', event => {
    const done = drag; drag = null; view.classList.remove('dragging');
    if (!done || done.moved) return;
    const id = done.target.closest?.('.hit')?.dataset.id;
    if (!id) return;
    if (event.shiftKey || event.ctrlKey || event.metaKey) { state.selection.has(id) ? state.selection.delete(id) : state.selection.add(id); } else state.selection = new Set([id]);
    state.last = id; draw();
  });
  view.addEventListener('pointercancel', () => { drag = null; view.classList.remove('dragging'); });
  view.addEventListener('keydown', event => {
    if (!state.meta) return;
    const step = state.meta.frame[2] * 0.1, moves = {ArrowLeft: [-step, 0], ArrowRight: [step, 0], ArrowUp: [0, -step], ArrowDown: [0, step]};
    if (moves[event.key]) { event.preventDefault(); const f = state.meta.frame; state.frame = [f[0] + moves[event.key][0], f[1] + moves[event.key][1], f[2], f[3]]; draw(); }
    else if (event.key === '+' || event.key === '=') zoom(1.25);
    else if (event.key === '-') zoom(0.8);
  });

  function download(name, content, type) {
    const url = URL.createObjectURL(new Blob([content], {type})), link = element('a', {href: url, download: name});
    link.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  const stem = () => (state.snapshot.source.label || 'trazos').replace(/\.[^.]+$/, '');

  $('file').addEventListener('change', event => { const file = event.target.files[0]; if (file) open(file); });
  $('apply').addEventListener('click', () => choose(false));
  $('add').addEventListener('click', () => choose(true));
  $('ids').addEventListener('keydown', event => { if (event.key === 'Enter') choose(false); });
  $('clear').addEventListener('click', () => { state.selection = new Set(); state.page = 1; $('filter-error').textContent = ''; draw(); });
  for (const id of ['color-by', 'rest', 'labels', 'label-text', 'per-page', 'markers', 'route', 'thin']) $(id).addEventListener('change', () => { if (['labels', 'label-text', 'per-page'].includes(id)) state.page = 1; draw(); });
  $('background').addEventListener('input', () => { $('background-value').textContent = `${$('background').value} %`; draw(); });
  $('previous').addEventListener('click', () => { state.page--; draw(); });
  $('next').addEventListener('click', () => { state.page++; draw(); });
  $('fit').addEventListener('click', () => { state.frame = null; draw(); });
  $('frame-selection').addEventListener('click', () => { state.frame = 'focus'; draw(); state.frame = [...state.meta.frame]; });
  $('zoom-in').addEventListener('click', () => zoom(1.25));
  $('zoom-out').addEventListener('click', () => zoom(0.8));
  $('copy').addEventListener('click', async () => {
    const text = state.inventory.strokes.filter(s => state.selection.has(s.id)).map(s => s.id).join(', ');
    try { await navigator.clipboard.writeText(text); $('selection-count').textContent = `${state.selection.size} identificadores copiados.`; }
    catch { $('ids').value = text; $('selection-count').textContent = 'No se pudo usar el portapapeles; los identificadores están en el campo de arriba.'; }
  });
  // The downloaded view is the plain one, without the viewer's click areas.
  $('save-view').addEventListener('click', () => download(`${stem()}-vista.svg`, kit.render.view(state.inventory, {...options(), width: state.meta.width}).svg, 'image/svg+xml'));
  $('save-inventory').addEventListener('click', () => download(`${stem()}-inventario.json`, JSON.stringify(state.inventory, null, 1), 'application/json'));
  let lastWidth = 0;
  new ResizeObserver(() => { const width = view.clientWidth; if (state.inventory && !drag && width !== lastWidth) { lastWidth = width; draw(); } }).observe(view);
})();
