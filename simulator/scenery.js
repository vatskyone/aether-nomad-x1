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
    const roof = (col, over, thick, up = top) => { const a = l + over, y = H - over * (up - H) / w; for (const e of [-1, 1]) { s.quad([-a, y, e * (w + over)], [a, y, e * (w + over)], [a, up, 0], [-a, up, 0], col); s.quad([-a, y - thick, e * (w + over)], [a, y - thick, e * (w + over)], [a, y, e * (w + over)], [-a, y, e * (w + over)], col.map(v => v * .7)); for (const q of [-a, a]) s.quad([q, y - thick, e * (w + over)], [q, y, e * (w + over)], [q, up, 0], [q, up - thick, 0], col.map(v => v * .7)); s.quad([-a, y - thick, e * (w + over)], [a, y - thick, e * (w + over)], [a, up - thick, 0], [-a, up - thick, 0], [.30, .22, .15]); } };
    if (h.kind === 0) {                                      // mountain house: stone below, wood above, wide roof, balcony
      const wood = [[.38, .24, .14], [.47, .31, .19], [.30, .20, .13], [.55, .39, .25]][r(1) * 4 | 0], base = 2.3; walls(low, base, r(2) < .5 ? [.80, .77, .70] : [.52, .50, .46], .05); walls(base, H, wood); gable(wood); roof(r(3) < .6 ? [.27, .27, .29] : [.36, .27, .21], 1.1, .22);
      for (const e of [0, 1]) { for (let x = -l + 1.6; x < l - 1; x += 2.5) { win(e, x, 1.35, .45, .5); if (H > 4.5) win(e, x, base + 1.25, .5, .55, [.62, .14, .10]); } } for (const e of [2, 3]) { win(e, -w * .45, base + 1.2); win(e, w * .45, base + 1.2); win(e, 0, H + .55, .45, .5); if (e === 3) { s.box(l, l + 1.1, base - .05, base + .06, -w * .85, w * .85, wood); s.quad([l + 1.1, base, -w * .85], [l + 1.1, base, w * .85], [l + 1.1, base + .85, w * .85], [l + 1.1, base + .85, -w * .85], wood.map(v => v * 1.25)); } }
      s.box(-l * .4 - .4, -l * .4 + .4, H, top + .9, w * .25 - .4, w * .25 + .4, [.60, .56, .50]);
    } else if (h.kind === 1) { const wall = [[.86, .82, .73], [.80, .72, .58], [.90, .88, .84]][r(1) * 3 | 0]; walls(low, H, wall); gable(wall); roof([.52, .27, .18], .55, .18); for (const e of [0, 1]) for (let x = -l + 1.6; x < l - 1; x += 2.8) { win(e, x, 1.5, .5, .65); if (H > 5.5) win(e, x, 4.4, .5, .6); } for (const e of [2, 3]) { win(e, -w * .4, 1.5); win(e, w * .4, 1.5); } s.box(l * .5 - .35, l * .5 + .35, H, top + .7, -.35, .35, [.55, .32, .24]); }
    else if (h.kind === 2) { const wood = r(1) < .5 ? [.36, .28, .21] : [.45, .16, .12]; walls(low, H, wood); gable(wood); roof([.40, .40, .40], .5, .15); s.quad([l + .04, 0, -w * .45], [l + .04, 0, w * .45], [l + .04, H * .8, w * .45], [l + .04, H * .8, -w * .45], [.20, .15, .11]); }
    else if (h.kind === 3) { const sheet = r(1) < .5 ? [.66, .69, .70] : [.45, .52, .50]; walls(low, H, sheet); gable(sheet); roof([.55, .57, .58], .3, .12); const d = h.b === undefined ? w : w; for (const e of [-1, 1]) { s.quad([-l * .8, 0, e * (d + .04)], [l * .8, 0, e * (d + .04)], [l * .8, H * .84, e * (d + .04)], [-l * .8, H * .84, e * (d + .04)], [.24, .26, .27]); for (let x = -l * .8; x < l * .8; x += l * .4) s.box(x - .06, x + .06, 0, H * .84, Math.min(e * d, e * (d + .10)), Math.max(e * d, e * (d + .10)), [.7, .7, .68]); } }
    else { const wall = [.91, .89, .84]; walls(low, H, wall); gable(wall, H + 5); roof([.28, .28, .30], .5, .2, H + 5); for (const e of [0, 1]) for (let x = -l + 3; x < l - 1; x += 3.2) win(e, x, H * .55, .4, 1.2); s.box(-l - 3.6, -l + .4, low, H + 8, -2, 2, wall); const y = H + 8, t = [-l - 1.6, y + 9.5, 0]; for (const [a, b] of [[[-l - 3.9, -2.3], [-l + .7, -2.3]], [[-l + .7, -2.3], [-l + .7, 2.3]], [[-l + .7, 2.3], [-l - 3.9, 2.3]], [[-l - 3.9, 2.3], [-l - 3.9, -2.3]]]) s.tri([a[0], y, a[1]], [b[0], y, b[1]], t, [.25, .32, .30]); for (const e of [-1, 1]) s.quad([-l - 2.4, H + 4.4, e * 2.05], [-l - .8, H + 4.4, e * 2.05], [-l - .8, H + 6.8, e * 2.05], [-l - 2.4, H + 6.8, e * 2.05], [.2, .22, .24], LIT); }
  }
  s.at = null; return s;
}
/* small things that stand on the ground: strip markers, fences, lamp posts; and all fixed lights */
function things() {
  const s = new Shape(), dots = [], lamp = (x, y, z, size, c) => dots.push(x, y, z, size, ...c);
  for (const q of STRIPS) {
    const L2 = q.len / 2, w = q.wide / 2 + 1.2, step = q.lights ? 50 : 40, n = Math.round(q.len / step);
    for (let i = 0; i <= n; i++) for (const b of [-w, w]) { const a = -L2 + q.len * i / n, [x, z] = world(q, a, b), y = heightAt(x, z), end = i === 0 || i === n; if (q.village && b > 0 && i % 2) continue;
      if (q.surface === 'paved') s.tube([x, y, z], [x, y + .28, z], .09, [.85, .82, .3], 5); else if (q.wild) { s.tube([x, y, z], [x, y + .85, z], .05, end ? RED : [.92, .92, .88], 4); s.tube([x, y + .55, z], [x, y + .85, z], .07, RED, 4); } else s.tube([x, y, z], [x, y + .55, z], .26, end ? RED : [.93, .93, .90], 6, .03);
      if (q.lights && !end) lamp(x, y + .45, z, .55, i > n - 4 ? [1, .72, .25, 1] : [1, .93, .75, 1]); }
    if (q.lights) for (let i = 0; i <= 8; i++) for (const e of [-1, 1]) { const [x, z] = world(q, e * (L2 + 1), -w + 2 * w * i / 8), y = heightAt(x, z); lamp(x, y + .35, z, .6, e < 0 ? [.15, 1, .35, 1] : [1, .10, .06, 1]); }
    if (q.surface === 'paved') for (let k = 1; k <= 6; k++) { const [x, z] = world(q, -L2 - 30 * k, 0); lamp(x, heightAt(x, z) + .8, z, .8, [1, .95, .85, 1]); }
  }
  // fences along the farm roads, lamp posts in the village
  ROADS.forEach(([a, b, w], i) => { const village = i < 4, l = Math.hypot(b[0] - a[0], b[1] - a[1]), ux = (b[0] - a[0]) / l, uz = (b[1] - a[1]) / l, step = village ? 38 : 8, off = village ? w + .8 : w + 3.2, side = village ? [1] : [1, -1]; if (!village && l > 1000) return;
    for (const e of side) { let last = null; for (let d = 6; d < l - 6; d += step) { const x = a[0] + ux * d - uz * off * e, z = a[1] + uz * d + ux * off * e; if (STRIPS.some(q => L.inStrip(q, x, z, 25)) || ROADS.some(([p, q, r], j) => { if (j === i) return false; const vx = q[0] - p[0], vz = q[1] - p[1], t = clamp(((x - p[0]) * vx + (z - p[1]) * vz) / (vx * vx + vz * vz), 0, 1); return Math.hypot(x - p[0] - vx * t, z - p[1] - vz * t) < r + 4; })) { last = null; continue; } const y = heightAt(x, z);
      if (village) { s.tube([x, y, z], [x, y + 4.2, z], .06, [.25, .27, .28], 5); lamp(x, y + 4.3, z, .9, [1, .74, .40, .95]); } else { s.box(x - .06, x + .06, y - .2, y + 1.15, z - .06, z + .06, [.42, .36, .28]); if (last) for (const h of [.5, .95]) s.quad([last[0], last[1] + h - .05, last[2]], [x, y + h - .05, z], [x, y + h + .05, z], [last[0], last[1] + h + .05, last[2]], [.46, .40, .31]); last = [x, y, z]; } } } });
  return {shape: s, dots: new Float32Array(dots)};
}
/* ---- the pine, one unit high: a trunk, and small flat pieces that carry a picture of a branch.
   In the pieces the colour numbers mean: place in the picture (two), how much light gets there, 1 = a branch. */
