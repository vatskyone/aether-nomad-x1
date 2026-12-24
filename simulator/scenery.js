/* Shapes and pictures for the landscape: houses, trees, grass, markers, clouds, and the simple B2 aircraft. World: x north, y up, z east, in metres. */
(function (root) {
'use strict';
const L = root.X1Land, {D, N, HALF, CELL, OX, OZ, STRIPS, HOUSES, ROADS, heightAt, world, hash, noise, clamp, mix, smooth} = L;
/* lists of flat triangles: place, direction, colour as seen on a screen, shine */
class Shape {
  constructor(shine = 0) { this.d = []; this.shine = shine; this.at = null; }
  put(p) { return this.at ? this.at(p) : p; }
  tri(a, b, c, col, shine = this.shine) { a = this.put(a); b = this.put(b); c = this.put(c); const u = [b[0] - a[0], b[1] - a[1], b[2] - a[2]], w = [c[0] - a[0], c[1] - a[1], c[2] - a[2]], n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1; for (const p of [a, b, c]) this.d.push(p[0], p[1], p[2], n[0] / l, n[1] / l, n[2] / l, col[0], col[1], col[2], shine); return this; }
  quad(a, b, c, d, col, shine) { return this.tri(a, b, c, col, shine).tri(a, c, d, col, shine); }
  box(x0, x1, y0, y1, z0, z1, col, shine) { const p = (i, j, k) => [i ? x1 : x0, j ? y1 : y0, k ? z1 : z0]; for (const [a, b, c, d] of [[[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], [[1, 0, 1], [0, 0, 1], [0, 1, 1], [1, 1, 1]], [[0, 0, 1], [0, 0, 0], [0, 1, 0], [0, 1, 1]], [[1, 0, 0], [1, 0, 1], [1, 1, 1], [1, 1, 0]], [[0, 1, 0], [1, 1, 0], [1, 1, 1], [0, 1, 1]]]) this.quad(p(...a), p(...b), p(...c), p(...d), col, shine); return this; }
  tube(a, b, r, col, n = 6, r2 = r, shine) {
    const d = b.map((v, i) => v - a[i]), l = Math.hypot(...d) || 1, e = d.map(v => v / l), s = Math.abs(e[1]) < .9 ? [0, 1, 0] : [1, 0, 0];
    let u = [e[1] * s[2] - e[2] * s[1], e[2] * s[0] - e[0] * s[2], e[0] * s[1] - e[1] * s[0]]; const k = Math.hypot(...u); u = u.map(v => v / k); const w = [e[1] * u[2] - e[2] * u[1], e[2] * u[0] - e[0] * u[2], e[0] * u[1] - e[1] * u[0]];
    const at = (p, q, i) => { const t = 2 * Math.PI * i / n; return p.map((v, m) => v + q * (Math.cos(t) * u[m] + Math.sin(t) * w[m])); };
    for (let i = 0; i < n; i++) { this.quad(at(a, r, i), at(b, r2, i), at(b, r2, i + 1), at(a, r, i + 1), col, shine); this.tri(a, at(a, r, i), at(a, r, i + 1), col, shine).tri(b, at(b, r2, i + 1), at(b, r2, i), col, shine); } return this;
  }
}
const WHITE = [.90, .89, .85], COAL = [.13, .14, .15], RED = [.80, .16, .11], METAL = [.62, .64, .66], RUBBER = [.10, .10, .11], LIT = 1;
/* ---- houses: length along x, width along z, ridge along x */
function houses() {
  const s = new Shape();
  for (const h of HOUSES) {
    const c = Math.cos(h.turn), k = Math.sin(h.turn), r = i => hash(h.seed * 3.7 + i, 11.3), l = h.l / 2, w = h.w / 2, H = h.h, top = h.top, low = -4;
    s.at = p => [h.x + p[0] * c - p[2] * k, h.y + p[1], h.z + p[0] * k + p[2] * c];
    const win = (side, x, y, ww = .55, hh = .7, trim = [.86, .84, .78]) => { const f = (a, b, o) => side < 2 ? [x + a, y + b, (side ? 1 : -1) * (w + o)] : [(side === 3 ? 1 : -1) * (l + o), y + b, x + a]; s.quad(f(-ww - .1, -hh - .1, .03), f(ww + .1, -hh - .1, .03), f(ww + .1, hh + .1, .03), f(-ww - .1, hh + .1, .03), trim).quad(f(-ww, -hh, .05), f(ww, -hh, .05), f(ww, hh, .05), f(-ww, hh, .05), [.20, .25, .29], LIT); };
    const walls = (y0, y1, col, o = 0) => { const a = l + o, b = w + o; for (const [p, q] of [[[-a, -b], [a, -b]], [[a, b], [-a, b]], [[-a, b], [-a, -b]], [[a, -b], [a, b]]]) s.quad([p[0], y0, p[1]], [q[0], y0, q[1]], [q[0], y1, q[1]], [p[0], y1, p[1]], col); };
    const gable = (col, up = top) => { for (const e of [-1, 1]) s.tri([e * l, H, -w], [e * l, up, 0], [e * l, H, w], col); };
    const roof = (col, over, thick, up = top, other = col) => { const a = l + over, y = H - over * (up - H) / w; for (const e of [-1, 1]) { s.quad([-a, y, e * (w + over)], [a, y, e * (w + over)], [a, up, 0], [-a, up, 0], e > 0 ? other : col); s.quad([-a, y - thick, e * (w + over)], [a, y - thick, e * (w + over)], [a, y, e * (w + over)], [-a, y, e * (w + over)], col.map(v => v * .7)); for (const q of [-a, a]) s.quad([q, y - thick, e * (w + over)], [q, y, e * (w + over)], [q, up, 0], [q, up - thick, 0], col.map(v => v * .7)); s.quad([-a, y - thick, e * (w + over)], [a, y - thick, e * (w + over)], [a, up - thick, 0], [-a, up - thick, 0], [.30, .22, .15]); } };
    const tin = {o: [.62, .37, .285], r: [.61, .315, .255], d: [.51, .32, .28], w: [.84, .86, .88], g: [.50, .52, .54]}, metal = tin[h.roof === 'b' ? 'd' : h.roof], half = h.roof === 'b' ? tin.w : metal;
    if (h.kind === 1) {                      // a plain house of logs or boards, with a porch and a metal roof
      const wood = [[.33, .25, .18], [.40, .33, .26], [.28, .23, .19], [.52, .49, .43]][r(1) * 4 | 0], side = r(2) < .5 ? -1 : 1, deep = 2.2; walls(low, .45, [.46, .45, .43], .08); walls(.45, H, wood); for (let y = .75; y < H; y += .34) walls(y, y + .05, wood.map(v => v * .72), .015); gable(wood.map(v => v * .92)); roof(metal, .75, .16, top, half);
      for (const e of [0, 1]) for (let x = -l + 1.6; x < l - 1; x += 2.9) win(e, x, H * .56, .55, .55); for (const e of [2, 3]) { win(e, 0, H * .56, .65, .6); win(e, 0, H + (top - H) * .34, .38, .38); }
      const z0 = side * w, z1 = side * (w + deep); s.box(-l * .8, l * .8, .1, .34, Math.min(z0, z1), Math.max(z0, z1), [.44, .36, .28]); s.quad([-l * .85, H * .98, z0], [l * .85, H * .98, z0], [l * .85, H * .80, z1 + side * .25], [-l * .85, H * .80, z1 + side * .25], metal); for (const q of [-.78, -.26, .26, .78]) s.box(l * q - .08, l * q + .08, .3, H * .82, z1 - .1, z1 + .1, wood.map(v => v * .8));
      const o = side * (w + .06); s.quad([-.5, .35, o], [.5, .35, o], [.5, 2.35, o], [-.5, 2.35, o], [.24, .16, .11]); s.box(l * .35, l * .35 + .7, H, top + .8, -side * w * .3 - .35, -side * w * .3 + .35, [.42, .39, .36]);
    } else if (h.kind === 2) { const wood = r(1) < .5 ? [.36, .30, .24] : [.42, .38, .33]; walls(low, H, wood); gable(wood); roof(metal, .5, .15); if (l > 15) for (let x = -l * .66; x < l * .8; x += l * .33) { const f = (a, t) => [x + a, H + (top - H) * t + .05, w * (1 - t)]; s.quad(f(-.5, .38), f(.5, .38), f(.5, .66), f(-.5, .66), [.80, .74, .56]); } s.quad([l + .04, 0, -w * .45], [l + .04, 0, w * .45], [l + .04, H * .8, w * .45], [l + .04, H * .8, -w * .45], [.20, .15, .11]); }
    else if (h.kind === 3) { const sheet = r(1) < .5 ? [.66, .69, .70] : [.45, .52, .50]; walls(low, H, sheet); gable(sheet); roof(metal, .3, .12); const d = h.b === undefined ? w : w; for (const e of [-1, 1]) { s.quad([-l * .8, 0, e * (d + .04)], [l * .8, 0, e * (d + .04)], [l * .8, H * .84, e * (d + .04)], [-l * .8, H * .84, e * (d + .04)], [.24, .26, .27]); for (let x = -l * .8; x < l * .8; x += l * .4) s.box(x - .06, x + .06, 0, H * .84, Math.min(e * d, e * (d + .10)), Math.max(e * d, e * (d + .10)), [.7, .7, .68]); } }
  }
  s.at = null; return s;
}
/* small things that stand on the ground: strip markers, fences, lamp posts; and all fixed lights */
function things() {
  const s = new Shape(), dots = [], lamp = (x, y, z, size, c) => dots.push(x, y, z, size, ...c);
  for (const q of STRIPS) {
    const L2 = q.len / 2, w = q.wide / 2 + 1.2, step = q.lights ? 50 : 40, n = Math.round(q.len / step);
    for (let i = 0; i <= n; i++) for (const b of [-w, w]) { const a = -L2 + q.len * i / n, [x, z] = world(q, a, b), y = heightAt(x, z), end = i === 0 || i === n;
      if (q.surface === 'paved') s.tube([x, y, z], [x, y + .28, z], .09, [.85, .82, .3], 5); else if (q.wild) { s.tube([x, y, z], [x, y + .85, z], .05, end ? RED : [.92, .92, .88], 4); s.tube([x, y + .55, z], [x, y + .85, z], .07, RED, 4); } else s.tube([x, y, z], [x, y + .55, z], .26, end ? RED : [.93, .93, .90], 6, .03);
      if (q.lights && !end) lamp(x, y + .45, z, .55, i > n - 4 ? [1, .72, .25, 1] : [1, .93, .75, 1]); }
    if (q.lights) for (let i = 0; i <= 8; i++) for (const e of [-1, 1]) { const [x, z] = world(q, e * (L2 + 1), -w + 2 * w * i / 8), y = heightAt(x, z); lamp(x, y + .35, z, .6, e < 0 ? [.15, 1, .35, 1] : [1, .10, .06, 1]); }
    if (q.surface === 'paved') for (let k = 1; k <= 6; k++) { const [x, z] = world(q, -L2 - 30 * k, 0); lamp(x, heightAt(x, z) + .8, z, .8, [1, .95, .85, 1]); }
  }
  // fences along the tracks
  ROADS.forEach(([a, b, w], i) => { if (w < 2.5) return; const l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, step = 8, off = w + 3.2;
    for (const e of [1, -1]) { let last = null; for (let d = 6; d < l - 6; d += step) { const x = a[0] + ux * d - uz * off * e, z = a[1] + uz * d + ux * off * e; if (STRIPS.some(q => L.inStrip(q, x, z, 25)) || ROADS.some(([p, q, r], j) => { if (j === i) return false; const vx = q[0] - p[0], vz = q[1] - p[1], t = clamp(((x - p[0]) * vx + (z - p[1]) * vz) / (vx * vx + vz * vz), 0, 1); return Math.hypot(x - p[0] - vx * t, z - p[1] - vz * t) < r + 4; })) { last = null; continue; } const y = heightAt(x, z);
      s.box(x - .06, x + .06, y - .2, y + 1.15, z - .06, z + .06, [.42, .36, .28]); if (last) for (const h of [.5, .95]) s.quad([last[0], last[1] + h - .05, last[2]], [x, y + h - .05, z], [x, y + h + .05, z], [last[0], last[1] + h + .05, last[2]], [.46, .40, .31]); last = [x, y, z]; } } });
  return {shape: s, dots: new Float32Array(dots)};
}
/* ---- pictures as numbers for the graphics chip */
function maps() {
  const wet = (i, j) => { let m = 255; for (let a = 0; a < 3; a++) for (let b = 0; b < 3; b++) m = Math.min(m, L.now.deep[clamp(i * 3 - 1 + a, 0, 3071) * 3072 + clamp(j * 3 - 1 + b, 0, 3071)]); return m; };          // the wettest of the fine points around
  const {G, wood} = L, n = N * N, A = new Uint8Array(n * 4), B = new Uint8Array(n * 4), half = new Float32Array(257 * 257);
  // how much sky a place sees: compare it with the mean height around it
  const mean = new Float32Array(n), t = new Float32Array(n), r = 5; for (let i = 0; i < N; i++) { let s = 0; for (let j = -r; j < N; j++) { if (j + r < N) s += G[i * N + j + r]; if (j - r - 1 >= 0) s -= G[i * N + j - r - 1]; if (j >= 0) t[i * N + j] = s / (Math.min(N - 1, j + r) - Math.max(0, j - r) + 1); } } for (let j = 0; j < N; j++) { let s = 0; for (let i = -r; i < N; i++) { if (i + r < N) s += t[(i + r) * N + j]; if (i - r - 1 >= 0) s -= t[(i - r - 1) * N + j]; if (i >= 0) mean[i * N + j] = s / (Math.min(N - 1, i + r) - Math.max(0, i - r) + 1); } }
  for (let i = 0, k = 0; i < N; i++) for (let j = 0; j < N; j++, k++) {
    const a = G[Math.max(0, i - 1) * N + j], b = G[Math.min(N - 1, i + 1) * N + j], c = G[i * N + Math.max(0, j - 1)], d = G[i * N + Math.min(N - 1, j + 1)], gx = (b - a) / 64, gz = (d - c) / 64, u = 1 / Math.sqrt(1 + gx * gx + gz * gz), q = k * 4;
    A[q] = 128 - gx * u * 127; A[q + 1] = 128 - gz * u * 127; A[q + 2] = wet(i, j); A[q + 3] = 255 * clamp(1 - (mean[k] - G[k]) / 90, .35, 1); B[q] = 255 * wood[k]; B[q + 2] = L.now.lush[k]; B[q + 3] = L.now.damp[k];
  }
  const mark = (x, z, reach) => { const i = Math.round((x - OX) / CELL + HALF), j = Math.round((z - OZ) / CELL + HALF); for (let p = -reach; p <= reach; p++) for (let q = -reach; q <= reach; q++) { const e = (i + p) * N + j + q; if (e >= 0 && e < n) B[e * 4 + 1] = 255; } };
  for (const s of STRIPS) for (let a = -s.len / 2 - 60; a <= s.len / 2 + 60; a += 25) mark(...world(s, a, 0), 2); for (const [a, b] of ROADS) { const l = Math.hypot(b[0] - a[0], b[1] - a[1]); for (let d = 0; d <= l; d += 25) mark(mix(a[0], b[0], d / l), mix(a[1], b[1], d / l), 1); }
  return {A, B};
}
function noisePicture() {                                       // soft noise that repeats without a seam, four different ones in the colour channels
  const n = 256, o = new Uint8Array(n * n * 4), f = new Float32Array(n * n);
  for (let c = 0; c < 4; c++) { f.fill(0); let amp = 1; for (let p = 8, q = 0; p <= 128; p *= 2, q++, amp *= .62) { const g = new Float32Array(p * p); for (let i = 0; i < g.length; i++) g[i] = hash(i + 13.7 * c, p + 3.1 * q); const cell = n / p; for (let i = 0; i < n; i++) { const y = i / cell, a = y | 0, v = y - a, sv = v * v * (3 - 2 * v), r0 = a * p, r1 = ((a + 1) % p) * p; for (let j = 0; j < n; j++) { const x = j / cell, b = x | 0, u = x - b, su = u * u * (3 - 2 * u), b1 = (b + 1) % p, e = g[r0 + b] + (g[r0 + b1] - g[r0 + b]) * su, h = g[r1 + b] + (g[r1 + b1] - g[r1 + b]) * su; f[i * n + j] += amp * (e + (h - e) * sv); } } }
    let m = 0, d = 0; for (const v of f) m += v; m /= f.length; for (const v of f) d += (v - m) ** 2; d = Math.sqrt(d / f.length); for (let i = 0; i < f.length; i++) o[i * 4 + c] = clamp(127.5 + (f[i] - m) / d * 46, 0, 255); }
  return o;
}
/* height below which a place lies in the shadow of a mountain: 513 x 513 points, 64 m apart, x first */
function hillShade(sun, out) { const g = hillWork(sun, out); let r; do r = g.next(); while (!r.done); return r.value; }
function* hillWork(sun, out) {
  const n = 513, G = L.G, S = out || new Float32Array(n * n), flat = Math.hypot(sun[0], sun[2]) || 1e-6, ux = sun[0] / flat, uz = sun[2] / flat, long = Math.abs(ux) > Math.abs(uz), major = long ? ux : uz, minor = (long ? uz : ux) / Math.abs(major), drop = 64 / Math.abs(major) * sun[1] / flat, dir = major > 0 ? 1 : -1;
  const idx = (a, b) => long ? b * n + a : a * n + b, high = (a, b) => long ? G[(a * 2) * N + b * 2] : G[(b * 2) * N + a * 2];
  for (let q = 0; q < n; q++) { if (q % 48 === 47) yield; const a = dir > 0 ? n - 1 - q : q, p = a + dir; for (let b = 0; b < n; b++) { if (p < 0 || p >= n) { S[idx(a, b)] = -1e3; continue; } const t = b + minor, i = Math.floor(t), f = t - i, i0 = clamp(i, 0, n - 1), i1 = clamp(i + 1, 0, n - 1), s = S[idx(p, i0)] * (1 - f) + S[idx(p, i1)] * f, h = high(p, i0) * (1 - f) + high(p, i1) * f; S[idx(a, b)] = Math.max(s, h) - drop; } }
  return S;
}
/* ---- clouds: where they are (a pattern that repeats every 28.8 km) and what they are made of (a block of noise) */
const spread = (f, lo, hi) => { const s = Float32Array.from(f).sort(), a = s[Math.floor(s.length * lo)], b = s[Math.floor(s.length * hi)]; return v => clamp((v - a) / (b - a), 0, 1); };
const STORMS = [[52, 61, 25, 1], [150, 38, 18, .9], [205, 128, 28, 1], [96, 158, 21, .95], [172, 214, 23, 1], [30, 226, 17, .85], [70, 73, 16, .9]];          // storm towers: place along z and x and size, in steps of 112.5 m, and strength
function cloudPlan() {                                          // first number: rank of the place, so that "30 % covered" really covers 30 %; second: how tall
  const n = 256, f = new Float32Array(n * n), g = new Float32Array(n * n); const add = (o, p, amp, seed) => { const r = new Float32Array(p * p); for (let i = 0; i < r.length; i++) r[i] = hash(i + 7.7 * seed, p + seed); for (let i = 0; i < n; i++) { const y = i * p / n, a = y | 0, v = y - a, sv = v * v * (3 - 2 * v), r0 = a * p, r1 = (a + 1) % p * p; for (let j = 0; j < n; j++) { const x = j * p / n, b = x | 0, u = x - b, su = u * u * (3 - 2 * u), b1 = (b + 1) % p; o[i * n + j] += amp * ((r[r0 + b] * (1 - su) + r[r0 + b1] * su) * (1 - sv) + (r[r1 + b] * (1 - su) + r[r1 + b1] * su) * sv); } } };
  add(f, 4, .5, 1); add(f, 9, .7, 2); add(f, 20, .55, 3); add(f, 44, .28, 4); add(g, 12, 1, 5); add(g, 26, .6, 6);
  const heaps = 330; for (let k = 0; k < heaps; k++) { const x = n * hash(k, 901), y = n * hash(k, 902), r = 5 + 11 * hash(k, 903) ** 2, amp = .55 + .5 * hash(k, 904); for (let i = Math.floor(x - r); i <= x + r; i++) for (let j = Math.floor(y - r); j <= y + r; j++) { const e = 1 - ((i - x) ** 2 + (j - y) ** 2) / (r * r); if (e > 0) { const q = (i % n + n) % n * n + (j % n + n) % n; f[q] = Math.max(f[q], f[q] * .6 + amp * e + .35); } } }
  // third number: storm towers, some every 29 km, with ragged edges; fourth: where the clouds are flat and where they stand up
  const t = new Float32Array(n * n), z = new Float32Array(n * n), y = new Float32Array(n * n); add(z, 6, 1, 7); add(z, 15, .5, 8); add(y, 16, 1, 9); add(y, 37, .7, 10); add(y, 80, .4, 11);
  for (const [x, w, r, m] of STORMS) for (let i = x - 60; i <= x + 60; i++) for (let j = w - 60; j <= w + 60; j++) { const q = (i + n) % n * n + (j + n) % n, e = Math.hypot(i - x, j - w) / r * (.72 + .28 * y[q]) , v = Math.max(0, 1 - e * .62) * m; if (v > t[q]) t[q] = v; }
  const o = new Uint8Array(n * n * 4), rank = Uint32Array.from(f.keys()).sort((a, b) => f[a] - f[b]); rank.forEach((q, i) => { o[q * 4] = 255 * i / (n * n - 1); }); const h = spread(g, .03, .97), l = spread(z, .03, .97); for (let i = 0; i < g.length; i++) { o[i * 4 + 1] = 255 * h(g[i]); o[i * 4 + 2] = 255 * t[i]; o[i * 4 + 3] = 255 * l(z[i]); } return o;
}
function cloudBlock() {                                         // 64 x 64 x 64 points, repeats without a seam: big billows, and small ones to fray the edges
  const n = 64, big = new Float32Array(n ** 3), small = new Float32Array(n ** 3);
  const balls = (o, p, amp, seed) => {                          // distance to the nearest of scattered points, turned over: round lumps
    const P = new Float32Array(p ** 3 * 3); for (let i = 0; i < P.length; i++) P[i] = hash(i + 3.3 * seed, seed); const at = new Int32Array(n), fr = new Float32Array(n); for (let i = 0; i < n; i++) { const x = i * p / n; at[i] = x | 0; fr[i] = x - at[i]; } const wrap = Array.from({length: p + 2}, (_, i) => (i + p - 1) % p);
    for (let z = 0, k = 0; z < n; z++) for (let y = 0; y < n; y++) for (let x = 0; x < n; x++, k++) { let m = 9; for (let c = -1; c < 2; c++) { const cz = wrap[at[z] + c + 1] * p * p, dz0 = c - fr[z]; for (let b = -1; b < 2; b++) { const cy = cz + wrap[at[y] + b + 1] * p, dy0 = b - fr[y]; for (let a = -1; a < 2; a++) { const q = (cy + wrap[at[x] + a + 1]) * 3, dx = a - fr[x] + P[q], dy = dy0 + P[q + 1], dz = dz0 + P[q + 2], d = dx * dx + dy * dy + dz * dz; if (d < m) m = d; } } } o[k] += amp * (1 - Math.sqrt(m)); }
  };
  balls(big, 4, 1, 1); balls(big, 9, .55, 2); balls(big, 18, .28, 3); balls(small, 6, 1, 4); balls(small, 13, .6, 5); balls(small, 25, .3, 6);
  const a = spread(big, .02, .99), b = spread(small, .02, .98), o = new Uint8Array(n ** 3 * 2); for (let i = 0; i < big.length; i++) { o[i * 2] = 255 * a(big[i]); o[i * 2 + 1] = 255 * b(small[i]); } return o;
}
/* places for plants, sorted into 8 x 8 squares with equally many in each, so that only the squares in view are drawn: x, z, turn, chance */
const PLOTS = 8;
function tufts(n, R, seed = 0) { const m = Math.floor(n / PLOTS / PLOTS), w = 2 * R / PLOTS, a = new Float32Array(m * PLOTS * PLOTS * 4); for (let i = 0, k = 0; i < PLOTS; i++) for (let j = 0; j < PLOTS; j++) for (let q = 0; q < m; q++, k += 4) { a[k] = (i + hash(k, 31 + seed)) * w; a[k + 1] = (j + hash(k, 32 + seed)) * w; a[k + 2] = hash(k, 33 + seed); a[k + 3] = hash(k, 34 + seed); } return a; }
/* stones and fallen trunks, one unit high: x, y, z, 0. Kind: [near, further away] */
const COVER = (() => {
  const o = [], shape = f => { const d = [], put = (...p) => { for (const [x, y, z, q = 0] of p) d.push(x, y, z, q); }; f(put); o.push(new Float32Array(d)); };
  // 4 stone: a ball of 80 triangles, bent out of shape on the graphics chip, and the same with 20
  const stone = fine => shape(put => { const g = (1 + Math.sqrt(5)) / 2, V = [[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]], u = p => { const l = Math.hypot(...p); return p.map(v => v / l); }, m = (a, b) => u(a.map((v, i) => v + b[i])); for (const f of [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]]) { const [a, b, c] = f.map(i => u(V[i])); if (!fine) { put(a, b, c); continue; } const d = m(a, b), e = m(b, c), h = m(c, a); for (const t of [[a, d, h], [b, e, d], [c, h, e], [d, e, h]]) put(...t); } });
  stone(true); stone(false);
  for (const n of [7, 4]) shape(put => { const at = (x, i) => [x, Math.cos(i / n * 6.283), Math.sin(i / n * 6.283)]; for (let i = 0; i < n; i++) { put(at(-1, i), at(1, i), at(1, i + 1), at(-1, i), at(1, i + 1), at(-1, i + 1)); if (n > 4) for (const x of [-1, 1]) put([x, 0, 0], at(x, i), at(x, i + 1)); } });
  return {4: [o[0], o[1]], 5: [o[2], o[3]]};
})(), FAR_FROM = {4: 28, 5: 45};
/* ---- the B2 has no detailed 3D model: a simple shape in body axes (x forward, y up, z right) */
function simple(v) {
  const P = (x, y, z) => [v.cg[0] - x, z - v.cg[1], y], S = v.side, at = (x, k) => { let i = 1; while (i < S.length - 1 && S[i][0] < x) i++; const a = S[i - 1], b = S[i], t = clamp((x - a[0]) / (b[0] - a[0]), 0, 1); return a[k] + (b[k] - a[k]) * t; }, GLASS = [.36, .50, .58];
  const W = [[.22, .20], [.35, .30], [1.1, .52], [1.5, .58], [3.0, .58], [6.95, .06]], wide = x => { let i = 1; while (i < W.length - 1 && W[i][0] < x) i++; const a = W[i - 1], b = W[i]; return a[1] + (b[1] - a[1]) * clamp((x - a[0]) / (b[0] - a[0]), 0, 1); };
  const body = new Shape(.25), glass = new Shape(.9), xs = [...new Set([...S.map(s => s[0]), ...W.map(w => w[0]), 2.5, 2.6])].sort((a, b) => a - b), ring = x => { const lo = at(x, 1), h = at(x, 2) - lo, w = wide(x), cut = x < 1.5 ? .52 : .30, r = [[.55, 0], [1, .16], [1, cut], [1, cut + .03], [1, .58], [.80, 1]]; return r.map(([a, b]) => [a * w, lo + b * h]); };
  for (let i = 1; i < xs.length; i++) { const x0 = xs[i - 1], x1 = xs[i], A = ring(x0), B = ring(x1), cols = [COAL, COAL, RED, WHITE, null];
    for (const s of [1, -1]) for (let k = 0; k < 5; k++) { const cab = k === 4 && x0 >= 1.42 && x1 <= 3.61 && !(x0 >= 2.5 && x1 <= 2.6); (cab ? glass : body).quad(P(x0, s * A[k][0], A[k][1]), P(x1, s * B[k][0], B[k][1]), P(x1, s * B[k + 1][0], B[k + 1][1]), P(x0, s * A[k + 1][0], A[k + 1][1]), cab ? GLASS : k === 4 ? (x0 < 1.42 ? COAL : WHITE) : cols[k]); }
    const scr = x0 >= 1.42 && x1 <= 1.96; (scr ? glass : body).quad(P(x0, -A[5][0], A[5][1]), P(x1, -B[5][0], B[5][1]), P(x1, B[5][0], B[5][1]), P(x0, A[5][0], A[5][1]), scr ? GLASS : x0 < 1.42 ? COAL : WHITE); body.quad(P(x0, -A[0][0], A[0][1]), P(x1, -B[0][0], B[0][1]), P(x1, B[0][0], B[0][1]), P(x0, A[0][0], A[0][1]), COAL); }
  { const r = ring(.22); for (const s of [1, -1]) for (let k = 0; k < 5; k++) body.tri(P(.22, 0, 1.3), P(.22, s * r[k][0], r[k][1]), P(.22, s * r[k + 1][0], r[k + 1][1]), COAL); } { const r = ring(1.42); for (const s of [1, -1]) for (let k = 0; k < 5; k++) body.quad(P(1.42, 0, r[k][1]), P(1.42, s * r[k][0], r[k][1]), P(1.42, s * r[k + 1][0], r[k + 1][1]), P(1.42, 0, r[k + 1][1]), [.20, .21, .22]); }
  const c = v.chord, le = v.wing[0], wz = y => v.wing[1] + Math.abs(y) * .026, foil = [[0, .01], [.06, .075], [.3, .112], [.6, .085], [.72, .063], [.72, -.012], [.3, -.036], [.06, -.03]];
  for (const s of [1, -1]) { const ys = [0, 2.0, 2.25, 4.9, 5.15, v.b / 2]; for (let i = 1; i < ys.length; i++) { const y0 = s * ys[i - 1], y1 = s * ys[i], red = i === 2 || i === 4; for (let k = 0; k < 8; k++) { const a = foil[k], b = foil[(k + 1) % 8], front = k === 0 || k === 7 || k === 1; body.quad(P(le + a[0] * c, y0, wz(y0) + a[1] * c), P(le + a[0] * c, y1, wz(y1) + a[1] * c), P(le + b[0] * c, y1, wz(y1) + b[1] * c), P(le + b[0] * c, y0, wz(y0) + b[1] * c), red && front ? RED : front || i === 5 ? COAL : WHITE); } }
    const y = s * v.b / 2; for (let k = 1; k < 7; k++) body.tri(P(le, y, wz(y)), P(le + foil[k][0] * c, y, wz(y) + foil[k][1] * c), P(le + foil[k + 1][0] * c, y, wz(y) + foil[k + 1][1] * c), COAL); body.tube(P(1.9, s * .57, .86), P(le + .18 * c, s * 2.75, wz(2.75) - .03), .035, COAL).tube(P(1.9, s * .57, .86), P(le + .62 * c, s * 2.75, wz(2.75) - .02), .03, COAL);
    const q = [[6.25, 1.62], [6.55, 1.62], [6.95, 1.62], [7.2, 1.62]]; for (const [i, cc] of [[0, COAL], [1, WHITE], [2, RED]]) body.quad(P(q[i][0], 0, 1.64), P(q[i][0] + .1, s * 1.8, 1.64), P(q[i + 1][0], s * 1.8, 1.64), P(q[i + 1][0], 0, 1.64), cc); }
  body.quad(P(5.75, 0, 1.70), P(6.35, 0, 2.62), P(6.62, 0, 2.62), P(6.45, 0, 1.62), COAL).quad(P(6.45, 0, 1.62), P(6.62, 0, 2.62), P(6.85, 0, 2.62), P(6.85, 0, 1.36), WHITE).quad(P(6.85, 0, 1.36), P(6.85, 0, 2.62), P(7.15, 0, 2.55), P(7.15, 0, 1.42), RED);
  const fl = (y0, y1, col) => { const f = new Shape(.25); for (const s of [1, -1]) { const a = s * y0, b = s * y1; for (const [z0, z1] of [[.05, -.01], [-.012, -.01]]) f.quad([0, wz(a) - wz(0) + z0 * c, a], [0, wz(b) - wz(0) + z0 * c, b], [-.28 * c, wz(b) - wz(0) + z1 * c, b], [-.28 * c, wz(a) - wz(0) + z1 * c, a], col); } return f; };
  const wheel = (r, w) => new Shape(.1).tube([0, 0, -w * .5], [0, 0, w * .5], r * .94, RUBBER, 16).tube([0, 0, -w * .32], [0, 0, w * .32], r, RUBBER, 16).tube([0, 0, -w * .53], [0, 0, w * .53], r * .4, METAL, 8);
  const legs = (squash, tail) => { const t = new Shape(.3), r = v.tyre[0] / 2; [-1, 1].forEach((s, i) => { const hub = P(v.mainX, s * (v.track / 2 - .15), r + squash[i]); t.tube(P(1.15, s * .5, .82), hub, .05, METAL).tube(P(1.75, s * .5, .82), hub, .028, METAL).tube(P(1.52, s * .56, 1.0), [hub[0] + .12, hub[1] + .04, hub[2] - s * .02], .035, RED); }); const a = 35 * D * (1 - tail), dx = v.tail[0] - 6.10, dz = v.tail[1] + .13 - 1.42, hub = [6.10 + dx * Math.cos(a) - dz * Math.sin(a), 1.42 + dx * Math.sin(a) + dz * Math.cos(a)]; t.tube(P(6.10, 0, 1.42), P(hub[0], 0, hub[1] + squash[2]), .03, COAL); return {shape: t, hub: P(hub[0], 0, hub[1] + squash[2])}; };
  return {body, glass, flap: fl(.62, 3.05, RED), ail: fl(3.1, v.b / 2 - .1, WHITE), wheel: wheel(v.tyre[0] / 2, v.tyre[1]), tail: wheel(.13, .09), legs, hinge: P(le + .72 * c, 0, wz(0))};
}
function propeller(v) { const p = new Shape(.4), R = v.propD / 2, n = v.blades; p.tube([.20, 0, 0], [-.12, 0, 0], .04, COAL, 10, .16); for (let i = 0; i < n; i++) { const t = i * 2 * Math.PI / n, e = [Math.cos(t), Math.sin(t)], g = [-e[1], e[0]], pt = (r, w, x) => [x, r * e[0] + w * g[0], r * e[1] + w * g[1]]; p.quad(pt(.1, -.05, .05), pt(R * .88, -.05, .01), pt(R * .88, .05, -.01), pt(.1, .08, -.05), COAL).quad(pt(R * .88, -.05, .01), pt(R, -.02, 0), pt(R, .02, 0), pt(R * .88, .05, -.01), RED); } return p; }
function disc(R) { const p = new Shape(.2); for (let i = 0; i < 40; i++) { const a = i / 20 * Math.PI, b = (i + 1) / 20 * Math.PI; p.tri([0, 0, 0], [0, R * Math.cos(a), R * Math.sin(a)], [0, R * Math.cos(b), R * Math.sin(b)], [.25, .25, .25]); } return p; }
root.X1Scenery = {Shape, houses, things, maps, noisePicture, hillShade, hillWork, cloudPlan, STORMS, cloudBlock, tufts, PLOTS, COVER, FAR_FROM, simple, propeller, disc, RED};
})(window);
