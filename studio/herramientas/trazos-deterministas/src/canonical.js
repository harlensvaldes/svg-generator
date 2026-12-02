/* Canonical JSON, SHA-256 and structural diff shared by Node and the browser. */
(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else (root.TrazosDeterministas = root.TrazosDeterministas || {}).canonical = api;
})(globalThis, () => {
  'use strict';
  const TOOL = Object.freeze({name: 'trazos-deterministas', version: '0.1.0-rc.3', contract: 1});
  const CANONICALIZATION = 'trazos-canonical-json/1';

  // Sorted keys, arrays in their own order, numbers in their shortest
  // round-trip form: no rounding and no dependence on insertion order.
  function canonicalize(value) {
    if (value === null) return 'null';
    if (typeof value === 'boolean') return value ? 'true' : 'false';
    if (typeof value === 'string') return JSON.stringify(value);
    if (typeof value === 'number') {
      if (!Number.isFinite(value)) throw new Error('Un número no finito no se puede representar de forma canónica.');
      return JSON.stringify(value);
    }
    if (Array.isArray(value)) {
      const items = [];
      for (let i = 0; i < value.length; i++) {
        if (value[i] === undefined) throw new Error('Una lista con huecos no se puede representar de forma canónica.');
        items.push(canonicalize(value[i]));
      }
      return `[${items.join(',')}]`;
    }
    if (typeof value === 'object') {
      const items = [];
      for (const key of Object.keys(value).sort()) {
        if (value[key] === undefined) throw new Error(`El campo «${key}» no tiene valor.`);
        items.push(`${JSON.stringify(key)}:${canonicalize(value[key])}`);
      }
      return `{${items.join(',')}}`;
    }
    throw new Error('El valor no se puede representar de forma canónica.');
  }

  const K = new Uint32Array([
    0x428a2f98, 0x71374491, 0xb5c0fbcf, 0xe9b5dba5, 0x3956c25b, 0x59f111f1, 0x923f82a4, 0xab1c5ed5,
    0xd807aa98, 0x12835b01, 0x243185be, 0x550c7dc3, 0x72be5d74, 0x80deb1fe, 0x9bdc06a7, 0xc19bf174,
    0xe49b69c1, 0xefbe4786, 0x0fc19dc6, 0x240ca1cc, 0x2de92c6f, 0x4a7484aa, 0x5cb0a9dc, 0x76f988da,
    0x983e5152, 0xa831c66d, 0xb00327c8, 0xbf597fc7, 0xc6e00bf3, 0xd5a79147, 0x06ca6351, 0x14292967,
    0x27b70a85, 0x2e1b2138, 0x4d2c6dfc, 0x53380d13, 0x650a7354, 0x766a0abb, 0x81c2c92e, 0x92722c85,
    0xa2bfe8a1, 0xa81a664b, 0xc24b8b70, 0xc76c51a3, 0xd192e819, 0xd6990624, 0xf40e3585, 0x106aa070,
    0x19a4c116, 0x1e376c08, 0x2748774c, 0x34b0bcb5, 0x391c0cb3, 0x4ed8aa4a, 0x5b9cca4f, 0x682e6ff3,
    0x748f82ee, 0x78a5636f, 0x84c87814, 0x8cc70208, 0x90befffa, 0xa4506ceb, 0xbef9a3f7, 0xc67178f2,
  ]);

  // One synchronous implementation for every runtime; the tests compare it with node:crypto.
  function sha256(input) {
    const bytes = typeof input === 'string' ? new TextEncoder().encode(input) : input;
    if (!(bytes instanceof Uint8Array)) throw new Error('SHA-256 necesita texto o bytes.');
    const length = bytes.length, padded = new Uint8Array(Math.ceil((length + 9) / 64) * 64);
    padded.set(bytes); padded[length] = 0x80;
    const view = new DataView(padded.buffer);
    view.setUint32(padded.length - 8, Math.floor(length / 0x20000000));
    view.setUint32(padded.length - 4, (length << 3) >>> 0);
    const h = new Uint32Array([0x6a09e667, 0xbb67ae85, 0x3c6ef372, 0xa54ff53a, 0x510e527f, 0x9b05688c, 0x1f83d9ab, 0x5be0cd19]);
    const w = new Uint32Array(64);
    for (let offset = 0; offset < padded.length; offset += 64) {
      for (let i = 0; i < 16; i++) w[i] = view.getUint32(offset + i * 4);
      for (let i = 16; i < 64; i++) {
        const x = w[i - 15], y = w[i - 2];
        const s0 = ((x >>> 7) | (x << 25)) ^ ((x >>> 18) | (x << 14)) ^ (x >>> 3);
        const s1 = ((y >>> 17) | (y << 15)) ^ ((y >>> 19) | (y << 13)) ^ (y >>> 10);
        w[i] = (w[i - 16] + s0 + w[i - 7] + s1) | 0;
      }
      let a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], k = h[7];
      for (let i = 0; i < 64; i++) {
        const s1 = ((e >>> 6) | (e << 26)) ^ ((e >>> 11) | (e << 21)) ^ ((e >>> 25) | (e << 7));
        const t1 = (k + s1 + ((e & f) ^ (~e & g)) + K[i] + w[i]) | 0;
        const s0 = ((a >>> 2) | (a << 30)) ^ ((a >>> 13) | (a << 19)) ^ ((a >>> 22) | (a << 10));
        const t2 = (s0 + ((a & b) ^ (a & c) ^ (b & c))) | 0;
        k = g; g = f; f = e; e = (d + t1) | 0; d = c; c = b; b = a; a = (t1 + t2) | 0;
      }
      h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += k;
    }
    return Array.from(h, word => word.toString(16).padStart(8, '0')).join('');
  }

  function fingerprint(value) {
    return {algorithm: 'sha256', canonicalization: CANONICALIZATION, value: sha256(canonicalize(value))};
  }
  const equal = (a, b) => canonicalize(a) === canonicalize(b);

  function describe(value) {
    if (value === undefined) return {type: 'ausente'};
    if (value === null) return {type: 'null'};
    if (Array.isArray(value)) return {type: 'lista', items: value.length, sha256: sha256(canonicalize(value))};
    if (typeof value === 'object') return {type: 'objeto', keys: Object.keys(value).length, sha256: sha256(canonicalize(value))};
    if (typeof value === 'string' && value.length > 80) return {type: 'texto', length: value.length, sha256: sha256(value)};
    return {type: typeof value === 'string' ? 'texto' : typeof value, value};
  }

  // Paths where two JSON values differ. Long values are summarised by hash:
  // the comparison itself is always made on content, never on the hash.
  function differences(a, b, limit = 50) {
    const found = [];
    (function walk(x, y, path) {
      if (found.length >= limit) return;
      const xo = x !== null && typeof x === 'object', yo = y !== null && typeof y === 'object';
      if (xo && yo && Array.isArray(x) === Array.isArray(y)) {
        if (Array.isArray(x)) {
          if (x.length !== y.length) { found.push({path, before: describe(x), after: describe(y)}); return; }
          for (let i = 0; i < x.length; i++) walk(x[i], y[i], `${path}/${i}`);
          return;
        }
        for (const key of [...new Set([...Object.keys(x), ...Object.keys(y)])].sort()) walk(x[key], y[key], `${path}/${key}`);
        return;
      }
      if (x === y) return;
      found.push({path: path || '/', before: describe(x), after: describe(y)});
    })(a, b, '');
    return found;
  }

  return {TOOL, CANONICALIZATION, canonicalize, sha256, fingerprint, equal, differences, describe};
});
