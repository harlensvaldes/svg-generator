/* SVG views built from an inventory. Pure string output: no DOM, no state,
   so the same code serves the CLI, the auxiliary viewer and a future panel
   inside Studio. Views never change the inventory they are given. */
(function (root, factory) {
  const node = typeof module === 'object' && module.exports;
  const api = node ? factory(require('./canonical.js'), require('./geometry.js')) : factory(root.TrazosDeterministas.canonical, root.TrazosDeterministas.geometry);
  if (node) module.exports = api; else root.TrazosDeterministas.render = api;
})(globalThis, (canonical, geometryApi) => {
  'use strict';
  const ZONE_COLORS = ['#1f77b4', '#d62728', '#2ca02c', '#9467bd', '#ff7f0e', '#008b8b', '#8c564b', '#c2185b', '#5d6d7e', '#827717', '#005f73', '#ae2012', '#3a5a40', '#5a189a', '#bb3e03', '#00695c'];
  const PASS_COLORS = {main: '#111111', detail: '#1565c0', micro: '#c62828'};
  const PASS_NAMES = {main: 'Principal', detail: 'Interior y detalles', micro: 'Microdetalle'};
  const LABEL_COLORS = ['#b00020', '#0b5cad', '#1b7f3b', '#7b2cbf', '#b45f06', '#00707a', '#8f1d5c', '#3d3d3d'];
  const DIRECTIONS = [[1, -1], [-1, -1], [1, 1], [-1, 1], [1, 0], [-1, 0], [0, -1], [0, 1]];
  const esc = text => String(text).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&apos;'}[c]));
  const n = value => String(Math.round(value * 1000) / 1000);
  const overlap = (a, b, gap) => a[0] < b[2] + gap && b[0] < a[2] + gap && a[1] < b[3] + gap && b[1] < a[3] + gap;

  function commonPrefix(ids) {
    if (!ids.length) return '';
    let prefix = ids[0];
    for (const id of ids) while (!id.startsWith(prefix)) prefix = prefix.slice(0, -1);
    // Only strip up to a separator so that the suffix stays recognisable.
    return prefix.slice(0, Math.max(prefix.lastIndexOf('-'), prefix.lastIndexOf('_'), prefix.lastIndexOf(':')) + 1);
  }

  function bind(walker) {
    function view(inventory, options = {}) {
      // Views are built only from documents that EditorDocument accepts: its
      // validation is what guarantees that identifiers, colours, sizes and
      // path text cannot carry markup into the SVG.
      if (inventory?.validation?.ok !== true) throw new Error('El documento no es válido para EditorDocument; no se generan vistas a partir de él.');
      const canvasWidth = Number(inventory.canvas.width), canvasHeight = Number(inventory.canvas.height);
      if (!(Number.isFinite(canvasWidth) && Number.isFinite(canvasHeight) && canvasWidth > 0 && canvasHeight > 0)) throw new Error('Las dimensiones del lienzo no son válidas.');
      const all = inventory.strokes, known = new Set(all.map(s => s.id));
      const focus = options.focus ? new Set(options.focus.filter(id => known.has(id))) : null;
      const rest = options.rest || (focus ? 'dim' : 'normal'), colorBy = options.colorBy || 'stroke';
      const labels = options.labels || 'none', labelText = options.labelText || 'suffix';
      const perPage = Number.isFinite(options.perPage) && options.perPage >= 1 ? Math.floor(options.perPage) : 40;
      const markers = options.markers || (focus && focus.size <= 12 ? 'focus' : 'none');
      const width = Math.min(20000, Math.max(200, Number.isFinite(options.width) ? Math.round(options.width) : 1200)), canvas = [0, 0, canvasWidth, canvasHeight];
      const drawn = all.filter(s => s.geometry && (!focus || focus.has(s.id) || rest !== 'hide'));
      const focused = focus ? all.filter(s => focus.has(s.id) && s.geometry) : [];

      // Frame in image coordinates.
      let frame = canvas;
      if (Array.isArray(options.frame) && options.frame.length === 4 && options.frame.every(Number.isFinite) && options.frame[2] > 0 && options.frame[3] > 0) frame = options.frame;
      else if (options.frame === 'focus' && focused.length) {
        const b = geometryApi.union(focused.map(s => s.geometry.inkBounds)), pad = Math.max(inventory.canvas.diagonal * 0.02, Math.max(b[2] - b[0], b[3] - b[1]) * 0.18);
        frame = [b[0] - pad, b[1] - pad, b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad];
      }
      // Keep the output proportions reasonable without distorting the drawing.
      const ratio = frame[3] / frame[2];
      if (ratio > 1.6) { const w = frame[3] / 1.6; frame = [frame[0] - (w - frame[2]) / 2, frame[1], w, frame[3]]; }
      else if (ratio < 0.4) { const h = frame[2] * 0.4; frame = [frame[0], frame[1] - (h - frame[3]) / 2, frame[2], h]; }
      const unit = frame[2] / width, drawingHeight = Math.round(frame[3] / unit), fbox = [frame[0], frame[1], frame[0] + frame[2], frame[1] + frame[3]];

      // Labels: real identifiers only, paged so that each page stays legible.
      // «position» puts the place in the sequence before the identifier; it
      // never replaces it.
      const prefix = labelText === 'id' ? '' : commonPrefix(all.map(s => s.id));
      const suffix = s => s.id.slice(prefix.length) || s.id;
      const text = s => labelText === 'position' ? `${s.position}·${suffix(s)}` : labelText === 'id' ? s.id : suffix(s);
      const walks = new Map(), walk = s => { if (!walks.has(s.id)) walks.set(s.id, walker(s.d, Math.max(0.5, unit))); return walks.get(s.id); };
      const anchored = (labels === 'none' ? [] : labels === 'all' ? drawn : focused).map(s => ({s, anchor: walk(s).at(0.5).point}))
        .filter(item => item.anchor[0] >= fbox[0] && item.anchor[0] <= fbox[2] && item.anchor[1] >= fbox[1] && item.anchor[1] <= fbox[3]);
      const pages = Math.max(1, Math.ceil(anchored.length / perPage)), page = Math.min(pages, Math.max(1, Number.isFinite(options.page) ? Math.floor(options.page) : 1));
      const onPage = anchored.slice((page - 1) * perPage, page * perPage), font = 13 * unit, boxHeight = font * 1.4, placed = [], overlapped = [];
      const labelColor = new Map(onPage.map((item, i) => [item.s.id, LABEL_COLORS[i % LABEL_COLORS.length]]));
      for (const item of onPage) {
        const boxWidth = text(item.s).length * font * 0.6 + font * 0.7;
        let chosen = null, fallback = null;
        search: for (const radius of [1.5, 2.6, 3.9, 5.4, 7.2, 9.5]) for (const [dx, dy] of DIRECTIONS) {
          const cx = item.anchor[0] + dx * (radius * font + (dx ? boxWidth / 2 : 0)), cy = item.anchor[1] + dy * radius * font;
          const b = [cx - boxWidth / 2, cy - boxHeight / 2, cx + boxWidth / 2, cy + boxHeight / 2];
          if (b[0] < fbox[0] || b[1] < fbox[1] || b[2] > fbox[2] || b[3] > fbox[3]) continue;
          if (!fallback) fallback = b;
          if (placed.some(p => overlap(p.box, b, font * 0.2)) || onPage.some(o => o !== item && o.anchor[0] > b[0] && o.anchor[0] < b[2] && o.anchor[1] > b[1] && o.anchor[1] < b[3])) continue;
          chosen = b; break search;
        }
        if (!chosen) {
          overlapped.push(item.s.id);
          chosen = fallback || [Math.min(fbox[2] - boxWidth, Math.max(fbox[0], item.anchor[0])), Math.min(fbox[3] - boxHeight, Math.max(fbox[1], item.anchor[1])), 0, 0];
          chosen = [chosen[0], chosen[1], chosen[0] + boxWidth, chosen[1] + boxHeight];
        }
        placed.push({item, box: chosen});
      }

      // Stroke styles.
      const zoneIndex = new Map(inventory.zones.map(z => [z.id, z.index])), minimum = (options.minStroke ?? 1.2) * unit;
      const base = s => colorBy === 'zone' ? (s.zone === null ? '#8a8a8a' : ZONE_COLORS[zoneIndex.get(s.zone) % ZONE_COLORS.length]) : colorBy === 'pass' ? (PASS_COLORS[s.pass] || '#8a8a8a') : s.color;
      const out = [];
      const interactive = Boolean(options.interactive);
      for (const s of drawn) {
        const chosen = !focus || focus.has(s.id), dimmed = !chosen && rest === 'dim', tagged = labelColor.get(s.id);
        // On a label page without a selection, strokes labelled elsewhere step back.
        const offPage = !focus && onPage.length > 0 && !tagged;
        const highlight=options.highlightColors?.[s.id];
        const color = dimmed ? '#9aa0a6' : /^#[0-9a-f]{6}$/i.test(highlight||'') ? highlight : tagged || (offPage ? '#b4b4b4' : focus && chosen && colorBy === 'stroke' ? '#d0006f' : base(s));
        out.push(`<path data-id="${esc(s.id)}" d="${esc(s.d)}" fill="none" stroke="${esc(color)}" stroke-width="${n(options.thin ? 2 * unit : Math.max(s.width, minimum))}" stroke-linecap="round" stroke-linejoin="round"${dimmed ? ' opacity="0.22"' : ''}/>`);
      }
      if (interactive) for (const s of drawn) out.push(`<path class="hit" data-id="${esc(s.id)}" d="${esc(s.d)}" fill="none" stroke="transparent" stroke-width="${n(Math.max(s.width, 10 * unit))}" pointer-events="stroke"><title>${esc(`${s.id} · posición ${s.position} · ${s.zoneName ?? 'sin zona'} · ${PASS_NAMES[s.pass] || s.pass}`)}</title></path>`);

      // Direction: marks along the route, start dot and end arrow.
      if (options.route) for (const s of focused.slice(0, 12)) {
        const w = walk(s), spacing = 30 * unit, count = Math.min(400, Math.floor(w.total / spacing));
        for (let i = 1; i <= count; i++) {
          const {point, direction} = w.at(i * spacing / w.total), size = 4.5 * unit, [ux, uy] = direction;
          out.push(`<path d="M ${n(point[0] + ux * size)} ${n(point[1] + uy * size)} L ${n(point[0] - ux * size - uy * size)} ${n(point[1] - uy * size + ux * size)} L ${n(point[0] - ux * size + uy * size)} ${n(point[1] - uy * size - ux * size)} Z" fill="#111111" stroke="#ffffff" stroke-width="${n(unit * 0.8)}"/>`);
        }
      }
      const marked = markers === 'all' ? drawn : markers === 'focus' ? focused : [];
      for (const s of marked) {
        const w = walk(s), [ex, ey] = s.geometry.end, [ux, uy] = w.at(1).direction, r = 4 * unit, length = 11 * unit, half = 5 * unit;
        out.push(`<path d="M ${n(ex)} ${n(ey)} L ${n(ex - ux * length - uy * half)} ${n(ey - uy * length + ux * half)} L ${n(ex - ux * length + uy * half)} ${n(ey - uy * length - ux * half)} Z" fill="#c1121f" stroke="#ffffff" stroke-width="${n(unit)}"/>`);
        out.push(`<circle cx="${n(s.geometry.start[0])}" cy="${n(s.geometry.start[1])}" r="${n(r)}" fill="#0a8f3c" stroke="#ffffff" stroke-width="${n(unit)}"/>`);
      }
      out.push('<g data-trazos-labels="true">');
      for (const {item, box} of placed) {
        const color = labelColor.get(item.s.id), cx = (box[0] + box[2]) / 2, cy = (box[1] + box[3]) / 2;
        const tx = Math.max(box[0], Math.min(box[2], item.anchor[0])), ty = Math.max(box[1], Math.min(box[3], item.anchor[1]));
        out.push(`<path d="M ${n(item.anchor[0])} ${n(item.anchor[1])} L ${n(tx)} ${n(ty)}" stroke="${color}" stroke-width="${n(unit)}" fill="none"/>`);
        out.push(`<circle cx="${n(item.anchor[0])}" cy="${n(item.anchor[1])}" r="${n(2.2 * unit)}" fill="${color}"/>`);
        out.push(`<rect x="${n(box[0])}" y="${n(box[1])}" width="${n(box[2] - box[0])}" height="${n(box[3] - box[1])}" rx="${n(font * 0.2)}" fill="#ffffff" fill-opacity="0.92" stroke="${color}" stroke-width="${n(unit)}"/>`);
        out.push(`<text x="${n(cx)}" y="${n(cy + font * 0.36)}" font-size="${n(font)}" text-anchor="middle" fill="${color}">${esc(text(item.s))}</text>`);
      }

      out.push('</g>');

      // Footer: what the view shows and where it comes from.
      const source = inventory.snapshot.source, fp = inventory.snapshot.fingerprint.value;
      const lines = [
        options.title || `${canonical.TOOL.name} ${canonical.TOOL.version} · vista de solo lectura`,
        `Fuente: ${source.type}${source.container ? ` (${source.container})` : ''}${source.label ? ` · ${source.label}` : ''} · huella ${fp.slice(0, 16)}… · lienzo ${canvas[2]} × ${canvas[3]} px · ${all.length} trazos`,
        `Encuadre: x ${n(frame[0])}, y ${n(frame[1])}, ${n(frame[2])} × ${n(frame[3])} px${options.thin ? ' · trazo fino: se dibuja el eje, no el grosor real' : ''}${focus ? ` · resaltados: ${focused.length}${options.filter ? ` (${options.filter})` : ''} · resto: ${rest === 'dim' ? 'atenuado' : rest === 'hide' ? 'oculto' : 'normal'}` : ''}`
          + (labels === 'none' ? '' : ` · etiquetas ${labelText === 'id' ? '(identificador real)' : `(${labelText === 'position' ? 'posición en la secuencia · ' : ''}${prefix ? `sufijo del identificador real; prefijo «${prefix}»` : 'identificador real'})`}: página ${page} de ${pages}, ${onPage.length} de ${anchored.length}`),
      ];
      if (marked.length || options.route) lines.push('Dirección: punto verde = inicio del trazo · flecha roja = final' + (options.route ? ' · triángulos negros = sentido del recorrido' : ''));
      const legend = colorBy === 'zone' ? [...inventory.zones.map(z => ({color: ZONE_COLORS[z.index % ZONE_COLORS.length], text: `${z.name} (${z.count})`})), ...(inventory.unzoned.length ? [{color: '#8a8a8a', text: `Sin zona (${inventory.unzoned.length})`}] : [])]
        : colorBy === 'pass' ? Object.keys(PASS_COLORS).map(p => ({color: PASS_COLORS[p], text: `${PASS_NAMES[p]} (${inventory.passes[p]})`})) : [];
      const footer = [], maxChars = Math.max(30, Math.floor((width - 24) / 6.1));
      let y = drawingHeight + 20;
      // Footer lines break at their « · » separators when the view is narrow.
      for (const line of lines) {
        let current = '';
        const rows = [];
        for (const part of line.split(' · ')) {
          if (current && current.length + part.length + 3 > maxChars) { rows.push(current); current = part; } else current = current ? `${current} · ${part}` : part;
        }
        rows.push(current);
        for (const row of rows) { footer.push(`<text x="12" y="${y}" font-size="12" fill="#222222">${esc(row)}</text>`); y += 17; }
      }
      if (legend.length) {
        let x = 12;
        for (const entry of legend) {
          const w = 20 + entry.text.length * 6.4 + 14;
          if (x + w > width - 8 && x > 12) { x = 12; y += 17; }
          footer.push(`<rect x="${x}" y="${y - 10}" width="12" height="12" fill="${entry.color}"/><text x="${x + 17}" y="${y}" font-size="12" fill="#222222">${esc(entry.text)}</text>`);
          x += w;
        }
        y += 17;
      }
      const height = y - 4;
      const meta = {
        tool: canonical.TOOL, fingerprint: fp, source: source.type, frame: frame.map(v => Math.round(v * 1000) / 1000), unitPerPixel: unit, width, height, drawingHeight,
        strokes: {total: all.length, drawn: drawn.length, focus: focus ? focused.length : null}, rest, colorBy,
        labels: {mode: labels, text: labelText, prefix, page, pages, perPage, candidates: anchored.length, labelled: onPage.map(item => item.s.id), overlapped},
      };
      const background = options.background?.href ? `<image x="0" y="0" width="${canvas[2]}" height="${canvas[3]}" href="${esc(options.background.href)}" opacity="${n(options.background.opacity ?? 0.3)}" preserveAspectRatio="none"/>` : '';
      const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" font-family="Arial, Helvetica, sans-serif">`
        + `<desc>${esc(JSON.stringify(meta))}</desc><rect width="${width}" height="${height}" fill="#ffffff"/>`
        + `<clipPath id="trazos-frame"><rect x="0" y="0" width="${width}" height="${drawingHeight}"/></clipPath>`
        + `<g clip-path="url(#trazos-frame)"><g class="drawing" transform="scale(${1 / unit}) translate(${-frame[0]} ${-frame[1]})">${background}`
        + `<rect x="0" y="0" width="${canvas[2]}" height="${canvas[3]}" fill="none" stroke="#c9c9c9" stroke-width="${n(unit)}"/>${out.join('')}</g></g>`
        // The footer has its own background so that it stays readable in renderers that ignore clip paths.
        + `<rect x="0" y="${drawingHeight}" width="${width}" height="${height - drawingHeight}" fill="#ffffff"/>`
        + `<line x1="0" y1="${drawingHeight}" x2="${width}" y2="${drawingHeight}" stroke="#c9c9c9"/>${footer.join('')}</svg>`;
      return {svg, meta};
    }
    return {view};
  }
  return {bind, ZONE_COLORS, PASS_COLORS, PASS_NAMES};
});
