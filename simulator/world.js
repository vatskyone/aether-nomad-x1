/* Landscape, aircraft and drawing (plain WebGL 2, no library). World: x north, y up, z east, in metres. */
(function (root) {
'use strict';
const D = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const STRIPS = [
  {name: 'Grass field, 600 m', surface: 'short grass', x: 0, z: 0, hdg: 0, len: 600, wide: 30, col: [.47, .53, .28]},
  {name: 'Dirt track, 450 m, bumpy', surface: 'rough dirt track', x: 900, z: 1500, hdg: 60, len: 450, wide: 14, col: [.55, .42, .28]},
  {name: 'Beach, soft sand, 500 m', surface: 'soft sand', x: -200, z: -1130, hdg: 5, len: 500, wide: 40, col: [.86, .77, .56]},
  {name: 'Wet beach, firm sand, 700 m', surface: 'firm sand', x: 1300, z: -1390, hdg: 340, len: 700, wide: 30, col: [.70, .61, .45]},
  {name: 'River gravel, 350 m', surface: 'gravel', x: 2300, z: 300, hdg: 110, len: 350, wide: 18, col: [.62, .61, .58]},
  {name: 'Soft wet meadow, 400 m', surface: 'soft wet ground', x: -1500, z: 900, hdg: 330, len: 400, wide: 30, col: [.31, .35, .19]},
  {name: 'Paved runway, 900 m', surface: 'paved', x: -1900, z: -300, hdg: 90, len: 900, wide: 23, col: [.30, .31, .32]}];
const inStrip = (s, x, z, grow = 0) => { const h = s.hdg * D, dx = x - s.x, dz = z - s.z; return Math.abs(dx * Math.cos(h) + dz * Math.sin(h)) < s.len / 2 + grow && Math.abs(-dx * Math.sin(h) + dz * Math.cos(h)) < s.wide / 2 + grow; };
const LAKE = {x: 500, z: -2150, a: 1500, b: 830}, waterAt = (x, z) => ((x - LAKE.x) / LAKE.a) ** 2 + ((z - LAKE.z) / LAKE.b) ** 2 < 1;
const surfaceAt = (x, z) => { for (const s of STRIPS) if (inStrip(s, x, z)) return s.surface; return 'long grass'; };
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const noise = (x, z) => { const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, s = t => t * t * (3 - 2 * t), a = hash(i, j), b = hash(i + 1, j), c = hash(i, j + 1), d = hash(i + 1, j + 1); return a + (b - a) * s(u) + (c - a) * s(v) + (a - b - c + d) * s(u) * s(v); };
const CELL = 125, HALF = 72, node = (i, j) => { const x = i * CELL, z = j * CELL, r = Math.hypot(x, z), k = clamp((r - 3400) / 3000, 0, 1); return k <= 0 ? 0 : k * k * (3 - 2 * k) * (250 + 1500 * noise(x / 1700 + 9, z / 1700) ** 1.5 + 350 * noise(x / 430, z / 430 + 5)); };
const grid = new Float32Array((2 * HALF + 1) ** 2); for (let i = -HALF; i <= HALF; i++) for (let j = -HALF; j <= HALF; j++) grid[(i + HALF) * (2 * HALF + 1) + j + HALF] = node(i, j);
const G = (i, j) => grid[(clamp(i, -HALF, HALF) + HALF) * (2 * HALF + 1) + clamp(j, -HALF, HALF) + HALF];
function heightAt(x, z) {
  if (x * x + z * z < 3250 ** 2) return 0;
  const i = Math.floor(x / CELL), j = Math.floor(z / CELL), u = x / CELL - i, v = z / CELL - j, a = G(i, j), b = G(i + 1, j), c = G(i, j + 1), d = G(i + 1, j + 1);
  return u + v < 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v);
}
/* ---- shapes: lists of flat triangles */
class Shape {
  constructor() { this.d = []; }
  tri(a, b, c, col) { const u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - a[i]), n = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...n) || 1; for (const p of [a, b, c]) this.d.push(...p, n[0] / l, n[1] / l, n[2] / l, ...col); return this; }
  quad(a, b, c, d, col) { return this.tri(a, b, c, col).tri(a, c, d, col); }
  tube(a, b, r, col, n = 6, r2 = r) {
    const d = b.map((v, i) => v - a[i]), l = Math.hypot(...d) || 1, e = d.map(v => v / l), s = Math.abs(e[1]) < .9 ? [0, 1, 0] : [1, 0, 0];
    let u = [e[1] * s[2] - e[2] * s[1], e[2] * s[0] - e[0] * s[2], e[0] * s[1] - e[1] * s[0]]; const k = Math.hypot(...u); u = u.map(v => v / k); const w = [e[1] * u[2] - e[2] * u[1], e[2] * u[0] - e[0] * u[2], e[0] * u[1] - e[1] * u[0]];
    const at = (p, q, i) => { const t = 2 * Math.PI * i / n; return p.map((v, m) => v + q * (Math.cos(t) * u[m] + Math.sin(t) * w[m])); };
    for (let i = 0; i < n; i++) { this.quad(at(a, r, i), at(b, r2, i), at(b, r2, i + 1), at(a, r, i + 1), col); this.tri(a, at(a, r, i), at(a, r, i + 1), col).tri(b, at(b, r2, i + 1), at(b, r2, i), col); } return this;
  }
}
const WHITE = [.90, .89, .85], COAL = [.13, .14, .15], RED = [.86, .17, .12], GLASS = [.36, .50, .58], METAL = [.62, .64, .66], RUBBER = [.10, .10, .11];
function aircraft(v) {
  const P = (x, y, z) => [v.cg[0] - x, z - v.cg[1], y], slim = v.sv > 2, S = v.side, at = (x, k) => { let i = 1; while (i < S.length - 1 && S[i][0] < x) i++; const a = S[i - 1], b = S[i], t = clamp((x - a[0]) / (b[0] - a[0]), 0, 1); return a[k] + (b[k] - a[k]) * t; };
  const W = slim ? [[.22, .20], [.35, .30], [1.1, .52], [1.5, .58], [3.1, .58], [4.7, .21], [6.95, .06]] : [[.22, .20], [.35, .30], [1.1, .52], [1.5, .58], [3.0, .58], [6.95, .06]];
  const wide = x => { let i = 1; while (i < W.length - 1 && W[i][0] < x) i++; const a = W[i - 1], b = W[i]; return a[1] + (b[1] - a[1]) * clamp((x - a[0]) / (b[0] - a[0]), 0, 1); };
  const body = new Shape(), glass = new Shape(), xs = [...new Set([...S.map(s => s[0]), ...W.map(w => w[0]), 2.5, 2.6])].sort((a, b) => a - b);
  const ring = x => { const lo = at(x, 1), h = at(x, 2) - lo, w = wide(x), cut = x < 1.5 ? .52 : .30, r = [[.55, 0], [1, .16], [1, cut], [1, cut + .03], [1, .58], [.80, 1]]; return r.map(([a, b]) => [a * w, lo + b * h]); };
  for (let i = 1; i < xs.length; i++) {
    const x0 = xs[i - 1], x1 = xs[i], A = ring(x0), B = ring(x1), cols = [COAL, COAL, RED, WHITE, null];
    for (const s of [1, -1]) for (let k = 0; k < 5; k++) { const cab = k === 4 && x0 >= 1.42 && x1 <= 3.61 && !(x0 >= 2.5 && x1 <= 2.6); (cab ? glass : body).quad(P(x0, s * A[k][0], A[k][1]), P(x1, s * B[k][0], B[k][1]), P(x1, s * B[k + 1][0], B[k + 1][1]), P(x0, s * A[k + 1][0], A[k + 1][1]), cab ? GLASS : k === 4 ? (x0 < 1.42 ? COAL : WHITE) : cols[k]); }
    const scr = x0 >= 1.42 && x1 <= 1.96; (scr ? glass : body).quad(P(x0, -A[5][0], A[5][1]), P(x1, -B[5][0], B[5][1]), P(x1, B[5][0], B[5][1]), P(x0, A[5][0], A[5][1]), scr ? GLASS : x0 < 1.42 ? COAL : WHITE);
    body.quad(P(x0, -A[0][0], A[0][1]), P(x1, -B[0][0], B[0][1]), P(x1, B[0][0], B[0][1]), P(x0, A[0][0], A[0][1]), COAL);
  }
  { const r = ring(.22); for (const s of [1, -1]) for (let k = 0; k < 5; k++) body.tri(P(.22, 0, 1.3), P(.22, s * r[k][0], r[k][1]), P(.22, s * r[k + 1][0], r[k + 1][1]), COAL); }
  { const r = ring(1.42); for (const s of [1, -1]) for (let k = 0; k < 5; k++) body.quad(P(1.42, 0, r[k][1]), P(1.42, s * r[k][0], r[k][1]), P(1.42, s * r[k + 1][0], r[k + 1][1]), P(1.42, 0, r[k + 1][1]), [.20, .21, .22]); }   // instrument panel
  const c = v.chord, le = v.wing[0], wz = y => v.wing[1] + Math.abs(y) * .026, foil = [[0, .01], [.06, .075], [.3, .112], [.6, .085], [.72, .063], [.72, -.012], [.3, -.036], [.06, -.03]];
  for (const s of [1, -1]) {
    const ys = [0, 2.0, 2.25, 4.9, 5.15, v.b / 2];
    for (let i = 1; i < ys.length; i++) { const y0 = s * ys[i - 1], y1 = s * ys[i], red = i === 2 || i === 4; for (let k = 0; k < 8; k++) { const a = foil[k], b = foil[(k + 1) % 8], front = k === 0 || k === 7 || k === 1; body.quad(P(le + a[0] * c, y0, wz(y0) + a[1] * c), P(le + a[0] * c, y1, wz(y1) + a[1] * c), P(le + b[0] * c, y1, wz(y1) + b[1] * c), P(le + b[0] * c, y0, wz(y0) + b[1] * c), red && front ? RED : front || i === 5 ? COAL : WHITE); } }
    const y = s * v.b / 2; for (let k = 1; k < 7; k++) body.tri(P(le, y, wz(y)), P(le + foil[k][0] * c, y, wz(y) + foil[k][1] * c), P(le + foil[k + 1][0] * c, y, wz(y) + foil[k + 1][1] * c), COAL);
    body.tube(P(1.9, s * .57, .86), P(le + .18 * c, s * 2.75, wz(2.75) - .03), .035, COAL).tube(P(1.9, s * .57, .86), P(le + .62 * c, s * 2.75, wz(2.75) - .02), .03, COAL);
    const q = [[6.25, 1.62], [6.55, 1.62], [6.95, 1.62], [7.2, 1.62]], half = 1.8;
    for (const [i, cc] of [[0, COAL], [1, WHITE], [2, RED]]) body.quad(P(q[i][0], 0, 1.64), P(q[i][0] + .1, s * half, 1.64), P(q[i + 1][0], s * half, 1.64), P(q[i + 1][0], 0, 1.64), cc);
  }
  const top = slim ? 2.95 : 2.62, f0 = slim ? 5.55 : 5.75; body.quad(P(f0, 0, 1.70), P(6.35, 0, top), P(6.62, 0, top), P(6.45, 0, 1.62), COAL).quad(P(6.45, 0, 1.62), P(6.62, 0, top), P(6.85, 0, top), P(6.85, 0, 1.36), WHITE).quad(P(6.85, 0, 1.36), P(6.85, 0, top), P(7.15, 0, top - .07), P(7.15, 0, 1.42), RED);
  const flap = new Shape(), fl = (y0, y1, col) => { for (const s of [1, -1]) { const a = s * y0, b = s * y1; for (const [z0, z1] of [[.05, -.01], [-.012, -.01]]) flap.quad([0, wz(a) - wz(0) + z0 * c, a], [0, wz(b) - wz(0) + z0 * c, b], [-.28 * c, wz(b) - wz(0) + z1 * c, b], [-.28 * c, wz(a) - wz(0) + z1 * c, a], col); } };
  fl(.62, 3.05, RED); const ail = new Shape(), keep = flap.d; flap.d = []; fl(3.1, v.b / 2 - .1, WHITE); ail.d = flap.d; flap.d = keep;
  const prop = new Shape(), R = v.propD / 2; prop.tube([.20, 0, 0], [-.12, 0, 0], .04, COAL, 10, .16); for (let i = 0; i < 3; i++) { const t = i * 2 * Math.PI / 3, e = [Math.cos(t), Math.sin(t)], g = [-e[1], e[0]], pt = (r, w, x) => [x, r * e[0] + w * g[0], r * e[1] + w * g[1]]; prop.quad(pt(.1, -.05, .05), pt(R * .88, -.05, .01), pt(R * .88, .05, -.01), pt(.1, .08, -.05), COAL).quad(pt(R * .88, -.05, .01), pt(R, -.02, 0), pt(R, .02, 0), pt(R * .88, .05, -.01), RED); }
  const disc = new Shape(); for (let i = 0; i < 28; i++) { const a = i / 14 * Math.PI, b = (i + 1) / 14 * Math.PI; disc.tri([0, 0, 0], [0, R * Math.cos(a), R * Math.sin(a)], [0, R * Math.cos(b), R * Math.sin(b)], [.12, .12, .12]); }
  const wheel = (r, w) => { const t = new Shape(); t.tube([0, 0, -w * .5], [0, 0, w * .5], r * .94, RUBBER, 16).tube([0, 0, -w * .32], [0, 0, w * .32], r, RUBBER, 16).tube([0, 0, -w * .53], [0, 0, w * .53], r * .4, METAL, 8); return t; };
  const legs = (squash, tail) => {
    const t = new Shape(), r = v.tyre[0] / 2;
    [-1, 1].forEach((s, i) => { const hub = P(v.mainX, s * (v.track / 2 - .15), r + squash[i]); t.tube(P(1.15, s * .5, .82), hub, .05, METAL).tube(P(1.75, s * .5, .82), hub, .028, METAL).tube(P(1.52, s * .56, 1.0), [hub[0] + .12, hub[1] + .04, hub[2] - s * .02], .035, RED); });
    const a = 35 * D * (1 - tail), px = 6.10, pz = slim ? 1.40 : 1.42, dx = v.tail[0] - px, dz = v.tail[1] + .13 - pz, hub = [px + dx * Math.cos(a) - dz * Math.sin(a), pz + dx * Math.sin(a) + dz * Math.cos(a)]; t.tube(P(px, 0, pz), P(hub[0], 0, hub[1] + squash[2]), .03, COAL); return {shape: t, hub: P(hub[0], 0, hub[1] + squash[2])};
  };
  return {body, glass, flap, ail, prop, disc, wheel: wheel(v.tyre[0] / 2, v.tyre[1]), tail: wheel(.13, .09), legs, hinge: P(le + .72 * c, 0, wz(0)), propAt: P(...[v.prop[0], 0, v.prop[1]]), eye: P(2.32, -.27, 1.80)};
}
/* ---- landscape, in the olive meadow style of the 3D model's "Try it" */
const ball = (n, squash, rough, col) => {                 // a ball with flat faces, for trees and bushes
  const g = (1 + Math.sqrt(5)) / 2, V = [[-1, g, 0], [1, g, 0], [-1, -g, 0], [1, -g, 0], [0, -1, g], [0, 1, g], [0, -1, -g], [0, 1, -g], [g, 0, -1], [g, 0, 1], [-g, 0, -1], [-g, 0, 1]].map(v => v.map(x => x / Math.hypot(1, g)));
  let F = [[0, 11, 5], [0, 5, 1], [0, 1, 7], [0, 7, 10], [0, 10, 11], [1, 5, 9], [5, 11, 4], [11, 10, 2], [10, 7, 6], [7, 1, 8], [3, 9, 4], [3, 4, 2], [3, 2, 6], [3, 6, 8], [3, 8, 9], [4, 9, 5], [2, 4, 11], [6, 2, 10], [8, 6, 7], [9, 8, 1]].map(f => f.map(i => V[i]));
  const mid = (a, b) => { const m = a.map((x, i) => x + b[i]), l = Math.hypot(...m); return m.map(x => x / l); };
  for (let k = 0; k < n; k++) F = F.flatMap(([a, b, c]) => { const d = mid(a, b), e = mid(b, c), f = mid(c, a); return [[a, d, f], [d, b, e], [f, e, c], [d, e, f]]; });
  const s = new Shape(), q = v => { const r = 1 + rough * (hash(v[0] * 9.1 + 3, v[1] * 7.3 + v[2] * 5.7) - .5); return [v[0] * r, (v[1] * squash + 1 * squash) * r, v[2] * r]; };
  for (const f of F) { const y = (f[0][1] + f[1][1] + f[2][1]) / 3; s.tri(...f.map(q), col.map(c => c * (.88 + .16 * y))); } return s;
};
function land() {
  const t = new Shape(), over = new Shape(), lake = new Shape(), things = new Shape();
  for (let i = -HALF; i < HALF; i++) for (let j = -HALF; j < HALF; j++) {
    const p = (a, b) => [a * CELL, G(a, b), b * CELL], q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)];
    for (const [a, b, c] of [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]) { const h = (a[1] + b[1] + c[1]) / 3, r = hash(a[0], c[2]) * .035, steep = Math.max(a[1], b[1], c[1]) - Math.min(a[1], b[1], c[1]); t.tri(a, b, c, h > 1050 ? [.86, .87, .86] : h > 700 || steep > 125 ? [.47 + r, .46 + r, .42 + r] : h > 1 ? [.40 + r, .45 + r, .24 + r] : [.40 + r * .4, .435 + r * .4, .23]); }
  }
  const N = 72, el = (k, i, y) => { const a = 2 * Math.PI * i / N; return [LAKE.x + (LAKE.a + k) * Math.cos(a), y, LAKE.z + (LAKE.b + k) * Math.sin(a)]; };
  for (let i = 0; i < N; i++) { over.quad(el(0, i, .02), el(70, i, .02), el(70, i + 1, .02), el(0, i + 1, .02), [.74, .68, .50]); lake.tri([LAKE.x, .03, LAKE.z], el(0, i, .03), el(0, i + 1, .03), [.20, .36, .42]); }
  for (const s of STRIPS) {
    const h = s.hdg * D, c = Math.cos(h), k = Math.sin(h), p = (a, b, y = .04) => [s.x + a * c - b * k, y, s.z + a * k + b * c], L = s.len / 2, w = s.wide / 2;
    for (let a = -L; a < L; a += 25) for (let b = 0; b < 3; b++) { const r = (hash(a + s.x, b) - .5) * .03, w0 = -w + b * 2 * w / 3, e = Math.min(L, a + 25); over.quad(p(a, w0), p(e, w0), p(e, w0 + 2 * w / 3), p(a, w0 + 2 * w / 3), s.col.map(v => v + r)); }
    if (s.surface === 'rough dirt track' || s.surface === 'soft wet ground') for (const b of [-1.4, 1.4]) over.quad(p(-L, b - .3, .045), p(L, b - .3, .045), p(L, b + .3, .045), p(-L, b + .3, .045), s.col.map(v => v * .82));
    if (s.surface === 'paved') { for (let a = -L + 40; a < L - 40; a += 40) over.quad(p(a, -.3, .05), p(a + 20, -.3, .05), p(a + 20, .3, .05), p(a, .3, .05), [.93, .93, .90]); for (const e of [-1, 1]) for (let b = -9; b <= 9; b += 3) over.quad(p(e * (L - 8), b - .8, .05), p(e * (L - 28), b - .8, .05), p(e * (L - 28), b + .8, .05), p(e * (L - 8), b + .8, .05), [.93, .93, .90]); }
    for (let a = -L; a <= L; a += 50) for (const b of [-w - 1, w + 1]) things.tube(p(a, b, 0), p(a, b, .6), .28, Math.abs(a) === L ? RED : [.95, .95, .92], 4, .02);
  }
  const clear = (x, z) => waterAt(x, z) || STRIPS.some(s => { const h = s.hdg * D, dx = x - s.x, dz = z - s.z; return Math.abs(-dx * Math.sin(h) + dz * Math.cos(h)) < s.wide / 2 + 16 && Math.abs(dx * Math.cos(h) + dz * Math.sin(h)) < s.len / 2 + 420; });
  const round = [], pine = [];
  for (let i = 0; i < 9500; i++) { const a = hash(i, 1) * 2 * Math.PI, r = 5900 * Math.sqrt(hash(i, 2)), x = r * Math.cos(a), z = r * Math.sin(a), y = heightAt(x, z), wood = noise(x / 420 + 40, z / 420); if (clear(x, z) || y > 720 || (r < 3400 && wood < .53)) continue; const big = 5 + 8 * hash(i, 3), tint = .82 + .32 * hash(i, 4); if (hash(i, 9) < (y > 60 ? .25 : .62)) round.push(x, y - .4, z, big * .42, big * .5, 6.28 * hash(i, 6), tint); else pine.push(x, y - .4, z, big * .30, big * 1.15, 6.28 * hash(i, 6), tint); }
  const tree = ball(1, .92, .10, [.235, .325, .165]), up = new Shape(); for (let i = 0; i < tree.d.length; i += 9) up.d.push(tree.d[i], tree.d[i + 1] * .8 + .42, ...tree.d.slice(i + 2, i + 9)); up.tube([0, 0, 0], [0, .6, 0], .09, [.33, .27, .20], 5);
  const fir = new Shape(); for (const [y0, y1, r] of [[.12, .52, 1], [.36, .76, .78], [.60, 1, .55]]) fir.tube([0, y0, 0], [0, y1, 0], r, [.19, .29, .215], 7, .02); fir.tube([0, 0, 0], [0, .2, 0], .14, [.33, .27, .20], 5);
  return {t, over, lake, things, up, fir, bush: ball(0, .62, .35, [.36, .46, .20]), round, pine};
}
/* ---- small matrix helpers, column by column */
const mul = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
const chain = (...m) => m.reduce(mul), move = (x, y, z) => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]), IDENT = move(0, 0, 0), FLIP = new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, -1, 0, 0, 0, 0, 1]);
const turnZ = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); }, turnX = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); }, turnY = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]); };
const SUN = [-.42, .74, .52], sl = Math.hypot(...SUN), S3 = SUN.map(v => v / sl);

