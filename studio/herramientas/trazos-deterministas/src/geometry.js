/* Geometry derived from the path grammar that EditorDocument accepts
   (M L C A Z). Parsing is always EditorDocument.pathSegments; this file only
   evaluates the segments it returns, because Studio measures paths with the
   browser and has no pure equivalent. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else (root.TrazosDeterministas = root.TrazosDeterministas || {}).geometry = api;
})(globalThis, () => {
  'use strict';
  const TAU = Math.PI * 2;
  // Requested accuracy of the adaptive quadrature, per curved segment, in image
  // pixels. It is a stopping criterion, not a proven bound.
  const LENGTH_TOLERANCE = 1e-7;

  function simpson(f, a, b, fa, fm, fb, whole, tolerance, depth) {
    const m = (a + b) / 2, flm = f((a + m) / 2), frm = f((m + b) / 2);
    const left = (m - a) / 6 * (fa + 4 * flm + fm), right = (b - m) / 6 * (fm + 4 * frm + fb), delta = left + right - whole;
    // A non-finite speed would never meet the stopping test.
    if (!Number.isFinite(delta)) throw new Error('La geometría produce valores no finitos.');
    if (depth >= 24 || Math.abs(delta) <= 15 * tolerance) return left + right + delta / 15;
    return simpson(f, a, m, fa, flm, fm, left, tolerance / 2, depth + 1) + simpson(f, m, b, fm, frm, fb, right, tolerance / 2, depth + 1);
  }
  function integrate(f) {
    let total = 0;
    for (let i = 0; i < 8; i++) {
      const a = i / 8, b = (i + 1) / 8, fa = f(a), fm = f((a + b) / 2), fb = f(b);
      total += simpson(f, a, b, fa, fm, fb, (b - a) / 6 * (fa + 4 * fm + fb), LENGTH_TOLERANCE / 8, 0);
    }
    return total;
  }
  const box = (a, b) => [Math.min(a[0], b[0]), Math.min(a[1], b[1]), Math.max(a[0], b[0]), Math.max(a[1], b[1])];
  const include = (bounds, p) => { bounds[0] = Math.min(bounds[0], p[0]); bounds[1] = Math.min(bounds[1], p[1]); bounds[2] = Math.max(bounds[2], p[0]); bounds[3] = Math.max(bounds[3], p[1]); };

  function line(a, b) {
    const dx = b[0] - a[0], dy = b[1] - a[1];
    return {kind: 'line', numeric: false, length: Math.hypot(dx, dy), bounds: box(a, b), at: t => [a[0] + dx * t, a[1] + dy * t], tangent: () => [dx, dy]};
  }
  function cubic(p0, p1, p2, p3) {
    const at = t => {
      const u = 1 - t, a = u * u * u, b = 3 * u * u * t, c = 3 * u * t * t, d = t * t * t;
      return [a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0], a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]];
    };
    const tangent = t => {
      const u = 1 - t;
      return [0, 1].map(i => 3 * (u * u * (p1[i] - p0[i]) + 2 * u * t * (p2[i] - p1[i]) + t * t * (p3[i] - p2[i])));
    };
    const bounds = box(p0, p3);
    for (const i of [0, 1]) {
      // Interior extremes: roots of the derivative on each axis.
      const a = -p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i], b = 2 * (p0[i] - 2 * p1[i] + p2[i]), c = p1[i] - p0[i], roots = [];
      if (Math.abs(a) <= 1e-12 * (Math.abs(b) + Math.abs(c) + 1)) { if (b !== 0) roots.push(-c / b); }
      else { const disc = b * b - 4 * a * c; if (disc >= 0) { const s = Math.sqrt(disc); roots.push((-b + s) / (2 * a), (-b - s) / (2 * a)); } }
      for (const t of roots) if (t > 0 && t < 1) include(bounds, at(t));
    }
    return {kind: 'cubic', numeric: true, length: integrate(t => Math.hypot(...tangent(t))), bounds, at, tangent};
  }
  // Endpoint to centre parameterisation, SVG 1.1 implementation notes F.6.5.
  function arc(p0, v) {
    const [x1, y1] = p0, x2 = v[5], y2 = v[6];
    let rx = Math.abs(v[0]), ry = Math.abs(v[1]);
    if (x1 === x2 && y1 === y2) return {kind: 'point', numeric: false, length: 0, bounds: [x1, y1, x1, y1], at: () => [x1, y1], tangent: () => [0, 0]};
    if (rx === 0 || ry === 0) return line(p0, [x2, y2]);
    const phi = v[2] * Math.PI / 180, cos = Math.cos(phi), sin = Math.sin(phi);
    const hx = (x1 - x2) / 2, hy = (y1 - y2) / 2, xp = cos * hx + sin * hy, yp = -sin * hx + cos * hy;
    // sqrt(lambda) of F.6.6, computed by dividing before squaring so that very
    // small or very large radii neither underflow nor overflow.
    const scale = Math.hypot(xp / rx, yp / ry);
    let coef = 0;
    if (scale > 1) { rx *= scale; ry *= scale; }
    else coef = (v[3] !== v[4] ? 1 : -1) * Math.sqrt(Math.max(0, (1 - scale * scale) / (scale * scale)));
    const cxp = coef * rx * (yp / ry), cyp = -coef * ry * (xp / rx);
    const cx = cos * cxp - sin * cyp + (x1 + x2) / 2, cy = sin * cxp + cos * cyp + (y1 + y2) / 2;
    const angle = (ux, uy, vx, vy) => Math.atan2(ux * vy - uy * vx, ux * vx + uy * vy);
    const ux = (xp - cxp) / rx, uy = (yp - cyp) / ry;
    const theta = angle(1, 0, ux, uy);
    let delta = angle(ux, uy, (-xp - cxp) / rx, (-yp - cyp) / ry);
    if (v[4] === 0 && delta > 0) delta -= TAU; else if (v[4] === 1 && delta < 0) delta += TAU;
    if (![rx, ry, cx, cy, theta, delta].every(Number.isFinite)) throw new Error('El arco produce valores no finitos.');
    const at = t => { const a = theta + delta * t, c = Math.cos(a), s = Math.sin(a); return [cx + rx * c * cos - ry * s * sin, cy + rx * c * sin + ry * s * cos]; };
    const tangent = t => { const a = theta + delta * t, c = Math.cos(a), s = Math.sin(a); return [delta * (-rx * s * cos - ry * c * sin), delta * (-rx * s * sin + ry * c * cos)]; };
    const bounds = box(p0, [x2, y2]), sign = Math.sign(delta), span = Math.abs(delta);
    const ax = Math.atan2(-ry * sin, rx * cos), ay = Math.atan2(ry * cos, rx * sin);
    for (const candidate of [ax, ax + Math.PI, ay, ay + Math.PI]) {
      const offset = (((candidate - theta) * sign) % TAU + TAU) % TAU;
      if (offset <= span) include(bounds, at(offset / span));
    }
    const circular = rx === ry;
    return {kind: 'arc', numeric: !circular, length: circular ? rx * span : integrate(t => Math.hypot(...tangent(t))), bounds, at, tangent,
      centre: [cx, cy], radii: [rx, ry], theta, delta};
  }

  function bind(E) {
    function parts(d) {
      const parsed = E.pathSegments(d);
      return {parsed, list: parsed.segments.map(s => s.command === 'C' ? cubic(s.start, s.values.slice(0, 2), s.values.slice(2, 4), s.values.slice(4, 6))
        : s.command === 'A' ? arc(s.start, s.values) : line(s.start, s.end))};
    }
    function describe(d) {
      const {parsed, list} = parts(d), commands = {M: 1, L: 0, C: 0, A: 0, Z: 0};
      for (const s of parsed.segments) commands[s.command]++;
      const bounds = [...list[0].bounds];
      for (const part of list) { include(bounds, part.bounds.slice(0, 2)); include(bounds, part.bounds.slice(2)); }
      const numeric = list.some(part => part.numeric);
      return {
        start: [...parsed.start], end: [...parsed.segments.at(-1).end], closed: parsed.segments.at(-1).command === 'Z',
        commands, segments: parsed.segments.length,
        length: list.reduce((sum, part) => sum + part.length, 0),
        lengthMethod: numeric ? 'cuadratura-adaptativa' : 'suma-de-segmentos',
        bounds,
      };
    }
    // Polyline approximation with cumulative length, for label anchors and
    // direction marks. `step` is the target spacing in image pixels.
    function walker(d, step = 1) {
      const {parsed, list} = parts(d), points = [[...parsed.start]], cumulative = [0];
      let total = 0;
      for (const part of list) {
        const count = part.kind === 'line' || part.kind === 'point' ? 1 : Math.max(4, Math.min(512, Math.ceil(part.length / step)));
        for (let i = 1; i <= count; i++) {
          const p = part.at(i / count), q = points.at(-1);
          total += Math.hypot(p[0] - q[0], p[1] - q[1]); points.push(p); cumulative.push(total);
        }
      }
      function direction(index) {
        for (let i = index; i < points.length - 1; i++) { const dx = points[i + 1][0] - points[i][0], dy = points[i + 1][1] - points[i][1], n = Math.hypot(dx, dy); if (n > 1e-9) return [dx / n, dy / n]; }
        for (let i = Math.min(index, points.length - 1); i > 0; i--) { const dx = points[i][0] - points[i - 1][0], dy = points[i][1] - points[i - 1][1], n = Math.hypot(dx, dy); if (n > 1e-9) return [dx / n, dy / n]; }
        return [1, 0];
      }
      function at(fraction) {
        const target = Math.max(0, Math.min(1, fraction)) * total;
        let low = 0, high = cumulative.length - 1;
        while (high - low > 1) { const mid = (low + high) >> 1; if (cumulative[mid] <= target) low = mid; else high = mid; }
        const span = cumulative[high] - cumulative[low], t = span > 0 ? (target - cumulative[low]) / span : 0;
        return {point: [points[low][0] + (points[high][0] - points[low][0]) * t, points[low][1] + (points[high][1] - points[low][1]) * t], direction: direction(low)};
      }
      return {points, cumulative, total, at};
    }
    return {describe, walker};
  }

  const union = list => list.reduce((acc, b) => acc ? [Math.min(acc[0], b[0]), Math.min(acc[1], b[1]), Math.max(acc[2], b[2]), Math.max(acc[3], b[3])] : [...b], null);
  const expand = (bounds, margin) => [bounds[0] - margin, bounds[1] - margin, bounds[2] + margin, bounds[3] + margin];
  return {bind, union, expand, LENGTH_TOLERANCE};
});
