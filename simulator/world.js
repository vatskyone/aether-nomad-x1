/* Landscape, aircraft shape and drawing (plain WebGL, no library). World: x north, y up, z east, in metres. */
(function (root) {
'use strict';
const D = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x));
const STRIPS = [
  {name: 'Grass field, 600 m', surface: 'short grass', x: 0, z: 0, hdg: 0, len: 600, wide: 30, col: [.42, .56, .24]},
  {name: 'Dirt track, 450 m, bumpy', surface: 'rough dirt track', x: 900, z: 1500, hdg: 60, len: 450, wide: 14, col: [.55, .42, .28]},
  {name: 'Beach, soft sand, 500 m', surface: 'soft sand', x: -200, z: -1130, hdg: 5, len: 500, wide: 40, col: [.86, .77, .56]},
  {name: 'Wet beach, firm sand, 700 m', surface: 'firm sand', x: 1300, z: -1390, hdg: 340, len: 700, wide: 30, col: [.70, .61, .45]},
  {name: 'River gravel, 350 m', surface: 'gravel', x: 2300, z: 300, hdg: 110, len: 350, wide: 18, col: [.62, .61, .58]},
  {name: 'Soft wet meadow, 400 m', surface: 'soft wet ground', x: -1500, z: 900, hdg: 330, len: 400, wide: 30, col: [.30, .40, .20]},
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
/* ---- landscape */
function land() {
  const t = new Shape(), over = new Shape();
  for (let i = -HALF; i < HALF; i++) for (let j = -HALF; j < HALF; j++) {
    const p = (a, b) => [a * CELL, G(a, b), b * CELL], q = [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)];
    for (const [a, b, c] of [[q[0], q[1], q[3]], [q[1], q[2], q[3]]]) { const h = (a[1] + b[1] + c[1]) / 3, r = hash(a[0], c[2]) * .05, steep = Math.max(a[1], b[1], c[1]) - Math.min(a[1], b[1], c[1]); t.tri(a, b, c, h > 780 - 120 * r ? [.92, .94, .96] : h > 420 || steep > 95 ? [.42 + r, .41 + r, .40 + r] : h > 1 ? [.20 + r, .31 + r, .19 + r] : [.35 + r, .46 + r, .22]); }
  }
  const N = 60, el = (k, i, y) => { const a = 2 * Math.PI * i / N; return [LAKE.x + (LAKE.a + k) * Math.cos(a), y, LAKE.z + (LAKE.b + k) * Math.sin(a)]; };
  for (let i = 0; i < N; i++) over.tri([LAKE.x, .02, LAKE.z], el(60, i, .02), el(60, i + 1, .02), [.78, .70, .52]);
  for (let i = 0; i < N; i++) over.tri([LAKE.x, .03, LAKE.z], el(0, i, .03), el(0, i + 1, .03), [.16, .36, .47]);
  const things = new Shape();
  for (const s of STRIPS) {
    const h = s.hdg * D, c = Math.cos(h), k = Math.sin(h), p = (a, b, y = .04) => [s.x + a * c - b * k, y, s.z + a * k + b * c], L = s.len / 2, w = s.wide / 2;
    for (let a = -L; a < L; a += 25) for (let b = 0; b < 3; b++) { const r = (hash(a + s.x, b) - .5) * .05, w0 = -w + b * 2 * w / 3; over.quad(p(a, w0), p(Math.min(L, a + 25), w0), p(Math.min(L, a + 25), w0 + 2 * w / 3), p(a, w0 + 2 * w / 3), s.col.map(v => v + r)); }
    if (s.surface === 'paved') for (let a = -L + 20; a < L - 20; a += 40) over.quad(p(a, -.3, .05), p(a + 20, -.3, .05), p(a + 20, .3, .05), p(a, .3, .05), [.95, .95, .95]);
    for (let a = -L; a <= L; a += 50) for (const b of [-w - 1, w + 1]) things.tube(p(a, b, 0), p(a, b, .6), .28, Math.abs(a) === L ? RED : [.96, .96, .93], 4, .02);
  }
  const clear = (x, z) => waterAt(x, z) || STRIPS.some(s => { const h = s.hdg * D, dx = x - s.x, dz = z - s.z; return Math.abs(-dx * Math.sin(h) + dz * Math.cos(h)) < s.wide / 2 + 14 && Math.abs(dx * Math.cos(h) + dz * Math.sin(h)) < s.len / 2 + 420; });
  for (let i = 0; i < 2600; i++) { const a = hash(i, 1) * 2 * Math.PI, r = 5600 * Math.sqrt(hash(i, 2)), x = r * Math.cos(a), z = r * Math.sin(a), y = heightAt(x, z), h = 6 + 9 * hash(i, 3); if (clear(x, z) || y > 480 || (r < 3300 && noise(x / 300, z / 300) < .52)) continue; const g = .20 + .10 * hash(i, 4); things.tube([x, y - 1, z], [x, y + h, z], h * .24, [g * .62, g, g * .55], 5, .05); }
  for (let i = 0; i < 2600; i++) { const s = STRIPS[i % 7], h = s.hdg * D, a = (hash(i, 5) - .5) * (s.len + 500), b = (hash(i, 6) - .5) * 260, x = s.x + a * Math.cos(h) - b * Math.sin(h), z = s.z + a * Math.sin(h) + b * Math.cos(h); if (waterAt(x, z) || STRIPS.some(q => inStrip(q, x, z, 3))) continue; const k = .25 + .7 * hash(i, 7), stone = hash(i, 8) > .8; things.tube([x, -.1, z], [x, k * (stone ? .5 : .8), z], k * .7, stone ? [.55, .54, .52] : [.30, .43, .17], 4, k * .15); }
  return {t, over, things};
}
/* ---- drawing */
const mul = (a, b) => { const o = new Float32Array(16); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + j] * b[i * 4 + k]; o[i * 4 + j] = s; } return o; };
const move = (x, y, z) => new Float32Array([1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1]), IDENT = move(0, 0, 0);
const turnZ = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]); }, turnX = a => { const c = Math.cos(a), s = Math.sin(a); return new Float32Array([1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]); };
class View {
  constructor(canvas) {
    this.cv = canvas; const gl = this.gl = canvas.getContext('webgl', {antialias: true}); if (!gl) throw new Error('no WebGL');
    const sh = (t, s) => { const o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); if (!gl.getShaderParameter(o, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(o)); return o; }, pr = this.p = gl.createProgram();
    gl.attachShader(pr, sh(gl.VERTEX_SHADER, 'attribute vec3 a,n,c;uniform mat4 V,M;uniform vec3 eye;varying vec3 vc,vn,vw;void main(){vec4 w=M*vec4(a,1.);vw=w.xyz-eye;vn=mat3(M[0].xyz,M[1].xyz,M[2].xyz)*n;vc=c;gl_Position=V*vec4(vw,1.);}'));
    gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, 'precision highp float;varying vec3 vc,vn,vw;uniform vec3 fog;uniform float dens,alpha,flat_,sunny;void main(){vec3 n=normalize(vn);if(dot(n,vw)>0.)n=-n;float s=max(0.,dot(n,normalize(vec3(-.35,.75,.45))));vec3 k=vc*mix(vec3(1.),vec3(.50,.54,.60)+(.62*s*sunny+.12*n.y)*vec3(1.,.96,.88),1.-flat_);float d=length(vw);float f=1.-exp(-pow(d*dens,1.4));gl_FragColor=vec4(mix(k,fog,f),alpha);}'));
    gl.linkProgram(pr); gl.useProgram(pr); this.u = {}; for (const k of ['V', 'M', 'eye', 'fog', 'dens', 'alpha', 'flat_', 'sunny']) this.u[k] = gl.getUniformLocation(pr, k);
    ['a', 'n', 'c'].forEach((k, i) => { this[k] = gl.getAttribLocation(pr, k); gl.enableVertexAttribArray(this[k]); });
    gl.enable(gl.DEPTH_TEST); gl.blendFunc(gl.SRC_ALPHA, gl.ONE_MINUS_SRC_ALPHA);
    const L = land(); this.world = {t: this.buf(L.t), over: this.buf(L.over), things: this.buf(L.things)}; this.live = gl.createBuffer(); this.rain = gl.createBuffer(); this.rot = 0; this.roll = 0;
    const sock = new Shape(); for (let i = 0; i < 4; i++) sock.tube([-i * .7, 0, 0], [-(i + 1) * .7, 0, 0], .36 - .06 * i, i % 2 ? [.95, .95, .95] : RED, 8, .30 - .06 * i); this.sock = this.buf(sock); const pole = new Shape(); pole.tube([0, 0, 0], [0, 6, 0], .07, [.9, .9, .9], 5); this.pole = this.buf(pole);
  }
  buf(s) { const gl = this.gl, b = gl.createBuffer(); gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(s.d), gl.STATIC_DRAW); return {b, n: s.d.length / 9}; }
  setAircraft(v) { const A = aircraft(v); this.A = A; this.parts = {}; for (const k of ['body', 'glass', 'flap', 'ail', 'prop', 'disc', 'wheel', 'tail']) this.parts[k] = this.buf(A[k]); }
  draw(m, M, alpha = 1) { const gl = this.gl; gl.bindBuffer(gl.ARRAY_BUFFER, m.b); gl.vertexAttribPointer(this.a, 3, gl.FLOAT, false, 36, 0); gl.vertexAttribPointer(this.n, 3, gl.FLOAT, false, 36, 12); gl.vertexAttribPointer(this.c, 3, gl.FLOAT, false, 36, 24); gl.uniformMatrix4fv(this.u.M, false, M); gl.uniform1f(this.u.alpha, alpha); gl.drawArrays(gl.TRIANGLES, 0, m.n); }
  frame(p, cam, w, dt) {
    const gl = this.gl, dpr = Math.min(2, devicePixelRatio || 1), W = Math.round(this.cv.clientWidth * dpr), H = Math.round(this.cv.clientHeight * dpr); if (this.cv.width !== W || this.cv.height !== H) { this.cv.width = W; this.cv.height = H; } gl.viewport(0, 0, W, H);
    const dull = clamp((12 - w.vis) / 10, 0, 1), fog = [.72, .82, .90].map((c, i) => c + ([.62, .66, .69][i] - c) * dull); gl.clearColor(...fog, 1); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    const f = cam.to.map((v, i) => v - cam.eye[i]), l = Math.hypot(...f), F = f.map(v => v / l), U = cam.up; let R = [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]]; const r = Math.hypot(...R); R = R.map(v => v / r); const Q = [R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0]];
    const look = new Float32Array([R[0], Q[0], -F[0], 0, R[1], Q[1], -F[1], 0, R[2], Q[2], -F[2], 0, 0, 0, 0, 1]), far = 16000, near = .25, e = 1 / Math.tan((cam.fov || 55) * D / 2 * (W < H ? 1.25 : 1)), proj = new Float32Array([e * H / W, 0, 0, 0, 0, e, 0, 0, 0, 0, -(far + near) / (far - near), -1, 0, 0, -2 * far * near / (far - near), 0]);
    gl.uniformMatrix4fv(this.u.V, false, mul(proj, look)); gl.uniform3fv(this.u.eye, cam.eye); gl.uniform3fv(this.u.fog, fog); gl.uniform1f(this.u.dens, 1.9 / (w.vis * 1000)); gl.uniform1f(this.u.flat_, 0); gl.uniform1f(this.u.sunny, 1 - .75 * dull);
    this.draw(this.world.t, IDENT); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-3, -3); gl.depthMask(false); this.draw(this.world.over, IDENT); gl.depthMask(true); gl.disable(gl.POLYGON_OFFSET_FILL); this.draw(this.world.things, IDENT);
    const s = w.strip, h = s.hdg * D, sx = s.x - Math.sin(h) * (s.wide / 2 + 14) - Math.cos(h) * s.len * .35, sz = s.z + Math.cos(h) * (s.wide / 2 + 14) - Math.sin(h) * s.len * .35, k = clamp(Math.hypot(p.wind[0], p.wind[2]) / 7, .08, 1), to = Math.atan2(p.wind[2], p.wind[0]) + Math.PI, cy = Math.cos(-to), sy = Math.sin(-to);
    this.draw(this.pole, move(sx, 0, sz)); this.draw(this.sock, mul(move(sx, 6, sz), mul(new Float32Array([cy, 0, -sy, 0, 0, 1, 0, 0, sy, 0, cy, 0, 0, 0, 0, 1]), turnZ((1 - k) * 1.35))));
    // aircraft
    const [a, b, c] = p.R, B = new Float32Array([...a, 0, ...b, 0, ...c, 0, ...p.x, 1]), A = this.A, T = this.parts; this.rot += p.rpm * dt * 60 + (p.rpm < .05 ? 0 : dt * 15); if (p.contact & 3) this.roll += Math.hypot(p.v[0], p.v[2]) * dt / (p.a.tyre[0] / 2);
    const legs = A.legs(p.compress, p.tail); gl.bindBuffer(gl.ARRAY_BUFFER, this.live); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(legs.shape.d), gl.DYNAMIC_DRAW); const live = {b: this.live, n: legs.shape.d.length / 9}, H2 = v => mul(B, move(...v)), fl = p.flap * D, wheels = [-1, 1].map((q, i) => H2([p.a.cg[0] - p.a.mainX, p.a.tyre[0] / 2 + p.compress[i] - p.a.cg[1], q * p.a.track / 2]));
    const all = [[T.body, B], [live, B], [T.flap, mul(H2(A.hinge), turnZ(fl))], [T.ail, mul(H2(A.hinge), turnZ(fl * .35))], ...wheels.map(q => [T.wheel, mul(q, turnZ(-this.roll))]), [T.tail, H2(legs.hub)]];
    const y = p.o.heightAt(p.x[0], p.x[2]); if (y < 1 && p.agl < 250) { const S = new Float32Array([1, 0, 0, 0, .45, 0, -.6, 0, 0, 0, 1, 0, 0, .06, 0, 1]); gl.enable(gl.BLEND); gl.depthMask(false); gl.uniform1f(this.u.flat_, 1); gl.enable(gl.POLYGON_OFFSET_FILL); gl.polygonOffset(-4, -4); gl.uniform3fv(this.u.fog, [.10, .13, .08]); gl.uniform1f(this.u.dens, 1); for (const [m, M] of all.slice(0, 1)) this.draw(m, mul(S, M), .28 * (1 - .8 * dull)); gl.disable(gl.POLYGON_OFFSET_FILL); gl.uniform1f(this.u.flat_, 0); gl.depthMask(true); gl.disable(gl.BLEND); gl.uniform3fv(this.u.fog, fog); gl.uniform1f(this.u.dens, 1.9 / (w.vis * 1000)); }
    for (const [m, M] of all) this.draw(m, M); if (!cam.inside) this.draw(T.glass, B);
    gl.enable(gl.BLEND); const pm = mul(H2(A.propAt), turnX(this.rot)); if (p.rpm < .35 || !cam.inside) this.draw(T.prop, pm, p.rpm < .35 ? 1 : .35); if (p.rpm > .08) { gl.depthMask(false); this.draw(T.disc, pm, .13); gl.depthMask(true); } gl.disable(gl.BLEND);
    if (w.wet) { const d = []; for (let i = 0; i < 320; i++) { const q = [0, 1, 2].map(m => (((hash(i, m) * 24 + (m === 1 ? -9 * this.rainT : 0) - cam.eye[m]) % 24) + 24) % 24 - 12 + cam.eye[m]); d.push(...q, 0, 1, 0, .85, .88, .92, q[0] + .02 * p.v[0] * .4, q[1] + .55, q[2] + .02 * p.v[2] * .4, 0, 1, 0, .85, .88, .92); } this.rainT = (this.rainT || 0) + dt; gl.bindBuffer(gl.ARRAY_BUFFER, this.rain); gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(d), gl.DYNAMIC_DRAW); gl.vertexAttribPointer(this.a, 3, gl.FLOAT, false, 36, 0); gl.vertexAttribPointer(this.n, 3, gl.FLOAT, false, 36, 12); gl.vertexAttribPointer(this.c, 3, gl.FLOAT, false, 36, 24); gl.uniformMatrix4fv(this.u.M, false, IDENT); gl.uniform1f(this.u.alpha, .5); gl.enable(gl.BLEND); gl.drawArrays(gl.LINES, 0, 640); gl.disable(gl.BLEND); }
  }
}
root.X1World = {STRIPS, surfaceAt, heightAt, waterAt, View, D};
})(window);