const VERT = `#version 300 es
layout(location=0) in vec3 a;layout(location=1) in vec3 n;layout(location=2) in vec3 c;layout(location=3) in vec3 ip;layout(location=4) in vec4 is;
uniform mat4 V,M,L;uniform vec3 eye,mid;uniform float time,sway;out vec3 vc,vn,vw,vp,vl;
void main(){vec3 p=a*vec3(is.x,is.y,is.x);float k=cos(is.z),s=sin(is.z);p=vec3(k*p.x+s*p.z,p.y,-s*p.x+k*p.z);vec3 m=n/vec3(is.x,is.y,is.x);m=vec3(k*m.x+s*m.z,m.y,-s*m.x+k*m.z);
p.x+=sway*p.y*sin(time*2.3+ip.x*.13+ip.z*.17);vec4 w=M*vec4(p,1.);w.xyz+=ip;vp=w.xyz;vw=w.xyz-eye;vn=mat3(M)*m;vc=c*is.w;vl=(L*vec4(w.xyz-mid,1.)).xyz*.5+.5;gl_Position=V*vec4(vw,1.);}`;
const FRAG = `#version 300 es
precision highp float;precision highp sampler2DShadow;in vec3 vc,vn,vw,vp,vl;out vec4 o;uniform vec3 fog,sun;uniform float dens,alpha,plain,sunny,grain,gloss,water,time,wet,soft;uniform sampler2DShadow shade;
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec3 k=vc;float d=length(vw);vec3 e=vw/d;if(plain>.5){o=vec4(mix(k,fog,1.-exp(-pow(d*dens,1.4))),alpha);return;}
vec3 n=normalize(vn);if(dot(n,e)>0.)n=-n;
if(grain>0.){float near=exp(-d/45.),mid=exp(-d/420.);k*=1.+grain*((ns(vp.xz*.045)-.5)*.16+(ns(vp.xz*.6)-.5)*.20*mid+(ns(vp.xz*vec2(7.,5.))-.5)*.30*near+(ns(vp.xz*31.)-.5)*.22*near*near);k*=1.-.22*wet;}
if(water>.5){float t=time*.5;n=normalize(vec3((ns(vp.xz*.35+t)-.5)*.14+(ns(vp.xz*1.7-t*1.6)-.5)*.16,1.,(ns(vp.zx*.31-t)-.5)*.14+(ns(vp.zx*1.9+t*1.3)-.5)*.16));}
float s=1.;vec3 q=vl;if(all(greaterThan(q.xy,vec2(.002)))&&all(lessThan(q.xy,vec2(.998)))){q.z=min(q.z-.0016,.9999);float r=(.6+soft)/1024.;s=0.;for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)s+=texture(shade,vec3(q.xy+vec2(i,j)*r,q.z));s=mix(1.,s/9.,sunny*.92+.08);}
float lit=max(0.,dot(n,sun));vec3 sky=vec3(.44,.475,.51)+n.y*vec3(.11,.11,.10);vec3 col=k*(sky*(.86+.14*s)+lit*s*sunny*vec3(.56,.53,.46)+(1.-sunny)*.20);
float shine=gloss+wet*grain*.35*smoothstep(.5,.75,ns(vp.xz*.22));if(shine>0.){vec3 r=reflect(e,n);float f=.04+.55*pow(1.-max(0.,dot(-e,n)),4.);col=mix(col,mix(fog*.62,fog*1.04,smoothstep(-.15,.4,r.y)),f*shine);col+=shine*sunny*s*pow(max(0.,dot(r,sun)),water>.5?160.:42.)*(water>.5?1.1:.32);}
o=vec4(mix(col,fog,1.-exp(-pow(d*dens,1.4))),alpha);}`;
const SKYV = `#version 300 es
out vec2 q;void main(){q=vec2((gl_VertexID<<1)&2,gl_VertexID&2)*2.-1.;gl_Position=vec4(q,.99999,1.);}`;
const SKYF = `#version 300 es
precision highp float;in vec2 q;out vec4 o;uniform vec3 r,u,f,fog,sun;uniform vec2 k;uniform float dull,time;
float h(vec2 p){p=fract(p*vec2(.1031,.1030));p+=dot(p,p.yx+33.33);return fract((p.x+p.y)*p.x);}
float ns(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
void main(){vec3 d=normalize(f+q.x*k.x*r+q.y*k.y*u);float y=max(0.,d.y);vec3 c=mix(fog,mix(vec3(.60,.73,.84),fog*.86,dull),pow(smoothstep(0.,.75,y),.7));
if(d.y>.01){vec2 p=d.xz/(d.y+.09)*1.5+time*.004;float n=ns(p)*.5+ns(p*2.1+7.)*.27+ns(p*4.3)*.15+ns(p*9.)*.08;float cover=smoothstep(mix(.52,.22,dull),mix(.78,.62,dull),n)*smoothstep(.01,.16,d.y);c=mix(c,mix(vec3(.97,.97,.965),vec3(.66,.69,.71),dull*n*1.3),cover*.85);}
c+=(1.-dull)*(vec3(1.,.95,.82)*(pow(max(0.,dot(d,sun)),900.)*1.5+pow(max(0.,dot(d,sun)),14.)*.10));o=vec4(c,1.);}`;