function pine(rich) {
  const bark = [.36, .31, .26], fir = new Shape(); fir.tube([0, -.03, 0], [0, .84, 0], .021, bark, 5, .004); for (let i = 9; i < fir.d.length; i += 10) fir.d[i] = 0;
  const piece = (sh, c, x, y, n, shade) => { for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, -1], [1, 1], [-1, 1]]) { const p = c.map((v, i) => v + x[i] * a + y[i] * b), l = Math.hypot(...n); sh.d.push(...p, n[0] / l, n[1] / l, n[2] / l, (a + 1) / 2, (1 - b) / 2, shade(p), 1); } };
  const L = rich ? 13 : 7; for (let k = 0; k < L; k++) { const h = k / (L - 1), n = rich ? 7 : 5, len = .235 * (1 - h) ** .85 + .035, y0 = .12 + .78 * h; for (let i = 0; i < n; i++) { const a = 6.283 * (i + .5 * (k % 2)) / n + .5 * hash(k, i + 60), l = len * (.85 + .35 * hash(i, k + 61)), o = [Math.cos(a), Math.sin(a)], drop = -.34 + .75 * h, tilt = (i % 2 ? 1 : -1) * (.55 + .5 * h + .3 * hash(i, k + 62)), flat = Math.sqrt(1 - Math.min(.9, tilt * tilt * .8)), w = l * .42 + .012, y = [o[0] * l * .5, drop * l * .5, o[1] * l * .5], x = [-o[1] * w * flat, tilt * w * .9, o[0] * w * flat]; piece(fir, [o[0] * l * .48, y0 + drop * l * .48, o[1] * l * .48], x, y, [o[0] * .8, .62, o[1] * .8], p => clamp(.38 + 2.6 * Math.hypot(p[0], p[2]) + .25 * h, .3, 1)); } }
  for (const a of [0, 1.05, 2.1]) piece(fir, [0, .90, 0], [.055 * Math.cos(a), 0, .055 * Math.sin(a)], [0, .10, 0], [Math.sin(a), .6, Math.cos(a)], () => .95);
  return fir;
}
/* a picture of one branch */
function branch() {
  const n = 256, cv = document.createElement('canvas'); cv.width = cv.height = n; const c = cv.getContext('2d', {willReadFrequently: true});
  c.lineCap = 'round'; const twig = (x, y, a, l, w) => { c.strokeStyle = '#4a4a4a'; c.lineWidth = w; c.beginPath(); c.moveTo(x, y); c.lineTo(x + Math.cos(a) * l, y + Math.sin(a) * l); c.stroke(); for (let i = 0; i < l; i += 3.4) for (const s of [-1, 1]) { const g = 110 + 130 * hash(i + x, s + y), b = a + s * (.75 + .25 * hash(i, x)), q = (7 + 6 * hash(x, i + s)) * (1 - .45 * i / l), px = x + Math.cos(a) * i, py = y + Math.sin(a) * i; c.strokeStyle = `rgb(${g},${g},${g})`; c.lineWidth = 1.5; c.beginPath(); c.moveTo(px, py); c.lineTo(px + Math.cos(b) * q, py + Math.sin(b) * q); c.stroke(); } };
  const up = -Math.PI / 2; for (let i = 0; i < 8; i++) for (const s of [-1, 1]) twig(128, 232 - i * 25 - (s > 0 ? 11 : 0), up + s * (1.0 - .05 * i), Math.min(112, 24 + 15 * (8 - i)) * (i < 1 ? .75 : 1) * (.85 + .3 * hash(i, s + 3)), 2.6); twig(128, 250, up, 232, 5);
  const im = c.getImageData(0, 0, n, n), d = new Uint8Array(im.data.buffer); for (let i = 0; i < d.length; i += 4) if (d[i + 3] < 8) d[i] = d[i + 1] = d[i + 2] = 150; return d;
}
/* ---- pictures as numbers for the graphics chip */
function maps() {
  const {H, W, G, wood} = L, n = N * N, A = new Uint8Array(n * 4), B = new Uint8Array(n * 4), half = new Float32Array(257 * 257);
  // how much sky a place sees: compare it with the mean height around it
  const mean = new Float32Array(n), t = new Float32Array(n), r = 5; for (let i = 0; i < N; i++) { let s = 0; for (let j = -r; j < N; j++) { if (j + r < N) s += G[i * N + j + r]; if (j - r - 1 >= 0) s -= G[i * N + j - r - 1]; if (j >= 0) t[i * N + j] = s / (Math.min(N - 1, j + r) - Math.max(0, j - r) + 1); } } for (let j = 0; j < N; j++) { let s = 0; for (let i = -r; i < N; i++) { if (i + r < N) s += t[(i + r) * N + j]; if (i - r - 1 >= 0) s -= t[(i - r - 1) * N + j]; if (i >= 0) mean[i * N + j] = s / (Math.min(N - 1, i + r) - Math.max(0, i - r) + 1); } }
  for (let i = 0, k = 0; i < N; i++) for (let j = 0; j < N; j++, k++) {
    const a = G[Math.max(0, i - 1) * N + j], b = G[Math.min(N - 1, i + 1) * N + j], c = G[i * N + Math.max(0, j - 1)], d = G[i * N + Math.min(N - 1, j + 1)], gx = (b - a) / 64, gz = (d - c) / 64, u = 1 / Math.sqrt(1 + gx * gx + gz * gz), q = k * 4;
    A[q] = 128 - gx * u * 127; A[q + 1] = 128 - gz * u * 127; A[q + 2] = W[k] < -999 ? 255 : clamp(128 + 16 * (H[k] - W[k]), 0, 255); A[q + 3] = 255 * clamp(1 - (mean[k] - G[k]) / 90, .35, 1); B[q] = 255 * wood[k];
    const x = (i - HALF) * CELL + OX, z = (j - HALF) * CELL + OZ, y = G[k]; if (y < 70 && y > 5.5 && u > .992 && W[k] < -999 && x * x + z * z < 6.2e7) { let f = smooth(.47, .55, noise(x / 1300 + 17, z / 1300 + 3)) * (1 - smooth(.05, .3, wood[k])) * smooth(70, 45, y); if (f > 0) { for (const s of STRIPS) { const [p, o] = L.local(s, x, z); if (Math.abs(p) < s.len / 2 + 160 && Math.abs(o) < 150) f = 0; } B[q + 2] = 255 * f; } } B[q + 3] = 255;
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
function hillShade(sun, out) {
  const n = 513, G = L.G, S = out || new Float32Array(n * n), flat = Math.hypot(sun[0], sun[2]) || 1e-6, ux = sun[0] / flat, uz = sun[2] / flat, long = Math.abs(ux) > Math.abs(uz), major = long ? ux : uz, minor = (long ? uz : ux) / Math.abs(major), drop = 64 / Math.abs(major) * sun[1] / flat, dir = major > 0 ? 1 : -1;
  const idx = (a, b) => long ? b * n + a : a * n + b, high = (a, b) => long ? G[(a * 2) * N + b * 2] : G[(b * 2) * N + a * 2];
  for (let q = 0; q < n; q++) { const a = dir > 0 ? n - 1 - q : q, p = a + dir; for (let b = 0; b < n; b++) { if (p < 0 || p >= n) { S[idx(a, b)] = -1e3; continue; } const t = b + minor, i = Math.floor(t), f = t - i, i0 = clamp(i, 0, n - 1), i1 = clamp(i + 1, 0, n - 1), s = S[idx(p, i0)] * (1 - f) + S[idx(p, i1)] * f, h = high(p, i0) * (1 - f) + high(p, i1) * f; S[idx(a, b)] = Math.max(s, h) - drop; } }
  return S;
}
/* ---- clouds: where they are (a pattern that repeats every 28.8 km) and what they are made of (a block of noise) */
const spread = (f, lo, hi) => { const s = Float32Array.from(f).sort(), a = s[Math.floor(s.length * lo)], b = s[Math.floor(s.length * hi)]; return v => clamp((v - a) / (b - a), 0, 1); };
function cloudPlan() {                                          // first number: rank of the place, so that "30 % covered" really covers 30 %; second: how tall
  const n = 256, f = new Float32Array(n * n), g = new Float32Array(n * n); const add = (o, p, amp, seed) => { const r = new Float32Array(p * p); for (let i = 0; i < r.length; i++) r[i] = hash(i + 7.7 * seed, p + seed); for (let i = 0; i < n; i++) { const y = i * p / n, a = y | 0, v = y - a, sv = v * v * (3 - 2 * v), r0 = a * p, r1 = (a + 1) % p * p; for (let j = 0; j < n; j++) { const x = j * p / n, b = x | 0, u = x - b, su = u * u * (3 - 2 * u), b1 = (b + 1) % p; o[i * n + j] += amp * ((r[r0 + b] * (1 - su) + r[r0 + b1] * su) * (1 - sv) + (r[r1 + b] * (1 - su) + r[r1 + b1] * su) * sv); } } };
  add(f, 4, .5, 1); add(f, 9, .7, 2); add(f, 20, .55, 3); add(f, 44, .28, 4); add(g, 12, 1, 5); add(g, 26, .6, 6);
  const heaps = 330; for (let k = 0; k < heaps; k++) { const x = n * hash(k, 901), y = n * hash(k, 902), r = 5 + 11 * hash(k, 903) ** 2, amp = .55 + .5 * hash(k, 904); for (let i = Math.floor(x - r); i <= x + r; i++) for (let j = Math.floor(y - r); j <= y + r; j++) { const e = 1 - ((i - x) ** 2 + (j - y) ** 2) / (r * r); if (e > 0) { const q = (i % n + n) % n * n + (j % n + n) % n; f[q] = Math.max(f[q], f[q] * .6 + amp * e + .35); } } }
  const o = new Uint8Array(n * n * 2), rank = Uint32Array.from(f.keys()).sort((a, b) => f[a] - f[b]); rank.forEach((q, i) => { o[q * 2] = 255 * i / (n * n - 1); }); const h = spread(g, .03, .97); for (let i = 0; i < g.length; i++) o[i * 2 + 1] = 255 * h(g[i]); return o;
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
function tufts(n, R) { const a = new Float32Array(n * 4); for (let i = 0; i < n; i++) { a[i * 4] = 2 * R * hash(i, 31); a[i * 4 + 1] = 2 * R * hash(i, 32); a[i * 4 + 2] = hash(i, 33); a[i * 4 + 3] = hash(i, 34); } return a; }
const BLADES = (() => { const d = []; for (let i = 0; i < 4; i++) { const a = i * 1.7, c = Math.cos(a), s = Math.sin(a), w = .075, l = .30 + .1 * i; d.push(-s * w + c * .05, 0, c * w + s * .05, s * w + c * .05, 0, -c * w + s * .05, c * l, .75 + .08 * i, s * l); } return new Float32Array(d); })();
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
root.X1Scenery = {Shape, houses, things, pine, branch, maps, noisePicture, hillShade, cloudPlan, cloudBlock, tufts, BLADES, simple, propeller, disc, RED};
})(window);
