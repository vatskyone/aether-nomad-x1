/* The land: heights, water, strips, forest and houses. The physics and the picture both use it. x north, y up, z east, in metres.
   An invented place, 33 km wide, in the manner of British Columbia: valleys cut by old glaciers meet in a wide basin with lakes and rivers, and a closed ring of
   summits stands around it. Beyond the ring the land goes on as its own mirror image, so there is no edge to see. */
(function (root) {
'use strict';
const D = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
const TOP = 4380, CELL = 32, N = 1025, HALF = 512, EDGE = CELL * HALF, OX = 3520, OZ = 4512;                // OX, OZ: middle of the land
/* hdg: landing direction, uphill where there is a slope. h: height of the middle. slope: rise per metre. room: half width of the levelled ground */
const STRIPS = [
  {name: 'Grass field, 600 m', surface: 'short grass', x: 0, z: 0, hdg: 0, len: 600, wide: 30, h: 9, col: [.31, .36, .18], near: 'plains'},
  {name: 'Dirt track, 450 m, bumpy', surface: 'rough dirt track', x: 900, z: 1500, hdg: 60, len: 450, wide: 14, h: 11, col: [.42, .30, .18], near: 'plains'},
  {name: 'Beach, soft sand, 500 m', surface: 'soft sand', x: -200, z: -1130, hdg: 5, len: 500, wide: 40, h: 3.6, col: [.72, .61, .40], near: 'lake'},
  {name: 'Wet beach, firm sand, 700 m', surface: 'firm sand', x: 1300, z: -1390, hdg: 340, len: 700, wide: 30, h: 3.4, col: [.52, .43, .29], near: 'lake'},
  {name: 'River gravel, 350 m', surface: 'gravel', x: 2300, z: 300, hdg: 110, len: 350, wide: 18, h: 11.4, col: [.46, .44, .40], near: 'river'},
  {name: 'Soft wet meadow, 400 m', surface: 'soft wet ground', x: -1500, z: 900, hdg: 330, len: 400, wide: 30, h: 7, col: [.20, .25, .10], near: 'plains'},
  {name: 'Paved runway, 900 m', surface: 'paved', x: -1900, z: -300, hdg: 90, len: 900, wide: 23, h: 8, col: [.13, .135, .14], near: 'plains', lights: true},
  {name: 'Hill pasture, 360 m, 7 % slope', surface: 'short grass', x: 5300, z: -1200, hdg: 20, len: 360, wide: 24, h: 190, slope: .07, col: [.34, .40, .17], near: 'hills', hill: true, wild: true},
  {name: 'Steep hill track, 280 m, 13 % slope', surface: 'rough dirt track', x: 6700, z: -3700, hdg: 325, len: 280, wide: 14, h: 260, slope: .13, col: [.37, .29, .20], near: 'hills', hill: true, wild: true},
  {name: 'Ridge top, 320 m, drop on both sides', surface: 'short grass', x: 7000, z: 1500, hdg: 75, len: 320, wide: 16, h: 420, slope: .02, col: [.38, .40, .19], near: 'hills', wild: true, ridge: true},
  {name: 'Forest clearing, 300 m', surface: 'long grass', x: -5200, z: 2500, hdg: 35, len: 300, wide: 20, h: 95, slope: .015, col: [.30, .36, .14], near: 'hills', hill: true, wild: true, tight: true, app: 190},
  {name: 'High meadow, 420 m, at 1,250 m', surface: 'long grass', x: 4300, z: 8200, hdg: 70, len: 420, wide: 24, h: 1250, slope: .05, col: [.36, .39, .17], near: 'mountains', wild: true, valley: true},
  {name: 'Ski village, 460 m, 8 % slope, at 2,000 m', surface: 'gravel', x: 8200, z: 8600, hdg: 45, len: 460, wide: 18, h: 2000, slope: .08, col: [.44, .40, .34], near: 'mountains', wild: true, village: true, valley: true, room: 380, lights: true},
  {name: 'Turquoise lake, 400 m of gravel, at 1,630 m', surface: 'gravel', x: 13420, z: 9470, hdg: 50, len: 400, wide: 22, h: 1631, slope: .03, col: [.50, .49, .46], near: 'mountains', wild: true, room: 110}];
for (const s of STRIPS) { s.slope = s.slope || 0; s.app = s.app || 115; s.c = Math.cos(s.hdg * D); s.s = Math.sin(s.hdg * D); s.down = s.slope > .025; }
const local = (s, x, z) => { const dx = x - s.x, dz = z - s.z; return [dx * s.c + dz * s.s, -dx * s.s + dz * s.c]; }, world = (s, a, b) => [s.x + a * s.c - b * s.s, s.z + a * s.s + b * s.c];
/* the ski resort above the village: groomed runs (points and half width) and two lifts */
const RESORT = STRIPS.find(s => s.village), RUNS = [[[2120, 190, 30], [1880, 330, 34], [1640, 230, 30], [1380, 370, 36], [1080, 290, 32], [800, 390, 36], [520, 260, 34], [330, 170, 30]], [[2120, 40, 26], [1850, -110, 30], [1560, 10, 28], [1250, -140, 34], [930, -40, 30], [640, -190, 34], [360, -130, 30]], [[1640, 230, 26], [1400, 60, 26], [1250, -140, 26]], [[1720, -860, 26], [1450, -640, 30], [1100, -560, 30], [760, -360, 34], [640, -190, 30]]].map(r => r.map(([a, b, w]) => [...world(RESORT, a, b), w])),
  LIFTS = [[[330, 128], [2110, 118], 11], [[330, -196], [1700, -820], 9]].map(([a, b, n]) => ({a: world(RESORT, ...a), b: world(RESORT, ...b), n}));
function run(x, z) { if (Math.abs(x - RESORT.x) > 2600 || Math.abs(z - RESORT.z) > 2600) return 0; let v = 0; for (const r of RUNS) for (let i = 1; i < r.length; i++) { const a = r[i - 1], b = r[i], ux = b[0] - a[0], uz = b[1] - a[1], t = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz), 0, 1), d = Math.hypot(x - a[0] - t * ux, z - a[1] - t * uz) - a[2] - (b[2] - a[2]) * t; v = Math.max(v, smooth(22, -10, d)); } return v; }
const inStrip = (s, x, z, grow = 0) => { const [a, b] = local(s, x, z); return Math.abs(a) < s.len / 2 + grow && Math.abs(b) < s.wide / 2 + grow; };
/* ---- smooth random numbers with their slope */
const P = new Uint8Array(512), R = new Float32Array(256); { let r = 20261223; const next = () => (r = (r * 16807) % 2147483647) / 2147483647; const p = Array.from({length: 256}, (_, i) => i); for (let i = 255; i > 0; i--) { const j = Math.floor(next() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; for (let i = 0; i < 256; i++) R[i] = next(); }
let nx = 0, nz = 0;                                          // slope of the last noise()
function noise(x, z) {
  const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, I = i & 255, J = j & 255, A = P[I] + J, B = P[I + 1] + J, a = R[P[A & 511]], b = R[P[B & 511]], c = R[P[(A + 1) & 511]], d = R[P[(B + 1) & 511]];
  const su = u * u * u * (u * (u * 6 - 15) + 10), sv = v * v * v * (v * (v * 6 - 15) + 10), du = 30 * u * u * (u - 1) * (u - 1), dv = 30 * v * v * (v - 1) * (v - 1), k = a - b - c + d;
  nx = du * (b - a + k * sv); nz = dv * (c - a + k * su); return a + (b - a) * su + (c - a) * sv + k * su * sv;
}
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
const fbm = (x, z, n) => { let s = 0, a = .5, t = 0; for (let k = 0; k < n; k++) { s += a * noise(x, z); t += a; a *= .5; const q = 1.6 * x + 1.2 * z; z = -1.2 * x + 1.6 * z; x = q; } return s / t; };
function worn(x, z, n) { let s = 0, a = 1, t = 0, dx = 0, dz = 0; for (let k = 0; k < n; k++) { const v = noise(x, z); dx += nx; dz += nz; s += a * v / (1 + .9 * (dx * dx + dz * dz)); t += a; a *= .5; const q = 1.6 * x + 1.2 * z; z = -1.2 * x + 1.6 * z; x = q; } return s / t; }   // steep places get less detail, as rain and ice leave them
function ridges(x, z, n) { let s = 0, a = .5, t = 0, w = 1; for (let k = 0; k < n; k++) { let r = 1 - Math.abs(2 * noise(x, z) - 1); r = r * r * w; w = Math.min(1, r * 2.4); s += a * r; t += a; a *= .52; const q = 1.6 * x + 1.2 * z; z = -1.2 * x + 1.6 * z + 7.3; x = q; } return s / t; }          // sharp crests, with smaller crests that run down from them
/* ---- the close-up shape of rock: a tile of 512 x 512 points that repeats. Numbers per point: slope in x, slope in z, height, how open the place is */
const ROCK = 512, ROCKS = [[620, 44, 3], [170, 11, 5]];          // size of the tile on the ground, height of the shapes in metres, how much they are smoothed for the ground itself
function rockTile() {
  const n = ROCK, h = new Float32Array(n * n), rnd = (i, j, p, s) => hash(((i % p) + p) % p + 17 * s, ((j % p) + p) % p + 5 * s), wave = (u, v, p, s) => { const x = u * p, y = v * p, i = Math.floor(x), j = Math.floor(y), a = x - i, b = y - j, e = a * a * (3 - 2 * a), f = b * b * (3 - 2 * b); return (rnd(i, j, p, s) * (1 - e) + rnd(i + 1, j, p, s) * e) * (1 - f) + (rnd(i, j + 1, p, s) * (1 - e) + rnd(i + 1, j + 1, p, s) * e) * f; };
  const warp = 64, WX = new Float32Array(warp * warp), WY = new Float32Array(warp * warp); for (let i = 0; i < warp; i++) for (let j = 0; j < warp; j++) { WX[i * warp + j] = .5 * wave(i / warp, j / warp, 4, 1) + .25 * wave(i / warp, j / warp, 9, 2); WY[i * warp + j] = .5 * wave(i / warp, j / warp, 4, 3) + .25 * wave(i / warp, j / warp, 9, 4); }
  const soft = (A, i, j) => { const x = i / 8, y = j / 8, a = x | 0, b = y | 0, u = x - a, v = y - b, a1 = (a + 1) % warp, b1 = (b + 1) % warp; return (A[a * warp + b] * (1 - u) + A[a1 * warp + b] * u) * (1 - v) + (A[a * warp + b1] * (1 - u) + A[a1 * warp + b1] * u) * v; };
  for (let i = 0, k = 0; i < n; i++) for (let j = 0; j < n; j++, k++) {
    const u = i / n + .16 * soft(WX, i, j), v = j / n + .16 * soft(WY, i, j); let s = 0, a = 1, w = 1; for (let o = 0, p = 5; o < 5; o++, p *= 2) { let r = 1 - Math.abs(2 * wave(u, v, p, 7 + o) - 1); r *= r * w; w = Math.min(1, .25 + 1.5 * r); s += a * r; a *= .5; }
    // cracks between blocks: the distance to the edge between the two nearest points
    let c = 1; for (const [p, d] of [[9, .26], [22, .15]]) { const x = u * p, y = v * p, I = Math.floor(x), J = Math.floor(y); let f1 = 9, f2 = 9, id = 0; for (let e = -1; e < 2; e++) for (let g = -1; g < 2; g++) { const q = I + e + rnd(I + e, J + g, p, 21) - x, t = J + g + rnd(I + e, J + g, p, 22) - y, m = q * q + t * t; if (m < f1) { f2 = f1; f1 = m; id = rnd(I + e, J + g, p, 23); } else if (m < f2) f2 = m; } const edge = Math.sqrt(f2) - Math.sqrt(f1); s += d * (.55 * id + .8 * smooth(0, .16, edge) - .8); }
    h[k] = s;
  }
  let lo = 1e9, hi = -1e9; const sort = Float32Array.from(h.filter((_, i) => i % 7 === 0)).sort(); lo = sort[Math.floor(sort.length * .01)]; hi = sort[Math.floor(sort.length * .995)]; for (let i = 0; i < h.length; i++) h[i] = clamp((h[i] - lo) / (hi - lo), 0, 1);
  const o = new Uint8Array(n * n * 4); for (let i = 0, k = 0; i < n; i++) for (let j = 0; j < n; j++, k++) { const g = (a, b) => h[((i + a + n) % n) * n + (j + b + n) % n], dx = (g(1, 0) - g(-1, 0)) * n / 2, dz = (g(0, 1) - g(0, -1)) * n / 2, open = .5 + 1.6 * (h[k] - (g(9, 0) + g(-9, 0) + g(0, 9) + g(0, -9) + g(6, 6) + g(-6, -6) + g(6, -6) + g(-6, 6)) / 8); o[k * 4] = clamp(127.5 + dx * 127 / 26, 0, 255); o[k * 4 + 1] = clamp(127.5 + dz * 127 / 26, 0, 255); o[k * 4 + 2] = 255 * h[k]; o[k * 4 + 3] = 255 * clamp(open, 0, 1); }
  return o;
}
const rock = rockTile(), small = ROCKS.map(([, , lod]) => { const s = 1 << lod, m = ROCK / s, o = new Float32Array(m * m); for (let i = 0; i < ROCK; i++) for (let j = 0; j < ROCK; j++) o[(i >> lod) * m + (j >> lod)] += rock[(i * ROCK + j) * 4 + 2] / 255 / s / s; return {m, o}; });
const relief = (x, z) => { let y = 0; ROCKS.forEach(([size, high], q) => { const {m, o} = small[q], a = (x / size - Math.floor(x / size)) * m - .5, b = (z / size - Math.floor(z / size)) * m - .5, i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, g = (p, r) => o[(p + m) % m * m + (r + m) % m]; y += high * ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v - .5); }); return y; };
/* ---- water. The valleys follow the rivers: north, east, height of the water, half width of the flat floor */
// lakes: arms that follow the valley, each point with its half width. Bays, narrows and islands come from noise
const LAKES = [
  {y: 2, arms: [[[-1300, -2550, 210], [-400, -1950, 510], [700, -2050, 610], [1450, -1850, 430], [1800, -1680, 190]], [[700, -2200, 420], [560, -2900, 260], [380, -3350, 150]], [[-500, -2100, 330], [-1000, -1950, 230], [-1500, -1800, 120]]]},
  {y: 1246, arms: [[[4780, 8680, 80], [4950, 8810, 130], [5130, 8850, 70]]]},
  {y: 12, arms: [[[-7700, 10000, 150], [-7900, 8700, 540], [-7850, 7500, 340], [-7600, 6300, 620], [-7350, 5100, 320], [-6950, 4250, 110]], [[-7600, 6400, 350], [-6900, 6900, 210], [-6500, 7500, 90]]]},
  {y: 5, arms: [[[-330, -8000, 150], [-450, -7100, 500], [-350, -6200, 300], [-120, -5300, 460], [-60, -4550, 130]]]},
  {y: 95, arms: [[[-1750, 10100, 130], [-1500, 9300, 430], [-1250, 8450, 250], [-950, 7600, 440], [-800, 6950, 120]]]},
  {y: 1620, name: 'Turquoise lake', arms: [[[13130, 9110, 150], [12780, 8730, 350], [12350, 8230, 250], [11960, 7720, 350], [11620, 7330, 130]]]}],
  TARNS = [[10300, 13800, 230], [4300, 14600, 280], [13900, -300, 250], [-4300, 11300, 210], [8300, -8100, 260], [-4700, -5600, 190], [15200, 12400, 250], [2400, 12200, 190], [6100, 12000, 200]];
const RIVERS = [
  [[14900, 11250, 2050, 60], [14250, 10470, 1740, 230], [13400, 9450, 1632, 430], [12900, 8860, 1620, 470], [11650, 7360, 1619.6, 430], [11180, 6830, 1617, 330], [10880, 6460, 1480, 110], [10600, 6100, 1300, 70], [8600, 4700, 640, 130], [7300, 4300, 330, 230], [5900, 3500, 150, 380], [4600, 2600, 62, 600], [3300, 1800, 24, 900], [2250, 1000, 12.5, 1300], [2137, 560, 10.4, 1600], [2239, 278, 9.8, 1700], [2345, -10, 9.2, 1700], [2650, -800, 6.5, 1600], [2450, -1600, 3.6, 1500], [2000, -2050, 2.0, 1500]],
  [[16800, -7000, 1250, 40], [13500, -5700, 560, 210], [10200, -4700, 300, 380], [8200, -3200, 205, 460], [6300, -2350, 120, 620], [4600, -2450, 45, 850], [3400, -1900, 12, 1200], [2450, -1600, 3.6, 1500]],
  [[15400, 5400, 1500, 40], [12600, 3700, 830, 170], [10400, 1700, 480, 280], [9000, -700, 290, 360], [8200, -3200, 205, 460]],
  [[-4300, 17600, 1300, 40], [-6300, 14800, 620, 160], [-7300, 12000, 160, 330], [-7700, 10000, 13, 560], [-7900, 7300, 12, 700], [-7300, 4700, 12, 700], [-6500, 3500, 11.6, 850], [-6350, 1700, 11, 1000], [-4900, 0, 9, 1300], [-3700, -1500, 6, 1400], [-1900, -2600, 3.4, 1300], [-900, -2350, 2, 1300]],
  [[3900, -9100, 1050, 40], [1800, -9100, 330, 180], [400, -8500, 30, 400], [-300, -8000, 5, 620], [-400, -6250, 5, 680], [-100, -4500, 5, 700], [250, -3300, 3, 950], [500, -2900, 2, 1100]],
  [[1300, 16600, 1500, 40], [-400, 14200, 800, 150], [-1500, 12000, 330, 260], [-1750, 10300, 96, 420], [-1300, 8500, 95, 560], [-800, 6900, 94, 480], [200, 5000, 55, 600], [1300, 3400, 27, 850], [2050, 2150, 16, 1100], [2250, 1000, 12.5, 1300]]];
const BASIN = [[-2700, 200, 4, 1700], [-600, 300, 4, 2300], [1800, -200, 4, 2200]], WAYS = [...RIVERS, BASIN].flatMap(r => r.slice(1).map((b, i) => { const a = r[i], ux = b[0] - a[0], uz = b[1] - a[1]; return [a[0], a[1], a[2], a[3], ux, uz, b[2] - a[2], b[3] - a[3], 1 / (ux * ux + uz * uz)]; }));
function river(x, z, RIVER) { let best = 1e9, y = 0; for (let i = 1; i < RIVER.length; i++) { const a = RIVER[i - 1], b = RIVER[i], ux = b[0] - a[0], uz = b[1] - a[1], t = clamp(((x - a[0]) * ux + (z - a[1]) * uz) / (ux * ux + uz * uz), 0, 1), d = Math.hypot(x - a[0] - t * ux, z - a[1] - t * uz); if (d < best) { best = d; y = a[2] + (b[2] - a[2]) * t; } } return [best, y]; }
/* ---- the grid */
const H = new Float32Array(N * N), W = new Float32Array(N * N).fill(-9999), G = new Float32Array(N * N), wood = new Float32Array(N * N), creek = new Float32Array(N * N);
// rivers and valleys do not run straight; near the strips they stay where they were planned
let bx = 0, bz = 0; function bend(x, z) { let f = 1; for (const s of STRIPS) { const d = (x - s.x) ** 2 + (z - s.z) ** 2; if (d < 1.7e6) f = Math.min(f, smooth(450, 1300, Math.sqrt(d))); } if (f > 0) { bx = x + f * (900 * (noise(x / 2100 + 7, z / 2100) - .5) + 330 * (noise(x / 640 + 3, z / 640 + 28) - .5)); bz = z + f * (900 * (noise(x / 2100, z / 2100 + 19) - .5) + 330 * (noise(x / 640 + 81, z / 640) - .5)); } else { bx = x; bz = z; } }
function natural(x, z) {
  const wx = 260 * (noise(x / 1900 + 7, z / 1900) - .5), wz = 260 * (noise(x / 1900, z / 1900 + 19) - .5);
  // the mountains, highest in the ring around the map
  const ex = (x - OX) / EDGE, ez = (z - OZ) / EDGE, rr = Math.sqrt(Math.sqrt(ex ** 4 + ez ** 4)) + .16 * (noise(x / 3600 + 4, z / 3600) - .5), ring = smooth(.60, .84, rr), vx = x + 2.4 * wx + 330 * (noise(x / 700 + 61, z / 700) - .5), vz = z + 2.4 * wz + 330 * (noise(x / 700, z / 700 + 44) - .5);
  const big = worn(vx / 4300 + 11.3, vz / 4300 + 2.7, 6), crest = ridges(vx / 5200 + 50, vz / 5200 + 9, 8), top0 = 420 + 560 * ring + mix(.78, .93, ring) * (2700 * Math.pow(big, 1.2) + 2500 * Math.pow(crest, 1.15) + 260 * (ridges(vx / 900 + 3, vz / 900 + 70, 3) - .4));
  const top = ring > 0 ? mix(top0, smax(top0, 2250 + 900 * (crest - .3), 500), ring) : top0;
  // the valleys: a flat floor, a gentle foot and then a steep side, as a glacier leaves them
  bend(x, z); const px = bx, pz = bz, spur = noise(x / 1150 + 71, z / 1150 + 13), side = (.34 + .50 * noise(x / 1700 + 23, z / 1700 + 51)) * (.42 + 1.35 * ridges(vx / 2300 + 13, vz / 2300 + 31, 5)) + .12 * (spur - .5); let c = 1e9, low = 0; for (const [ax, az, y, w, ux, uz, dy, dw, k] of WAYS) { let t = ((px - ax) * ux + (pz - az) * uz) * k; t = t < 0 ? 0 : t > 1 ? 1 : t; const qx = px - ax - t * ux, qz = pz - az - t * uz, d = Math.max(0, Math.sqrt(qx * qx + qz * qz) - w - dw * t), h = y + dy * t + .07 * Math.min(d, 320) + side * Math.max(0, d - 220 - 260 * spur); if (h < c) { c = h; low = y + dy * t; } }
  return smin(Math.max(top, c + 340 * smooth(260, 20, c - low)), c + 3 + 13 * fbm(x / 1500 + 3, z / 1500 + 8, 3) + 60 * (noise(x / 620 + 5, z / 620) - .5) * smooth(40, 260, c), 320);
}
function each(x, z, r, fn) { const i0 = clamp(Math.ceil((x - r - OX) / CELL) + HALF, 0, N), i1 = clamp(Math.floor((x + r - OX) / CELL) + HALF, -1, N - 1), j0 = clamp(Math.ceil((z - r - OZ) / CELL) + HALF, 0, N), j1 = clamp(Math.floor((z + r - OZ) / CELL) + HALF, -1, N - 1); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) fn(i * N + j, (i - HALF) * CELL + OX, (j - HALF) * CELL + OZ); }
const smin = (a, b, k) => { const h = clamp(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h); }, smax = (a, b, k) => -smin(-a, -b, k);          // joins two slopes without an edge
/* rain: drops run down, take rock with them where they are fast and leave it where they slow down. This cuts the gullies and sharpens the ridges */
function rain() {
  const keep = new Float32Array(N * N); for (let k = 0; k < keep.length; k++) keep[k] = smooth(260, 700, H[k]); for (const s of STRIPS) if (s.near !== 'plains') each(s.x, s.z, 2600, (k, x, z) => { const [a, b] = local(s, x, z), e = Math.max(0, Math.abs(a) - s.len / 2), q = Math.max(Math.abs(b) - (s.room || 90) - .12 * e, 0); if (q < 420 && e < 2300) keep[k] *= smooth(60, 420, Math.max(q, e - 1900)); });
  const drops = 170000, steps = 46, at9 = [0, N, -N, 1, -1, N + 1, N - 1, 1 - N, -N - 1], part = [.28, .12, .12, .12, .12, .06, .06, .06, .06];
  for (let d = 0; d < drops; d++) {
    let x = 2 + (N - 5) * hash(d, 611), z = 2 + (N - 5) * hash(d, 612), dx = 0, dz = 0, v = 1, water = 1, load = 0; if (keep[(x | 0) * N + (z | 0)] < .05) continue;
    for (let t = 0; t < steps; t++) {
      const i = x | 0, j = z | 0, u = x - i, w = z - j, k = i * N + j, a = H[k], b = H[k + N], c = H[k + 1], e = H[k + N + 1], gx = (b - a) * (1 - w) + (e - c) * w, gz = (c - a) * (1 - u) + (e - b) * u, h0 = a * (1 - u) * (1 - w) + b * u * (1 - w) + c * (1 - u) * w + e * u * w;
      dx = dx * .12 - gx * .88; dz = dz * .12 - gz * .88; const l = Math.hypot(dx, dz); if (l < 1e-4) break; dx /= l; dz /= l; x += dx; z += dz; if (x < 2 || z < 2 || x > N - 4 || z > N - 4) break;
      const p = x | 0, q = z | 0, r = x - p, s = z - q, m = p * N + q, h1 = H[m] * (1 - r) * (1 - s) + H[m + N] * r * (1 - s) + H[m + 1] * (1 - r) * s + H[m + N + 1] * r * s, fall = h0 - h1, can = Math.max(fall, .4) * v * water * .55;
      if (load > can || fall < 0) { const put = fall < 0 ? Math.min(load, -fall) : (load - can) * .12; load -= put; H[k] += put * (1 - u) * (1 - w); H[k + N] += put * u * (1 - w); H[k + 1] += put * (1 - u) * w; H[k + N + 1] += put * u * w; }
      else { const take = Math.min((can - load) * .10, fall * .5) * keep[k]; load += take; for (let b = 0; b < 9; b++) H[k + at9[b]] -= take * part[b]; }
      v = Math.sqrt(Math.max(.1, v * v * .82 + fall * .05)); if (v > 4) v = 4; water *= .975;
    }
  }
}
/* streams: every place passes its rain on to its lowest neighbour. Where much water comes together a stream shows */
function streams() {
  const n = N * N, S = 4096, bin = new Uint32Array(S + 1), order = new Uint32Array(n), q = new Uint16Array(n); let top = 0; for (let k = 0; k < n; k++) if (H[k] > top) top = H[k]; for (let k = 0; k < n; k++) { q[k] = clamp((1 - H[k] / top) * (S - 1), 0, S - 1); bin[q[k] + 1]++; } for (let k = 0; k < S; k++) bin[k + 1] += bin[k]; for (let k = 0; k < n; k++) order[bin[q[k]]++] = k;
  const A = new Float32Array(n).fill(1), to = [N, -N, 1, -1, N + 1, N - 1, 1 - N, -N - 1];
  for (let o = 0; o < n; o++) { const k = order[o], i = (k / N) | 0, j = k - i * N; if (i < 2 || j < 2 || i > N - 3 || j > N - 3) continue; let best = 0, d = 0; for (let t = 0; t < 8; t++) { const g = (H[k] - H[k + to[t]]) * (t < 4 ? 1 : .7071); if (g > best) { best = g; d = to[t]; } } if (d) A[k + d] += A[k]; if (H[k] > 25) creek[k] = clamp((Math.log2(A[k]) - 7.4) / 4, 0, 1) * smooth(.4, 1.6, best); }
}
function build() {
  // worked out for every second point; the points between follow a smooth curve
  const M = HALF + 1; for (let i = 0; i < M; i++) for (let j = 0; j < M; j++) H[2 * i * N + 2 * j] = natural((2 * i - HALF) * CELL + OX, (2 * j - HALF) * CELL + OZ);
  for (let i = 0; i < N; i += 2) for (let j = 1; j < N; j += 2) { const k = i * N + j; H[k] = .5625 * (H[k - 1] + H[k + 1]) - .0625 * (H[j > 1 ? k - 3 : k - 1] + H[j < N - 2 ? k + 3 : k + 1]); }
  for (let i = 1; i < N; i += 2) for (let j = 0; j < N; j++) { const k = i * N + j; H[k] = .5625 * (H[k - N] + H[k + N]) - .0625 * (H[i > 1 ? k - 3 * N : k - N] + H[i < N - 2 ? k + 3 * N : k + N]); }
  for (const s of STRIPS) {
    // valleys that open below the high strips, so that there is a way in and out, and a mountain above
    if (s.valley) each(s.x, s.z, 7600, (k, x, z) => {
      const dx = x - s.x, dz = z - s.z, a = dx * s.c + dz * s.s, side = Math.abs(dz * s.c - dx * s.s), end = s.len / 2, up = Math.max(0, a - end), down = Math.max(0, -a - end - 60), w = smooth(6800, 3200, down) * smooth(3600, 1700, up) * smooth(3900, 2100, side - .12 * down); if (w <= 0) return;
      const n1 = noise(x / 1250 + 3, z / 1250) - .5, n2 = noise(x / 430 + 8, z / 430) - .5, far = smooth(250, 900, side + up * .7), rise = s.h + s.slope * clamp(a, -end, end), floor = Math.max(60, rise - .17 * down) + .15 * up + .00021 * up * up + 40 * (fbm(x / 700 + 8, z / 700, 4) - .5) * 2 * far, wall = floor + Math.pow(Math.max(0, side + (620 * n1 + 260 * n2) * far - 290 - .10 * down), 1.2) * (.24 + .36 * noise(x / 620 + 40, z / 620));
      let h = smin(H[k], wall, 40 + 200 * far); const near = smooth(1500, 560, Math.hypot(side * .8, up, down)); if (near > 0) h = mix(h, smax(h, rise + .10 * up - 2, 50), near);
      const back = rise - 60 + (.32 + .22 * noise(x / 420, z / 420)) * Math.max(0, up - 260); if (up > 0) h = mix(h, smax(h, back, 160), smooth(200, 700, up) * smooth(1700, 700, side)); H[k] = mix(H[k], h, w);
    });
    // a rounded hill for the strips on the hills, and room around the ridge so that it really drops on both sides
    if (s.hill) each(s.x, s.z, 2400, (k, x, z) => { const [a, b] = local(s, x, z), d = Math.hypot(Math.max(0, Math.abs(a) - s.len / 2 - 60), Math.max(0, Math.abs(b) - 80)); H[k] = smax(H[k], s.h + s.slope * clamp(a, -s.len / 2 - 60, s.len / 2 + 60) - .13 * d - .00012 * d * d + 26 * (noise(x / 420, z / 420 + 9) - .5) * smooth(100, 600, d), 40); });
    if (s.ridge) each(s.x, s.z, 3300, (k, x, z) => { const d = Math.hypot(x - s.x, z - s.z); H[k] = smin(H[k], s.h - 230 + .75 * Math.max(0, d - 1500 - 900 * (noise(x / 900, z / 900 + 33) - .3)), 160); });
    if (s.ridge) each(s.x, s.z, 1500, (k, x, z) => { const dx = x - s.x, dz = z - s.z, a = dx * s.c + dz * s.s, b = dz * s.c - dx * s.s, e = Math.max(0, Math.abs(a) - 210), d = Math.hypot(e * .8, b); if (d < 1300) H[k] = Math.max(H[k], s.h + s.slope * clamp(a, -210, 210) - Math.pow(Math.max(0, d - 40), 1.06) * (.40 + .16 * noise(x / 170, z / 170))); });
    // no hill right in front of a strip
    const mild = s.tight ? .085 : s.wild ? .06 : .035; each(s.x, s.z, 3600, (k, x, z) => { const dx = x - s.x, dz = z - s.z, a = dx * s.c + dz * s.s, side = Math.abs(dz * s.c - dx * s.s), e = Math.max(0, Math.abs(a) - s.len / 2 - 55); if (s.valley) return; const top = s.h + s.slope * clamp(a, -s.len / 2 - 55, s.len / 2 + 55) + e * (a > 0 ? mild + s.slope * 1.1 : mild) + Math.max(0, side - 110 - .10 * e) * .30 + Math.max(0, e - 2200) * .3 + (s.wild ? 420 * smooth(180, 900, side - .10 * e) * ridges(x / 1500 + 5, z / 1500, 5) : 0); const q = Math.max(e, side); H[k] = mix(smin(H[k], top, 1 + 70 * smooth(150, 900, q)), H[k], smooth(2200, 3500, q)); });
  }
  rain();
  { let top = 0; for (let k = 0; k < H.length; k++) if (H[k] > top) top = H[k]; const f = (TOP - 2700) / (top - 2700) - 1; for (let k = 0; k < H.length; k++) if (H[k] > 2700) H[k] += f * (H[k] - 2700); }          // the highest summit
  streams();
  for (const RIVER of RIVERS) { const done = new Uint8Array(N * N); for (let q = 1; q < RIVER.length; q++) { const A = RIVER[q - 1], B = RIVER[q]; each((A[0] + B[0]) / 2, (A[1] + B[1]) / 2, Math.hypot(A[0] - B[0], A[1] - B[1]) / 2 + 1300, (k, x, z) => { if (done[k]) return; done[k] = 1; bend(x, z); const [d0, y] = river(bx, bz, RIVER), h = H[k], d = d0 + 190 * (noise(x / 520 + 60, z / 520) - .5) * smooth(60, 330, d0), src = smooth(500, 1900, Math.hypot(x - RIVER[0][0], z - RIVER[0][1])), bank = y + (d0 - 27) * (d0 < 27 ? .07 : .045) + Math.max(0, d - 90) * .34 * smooth(20, 200, y) + Math.max(0, d - 170) * .05; if (src <= 0) return; const g = h > bank ? bank + (h - bank) * smooth(180, 700, d) : d0 < 190 ? mix(bank, h, smooth(85, 190, d0)) : h; H[k] = mix(h, g, src); if (d0 < 170) creek[k] = 0; if (d0 < 82 && src > .97) W[k] = Math.max(y, W[k]); }); } }
  const lakes = [...LAKES, ...TARNS.map(([x, z, w], i) => { const t = 6.283 * hash(i, 71), u = t + 2 + 2 * hash(i, 72), p = (a, r, k) => [x + r * w * Math.cos(a), z + r * w * Math.sin(a), k * w]; let y = 1e9; for (let k = 0; k < 12; k++) y = Math.min(y, read(H, x + 1.3 * w * Math.cos(k * .5236), z + 1.3 * w * Math.sin(k * .5236))); return {y: y + 6, arms: [[p(t, 1.1, .25), [x, z, .62 * w], p(u, 1.2, .3)]]}; })];
  for (const q of lakes) {
    const all = q.arms.flat(), seg = q.arms.flatMap(r => r.slice(1).map((b, i) => [...r[i], b[0] - r[i][0], b[1] - r[i][1], b[2] - r[i][2]])), wide = Math.max(...all.map(p => p[2])), lo = [0, 1].map(k => Math.min(...all.map(p => p[k]))), hi = [0, 1].map(k => Math.max(...all.map(p => p[k]))); q.x = (lo[0] + hi[0]) / 2; q.z = (lo[1] + hi[1]) / 2;
    each(q.x, q.z, Math.hypot(hi[0] - lo[0], hi[1] - lo[1]) / 2 + 2.2 * wide + 250, (k, x, z) => {
      if (wide > 160) bend(x, z); else { bx = x; bz = z; } let d = 1e9, w = 1; for (const [ax, az, aw, ux, uz, dw] of seg) { const t = clamp(((bx - ax) * ux + (bz - az) * uz) / (ux * ux + uz * uz), 0, 1), v = aw + dw * t, e = Math.hypot(bx - ax - t * ux, bz - az - t * uz) - v; if (e < d) { d = e; w = v; } } if (d > 1.7 * wide + 100) return;
      let calm = 1; for (const s of STRIPS) if (Math.abs(s.x - x) < 1100 && Math.abs(s.z - z) < 1100) calm = Math.min(calm, smooth(200, 800, Math.hypot(...local(s, x, z).map((v, i) => Math.max(0, Math.abs(v) - (i ? s.wide : s.len) / 2)))));
      const m = Math.min(w, 420) + 60; d += (.25 + .75 * calm) * m * (1.1 * (noise(x / 830 + 3, z / 830 + 47) - .5) + .75 * (noise(x / 350 + 9, z / 350 + 5) - .5) + .34 * (noise(x / 150, z / 150 + 77) - .5)) + 16;
      const reach = Math.max(80, .45 * wide), shore = q.y + d * (d < 0 ? .06 : .028 + .10 * smooth(.45, .75, noise(x / 420 + 31, z / 420)) * calm); if (d > 0 && W[k] > -999 && W[k] < q.y - .05) return; if (d < reach) { H[k] = d < 0 ? Math.max(shore, q.y - 9) : mix(shore, H[k], smooth(reach * .2, reach, d)); if (d > 0 && d < 50) H[k] = Math.max(H[k], q.y + .15 + .012 * d); if (d < 120 && (d < 50 || H[k] > q.y)) W[k] = q.y; }
    });
  }
  for (const s of STRIPS) { const flat = s.near === 'plains' || s.near === 'lake' || s.near === 'river', far = s.ridge ? 60 : flat ? 110 : 260, room = s.ridge ? 38 : s.room || 62, over = s.room ? 90 : 55; each(s.x, s.z, s.len / 2 + room + far + over + 40, (k, x, z) => { const dx = x - s.x, dz = z - s.z, a = dx * s.c + dz * s.s, b = Math.abs(dz * s.c - dx * s.s), d = Math.hypot(Math.max(0, Math.abs(a) - s.len / 2 - over), Math.max(0, b - s.wide / 2 - room)); if (d < far) { const y = s.h + s.slope * clamp(a, -s.len / 2 - 130, s.len / 2 + 130); H[k] = mix(y, H[k], smooth(0, far, d)); if (d < 30 && W[k] > y - .8) W[k] = -9999; } }); }
  for (let k = 0; k < H.length; k++) G[k] = Math.max(H[k], W[k]);
}
const fold = i => { i = Math.abs(i) % (2 * N - 2); return i < N ? i : 2 * N - 2 - i; }, at = (A, i, j) => A[(i >= 0 && i < N ? i : fold(i)) * N + (j >= 0 && j < N ? j : fold(j))];          // beyond the border: the mirror image
function read(A, x, z) { const p = (x - OX) / CELL + HALF, q = (z - OZ) / CELL + HALF, i = Math.floor(p), j = Math.floor(q), u = p - i, v = q - j, a = at(A, i, j), b = at(A, i + 1, j), c = at(A, i, j + 1), d = at(A, i + 1, j + 1); return u + v < 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v); }
/* rock stands out of the steep ground */
const node = (i, j) => { const x = (at(G, i + 1, j) - at(G, i - 1, j)) / (2 * CELL), z = (at(G, i, j + 1) - at(G, i, j - 1)) / (2 * CELL), u = 1 / Math.sqrt(1 + x * x + z * z); return [x * u, z * u]; };
function craggy(x, z) { const p = (x - OX) / CELL + HALF, q = (z - OZ) / CELL + HALF, i = Math.floor(p), j = Math.floor(q), u = p - i, v = q - j, a = node(i, j), b = node(i + 1, j), c = node(i, j + 1), d = node(i + 1, j + 1), m = k => (a[k] * (1 - u) + b[k] * u) * (1 - v) + (c[k] * (1 - u) + d[k] * u) * v, X = m(0), Z = m(1); return smooth(.10, .30, 1 - Math.sqrt(Math.max(.05, 1 - X * X - Z * Z))); }
function heightAt(x, z) { const h = read(G, x, z), [a, b] = slopeAt(x, z); if (a * a + b * b < .06) return h; const m = craggy(x, z); return m > 0 ? h + relief(x, z) * m : h; }
function slopeAt(x, z) { const p = (x - OX) / CELL + HALF, q = (z - OZ) / CELL + HALF, i = Math.floor(p), j = Math.floor(q), a = at(G, i, j), b = at(G, i + 1, j), c = at(G, i, j + 1), d = at(G, i + 1, j + 1); return p - i + q - j < 1 ? [(b - a) / CELL, (c - a) / CELL] : [(d - c) / CELL, (d - b) / CELL]; }
function waterAt(x, z) { const p = (x - OX) / CELL + HALF, q = (z - OZ) / CELL + HALF, i = Math.floor(p), j = Math.floor(q); if (at(W, i, j) < -999 || at(W, i + 1, j + 1) < -999) return false; const f = p - i, g = q - j, e = (a, b) => at(H, a, b) - Math.max(at(W, a, b), -999); return e(i, j) * (1 - f) * (1 - g) + e(i + 1, j) * f * (1 - g) + e(i, j + 1) * (1 - f) * g + e(i + 1, j + 1) * f * g < 0; }
const surfaceAt = (x, z) => { for (const s of STRIPS) if (inStrip(s, x, z)) return s.surface; if (run(x, z) > .4) return 'snow'; const h = heightAt(x, z); return h > 2150 ? 'snow' : h > 1700 ? 'rough dirt track' : 'long grass'; };
/* ---- houses: x, z, turn, width, length, wall height, kind. Kinds: 0 mountain house, 1 farm house, 2 barn, 3 hangar, 4 church */
const HOUSES = [], ROADS = [];
function settle() {
  const v = STRIPS.find(s => s.village), put = (s, a, b, turn, w, l, h, kind) => { const [x, z] = world(s, a, b); HOUSES.push({x, z, turn: s.hdg * D + turn, w, l, h, kind, seed: HOUSES.length}); };
  for (const [row, b] of [[0, 62], [1, 112], [2, 168], [3, 226], [4, 282]]) for (let k = 0; k < 9; k++) { const a = -150 + 47 * k + 13 * (row % 2) + 10 * (hash(k, row) - .5); if (row === 2 && (k === 3 || k === 4)) continue; if (hash(k + 3, row + 9) < .16 + .06 * row) continue; put(v, a, b + 8 * (hash(row, k) - .5), (hash(k, row + 5) - .5) * .35 + (hash(k, row + 7) < .3 ? Math.PI / 2 : 0), 8 + 2.5 * hash(k, row + 1), 10 + 4 * hash(k, row + 2), 4.6 + 1.6 * hash(k, row + 3), 0); }
  for (const [row, b] of [[0, -232], [1, -286], [2, -338]]) for (let k = 0; k < 8; k++) { const a = -170 + 46 * k + 20 * (row % 2); if (hash(k + 5, row + 29) < .2) continue; put(v, a, b + 8 * (hash(row, k + 40) - .5), (hash(k, row + 45) - .5) * .4 + (hash(k, row + 47) < .3 ? Math.PI / 2 : 0), 9 + 3 * hash(k, row + 41), 11 + 4 * hash(k, row + 42), 5 + 1.8 * hash(k, row + 43), 0); }
  put(v, 268, 214, Math.PI / 2, 19, 34, 14.5, 5); put(v, 276, 306, Math.PI / 2 + .1, 17, 30, 12, 5); for (const [a, b] of [[316, 128], [316, -190]]) put(v, a, b, 0, 11, 17, 5.2, 6);          // two hotels and the lower stations of the lifts
  put(v, 13, 170, 0, 8, 19, 7.5, 4); put(v, 190, -34, 0, 13, 16, 4.2, 3); for (let k = 0; k < 5; k++) put(v, -120 + 85 * k, -95 - 60 * hash(k, 77), hash(k, 78) * 3, 6, 8, 3, 2);
  ROADS.push([world(v, -190, 88), world(v, 270, 88), 2.6], [world(v, -170, 196), world(v, 250, 196), 2.4], [world(v, 40, 12), world(v, 40, 290), 2.4], [world(v, -150, 88), world(v, -170, 196), 2.2]);
  const home = STRIPS[0]; put(home, -190, 52, 0, 16, 20, 5, 3); put(home, -150, 50, 0, 12, 13, 4.2, 3); put(home, -232, 58, .2, 9, 13, 3.6, 1); put(home, -262, 92, 1.4, 10, 22, 5, 2);
  ROADS.push([world(home, -330, 74), world(home, 40, 74), 2.2], [world(home, -330, 74), [-1200, 420], 2.4], [[-1200, 420], [-2250, 60], 2.4], [world(home, 40, 74), [900, 700], 2.2], [[900, 700], [1050, 1330], 2.2], [[-1200, 420], [-3300, 1700], 2.2]);
  const paved = STRIPS[6]; put(paved, -120, -58, 0, 18, 26, 6, 3); put(paved, -80, -56, 0, 14, 16, 5, 3); put(paved, -30, -52, 0, 9, 12, 6.5, 1);
  for (let k = 0; k < 90 && HOUSES.length < 172; k++) { const a = hash(k, 401) * 6.283, r = 900 + 4300 * hash(k, 402), x = r * Math.cos(a), z = r * Math.sin(a); if (heightAt(x, z) > 90 || read(W, x, z) > -9000 || waterAt(x, z) || STRIPS.some(s => { const [p, q] = local(s, x, z); return Math.abs(p) < s.len / 2 + 900 && Math.abs(q) < 130 + .1 * Math.max(0, Math.abs(p) - s.len / 2); })) continue; const t = hash(k, 403) * 3; for (const [p, q, w, l, h, kind] of [[0, 0, 9, 12, 4, 1], [26, 8, 11, 22, 5, 2], [8, 27, 8, 11, 3.4, 2]]) HOUSES.push({x: x + p * Math.cos(t) - q * Math.sin(t), z: z + p * Math.sin(t) + q * Math.cos(t), turn: t + (kind === 2 ? 1.57 : 0), w, l, h, kind, seed: HOUSES.length}); }
  for (const l of LIFTS) HOUSES.push({x: l.b[0], z: l.b[1], turn: Math.atan2(l.b[1] - l.a[1], l.b[0] - l.a[0]), w: 11, l: 15, h: 5.2, kind: 6, seed: HOUSES.length});
  for (const h of HOUSES) { h.y = Math.min(...[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => heightAt(h.x + a * h.l * .4, h.z + b * h.w * .4))); h.top = h.kind === 4 ? h.h + 5 : h.h + h.w * (h.kind === 3 ? .22 : .42); }
}
/* ---- forest: how likely a tree is, 0 to 1 */
const free = (x, z, r = 0) => { for (const s of STRIPS) { const [a, b] = local(s, x, z), e = Math.max(0, Math.abs(a) - s.len / 2), reach = s.tight ? 170 : s.wild ? 520 : 460; if (e < reach && Math.abs(b) < s.wide / 2 + (s.tight ? 9 : 17) + e * .10 + r) return false; if (s.village && a > -330 && a < 345 && b > -375 && b < 355) return false; } return true; };
const TIGHT = STRIPS.find(s => s.tight);
function plant() {
  for (let i = 1; i < N - 1; i++) for (let j = 1; j < N - 1; j++) {
    const k = i * N + j, x = (i - HALF) * CELL + OX, z = (j - HALF) * CELL + OZ, h = H[k]; if (W[k] > h - 1.2 || h > 2170 && (h > 2500 || Math.hypot(x - RESORT.x, z - RESORT.z) > 3200)) continue; const gx = G[k + N] - G[k - N], gz = G[k + 1] - G[k - 1], s = Math.sqrt(gx * gx + gz * gz) / (2 * CELL); if (s > .95) continue;
    const n = fbm(x / 900 + 40, z / 900 + 12, 3), low = smooth(.46, .55, n), high = smooth(.40, .54, n + .14 * Math.min(1, s * 2.5) + .05), k2 = smooth(35, 120, h); let f = mix(low, high, k2) * (1 - smooth(1720, 2130, h + 260 * (noise(x / 300, z / 300) - .5) - 330 * smooth(3300, 1500, Math.hypot(x - RESORT.x, z - RESORT.z)))) * (1 - smooth(.7, .95, s));
    const dx = x - TIGHT.x, dz = z - TIGHT.z; if (dx * dx + dz * dz < 810000) f = Math.max(f, 1 - smooth(500, 900, Math.hypot(dx, dz))); wood[k] = f * (1 - .9 * smooth(.08, .3, creek[k])) * (1 - smooth(0, .4, run(x, z)));
  }
}
/* ---- trees of one square of land, made when first needed: x, y, z, size, 1, turn, tint. Pines only */
const TILE = 512, tiles = new Map();
function trees(ti, tj) { const g = grow(ti, tj); let r; do r = g.next(); while (!r.done); return r.value; }
/* the same in portions, so that new forest never holds up a picture */
function* grow(ti, tj) {
  const key = ti * 4096 + tj; let t = tiles.get(key); if (t) return t; t = []; const step = 13.5, n = Math.floor(TILE / step);
  if (Math.abs(ti * TILE - OX) < EDGE - TILE && Math.abs(tj * TILE - OZ) < EDGE - TILE) for (let i = 0; i < n; i++, i % 6 || (yield)) for (let j = 0; j < n; j++) { const a = ti * 97 + i, b = tj * 89 + j, x = ti * TILE + (i + .1 + .8 * hash(a, b)) * step, z = tj * TILE + (j + .1 + .8 * hash(b, a + 7)) * step, f = read(wood, x, z), lone = .004; if (hash(a + 31, b + 17) > f * .86 + lone || !free(x, z)) continue; if (run(x, z) > .02) continue; const y = heightAt(x, z); if (f < .05 && (y > 1700 || waterAt(x, z) || waterAt(x + 9, z) || waterAt(x - 9, z))) continue; if (HOUSES.some(h => Math.abs(h.x - x) < 17 && Math.abs(h.z - z) < 17)) continue; const size = 10 + 12 * hash(a, b + 3) * (1 - .5 * smooth(900, 1700, y)); t.push(x, y - .3, z, size, 1, 6.283 * hash(a, b + 11), .78 + .44 * hash(a + 2, b + 5)); }
  tiles.set(key, t = new Float32Array(t)); if (tiles.size > 1500) tiles.delete(tiles.keys().next().value); return t;
}
/* what a point of the aircraft hits: 'tree', 'house' or null */
function hits(x, y, z) {
  const t = trees(Math.floor(x / TILE), Math.floor(z / TILE)); for (let i = 0; i < t.length; i += 7) { const dx = t[i] - x, dz = t[i + 2] - z; if (dx > 5 || dx < -5 || dz > 5 || dz < -5) continue; const s = t[i + 3], u = (y - t[i + 1]) / s; if (u < 0 || u > .97) continue; const r = u < .1 ? .3 : .24 * s * (1 - u) + .15; if (dx * dx + dz * dz < r * r * .8) return 'tree'; }
  for (const h of HOUSES) { const dx = x - h.x, dz = z - h.z; if (dx * dx + dz * dz > 400 || y > h.y + h.top + 1) continue; const c = Math.cos(h.turn), s = Math.sin(h.turn), a = Math.abs(dx * c + dz * s), b = Math.abs(-dx * s + dz * c); if (a < h.l / 2 && b < h.w / 2 && y < h.y + h.h + (h.top - h.h) * (1 - 2 * b / h.w)) return 'house'; } return null;
}
const T0 = Date.now(); build(); const T1 = Date.now(); plant(); const T2 = Date.now(); settle(); if (root.X1Times) console.log('land', T1 - T0, 'forest', T2 - T1, 'houses', Date.now() - T2);
const api = {STRIPS, HOUSES, ROADS, LAKES, RIVERS, LIFTS, RUNS, run, RESORT, creek, CELL, N, HALF, EDGE, OX, OZ, TILE, D, H, W, G, wood, heightAt, slopeAt, waterAt, surfaceAt, inStrip, local, world, noise, fbm, hash, trees, grow, hits, free, rock, ROCK, ROCKS, smooth, clamp, mix};
root.X1Land = api; if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
