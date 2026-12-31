/* What only Moab has: houses and larger buildings from open maps, roads painted into pictures around the camera, bridges, power lines and the well-known rock arches. World: x north, y up, z east, in metres. */
(function (root) {
'use strict';
const L = root.X1Land, S = root.X1Scenery, {Shape} = S, {heightAt, hash, mix, clamp, smooth, OX, OZ} = L, LOT = 1024, LIT = 1;
/* a program for the graphics chip, set to the place: how fine its heights are, how much made-up relief its rock has, desert or forest */
const tuned = text => { const m = L.map; if (!m.desert) return text; const i = text.indexOf('\n') + 1; return text.slice(0, i) + `#define DESERT 1\n#define HALF_ ${L.HALF}\n#define CELL_ ${m.cell.toFixed(1)}\n#define CRAG_ ${m.crag}\n` + text.slice(i); };
/* ---- buildings. The outline, place and size are real, most heights too; walls, doors and windows are made up */
const WALLS = [[.80, .72, .60], [.72, .60, .47], [.86, .82, .74], [.62, .44, .33], [.58, .52, .45], [.74, .50, .37], [.66, .66, .62], [.52, .44, .36]], GLASS = [.17, .21, .24];
function house(s, h) {
  const c = Math.cos(h.turn), k = Math.sin(h.turn), r = i => hash(h.seed * 3.7 + i, 11.3), l = h.l / 2, w = h.w / 2, H = h.h, top = h.top, low = -3, wall = WALLS[Math.floor(8 * r(1))], small = l * w < 10, roof = h.tone; s.at = p => [h.x + p[0] * c - p[2] * k, h.y + p[1], h.z + p[0] * k + p[2] * c];
  for (const [p, q] of [[[-l, -w], [l, -w]], [[l, w], [-l, w]], [[-l, w], [-l, -w]], [[l, -w], [l, w]]]) s.quad([p[0], low, p[1]], [q[0], low, q[1]], [q[0], H, q[1]], [p[0], H, p[1]], wall);
  if (r(2) < .16) { h.top = H + .3; s.quad([-l, H - .2, -w], [l, H - .2, -w], [l, H - .2, w], [-l, H - .2, w], roof); }          // a flat roof, as many here have
  else { for (const e of [-1, 1]) s.tri([e * l, H, -w], [e * l, top, 0], [e * l, H, w], wall); const o = small ? .15 : .5, y = H - o * (top - H) / w, a = l + o; for (const e of [-1, 1]) { s.quad([-a, y, e * (w + o)], [a, y, e * (w + o)], [a, top, 0], [-a, top, 0], roof); s.quad([-a, y - .15, e * (w + o)], [a, y - .15, e * (w + o)], [a, y, e * (w + o)], [-a, y, e * (w + o)], [.80, .77, .70]); } }
  if (small) return; const hole = (x, e, a, y0, y1, col) => s.quad([x - a, y0, e * (w + .04)], [x + a, y0, e * (w + .04)], [x + a, y1, e * (w + .04)], [x - a, y1, e * (w + .04)], col, col === GLASS ? LIT : 0);
  for (const e of [-1, 1]) { const n = Math.max(1, Math.min(4, Math.round(l / 2.3))); for (let i = 0; i < n; i++) { const x = -l + (i + .5) * 2 * l / n; if (e < 0 && i === n >> 1) hole(x, e, .5, .1, 2.05, [.34, .22, .16]); else hole(x, e, .65, 1, Math.min(H - .3, 2.1), GLASS); } }
}
function block(s, h) {
  s.at = null; const r = h.ring, n = r.length / 2, y = h.y, top = y + h.h, wall = WALLS[Math.floor(8 * hash(h.seed, 5.1))], floors = Math.max(1, Math.round(h.h / 3.6)), p = i => [r[2 * (i % n)], r[2 * (i % n) + 1]];
  for (let i = 0; i < n; i++) { const [a, b] = p(i), [c, d] = p(i + 1), l = Math.hypot(c - a, d - b), nx = -(d - b) / l * .05, nz = (c - a) / l * .05; s.quad([a, y - 4, b], [c, y - 4, d], [c, top + .5, d], [a, top + .5, b], wall); if (l < 5) continue;
    for (const e of [-1, 1]) for (let f = 0; f < floors; f++) { const y0 = y + f * h.h / floors + .9, y1 = y0 + 1.35, m = Math.min(12, Math.floor(l / 4)); for (let k = 0; k < m; k++) { const t0 = (k + .22) / m, t1 = (k + .78) / m, q = (t, v) => [a + (c - a) * t + e * nx, v, b + (d - b) * t + e * nz]; s.quad(q(t0, y0), q(t1, y0), q(t1, y1), q(t0, y1), GLASS, LIT); } } }
  for (let i = 0; i < h.tri.length; i += 3) s.tri(...[0, 1, 2].map(k => { const [a, b] = p(h.tri[i + k]); return [a, top, b]; }), h.tone);
}
/* in squares of about 1 km, so that far ones can be left out */
function lots() {
  const at = new Map(); for (const h of L.HOUSES) { const k = Math.floor(h.x / LOT) * 65536 + Math.floor(h.z / LOT); if (!at.has(k)) at.set(k, []); at.get(k).push(h); }
  return [...at.values()].map(list => { const s = new Shape(); let lo = 1e9, hi = -1e9, x0 = 1e9, x1 = -1e9, z0 = 1e9, z1 = -1e9; for (const h of list) { h.kind === 9 ? house(s, h) : block(s, h); lo = Math.min(lo, h.y); hi = Math.max(hi, h.y + h.h + 4); x0 = Math.min(x0, h.x); x1 = Math.max(x1, h.x); z0 = Math.min(z0, h.z); z1 = Math.max(z1, h.z); } return {d: s.d, x: (x0 + x1) / 2, y: (lo + hi) / 2, z: (z0 + z1) / 2, r: Math.hypot(x1 - x0, z1 - z0, hi - lo) / 2 + 40}; });
}
/* ---- bridges, power lines and arches */
const STEEL = [.40, .41, .42], CONCRETE = [.70, .65, .58], WOOD = [.33, .25, .19];
function bridge(s, b) {
  const deck = b.rail ? [.42, .38, .35] : b.w > 3 ? [.36, .36, .36] : [.56, .50, .44], side = b.w > 3 ? CONCRETE : [.45, .30, .22]; let run = 0, next = b.long > 90 ? 32 : b.long / 2;
  for (let i = 1; i < b.points.length; i++) { const u = b.points[i - 1], v = b.points[i], l = Math.hypot(v[0] - u[0], v[2] - u[2]); if (l < .1) continue; const nx = -(v[2] - u[2]) / l, nz = (v[0] - u[0]) / l, at = (p, o, y) => [p[0] + nx * o, p[1] + y, p[2] + nz * o], W = b.w, T = b.w > 3 ? 1.6 : 1.1;
    s.quad(at(u, -W, 0), at(v, -W, 0), at(v, W, 0), at(u, W, 0), deck); s.quad(at(u, -W, -T), at(v, -W, -T), at(v, W, -T), at(u, W, -T), side.map(c => c * .8)); if (b.w > 4.5 && !b.rail) s.quad(at(u, -.2, .03), at(v, -.2, .03), at(v, .2, .03), at(u, .2, .03), [.76, .60, .16]);
    for (const e of [-1, 1]) { s.quad(at(u, e * W, -T), at(v, e * W, -T), at(v, e * W, .25), at(u, e * W, .25), side); for (const [y, t] of [[.95, .12], [.55, .08]]) s.quad(at(u, e * W, y), at(v, e * W, y), at(v, e * W, y + t), at(u, e * W, y + t), side.map(c => c * .9)); for (let d = 1; d < l; d += 3) { const p = [mix(u[0], v[0], d / l), mix(u[1], v[1], d / l), mix(u[2], v[2], d / l)]; s.quad(at(p, e * W - .07, 0), at(p, e * W + .07, 0), at(p, e * W + .07, 1), at(p, e * W - .07, 1), side); } }
    while (next < run + l) { const t = (next - run) / l, p = [mix(u[0], v[0], t), mix(u[1], v[1], t) - T, mix(u[2], v[2], t)], g = heightAt(p[0], p[2]) - 5; if (p[1] - g > 6) for (const o of b.w > 3 ? [-W * .55, W * .55] : [0]) s.tube([p[0] + nx * o, g, p[2] + nz * o], [p[0] + nx * o, p[1], p[2] + nz * o], b.w > 3 ? .9 : .5, CONCRETE.map(c => c * .92), 8); next += 32; } run += l; }
}
function power(s, line) {
  const big = line.volt > 200, high = big ? 34 : line.volt > 100 ? 21 : 15, arm = big ? 9.5 : line.volt > 100 ? 4.8 : 1.6, spots = []; line.points.forEach((p, i) => { if (!i) return spots.push(p); const u = line.points[i - 1], l = Math.hypot(p[0] - u[0], p[2] - u[2]), n = Math.ceil(l / (big ? 420 : 260)); for (let k = 1; k <= n; k++) { const x = mix(u[0], p[0], k / n), z = mix(u[2], p[2], k / n); spots.push([x, heightAt(x, z), z]); } });
  let last = null; spots.forEach((p, i) => { const q = spots[Math.min(i + 1, spots.length - 1)], o = spots[Math.max(i - 1, 0)], a = Math.atan2(q[2] - o[2], q[0] - o[0]), nx = -Math.sin(a), nz = Math.cos(a), at = (b, y) => [p[0] + nx * b, p[1] + y, p[2] + nz * b];
    if (big) { for (const [b, c] of [[-4, -4], [4, -4], [4, 4], [-4, 4]]) s.tube([p[0] + nx * b + Math.cos(a) * c, p[1] - 1, p[2] + nz * b + Math.sin(a) * c], at(0, high + 3), .16, STEEL, 3, .1); for (let y = 6; y < high; y += 7) { const t = 4 * (1 - y / (high + 3)); s.box(p[0] - t, p[0] + t, p[1] + y, p[1] + y + .18, p[2] - t, p[2] + t, STEEL); } } else if (arm > 3) for (const b of [-arm / 2, arm / 2]) s.tube(at(b, -1), at(b, high + .8), .24, WOOD, 5, .17); else s.tube(at(0, -1), at(0, high + .6), .2, WOOD, 5, .14);
    s.tube(at(-arm, high), at(arm, high), big ? .25 : .12, big ? STEEL : WOOD, 4); const ends = [-arm, 0, arm].map(b => at(b, high - (big ? 3 : 1))); for (const e of ends) s.tube(e, [e[0], p[1] + high, e[2]], .07, [.45, .42, .40], 3);
    if (last) ends.forEach((e, k) => { const f = last[k], n = 8, l = Math.hypot(e[0] - f[0], e[2] - f[2]), sag = l * l / 9000 + 1, pt = t => [mix(f[0], e[0], t), mix(f[1], e[1], t) - 4 * sag * t * (1 - t), mix(f[2], e[2], t)]; for (let j = 0; j < n; j++) { const u = pt(j / n), v = pt((j + 1) / n); s.quad(u, v, [v[0], v[1] + .05, v[2]], [u[0], u[1] + .05, u[2]], [.20, .20, .21]); s.quad(u, v, [v[0] + nx * .05, v[1], v[2] + nz * .05], [u[0] + nx * .05, u[1], u[2] + nz * .05], [.20, .20, .21]); } }); last = ends; });
}
// red sandstone, in layers
const stone = (y, i) => { const b = .5 + .5 * Math.sin(y * .9 + 2 * Math.sin(y * .23)), q = .92 + .16 * hash(i, 7.7); return [(.74 + .08 * b) * q, (.47 + .09 * b) * q, (.33 + .08 * b) * q]; };
/* a band of rock from one foot over the top to the other. path(t): middle, thick(t): half width across and half height */
function band(s, path, thick, seed, solid = true) {
  const N = 44, M = 18, P = [], p0 = path(0), p1 = path(1), fl = Math.hypot(p1[0] - p0[0], p1[2] - p0[2]), across = fl > 1 ? [-(p1[2] - p0[2]) / fl, 0, (p1[0] - p0[0]) / fl] : [1, 0, 0], lump = (i, j) => 1 + .10 * (hash(i * 1.7 + seed, (j % M) * 2.3 + seed) - .5) + .10 * Math.sin(i * .55 + seed) * Math.cos(j / M * 6.283 + seed) + .07 * Math.sin(i * 1.3 + 2 * seed) * Math.sin(j / M * 12.566); for (let i = 0; i <= N; i++) { const t = i / N, c = path(t), a = path(Math.max(0, t - .02)), b = path(Math.min(1, t + .02)), d = b.map((v, k) => v - a[k]), l = Math.hypot(...d), T = d.map(v => v / l), side = across, up = [T[1] * side[2] - T[2] * side[1], T[2] * side[0] - T[0] * side[2], T[0] * side[1] - T[1] * side[0]], [w, h] = thick(t); P.push(Array.from({length: M}, (_, j) => { const q = j / M * 2 * Math.PI, m = lump(i, j), u = Math.sign(Math.cos(q)) * Math.abs(Math.cos(q)) ** .75 * w * m, v = Math.sign(Math.sin(q)) * Math.abs(Math.sin(q)) ** .75 * h * m; return c.map((e, k) => e + side[k] * u + up[k] * v); })); if (solid) L.bump({x: c[0], z: c[2], turn: 0, l: 2 * Math.max(w, h * Math.abs(T[1])) * .85, w: 2 * Math.max(w, h * Math.abs(T[1])) * .85, low: c[1] - (Math.abs(T[1]) > .6 ? 4 : h * .85), top: c[1] + (Math.abs(T[1]) > .6 ? 4 : h * .85), kind: 12, rock: true}, Math.max(w, h)); }
  const n = P.map((r, i) => r.map((_, j) => { const u = P[Math.min(N, i + 1)][j].map((v, k) => v - P[Math.max(0, i - 1)][j][k]), w = r[(j + 1) % M].map((v, k) => v - r[(j + M - 1) % M][k]), c = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...c) || 1; return c.map(v => v / l); })), tone = P.map((r, i) => r.map((p, j) => stone(p[1], i * 31 + j)));
  const put = (i, j) => { j %= M; s.d.push(...P[i][j], ...n[i][j], ...tone[i][j], 0); }; for (let i = 0; i < N; i++) for (let j = 0; j < M; j++) { put(i, j); put(i + 1, j); put(i + 1, j + 1); put(i, j); put(i + 1, j + 1); put(i, j + 1); }
}
const over = (a, b, rise, lean = 0) => { const n = Math.hypot(b[0] - a[0], b[2] - a[2]), nx = -(b[2] - a[2]) / n, nz = (b[0] - a[0]) / n; return t => { const q = Math.PI * t, x = .5 - .5 * Math.cos(q), y = Math.sin(q) ** .8; return [mix(a[0], b[0], x) + nx * lean * y, mix(a[1], b[1], x) + rise * y, mix(a[2], b[2], x) + nz * lean * y]; }; };
/* Real sizes, from the National Park Service and the Bureau of Land Management; the place is right within about 20 m. The heights in the data know the walls of rock, but not the holes in them */
function arches(s) {
  const g = (x, z, up = 0) => [x + OX, heightAt(x + OX, z + OZ) + up, z + OZ];
  { const a = g(-5583, -1905, 0), b = g(-5625, -1893, -2), lift = b[1] + 36 - Math.max(a[1], b[1]); band(s, over([a[0], b[1] + 16, a[2]], b, Math.max(20, lift - 4)), t => [mix(5.5, 4, t), mix(5.5, 3.6, Math.sin(Math.PI * t))], 3); }          // Corona Arch: the hole is 43 m wide and 32 m high
  { const a = g(6123, 5632, -6), b = g(6091, 5647, -6); band(s, over(a, b, 14), t => [6, 5], 11); }          // North Window
  { const a = g(6027, 5648, -6), b = g(5993, 5649, -4); band(s, over(a, b, 16), t => [6, 5.5], 17); }          // South Window
  { const a = g(5930, 5472, -10), b = g(5906, 5476, -3); band(s, over([a[0], b[1], a[2]], b, 25), t => [5, 4.5], 23); }          // Turret Arch
  { const f = g(6531, 5273, -3), a = g(6573, 5245, 0), b = g(6585, 5229, 0); band(s, over([a[0], f[1] + 12, a[2]], f, 28, 5), t => [mix(6, 4, t), 4.6], 31); band(s, over([b[0], f[1] + 12, b[2]], f, 33, -7), t => [mix(6, 4, t), 4.4], 37); }          // Double Arch
  { const a = g(12556, 8545, -2), b = g(12566, 8563, -2); band(s, over(a, b, 18.5), t => [mix(3.2, 2.2, t), mix(2.6, 3.0, Math.sin(Math.PI * t))], 53); }          // Delicate Arch: 20 m tall, it stands free on the edge of a rock bowl
  { const x = 7833 + OX, z = 2879 + OZ, y = heightAt(7795 + OX, 2847 + OZ), column = (y0, y1, w, seed) => band(s, t => [x, mix(y0, y1, t), z], t => { const q = w(t); return [q, q]; }, seed); column(y - 4, y + 22.5, t => mix(9.5, 3.1, t ** .7), 41); column(y + 21.6, y + 39, t => 8.2 * Math.sqrt(Math.max(.02, 1 - (2 * t - .9) ** 2 / 1.25)), 43); }          // Balanced Rock, 39 m
}
function works() { const s = new Shape(); for (const b of L.BUILT.bridges) bridge(s, b); for (const l of L.BUILT.power) power(s, l); arches(s); return s; }
/* ---- the parts of the picture that belong to Moab */
const V = root.X1World.View.prototype;
V.desertStart = function () {
  const gl = this.gl; if (!L.map.desert) { this.lots = []; return; }
  this.lots = lots().map(q => ({...q, m: this.mesh(q.d), d: null})); this.works = this.mesh(works().d);
  // every piece of road once, sorted by squares of 2 km
  const all = new Set(), sq = new Map(); for (const l of L.ways.values()) for (const r of l) all.add(r); for (const r of all) { const k = Math.floor((r.a[0] + r.b[0]) / 4096) * 4096 + Math.floor((r.a[1] + r.b[1]) / 4096); if (!sq.has(k)) sq.set(k, []); sq.get(k).push(r); }
  const d = new Float32Array(all.size * 6), runs = []; let n = 0; for (const l of sq.values()) { let long = 0; const from = n; for (const r of l) { d.set([...r.a, ...r.b, r.w, r.kind], 6 * n++); long = Math.max(long, Math.hypot(r.b[0] - r.a[0], r.b[1] - r.a[1])); } const q = l[0]; runs.push({from, n: n - from, x: (Math.floor((q.a[0] + q.b[0]) / 4096) + .5) * 2048, z: (Math.floor((q.a[1] + q.b[1]) / 4096) + .5) * 2048, r: 1024 + long / 2 + 10}); }
  const v = gl.createVertexArray(), b = gl.createBuffer(); gl.bindVertexArray(v); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); for (const i of [0, 1]) { gl.enableVertexAttribArray(i); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null);
  // a parking place is filled with pieces of road, side by side: the same program paints it
  const rows = []; for (const q of L.BUILT.fields) if (q.kind === 1) { const xs = q.ring.filter((_, i) => !(i % 2)); for (let x = Math.min(...xs) + 1.5; x < Math.max(...xs); x += 3) { const z = []; for (let i = 0, n = q.ring.length; i < n; i += 2) { const a = [q.ring[i], q.ring[i + 1]], c = [q.ring[(i + 2) % n], q.ring[(i + 3) % n]]; if (a[0] > x !== c[0] > x) z.push(a[1] + (x - a[0]) / (c[0] - a[0]) * (c[1] - a[1])); } z.sort((a, c) => a - c); for (let i = 0; i + 1 < z.length; i += 2) if (z[i + 1] - z[i] > 3) rows.push(x, z[i] + 1.5, x, z[i + 1] - 1.5, 1.7, 1); } }
  const v2 = gl.createVertexArray(), b2 = gl.createBuffer(); gl.bindVertexArray(v2); gl.bindBuffer(gl.ARRAY_BUFFER, b2); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(rows), gl.STATIC_DRAW); for (const [i, m, o] of [[0, 4, 0], [1, 2, 16]]) { gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, m, gl.FLOAT, false, 24, o); gl.vertexAttribDivisor(i, 1); } gl.bindVertexArray(null);
  this.lanes = {v, b, runs, v2, n2: rows.length / 6, f: gl.createFramebuffer(), at: [512, 2048, 8192].map(size => ({size, x: 1e9, z: 1e9, on: 0}))};
};
/* three pictures of the roads, 0.5, 2 and 8 m a point. One is painted again when the camera has come an eighth of its size further */
V.roads = function (eye) {
  const W = this.lanes, gl = this.gl; if (!W || !this.photoT) return; let bound = false;
  W.at.forEach((q, i) => { const step = q.size / 8, x = Math.round(eye[0] / step) * step, z = Math.round(eye[2] / step) * step; if (q.on && q.x === x && q.z === z) return; q.x = x; q.z = z; q.on = 1; const p = this.P.way; if (!bound) { bound = true; gl.useProgram(p.p); gl.bindFramebuffer(gl.FRAMEBUFFER, W.f); gl.disable(gl.DEPTH_TEST); gl.disable(gl.CULL_FACE); gl.enable(gl.BLEND); gl.blendEquation(gl.MAX); gl.blendFunc(gl.ONE, gl.ONE); gl.clearColor(0, 0, 0, 1); }
    for (let l = 0; l < 4; l++) { const n = 1024 >> l; gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, this.photoT, l, 15 + i); gl.viewport(0, 0, n, n); gl.clear(gl.COLOR_BUFFER_BIT); gl.uniform4f(p.u.at, x, z, q.size, q.size / n);
      gl.bindVertexArray(W.v); gl.bindBuffer(gl.ARRAY_BUFFER, W.b); for (const r of W.runs) { if (Math.max(Math.abs(r.x - x), Math.abs(r.z - z)) > q.size / 2 + r.r) continue; gl.vertexAttribPointer(0, 4, gl.FLOAT, false, 24, r.from * 24); gl.vertexAttribPointer(1, 2, gl.FLOAT, false, 24, r.from * 24 + 16); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, r.n); }
      if (W.n2) { gl.bindVertexArray(W.v2); gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, W.n2); } } });
  if (bound) { gl.framebufferTextureLayer(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, null, 0, 0); gl.blendEquation(gl.FUNC_ADD); gl.disable(gl.BLEND); gl.bindVertexArray(null); gl.bindFramebuffer(gl.FRAMEBUFFER, null); }
};
V.roadsAt = function (u) { const W = this.lanes; ['way_a', 'way_b', 'way_c'].forEach((k, i) => { if (u[k]) { const q = W && W.at[i]; gl_(this, u[k], q && q.on ? [q.x, q.z, q.size, 1] : [0, 0, 1, 0]); } }); };
const gl_ = (view, at, v) => view.gl.uniform4f(at, ...v);
/* everything that people built, within reach and in view */
V.town = function (q, solid, M, eye, reach, sees = null) {
  solid(q, this.houses, M); solid(q, this.things, M); if (this.works && this.works.n) solid(q, this.works, M); for (const l of this.lots) { const c = [l.x - eye[0], l.y - eye[1], l.z - eye[2]]; if (Math.hypot(...c) > reach + l.r || sees && !sees(c, l.r)) continue; solid(q, l.m, M); }
};
root.X1Desert = {tuned, lots, works};
})(window);