class View {
  constructor(canvas) {
    this.cv = canvas; const gl = this.gl = canvas.getContext('webgl2', {antialias: true, powerPreference: 'high-performance'}); if (!gl) throw new Error('no WebGL 2');
    const make = (v, f) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, v], [gl.FRAGMENT_SHADER, f]]) { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); gl.attachShader(p, o); } gl.linkProgram(p); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const k = gl.getActiveUniform(p, i).name; u[k] = gl.getUniformLocation(p, k); } return {p, u}; };
    this.main = make(VERT, FRAG); this.sky = make(SKYV, SKYF); this.u = this.main.u; this.empty = gl.createVertexArray();
    this.map = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.map); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, 1024, 1024, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
    for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE], [gl.TEXTURE_COMPARE_FUNC, gl.LEQUAL]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
    this.fb = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, this.map, 0); gl.drawBuffers([gl.NONE]); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
    gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA); const L = land(); this.w = {}; for (const k of ['t', 'over', 'lake', 'things']) this.w[k] = this.mesh(L[k].d);
    this.trees = [this.many(L.up, new Float32Array(L.round)), this.many(L.fir, new Float32Array(L.pine))]; this.bush = this.many(L.bush, new Float32Array(7)); this.live = this.mesh([]); this.rain = this.mesh([]);
    const sock = new Shape(); for (let i = 0; i < 4; i++) sock.tube([-i * .7, 0, 0], [-(i + 1) * .7, 0, 0], .36 - .06 * i, i % 2 ? [.95, .95, .92] : RED, 8, .30 - .06 * i); this.sock = this.mesh(sock.d); const pole = new Shape(); pole.tube([0, 0, 0], [0, 6, 0], .07, [.9, .9, .88], 5); this.pole = this.mesh(pole.d);
    const box = new Shape(), b = (x0, x1, y0, y1, z0, z1, c) => { const p = (i, j, k) => [i ? x1 : x0, j ? y1 : y0, k ? z1 : z0]; for (const [a, d, e, f] of [[[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0]], [[0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], [[0, 0, 0], [0, 1, 0], [0, 1, 1], [0, 0, 1]], [[1, 0, 0], [1, 1, 0], [1, 1, 1], [1, 0, 1]], [[0, 1, 0], [1, 1, 0], [1, 1, 1], [0, 1, 1]], [[0, 0, 0], [1, 0, 0], [1, 0, 1], [0, 0, 1]]]) box.quad(p(...a), p(...d), p(...e), p(...f), c); }; b(0, .16, -.30, 0, -.48, .48, [.17, .18, .19]); this.dash = this.mesh(box.d);
    this.rot = 0; this.roll = 0; this.time = 0; this.dust = []; this.at = [1e9, 0];
  }
  mesh(d, index = null, colour = null) {                    // d: place, face direction, colour; or without colour
    const gl = this.gl, v = gl.createVertexArray(), b = gl.createBuffer(), k = colour ? 24 : 36; gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d instanceof Float32Array ? d : new Float32Array(d), gl.STATIC_DRAW);
    for (let i = 0; i < (colour ? 2 : 3); i++) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, k, 12 * i); } if (index) { gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, index, gl.STATIC_DRAW); } gl.bindVertexArray(null);
    return {v, b, n: index ? index.length : d.length / 9, index: !!index, colour};
  }
  many(shape, list) { const gl = this.gl, m = this.mesh(shape.d); m.ib = gl.createBuffer(); gl.bindVertexArray(m.v); gl.bindBuffer(gl.ARRAY_BUFFER, m.ib); gl.bufferData(gl.ARRAY_BUFFER, list, gl.DYNAMIC_DRAW); for (const [i, n, o] of [[3, 3, 0], [4, 4, 12]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 28, o); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null); m.count = list.length / 7; return m; }
  setAircraft(v) {
    this.v = v; const tall = v.name === 'B3-X' && root.X1ModelX, plus = !tall && v.name === 'B3 Plus' && root.X1Model && root.X1ModelPlus, real = tall || (plus ? {...root.X1Model, ...plus} : v.name.startsWith('B3') && root.X1Model); this.x = !!tall; this.A = aircraft(v); this.real = real;
    if (real) { this.A.eye = [v.cg[0] - 2.26, 1.80 - v.cg[1], -.27]; const have = this.models = this.models || {}, name = tall ? 'x' : plus ? 'plus' : 'b3'; if (have[name]) this.parts3 = have[name]; else { this.parts3 = have[name] = {}; const un = (s, T) => new T(Uint8Array.from(atob(s), c => c.charCodeAt(0)).buffer); for (const [k, q] of Object.entries(real)) { const p = un(q.p, Int16Array), n = un(q.n, Int8Array), d = new Float32Array(p.length * 2); for (let i = 0; i < p.length / 3; i++) { d[6 * i] = -p[3 * i] / 4000; d[6 * i + 1] = p[3 * i + 2] / 4000; d[6 * i + 2] = p[3 * i + 1] / 4000; d[6 * i + 3] = -n[3 * i] / 127; d[6 * i + 4] = n[3 * i + 2] / 127; d[6 * i + 5] = n[3 * i + 1] / 127; } const c = [0, 2, 4].map(i => (parseInt(q.colour.substr(i, 2), 16) / 255) ** 1.12); this.parts3[k] = Object.assign(this.mesh(d, un(q.i, Uint16Array), c), {group: q.group, sides: q.sides, zero: q.zero.map(e => e / 1000)}); } } }
    else { this.parts = {}; for (const k of ['body', 'glass', 'flap', 'ail', 'prop', 'wheel', 'tail']) this.parts[k] = this.mesh(this.A[k].d); }
    this.disc = this.mesh(this.A.disc.d);
  }
  draw(m, M, alpha = 1) { const gl = this.gl; if (!m.n) return; gl.bindVertexArray(m.v); if (m.colour) gl.vertexAttrib3f(2, ...m.colour); gl.uniformMatrix4fv(this.u.M, false, M); gl.uniform1f(this.u.alpha, alpha); if (m.count) gl.drawArraysInstanced(gl.TRIANGLES, 0, m.n, m.count); else if (m.index) gl.drawElements(gl.TRIANGLES, m.n, gl.UNSIGNED_SHORT, 0); else gl.drawArrays(gl.TRIANGLES, 0, m.n); }
  refill(m, d) { const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, m.b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.DYNAMIC_DRAW); m.n = d.length / 9; }
  pose(p, B, inside) {                                       // every part of the aircraft and where it is now: [mesh, matrix, kind]
    const out = [], cg = p.a.cg, at = (x, y, z) => move(cg[0] - x, z - cg[1], y), fl = p.flap * D, mv = p.moved, spin = this.rot, on = p.contact;
    if (!this.real) {
      const A = this.A, T = this.parts, legs = A.legs(p.compress, p.tail); this.refill(this.live, legs.shape.d); const H = mul(B, move(...A.hinge));
      out.push([T.body, B], [this.live, B], [T.flap, mul(H, turnZ(fl))], [T.ail, mul(H, turnZ(fl * .35))], [T.tail, mul(B, move(...legs.hub))]); [-1, 1].forEach((q, i) => out.push([T.wheel, chain(B, move(cg[0] - p.a.mainX, p.a.tyre[0] / 2 + p.compress[i] - cg[1], q * p.a.track / 2), turnZ(-this.roll))]));
      if (!inside) out.push([T.glass, B, 'glass']); out.push([T.prop, chain(B, move(...A.propAt), turnX(spin)), 'prop']); return out;
    }
    const lift = c => { let a = 0; for (let i = 0; i < 6; i++) a += (c - .53 * Math.sin(a) - .35 * (1 - Math.cos(a))) / (.53 * Math.cos(a) + .35 * Math.sin(a)); return a; }, tailUp = (1 - p.tail) * 26 * D + (p.tail > .9 ? p.compress[2] * 1.4 : 0);
    const X = this.x, wingAt = X ? at(0, 0, 2.25) : mul(at(0, 0, 2.17), turnX(-1.5 * D));
    const swing = c => { let a = 0; for (let i = 0; i < 6; i++) a += (c - .65 * Math.sin(a) - .365 * (1 - Math.cos(a))) / (.65 * Math.cos(a) + .365 * Math.sin(a)); return a; };   // B3-X: legs swing sideways
    const legX = X ? chain(B, at(6.45, 0, 1.352), move(0, p.tail > .5 ? p.compress[2] : 0, 0), turnZ((1 - p.tail) * 100 * D)) : null;
    for (const m of Object.values(this.parts3)) {
      const g = m.group; if (inside && (g === 'glass' || g === 'people')) continue;
      for (let i = 0; i < m.sides; i++) {
        const side = m.sides === 2 ? (i ? FLIP : IDENT) : IDENT, base = mul(B, side), Z = at(...m.zero), wing = wingAt, roll = (i ? -1 : 1) * mv.roll, c = p.compress[i ? 0 : 1]; let M;
        if (g === 'wing') M = mul(base, wing);
        else if (g === 'flap') M = chain(base, wing, move(-m.zero[0], m.zero[2] - 2.17, 0), turnZ(fl));
        else if (g === 'aileron') M = chain(base, wing, move(-m.zero[0], m.zero[2] - 2.17, 0), turnZ(fl * .3 - roll * 18 * D));
        else if (g === 'elevator') M = chain(base, Z, turnZ(-mv.stick * 22 * D));
        else if (g === 'rudder') M = chain(base, Z, turnY(mv.rudder * 24 * D));
        else if (X && g === 'arm') M = chain(base, Z, turnX(-swing(c)));
        else if (X && (g === 'damper' || g === 'rod')) { const a = swing(c), o = .436 * Math.cos(a) + .343 * Math.sin(a), y = .436 * Math.sin(a) - .343 * Math.cos(a), tilt = turnX(Math.atan2(.232, .583) - Math.atan2(o - .204, .24 - y)); M = g === 'damper' ? chain(base, Z, tilt) : chain(base, Z, move(0, y + .343, o - .436), tilt); }
        else if (X && g === 'wheel') { for (const s of [-1, 1]) { const a = swing(p.compress[s < 0 ? 0 : 1]); out.push([m, chain(B, at(1.68, s * (.40 + .65 * Math.cos(a) + .365 * Math.sin(a)), .735), move(0, .65 * Math.sin(a) - .365 * Math.cos(a), 0), turnX(-s * a), turnZ(-this.roll))]); } continue; }
        else if (X && g === 'tail_leg') M = legX;
        else if (X && g === 'tail_wheel') M = chain(legX, move(0, -.4796, 0), turnZ(-this.roll * 3.1));
        else if (g === 'tail_brace') { if (p.tail < .98) continue; M = mul(base, Z); }
        else if (g === 'arm') M = chain(base, Z, turnZ(-lift(c)));
        else if (g === 'damper' || g === 'rod') { const a = -lift(c), ex = -.318, ey = -.135, x = Math.cos(a) * ex - Math.sin(a) * ey - ex, y = Math.sin(a) * ex + Math.cos(a) * ey - ey, tilt = Math.atan2(-.018 + x, .425 - y) - Math.atan2(-.018, .425); M = g === 'damper' ? chain(base, Z, turnZ(tilt)) : chain(base, Z, move(x, y, 0), turnZ(tilt)); }
        else if (g === 'wheel') { for (const s of [-1, 1]) { const a = -lift(p.compress[s < 0 ? 0 : 1]), x = Math.cos(a) * -.53 + Math.sin(a) * .35, y = Math.sin(a) * -.53 - Math.cos(a) * .35; out.push([m, chain(B, at(1.15, s * 1.05, .72), move(x, y, 0), turnZ(-this.roll))]); } continue; }
        else if (g === 'tail_leg') M = chain(base, Z, turnZ(-tailUp));
        else if (g === 'tail_wheel') M = chain(base, at(5.88, 0, 1.478), turnZ(-tailUp), move(-.57, -.278, 0), turnZ(-this.roll * 2.85));
        else if (g === 'cover') M = chain(base, Z, turnX(-90 * D * clamp(p.tail * 1.6, 0, 1)));
        else if (g === 'propeller') M = chain(base, at(.18, 0, 1.33), turnX(spin));
        else M = mul(base, Z);
        out.push([m, M, g === 'glass' ? 'glass' : g === 'propeller' ? 'prop' : '']);
      }
    }
    if (inside) out.push([this.dash, chain(B, at(1.62, 0, 1.60))]);
    return out;
  }
  frame(p, cam, w, dt) {
    const gl = this.gl, u = this.u, dpr = Math.min(2, devicePixelRatio || 1), W = Math.round(this.cv.clientWidth * dpr), H = Math.round(this.cv.clientHeight * dpr); if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; }
    this.time += dt; this.rot += p.turns / 60 * 6.283 * dt * .31; if (p.contact & 3) this.roll += (p.v[0] * p.R[0][0] + p.v[2] * p.R[0][2]) * dt / (p.a.tyre[0] / 2);
    const dull = clamp((13 - w.vis) / 10, w.wet ? .55 : 0, 1), fog = [.90, .915, .92].map((c, i) => c + ([.66, .69, .71][i] - c) * dull), dens = 1.75 / (w.vis * 1000), sunny = 1 - .88 * dull;
    const f = cam.to.map((v, i) => v - cam.eye[i]), l = Math.hypot(...f), F = f.map(v => v / l), U = cam.up; let R = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]]; const r = Math.hypot(...R); R = R.map(v => v / r); const Q = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]];
    const look = new Float32Array([R[0], Q[0], -F[0], 0, R[1], Q[1], -F[1], 0, R[2], Q[2], -F[2], 0, 0, 0, 0, 1]), far = 16000, near = cam.inside ? .12 : .4, e = 1 / Math.tan((cam.fov || 55) * D / 2 * (W < H ? 1.25 : 1)), proj = new Float32Array([e * H / W, 0, 0, 0, 0, e, 0, 0, 0, 0, -(far + near) / (far - near), -1, 0, 0, -2 * far * near / (far - near), 0]);
    const B = new Float32Array([...p.R[0], 0, ...p.R[1], 0, ...p.R[2], 0, ...p.x, 1]), parts = this.pose(p, B, cam.inside);
    // the aircraft as the sun sees it, for the shadows
    const a1 = [S3[2], 0, -S3[0]], n1 = Math.hypot(...a1), A1 = a1.map(v => v / n1), A2 = [S3[1] * A1[2] - S3[2] * A1[1], S3[2] * A1[0] - S3[0] * A1[2], S3[0] * A1[1] - S3[1] * A1[0]], z = 1 / 7.6, LM = new Float32Array([A1[0] * z, A2[0] * z, -S3[0] * z, 0, A1[1] * z, A2[1] * z, -S3[1] * z, 0, A1[2] * z, A2[2] * z, -S3[2] * z, 0, 0, 0, 0, 1]);
    gl.useProgram(this.main.p); gl.vertexAttrib3f(3, 0, 0, 0); gl.vertexAttrib4f(4, 1, 1, 0, 1); gl.uniform1i(u.shade, 0); gl.uniform1f(u.sway, 0); gl.uniform1f(u.time, this.time); gl.uniform3fv(u.mid, p.x); gl.uniformMatrix4fv(u.L, false, LM); gl.enable(gl.DEPTH_TEST); gl.depthMask(true); gl.disable(gl.BLEND);
    gl.bindTexture(gl.TEXTURE_2D, null); gl.bindFramebuffer(gl.FRAMEBUFFER, this.fb); gl.viewport(0, 0, 1024, 1024); gl.clear(gl.DEPTH_BUFFER_BIT); gl.uniform3fv(u.eye, p.x); gl.uniformMatrix4fv(u.V, false, LM); gl.uniform1f(u.plain, 1);
    for (const [m, M, kind] of parts) if (kind !== 'glass' && !(kind === 'prop' && p.turns > 900)) this.draw(m, M);
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.clear(gl.DEPTH_BUFFER_BIT | gl.COLOR_BUFFER_BIT); gl.bindTexture(gl.TEXTURE_2D, this.map);
    gl.useProgram(this.sky.p); const k = this.sky.u; gl.uniform3fv(k.r, R); gl.uniform3fv(k.u, Q); gl.uniform3fv(k.f, F); gl.uniform3fv(k.fog, fog); gl.uniform3fv(k.sun, S3); gl.uniform2f(k.k, W / H / e, 1 / e); gl.uniform1f(k.dull, dull); gl.uniform1f(k.time, this.time); gl.bindVertexArray(this.empty); gl.depthMask(false); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.depthMask(true);
    gl.useProgram(this.main.p); const set = (o) => { for (const [q, v] of Object.entries(o)) gl.uniform1f(u[q], v); };
    gl.uniformMatrix4fv(u.V, false, mul(proj, look)); gl.uniform3fv(u.eye, cam.eye); gl.uniform3fv(u.fog, fog); gl.uniform3fv(u.sun, S3); set({dens, plain: 0, sunny, grain: 1, gloss: 0, water: 0, wet: w.wet ? 1 : 0, soft: clamp(p.agl / 25, 0, 5)});
    this.draw(this.w.t, IDENT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-3, -3); gl.depthMask(false); this.draw(this.w.over, IDENT); set({grain: 0, gloss: 1, water: 1}); this.draw(this.w.lake, IDENT); set({gloss: 0, water: 0}); gl.depthMask(true); gl.disable(gl.POLYGON_OFFSET_FILL);
    this.draw(this.w.things, IDENT); const wk = clamp(Math.hypot(p.wind[0], p.wind[2]) / 12, 0, 1); set({sway: .006 + .035 * wk}); for (const t of this.trees) this.draw(t, IDENT);
    const cell = 24, ci = Math.round(cam.eye[0] / cell), cj = Math.round(cam.eye[2] / cell); if (ci !== this.at[0] || cj !== this.at[1]) { this.at = [ci, cj]; const o = []; for (let i = ci - 10; i <= ci + 10; i++) for (let j = cj - 10; j <= cj + 10; j++) for (let q = 0; q < 11; q++) { const x = (i + hash(i * 7 + q, j)) * cell, y = (j + hash(i, j * 7 + q)) * cell; if (x * x + y * y > 3200 ** 2 || waterAt(x, y) || noise(x / 60, y / 60) < .30 || STRIPS.some(s => inStrip(s, x, y, 2.5))) continue; const g = .18 + .55 * hash(x, y) ** 2; o.push(x, -.05, y, g, g * (.6 + .5 * hash(y, x)), 6 * hash(q, x), .82 + .36 * hash(y, q)); } gl.bindBuffer(gl.ARRAY_BUFFER, this.bush.ib); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(o), gl.DYNAMIC_DRAW); this.bush.count = o.length / 7; } this.draw(this.bush, IDENT); set({sway: 0});
    const s = w.strip, h = s.hdg * D, sx = s.x - Math.sin(h) * (s.wide / 2 + 14) - Math.cos(h) * s.len * .35, sz = s.z + Math.cos(h) * (s.wide / 2 + 14) - Math.sin(h) * s.len * .35, to = Math.atan2(p.wind[2], p.wind[0]) + Math.PI;
    this.draw(this.pole, move(sx, 0, sz)); this.draw(this.sock, chain(move(sx, 6, sz), turnY(-to), turnZ((1 - clamp(Math.hypot(p.wind[0], p.wind[2]) / 7, .08, 1)) * 1.35 + .05 * Math.sin(this.time * 7))));
    set({gloss: .8}); for (const [m, M, kind] of parts) if (!kind) this.draw(m, M); const fast = p.turns > 900;
    if (!fast) for (const [m, M, kind] of parts) if (kind === 'prop') this.draw(m, M);
    gl.enable(gl.BLEND); set({gloss: 1}); gl.depthMask(false); for (const [m, M, kind] of parts) if (kind === 'glass') this.draw(m, M, .55);
    if (fast) { for (const [m, M, kind] of parts) if (kind === 'prop') this.draw(m, M, .30); this.draw(this.disc, mul(B, move(...this.A.propAt)), .12); }
    // dust, sand or spray behind the wheels
    const rough = {'soft sand': [.80, .72, .53, 1], 'firm sand': [.72, .65, .49, .4], 'rough dirt track': [.60, .50, .37, 1], 'gravel': [.62, .60, .56, .6]}[p.surface], splash = w.wet || p.surface === 'soft wet ground', gs = Math.hypot(p.v[0], p.v[2]); if ((p.contact & 3) && gs > 5 && dt > 0 && (rough || splash) && this.dust.length < 90) for (const q of [-1, 1]) if (Math.random() < gs / 28 * (splash ? .8 : rough[3])) { const o = p.toWorld([0, 0, q]); this.dust.push({x: p.x[0] + o[0], y: .1, z: p.x[2] + o[2], vx: p.v[0] * .25 + (Math.random() - .5), vy: splash ? 2.2 : .9, vz: p.v[2] * .25 + (Math.random() - .5), t: 0, c: splash ? [.80, .84, .86] : rough, life: splash ? .5 : 1.8}); }
    this.dust = this.dust.filter(q => (q.t += dt) < q.life); if (this.dust.length) { set({plain: 1}); for (const q of this.dust) { q.x += (q.vx + p.wind[0] * .5) * dt; q.y += q.vy * dt; q.z += (q.vz + p.wind[2] * .5) * dt; q.vy -= (splash ? 7 : .5) * dt; q.vx *= 1 - dt; q.vz *= 1 - dt; const g = (splash ? .10 : .25) + q.t * (splash ? .5 : .9), d = [], c = [q.x, Math.max(.05, q.y), q.z]; for (let i = 0; i < 8; i++) for (const a of [null, i, i + 1]) { const t = a === null ? 0 : a / 4 * Math.PI, m = a === null ? 0 : g; d.push(...c.map((v, j) => v + m * (Math.cos(t) * R[j] + Math.sin(t) * Q[j])), 0, 1, 0, ...q.c.slice(0, 3)); } this.refill(this.live, d); this.draw(this.live, IDENT, .28 * (1 - q.t / q.life)); } }
    if (w.wet) { const d = [], v = p.v.map((e, i) => cam.near ? e : 0), wx = p.wind[0], wz = p.wind[2]; for (let i = 0; i < 520; i++) { const q = [0, 1, 2].map(m => { const o = hash(i, m) * 26 + [wx, -9, wz][m] * this.time - cam.eye[m]; return ((o % 26) + 26) % 26 - 13 + cam.eye[m]; }), t = .045; d.push(...q, 0, 1, 0, .80, .83, .86, q[0] - (wx - v[0]) * t, q[1] + (9 + v[1]) * t, q[2] - (wz - v[2]) * t, 0, 1, 0, .80, .83, .86); } this.refill(this.rain, d); set({plain: 1}); gl.bindVertexArray(this.rain.v); gl.uniformMatrix4fv(u.M, false, IDENT); gl.uniform1f(u.alpha, .42); gl.drawArrays(gl.LINES, 0, 1040); }
    gl.depthMask(true); gl.disable(gl.BLEND); gl.bindVertexArray(null);
  }
}
root.X1World = {STRIPS, surfaceAt, heightAt, waterAt, View, D};
})(window);
