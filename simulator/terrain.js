/* The land: heights, water, strips, forest and houses. The physics and the picture both use it. x north, y up, z east, in metres.
   Two real places, each 33 km wide: British Columbia around 51.6237 N, 124.9709 W (bc.js, made by make_bc.py) and Moab in Utah around 38.6305 N, 109.5977 W (moab.js, made by make_moab.py).
   Heights, water, plants and a photo from space come from those files. use() chooses the place, unpack() and lay() put it on the grid; then everything that draws the land has to be made anew.
   Beyond the border the land goes on as its own mirror image, so there is no edge to see. */
(function (root) {
'use strict';
const D = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); }, mix = (a, b, t) => a + (b - a) * t;
const EDGE = 16384, OX = 3520, OZ = 4512, FINE = 3072;          // OX, OZ: middle of the land. FINE: points of the photo and the water along one side
let CELL = 32, N = 1025, HALF = 512, FLOOR = 700, CRAG = 1, map = null;          // the grid of heights, set by use(). FLOOR: metres above the sea at y = 0. CRAG: how much made-up rock relief stands out of steep ground
/* The strips are my own picks on ground that is level enough in the height data; nobody has checked them on site. x and z are counted from the middle of the map, h is metres above the sea.
   hdg: landing direction, uphill where there is a slope. h: height of the middle. slope: rise per metre */
const BC_STRIPS = [
  {name: 'Valley meadow, 600 m', surface: 'long grass', x: -1033, z: -558, hdg: 20, len: 600, wide: 28, h: 756, slope: .003, col: [.35, .37, .21], near: 'plains', app: 125, lights: true},
  {name: 'River fan, 420 m of gravel', surface: 'gravel', x: -2508, z: -1304, hdg: 39, len: 420, wide: 20, h: 772, slope: .024, col: [.50, .48, .43], near: 'mountains', wild: true},
  {name: 'Lake lookout, 400 m above the upper lake', surface: 'gravel', x: 6439, z: 5869, hdg: 218, len: 400, wide: 20, h: 871, slope: .036, col: [.46, .42, .35], near: 'mountains', wild: true},
  {name: 'Upper lake meadow, 400 m, soft', surface: 'soft wet ground', x: 8070, z: 6439, hdg: 49, len: 400, wide: 24, h: 805, slope: .029, col: [.24, .30, .12], near: 'mountains', wild: true},
  {name: 'Old logging field, 500 m', surface: 'rough dirt track', x: 9294, z: 10558, hdg: 279, len: 500, wide: 18, h: 836, slope: .061, col: [.46, .36, .27], near: 'mountains', wild: true},
  {name: 'Forest hill, 300 m', surface: 'long grass', x: 5243, z: 4077, hdg: 57, len: 300, wide: 18, h: 1021, slope: .075, col: [.32, .37, .16], near: 'mountains', wild: true, tight: true, app: 150},
  {name: 'Red mountain, 420 m, at 2,090 m', surface: 'gravel', x: -192, z: -7991, hdg: 306, len: 420, wide: 20, h: 2089, slope: .061, col: [.52, .42, .32], near: 'mountains', wild: true},
  {name: 'North plateau, 420 m, at 2,190 m', surface: 'gravel', x: 11932, z: -1046, hdg: 318, len: 420, wide: 20, h: 2187, slope: .083, col: [.50, .45, .38], near: 'mountains', wild: true},
  {name: 'West shelf, 420 m, at 2,230 m', surface: 'gravel', x: 1426, z: -12263, hdg: 148, len: 420, wide: 20, h: 2226, slope: .057, col: [.50, .46, .40], near: 'mountains', wild: true},
  {name: 'North-west shoulder, 340 m, at 2,100 m', surface: 'gravel', x: 10629, z: -9358, hdg: 335, len: 340, wide: 18, h: 2104, slope: .069, col: [.50, .46, .40], near: 'mountains', wild: true},
  {name: 'South shoulder, 400 m, at 2,120 m', surface: 'gravel', x: -7697, z: -8339, hdg: 184, len: 400, wide: 20, h: 2124, slope: .086, col: [.50, .46, .40], near: 'mountains', wild: true},
  {name: 'Snowfield, 500 m, at 2,380 m', surface: 'snow', x: -11544, z: 1714, hdg: 56, len: 500, wide: 30, h: 2376, slope: .079, col: [.80, .83, .88], near: 'mountains', wild: true},
  {name: 'High village, 500 m, at 1,930 m', surface: 'gravel', x: 13340, z: 10844, hdg: 42, len: 500, wide: 22, h: 1934, slope: 0, col: [.50, .46, .39], near: 'mountains', wild: true, lights: true, village: true}];
/* straight stretches of open water for the version on floats, found by looking for the longest one on each lake. hdg: direction to land; back: take-off goes the other way, where the ground stays low */
const BC_WATERS = [
  {name: 'Upper lake, 4 km of open water', surface: 'water', x: 5404, z: 2962, hdg: 40, len: 1600, wide: 80, h: 794, near: 'mountains', water: true, app: 115},
  {name: 'Lower lake, 2 km of open water', surface: 'water', x: -4577, z: -2822, hdg: 220, len: 1200, wide: 80, h: 753.5, near: 'mountains', water: true, back: true, app: 130}];
/* Moab. Canyonlands Field (the airport of the town) and Sky Ranch are real: runway ends, width, surface and heights from the public airport lists, taxiways from OpenStreetMap. Sky Ranch is private, a real pilot needs permission.
   All others are my own picks on level ground in the height data, outside the parks; nobody has checked them on site */
const MOAB_STRIPS = [
  {name: "Canyonlands Field, 2,243 m, paved, Moab's airport", surface: 'paved', x: 13797.5, z: -13685.6, hdg: 39.99, len: 2243, wide: 30, h: 1388.4, slope: 0.0007, col: [.33, .325, .32], near: 'plains', app: 125, lights: true},
  {name: "Canyonlands Field, 646 m, gravel runway", surface: 'gravel', x: 15258.4, z: -13030.4, hdg: 337.7, len: 646, wide: 18, h: 1393.6, slope: 0.0074, col: [.62, .47, .37], near: 'plains', app: 120},
  {name: "Sky Ranch, 1,125 m, paved, real airstrip", surface: 'paved', x: -15105, z: 13149, hdg: 133.2, len: 1125, wide: 18, h: 1480.4, slope: 0.0221, col: [.36, .35, .34], near: 'plains', app: 125},
  {name: "Sand Flats, 420 m, by the Slickrock Trail", surface: 'firm sand', x: -5504, z: 8059, hdg: 120, len: 420, wide: 20, h: 1436.6, slope: 0.009, col: [.68, .47, .34], near: 'mountains', wild: true},
  {name: "Kane Creek, 420 m, by the Colorado", surface: 'gravel', x: -12690, z: -3710, hdg: 100, len: 420, wide: 20, back: true, h: 1209.1, slope: 0.011, col: [.62, .44, .33], near: 'mountains', wild: true, app: 120},
  {name: "Gold Bar Rim, 520 m", surface: 'rough dirt track', x: -3148, z: -6692, hdg: 320, len: 520, wide: 20, h: 1398.5, slope: 0.006, col: [.66, .46, .34], near: 'mountains', wild: true, app: 130},
  {name: "Sevenmile, 520 m", surface: 'rough dirt track', x: 4091, z: -8554, hdg: 230, len: 520, wide: 20, h: 1383.6, slope: 0.01, col: [.65, .43, .31], near: 'mountains', wild: true},
  {name: "Behind the Rocks, 420 m", surface: 'soft sand', x: -13385, z: 2592, hdg: 180, len: 420, wide: 20, h: 1473.4, slope: 0.015, col: [.70, .47, .33], near: 'mountains', wild: true},
  {name: "Determination Towers, 420 m", surface: 'rough dirt track', x: 5210, z: -11380, hdg: 140, len: 420, wide: 20, h: 1538.5, slope: 0.021, col: [.64, .43, .32], near: 'mountains', wild: true, app: 120},
  {name: "Dubinky, 520 m", surface: 'firm sand', x: 11460, z: -14040, hdg: 290, len: 520, wide: 20, h: 1387.6, slope: 0.003, col: [.66, .47, .35], near: 'mountains', wild: true, app: 120},
  {name: "Klondike, 520 m", surface: 'rough dirt track', x: 14530, z: -8260, hdg: 130, len: 520, wide: 20, h: 1430.3, slope: 0.007, col: [.62, .47, .36], near: 'mountains', wild: true, app: 120},
  {name: "Porcupine Rim, 420 m, on the edge of the cliff", surface: 'gravel', x: 748, z: 11807, hdg: 100, len: 420, wide: 20, h: 1663.8, slope: 0.031, col: [.64, .47, .36], near: 'mountains', wild: true},
  {name: "High mesa, 420 m, at 1,850 m", surface: 'firm sand', x: -10210, z: -13080, hdg: 220, len: 420, wide: 20, h: 1850.2, slope: 0.001, col: [.62, .43, .32], near: 'mountains', wild: true, app: 120}];
const MOAB_WATERS = [
  {name: 'Colorado River by the Portal, 1.5 km straight', surface: 'water', x: -7091, z: 1481, hdg: 198, len: 1200, wide: 50, near: 'mountains', water: true, back: true, app: 125},
  {name: 'Colorado River at Amasa Back, 1.5 km straight', surface: 'water', x: -9012, z: -3063, hdg: 180, len: 1200, wide: 50, near: 'mountains', water: true, back: true, app: 125}];
/* the places to choose from. data: where the file puts its numbers. noon: height of the sun at midday in July */
const MAPS = {
  bc: {name: 'British Columbia', about: 'Mountains, lakes and forest', file: 'bc.js', data: 'X1BC', cell: 32, floor: 700, low: 60, noon: 57, crag: 1, desert: false, strips: BC_STRIPS, waters: BC_WATERS, lakes: [{name: 'Upper lake', x: 5684, z: 3058}, {name: 'Lower lake', x: -4528, z: -2752}]},          // the names of the lakes are mine
  moab: {name: 'Moab, Utah', about: 'Red canyons and the Colorado River', file: 'moab.js', data: 'X1MOAB', more: [['moab-fine.js', 'X1MOABFINE'], ['desert-trees.js', 'X1DESERT'], ['desert-plants.js', 'X1DESERTPLANTS']], cell: 16, floor: 1150, low: 80, noon: 72, crag: .22, desert: true, strips: MOAB_STRIPS, waters: MOAB_WATERS, lakes: [],
    marks: [['Merrimac Butte', 3653, -12649], ['Courthouse Rock', 8118, -11233], ['Balanced Rock', 7829, 2878], ['The Windows', 6070, 5660], ['Three Gossips', 590, -528], ['Tower of Babel', 1197, -369], ['Corona Arch', -5606, -1901], ['Delicate Arch', 12561, 8554], ['Moab', -6295, 3999], ['The Portal', -7000, 1600]]}};
const STRIPS = [], WATERS = [], PLACES = [], LAKES = [];
const local = (s, x, z) => { const dx = x - s.x, dz = z - s.z; return [dx * s.c + dz * s.s, -dx * s.s + dz * s.c]; }, world = (s, a, b) => [s.x + a * s.c - b * s.s, s.z + a * s.s + b * s.c];
const inStrip = (s, x, z, grow = 0) => { const [a, b] = local(s, x, z); return Math.abs(a) < s.len / 2 + grow && Math.abs(b) < s.wide / 2 + grow; };
/* ---- smooth random numbers */
const P = new Uint8Array(512), R = new Float32Array(256); { let r = 20261223; const next = () => (r = (r * 16807) % 2147483647) / 2147483647; const p = Array.from({length: 256}, (_, i) => i); for (let i = 255; i > 0; i--) { const j = Math.floor(next() * (i + 1)); [p[i], p[j]] = [p[j], p[i]]; } for (let i = 0; i < 512; i++) P[i] = p[i & 255]; for (let i = 0; i < 256; i++) R[i] = next(); }
function noise(x, z) {
  const i = Math.floor(x), j = Math.floor(z), u = x - i, v = z - j, I = i & 255, J = j & 255, A = P[I] + J, B = P[I + 1] + J, a = R[P[A & 511]], b = R[P[B & 511]], c = R[P[(A + 1) & 511]], d = R[P[(B + 1) & 511]];
  const su = u * u * u * (u * (u * 6 - 15) + 10), sv = v * v * v * (v * (v * 6 - 15) + 10), k = a - b - c + d;
  return a + (b - a) * su + (c - a) * sv + k * su * sv;
}
const hash = (a, b) => { const s = Math.sin(a * 127.1 + b * 311.7) * 43758.5453; return s - Math.floor(s); };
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
const relief = (x, z) => { let y = 0; ROCKS.forEach(([size, high], q) => { const {m, o} = small[q], a = (x / size - Math.floor(x / size)) * m - .5, b = (z / size - Math.floor(z / size)) * m - .5, i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, g = (p, r) => o[(p + m) % m * m + (r + m) % m]; y += CRAG * high * ((g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v - .5); }); return y; };
/* ---- the grid */
let H, W, G, wood; const now = {floor: FLOOR, low: 60, photo: null, deep: null, ice: null, lush: null, damp: null, flow: null};          // low: height from which the clouds are counted. lush: how strongly plants grow, damp: how much water is in them, both from the infrared of the satellites
function each(x, z, r, fn) { const i0 = clamp(Math.ceil((x - r - OX) / CELL) + HALF, 0, N), i1 = clamp(Math.floor((x + r - OX) / CELL) + HALF, -1, N - 1), j0 = clamp(Math.ceil((z - r - OZ) / CELL) + HALF, 0, N), j1 = clamp(Math.floor((z + r - OZ) / CELL) + HALF, -1, N - 1); for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) fn(i * N + j, (i - HALF) * CELL + OX, (j - HALF) * CELL + OZ); }
/* level ground for the strips */
function level() {
  for (const s of STRIPS) { const flat = s.near === 'plains', far = map.desert ? 70 : flat ? 110 : 260, room = map.desert ? 12 : 62, over = map.desert ? 25 : 55; each(s.x, s.z, s.len / 2 + room + far + over + 40, (k, x, z) => { const dx = x - s.x, dz = z - s.z, a = dx * s.c + dz * s.s, b = Math.abs(dz * s.c - dx * s.s), d = Math.hypot(Math.max(0, Math.abs(a) - s.len / 2 - over), Math.max(0, b - s.wide / 2 - room)); if (d < far) { const y = s.h + s.slope * clamp(a, -s.len / 2 - 130, s.len / 2 + 130); H[k] = mix(y, H[k], smooth(0, far, d)); if (d < 30 && W[k] > y - .8) W[k] = -9999; } }); }
}
const fold = i => { i = Math.abs(i) % (2 * N - 2); return i < N ? i : 2 * N - 2 - i; }, at = (A, i, j) => A[(i >= 0 && i < N ? i : fold(i)) * N + (j >= 0 && j < N ? j : fold(j))];          // beyond the border: the mirror image
function read(A, x, z) { const p = (x - OX) / CELL + HALF, q = (z - OZ) / CELL + HALF, i = Math.floor(p), j = Math.floor(q), u = p - i, v = q - j, a = at(A, i, j), b = at(A, i + 1, j), c = at(A, i, j + 1), d = at(A, i + 1, j + 1); return u + v < 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v); }
/* rock stands out of the steep ground */
const node = (i, j) => { const x = (at(G, i + 1, j) - at(G, i - 1, j)) / (2 * CELL), z = (at(G, i, j + 1) - at(G, i, j - 1)) / (2 * CELL), u = 1 / Math.sqrt(1 + x * x + z * z); return [x * u, z * u]; };
function craggy(x, z) { const p = (x - OX) / CELL + HALF, q = (z - OZ) / CELL + HALF, i = Math.floor(p), j = Math.floor(q), u = p - i, v = q - j, a = node(i, j), b = node(i + 1, j), c = node(i, j + 1), d = node(i + 1, j + 1), m = k => (a[k] * (1 - u) + b[k] * u) * (1 - v) + (c[k] * (1 - u) + d[k] * u) * v, X = m(0), Z = m(1); return smooth(.10, .30, 1 - Math.sqrt(Math.max(.05, 1 - X * X - Z * Z))); }
/* what the laser survey found between the points of the grid: metres, every 4 m, packed so that small steps stay fine. The same sum as real() in shaders.js */
let fine = null; const fineAt = (x, z) => { const m = fine.n, p = ((x - OX) / (2 * EDGE) + .5) * m - .5, q = ((z - OZ) / (2 * EDGE) + .5) * m - .5, i = Math.floor(p), j = Math.floor(q); if (i < 0 || j < 0 || i > m - 2 || j > m - 2) return 0; const u = p - i, v = q - j, k = i * m + j, d = fine.d, e = ((d[k] * (1 - u) + d[k + m] * u) * (1 - v) + (d[k + 1] * (1 - u) + d[k + m + 1] * u) * v - 128) / 127; return Math.sign(e) * Math.abs(e) ** (1 / fine.bend) * fine.most; };
function heightAt(x, z) { const h = read(G, x, z) + (fine ? fineAt(x, z) : 0), [a, b] = slopeAt(x, z); if (a * a + b * b < .06) return h; const m = craggy(x, z); return m > 0 ? h + relief(x, z) * m * dryland(x, z) : h; }
/* no rock relief at the water, or it would lift the edge of a lake: 0 at the water, 1 on dry land. The same sum as in crag() in shaders.js */
let damp4 = null; const FOUR = FINE / 4;
function dryland(x, z) { if (!damp4) return 1; const a = ((x - OX) / (2 * EDGE) + .5) * FOUR - .5, b = ((z - OZ) / (2 * EDGE) + .5) * FOUR - .5, i = Math.floor(a), j = Math.floor(b), u = a - i, v = b - j, g = (p, q) => damp4[clamp(p, 0, FOUR - 1) * FOUR + clamp(q, 0, FOUR - 1)]; return smooth(.55, .90, (g(i, j) * (1 - u) + g(i + 1, j) * u) * (1 - v) + (g(i, j + 1) * (1 - u) + g(i + 1, j + 1) * u) * v); }
function dampness() { damp4 = new Float32Array(FOUR * FOUR); for (let p = 0; p < FINE * FINE; p++) damp4[((p / FINE | 0) >> 2) * FOUR + ((p % FINE) >> 2)] += now.deep[p] / 4080; }
function slopeAt(x, z) { const p = (x - OX) / CELL + HALF, q = (z - OZ) / CELL + HALF, i = Math.floor(p), j = Math.floor(q), a = at(G, i, j), b = at(G, i + 1, j), c = at(G, i, j + 1), d = at(G, i + 1, j + 1); return p - i + q - j < 1 ? [(b - a) / CELL, (c - a) / CELL] : [(d - c) / CELL, (d - b) / CELL]; }
/* water: how high the ground lies above the water, in metres. Below 0 it is wet */
const LEVEL = Float32Array.from({length: 256}, (_, b) => { const s = 96 - b; return b >= 96 ? (b - 128) / 16 : -2 - s / 16 - .00355 * s * s; });          // see coded() in make_bc.py
const deepAt = (x, z) => { const i = Math.floor(((x - OX) / (2 * EDGE) + .5) * FINE), j = Math.floor(((z - OZ) / (2 * EDGE) + .5) * FINE); return i < 0 || j < 0 || i >= FINE || j >= FINE ? 9 : LEVEL[now.deep[i * FINE + j]]; };
/* how the water runs, metres a second: nothing on lakes. The same sum as in the picture (water() in shaders.js) */
const flowAt = (x, z) => { const n = FINE / 2, i = Math.floor(((x - OX) / (2 * EDGE) + .5) * n), j = Math.floor(((z - OZ) / (2 * EDGE) + .5) * n); if (!now.flow || i < 0 || j < 0 || i >= n || j >= n) return [0, 0]; const q = (i * n + j) * 4, a = (now.flow[q] - 128) / 127, b = (now.flow[q + 1] - 128) / 127, l = Math.hypot(a, b); if (l < .05) return [0, 0]; const v = smooth(.05, .28, l) * Math.min(4.5, .7 + 12 * now.flow[q + 2] / 255) / l; return [a * v, b * v]; };
const waterAt = (x, z) => deepAt(x, z) < -.05;
const surfaceAt = (x, z) => { for (const s of STRIPS) if (inStrip(s, x, z)) return s.surface; const i = Math.round((x - OX) / CELL + HALF), j = Math.round((z - OZ) / CELL + HALF), k = clamp(i, 0, N - 1) * N + clamp(j, 0, N - 1); if (map.desert) { const r = roadAt(x, z); return r ? r.kind % 2 ? 'paved' : r.kind ? 'gravel' : 'rough dirt track' : deepAt(x, z) < 1 ? 'soft sand' : now.lush[k] > 110 ? 'long grass' : 'rough dirt track'; } return now.ice[k] > 128 ? 'snow' : deepAt(x, z) < 1.3 ? 'gravel' : wood[k] > .15 || G[k] < 900 ? 'long grass' : 'rough dirt track'; };
/* ---- houses: x, z, turn, width, length, wall height, kind. Kinds: 0 wooden house, 2 barn, 3 hangar */
const HOUSES = [], ROADS = [];
/* the real buildings of this place: metres north and east of the middle, turn in degrees, length, width, wall height, kind (1 house, 2 barn, 3 shed of sheet metal), roof (o terracotta, r red, d dull red, b half dull red and half white, w white metal, g grey). Place, size, direction and roof colour of the homestead were read from an air photo, to about 3 m; the farms and the last shed from the satellite photo, to about 10 m. Heights, walls, doors and windows are a guess */
const REAL = [
  // the homestead in the main valley
  [-1694, -1485, 33, 41, 22, 5.6, 2, 'o'],
  [-1543, -1436, -6, 16, 11, 3.4, 1, 'r'],
  [-1567, -1415, -12, 15, 13, 3.4, 1, 'd'],
  [-1577, -1374, -6, 18, 11, 3.8, 2, 'r'],
  [-1622, -1394, -6, 15, 8, 3, 1, 'd'],
  [-1642, -1370, 80, 24, 12, 3.4, 1, 'b'],
  [-1597, -1497, 82, 14, 11, 3.6, 1, 'd'],
  [-1769, -1328, 12, 11, 10, 3, 3, 'g'],
  [-1758, -1413, 98, 14, 7, 2.6, 3, 'g'],
  [-1563, -1294, 12, 8, 3, 2.4, 3, 'w'], [-1905, -894, 60, 10, 7, 2.8, 3, 'g'],
  // the farms in the north-east, by the lake
  [12552, 15457, 60, 16, 10, 3.4, 1, 'o'], [12531, 15527, 20, 15, 10, 3.4, 1, 'o'], [12498, 15497, 60, 18, 12, 4.2, 2, 'o'], [13215, 15684, 160, 32, 13, 4.6, 3, 'w'], [13183, 15705, 160, 18, 12, 4.2, 3, 'w'], [13230, 15814, 90, 13, 9, 3.2, 1, 'w'], [13180, 15909, 5, 22, 12, 4.4, 3, 'w'], [13190, 16001, 80, 24, 16, 4.8, 3, 'w'], [13133, 15950, 130, 15, 9, 3.2, 1, 'w'], [13106, 15986, 25, 14, 9, 3.2, 1, 'g'], [13057, 15656, 0, 12, 8, 3, 1, 'g'],
  [12049, 15630, 95, 20, 16, 4.6, 3, 'w'], [11986, 15470, 20, 20, 13, 4.4, 3, 'w'], [11983, 15511, 20, 22, 13, 4.4, 3, 'w'], [11942, 15511, 110, 18, 12, 4.2, 3, 'w']];
/* real tracks in the same photo */
const LANES = [[[11410, 15065], [11510, 15200], [11600, 15300], [11750, 15345], [11900, 15350], [12130, 15425], [12340, 15655], [12490, 15735], [12590, 15835]], [[12520, 15700], [13140, 16030], [13225, 15730]], [[11760, 15390], [11700, 15510], [11700, 15650], [11820, 15990]],
  [[-1502, -1375], [-1519, -1394], [-1540, -1400], [-1559, -1393], [-1602, -1390], [-1616, -1411], [-1645, -1409], [-1677, -1394], [-1714, -1391], [-1738, -1384]],
  [[-1551, -1398], [-1562, -1443], [-1568, -1477], [-1571, -1487], [-1593, -1480]],
  [[-1556, -1493], [-1552, -1515], [-1539, -1557]],
  [[-1601, -1388], [-1600, -1341], [-1602, -1302], [-1612, -1279], [-1662, -1293], [-1738, -1324], [-1768, -1350]],
  [[-1690, -1465], [-1724, -1486], [-1745, -1481], [-1752, -1458], [-1745, -1424], [-1755, -1384], [-1768, -1350]]];
/* groves between the buildings, and below them lawns and yards without trees: north, east, half length north, half length east */
const GROVES = [[-1647, -1306, 33, 21], [-1710, -1362, 29, 27], [-1652, -1431, 35, 19], [-1710, -1432, 33, 35], [-1585, -1435, 23, 13], [-1643, -1466, 19, 21], [-1545, -1322, 22, 20], [-1593, -1276, 17, 8], [-1538, -1411, 10, 9], [-1766, -1455, 13, 57], [-1602, -1458, 14, 19], [-1705, -1405, 28, 14], [-1633, -1551, 38, 57], [-1705, -1563, 47, 35], [-1571, -1551, 26, 47]];
const YARDS = [[-1645, -1369, 27, 32], [-1585, -1509, 20, 17], [-1545, -1355, 40, 28], [-1667, -1508, 22, 22], [-1726, -1505, 17, 17], [-1738, -1350, 21, 26], [-1557, -1302, 13, 14]];
/* what is not in the photos but my own: a village at the high strip, small groups of houses on level ground in the valleys, cabins with a jetty on the lakes, a hut at each wild strip. The sites were looked for in the height data (level, dry, not under an approach).
   kinds: 4 timber house on a stone base, 5 large lodge, 6 jetty, 7 chapel, 8 log hut */
const CABINS = [[3236, 794, 79, 17], [3596, 1244, 214, 16], [3236, 866, 259, 24], [6062, 4178, 0, 18], [5450, 3224, 349, 23], [6278, 2648, 113, 21], [3632, 1874, 293, 20], [-2695, -2236, 135, 25], [-5755, -4162, 214, 16], [-2569, -1678, 315, 16], [-4153, -1966, 281, 19], [-2875, -1426, 90, 18], [-5359, -3046, 315, 22], [-4549, -2956, 90, 23]];          // north, east, direction to the water in degrees, metres to the water
const HAMLETS = [[8040, 8280, 40, 7], [9720, 12840, 95, 6], [7440, 6120, 50, 5], [4080, 1320, 30, 6], [-5520, -3960, 70, 5], [-3360, -2040, 10, 5], [5280, 4440, 120, 4]];          // north, east, direction of the lane, houses
const LAMPS = [], OWN = [];          // street lamps: place and direction to the lane. OWN: tracks of these places
function settle() {
  const put = (x, z, turn, l, w, h, kind, roof, more) => HOUSES.push({x, z, turn, l, w, h, kind, roof, ...more});
  const v = STRIPS.find(s => s.village), at_ = (a, b) => world(v, a - 60, -b), T = v.hdg * D, Q = Math.PI / 2, lane = (w, ...l) => { for (let i = 1; i < l.length; i++) OWN.push([l[i - 1], l[i], w]); };
  // the village: two lanes along the strip, one across, lodge and chapel at the crossing
  lane(2.5, at_(120, 10), at_(120, 116), at_(122, 184), at_(128, 236)); lane(2.4, at_(-22, 108), at_(40, 118), at_(120, 116), at_(196, 120), at_(262, 112)); lane(2.2, at_(8, 176), at_(60, 188), at_(122, 184), at_(190, 190), at_(246, 180));
  [[-12, 128, 0, 13, 9, 'g'], [14, 94, 0, 12, 9, 'd'], [40, 138, 0, 13, 9.5, 'g'], [66, 97, 0, 14, 9, 'r'], [150, 98, 0, 13, 9, 'g'], [182, 140, 0, 12, 9, 'd'], [212, 100, 0, 14, 10, 'g'], [238, 134, 0, 12, 9, 'r'], [16, 198, 1, 12, 9, 'g'], [44, 168, 0, 12, 8.5, 'd'], [66, 208, 0, 13, 9, 'g'], [92, 168, 1, 11, 8.5, 'g'], [156, 206, 0, 13, 9.5, 'd'], [186, 170, 0, 12, 9, 'g'], [214, 208, 1, 12, 9, 'r'], [242, 162, 0, 13, 9, 'g'], [104, 236, 1, 12, 9, 'g'], [150, 240, 1, 11, 8.5, 'd']].forEach(([a, b, q, l, w, roof], i) => { const [x, z] = at_(a, b); put(x, z, T + q * Q + .10 * (hash(i, 5) - .5), l, w, 5.2 + .7 * hash(i, 9), 4, roof); });
  put(...at_(84, 143), T, 34, 14, 9.2, 5, 'g'); put(...at_(146, 152), T + Q, 15, 7.5, 5, 7, 'g'); put(...at_(-70, 46), T, 18, 15, 4.8, 3, 'g'); put(...at_(-96, 46), T, 16, 13, 4.4, 3, 'w'); put(...at_(-44, 44), T, 9, 6, 2.8, 3, 'd');
  for (const a of [-10, 26, 58, 96, 140, 172, 206, 244]) LAMPS.push(at_(a, 112)); for (const a of [30, 76, 160, 204]) LAMPS.push(at_(a, 180)); for (const b of [30, 60, 90, 150, 214]) LAMPS.push(at_(125, b));
  HAMLETS.forEach(([n, e, dir, many], k) => { const c = Math.cos(dir * D), s = Math.sin(dir * D), at = (a, b) => [n + OX + a * c - b * s, e + OZ + a * s + b * c], L_ = many * 13; lane(2.2, at(-L_ - 30, 5), at(-L_ * .3, -2), at(L_ * .4, 3), at(L_ + 34, -4)); LAMPS.push(at(0, 6));
    for (let i = 0; i < many; i++) { const r = j => hash(k * 17 + i, j), side = i % 2 ? 1 : -1, kind = i === 1 ? 2 : i === many - 1 ? 3 : r(3) < .4 ? 4 : 1; put(...at((i - (many - 1) / 2) * 26 + 6 * r(1), side * (18 + 7 * r(2))), dir * D + .3 * (r(4) - .5), kind === 2 ? 18 : 11 + 4 * r(5), kind === 2 ? 11 : 8.5 + 2 * r(6), kind === 2 ? 4.4 : kind === 4 ? 5 : 3.2, kind, 'grdowg'[Math.floor(6 * r(7))]); } });
  CABINS.forEach(([n, e, dir, d], i) => { const c = Math.cos(dir * D), s = Math.sin(dir * D), x = n + OX, z = e + OZ; put(x - 2 * c, z - 2 * s, dir * D + Q, 10 + 3 * hash(i, 1), 7.5 + 1.5 * hash(i, 2), 3, hash(i, 3) < .35 ? 4 : 8, 'grdg'[i % 4]); HOUSES.at(-1).h = HOUSES.at(-1).kind === 4 ? 5 : 3; const j = d + 5; put(x + j * c, z + j * s, dir * D, 16, 2.2, .1, 6, 'g', {boat: hash(i, 4)}); });
  for (const s of STRIPS) if (s.wild && !s.village) put(...world(s, -s.len / 2 + 75, s.wide / 2 + (s.tight ? 13 : 23)), s.hdg * D, 7.5, 5.5, 2.7, 8, 'grd'[Math.floor(3 * hash(s.len, s.h))]);
}
function seat() {
  for (const h of HOUSES) { h.y = Math.min(...[[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, b]) => heightAt(h.x + a * h.l * .4, h.z + b * h.w * .4))); h.top = h.h + h.w * [.42, .34, .36, .22, .44, .42, 0, .72, .42][h.kind]; if (h.kind === 6) h.y = heightAt(h.x + 5 * Math.cos(h.turn), h.z + 5 * Math.sin(h.turn)) + .55; }
}
/* ---- forest: how likely a tree is, 0 to 1 */
const free = (x, z, r = 0) => { for (const s of STRIPS) { const [a, b] = local(s, x, z), e = Math.max(0, Math.abs(a) - s.len / 2), reach = s.tight ? 170 : s.wild ? 520 : 460; if (e < reach && Math.abs(b) < s.wide / 2 + (s.tight ? 9 : 17) + e * .10 + r) return false; } return true; };
/* ---- trees of one square of land, made when first needed: x, y, z, size, kind, turn, tint. Kind 1: pines, in the desert junipers and pinyon pines; 2: cottonwoods by the water and in the town */
const bare = new Set(), full = new Set(), spot = (x, z) => Math.floor(x / 4) * 65536 + Math.floor(z / 4), TILE = 512, tiles = new Map(), near = (l, x, z) => l.filter(q => q.x > x - 1100 && q.x < x + TILE + 1100 && q.z > z - 1100 && q.z < z + TILE + 1100);          // near: those that can matter for a square
function trees(ti, tj) { const g = grow(ti, tj); let r; do r = g.next(); while (!r.done); return r.value; }
/* the same in portions, so that new forest never holds up a picture */
function* grow(ti, tj) {
  const key = ti * 4096 + tj; let t = tiles.get(key); if (t) return t; t = []; const step = 7.2, X = ti * TILE, Z = tj * TILE, wide = near(STRIPS, X, Z), town = near(HOUSES, X, Z).length > 0, n = Math.floor(TILE / step);
  if (Math.abs(ti * TILE - OX) < EDGE - TILE && Math.abs(tj * TILE - OZ) < EDGE - TILE) for (let i = 0; i < n; i++, i % 3 || (yield)) for (let j = 0; j < n; j++) { const a = ti * 97 + i, b = tj * 89 + j, x = ti * TILE + (i + .1 + .8 * hash(a, b)) * step, z = tj * TILE + (j + .1 + .8 * hash(b, a + 7)) * step, f = town && full.has(spot(x, z)) ? .56 : read(wood, x, z), dry = map.desert; if (f < .04 || hash(a + 31, b + 17) > smooth(.02, .62, f) * .90 || wide.length && !free(x, z)) continue; if (deepAt(x, z) < .8) continue; const y = heightAt(x, z); if (bare.has(spot(x, z)) || dry && roadNear(x, z, 1.5)) continue; const q = hash(a, b + 3); if (dry) { const wet = now.lush[clamp(Math.round((x - OX) / CELL + HALF), 0, N - 1) * N + clamp(Math.round((z - OZ) / CELL + HALF), 0, N - 1)] > 112 || deepAt(x, z) < 4; if (!wet && slopeAt(x, z).some(v => Math.abs(v) > .75)) continue; t.push(x, y - .15, z, wet ? 5 + 11 * q * q : 2.2 + 3.6 * q, wet ? 2 : 1, 6.283 * hash(a, b + 11), .78 + .44 * hash(a + 2, b + 5)); continue; } const size = (q < .22 ? 4 + 26 * q : 9.5 + 12.5 * (q - .22) / .78) * (1 - .30 * smooth(800, 1250, y)); t.push(x, y - .3, z, size, 1, 6.283 * hash(a, b + 11), .78 + .44 * hash(a + 2, b + 5)); }
  tiles.set(key, t = new Float32Array(t)); if (tiles.size > 1500) tiles.delete(tiles.keys().next().value); return t;
}
/* what a point of the aircraft hits: 'tree', 'house' or null */
function hits(x, y, z) {
  const t = trees(Math.floor(x / TILE), Math.floor(z / TILE)); for (let i = 0; i < t.length; i += 7) { const dx = t[i] - x, dz = t[i + 2] - z; if (dx > 5 || dx < -5 || dz > 5 || dz < -5) continue; const s = t[i + 3], u = (y - t[i + 1]) / s; if (u < 0 || u > .97) continue; const r = u < .06 ? .3 : .17 * s * (1 - u) + .15; if (dx * dx + dz * dz < r * r * .8) return 'tree'; }
  for (const h of map.desert ? around.get(cell_(x, z)) || [] : HOUSES) { if (h.kind === 12) { if (y < h.top && y > h.low ) { const c = Math.cos(h.turn), s = Math.sin(h.turn); if (Math.abs((x - h.x) * c + (z - h.z) * s) < h.l / 2 && Math.abs((z - h.z) * c - (x - h.x) * s) < h.w / 2) return h.rock ? 'rock' : 'house'; } continue; } const dx = x - h.x, dz = z - h.z; if (h.kind === 6 || dx * dx + dz * dz > (map.desert ? 40000 : 900) || y > h.y + h.top + 1) continue; const c = Math.cos(h.turn), s = Math.sin(h.turn), a = Math.abs(dx * c + dz * s), b = Math.abs(-dx * s + dz * c); if (a < h.l / 2 && b < h.w / 2 && y < h.y + h.h + (h.top - h.h) * (1 - 2 * b / h.w) && (!h.ring || inside(h.ring, x, z))) return 'house'; } return null;
}
async function bytes(s) { const b = atob(s), a = new Uint8Array(b.length); for (let i = 0; i < a.length; i++) a[i] = b.charCodeAt(i); return new Uint8Array(await new Response(new Blob([a]).stream().pipeThrough(new DecompressionStream('deflate'))).arrayBuffer()); }
const sums = b => { const n = N * N, o = new Int32Array(n); for (let k = 0; k < n; k++) { const d = (b[k] | b[k + n] << 8) << 16 >> 16, i = k >= N, j = k % N > 0; o[k] = d + (i ? o[k - N] : 0) + (j ? o[k - 1] : 0) - (i && j ? o[k - N - 1] : 0); } for (let k = 0; k < n; k++) o[k] = o[k] << 16 >> 16; return o; };
/* ---- unpacks the numbers of the place and puts them on the grid */
async function unpack(d) { if (d.roads) return unpackMoab(d); const [h, w, v, f, ice, lush, damp, way] = await Promise.all([d.h, d.w, d.v, d.wood, d.ice, d.lush, d.damp, d.flow].map(bytes)), n = way.length / 3, flow = new Uint8Array(n * 4); for (let k = 0; k < n; k++) { flow[k * 4] = way[k]; flow[k * 4 + 1] = way[k + n]; flow[k * 4 + 2] = way[k + 2 * n]; } return {flow, H: sums(h), W: sums(w), deep: v, wood: f, ice, lush, damp, photo: d.photo}; }
/* water lies level. The grid is coarser than the shores, so without this a lake or stream would be pulled up the slope at its edge.
   Lakes: every corner of the grid that touches the lake comes to its height. Streams: level from bank to bank, falling only along their way */
function still() {
  const M = FINE / (N - 1), D8 = now.deep, F = now.flow, half = FINE / 2, keep = new Uint8Array(N * N), WET = 128;
  for (const s of STRIPS) each(s.x, s.z, s.len / 2 + 180, (k, x, z) => { const [a, b] = local(s, x, z); if (Math.abs(a) < s.len / 2 + (map.desert ? 30 : 90) && Math.abs(b) < s.wide / 2 + (map.desert ? 17 : 95)) keep[k] = 1; });
  const hAt = p => { const x = ((p / FINE | 0) + .5) / M, z = (p % FINE + .5) / M, i = Math.min(N - 2, x | 0), j = Math.min(N - 2, z | 0), u = x - i, v = z - j, k = i * N + j, a = G[k], b = G[k + N], c = G[k + 1], d = G[k + N + 1]; return u + v < 1 ? a + (b - a) * u + (c - a) * v : d + (c - d) * (1 - u) + (b - d) * (1 - v); };
  const way = p => { const q = ((p / FINE | 0) >> 1) * half + ((p % FINE) >> 1); return [(F[q * 4] - 128) / 127, (F[q * 4 + 1] - 128) / 127]; }, runs = p => { const [a, b] = way(p); return a * a + b * b > .0025; };
  const wet = []; for (let p = FINE; p < FINE * (FINE - 1); p++) if (D8[p] < WET) wet.push(p); const calm = new Int32Array(FINE * FINE), pools = [], flows = [];
  for (const p of wet) if (runs(p)) flows.push(p); else calm[p] = -1;
  // lakes and ponds, one piece at a time
  for (const p of wet) { if (calm[p] !== -1) continue; const l = [p], id = pools.length + 1; calm[p] = id; for (let i = 0; i < l.length; i++) for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) { const q = l[i] + a * FINE + b; if (calm[q] === -1) { calm[q] = id; l.push(q); } } pools.push(l); }
  const share = new Float32Array(N * N), sum = new Float32Array(N * N), spread = (l, f) => { const at_ = new Set(); for (const p of l) { const x = ((p / FINE | 0) + .5) / M, z = (p % FINE + .5) / M, i = Math.min(N - 2, x | 0), j = Math.min(N - 2, z | 0), u = x - i, v = z - j, h = f ? f(p) : 0; for (const [k, w] of [[i * N + j, (1 - u) * (1 - v)], [i * N + N + j, u * (1 - v)], [i * N + j + 1, (1 - u) * v], [i * N + N + j + 1, u * v]]) { share[k] += w; sum[k] += w * h; at_.add(k); } } return at_; };
  const done = new Uint8Array(N * N);
  for (const l of pools) {
    const at_ = spread(l), seen = new Map(); let y = null, most = 0; for (const k of at_) if (W[k] > -999) { const n = (seen.get(W[k]) || 0) + share[k]; seen.set(W[k], n); if (n > most) { most = n; y = W[k]; } }
    if (y === null) { const h = l.map(hAt).sort((a, b) => a - b); y = h[h.length * .3 | 0]; }
    for (const k of at_) { if (!keep[k]) { G[k] = y; done[k] = 1; } share[k] = 0; sum[k] = 0; }
  }
  // streams: the lowest place between the banks counts for the whole width
  for (let turn = 0; turn < 3; turn++) {
    const low = p => { const [a, b] = way(p), m = Math.hypot(a, b), dx = -b / m, dz = a / m; let y = hAt(p); for (const s of [1, -1]) for (let n = 1; n < 9; n++) { const q = p + s * Math.round(dx * n) * FINE + s * Math.round(dz * n); if (!(D8[q] < WET)) break; y = Math.min(y, hAt(q)); } return y; };
    const at_ = spread(flows, low); for (const k of at_) { const w = share[k] / (M * M), y = sum[k] / share[k]; if (w > .03 && !done[k] && !keep[k]) G[k] += Math.max(-14, Math.min(1, y - G[k])) * Math.min(1, w * 9); share[k] = 0; sum[k] = 0; }
  }
}
function lay(d) {
  Object.assign(now, {deep: d.deep, ice: d.ice, lush: d.lush, damp: d.damp, flow: d.flow, photo: d.photo});
  for (let k = 0; k < H.length; k++) { H[k] = d.H[k] / 4; W[k] = d.W[k] < -9000 ? -9999 : d.W[k] / 4; wood[k] = d.wood[k] / 255; } level(); for (let k = 0; k < H.length; k++) G[k] = Math.max(H[k], W[k]);
  still();
  for (const s of STRIPS) { each(s.x, s.z, s.len / 2 + 700, (k, x, z) => { if (!free(x, z)) wood[k] *= .1; }); for (let a = -s.len / 2 - 60; a <= s.len / 2 + 60; a += 5) for (let b = -s.wide / 2 - 10; b <= s.wide / 2 + 10; b += 5) { const [x, z] = world(s, a, b); const k = Math.floor(((x - OX) / (2 * EDGE) + .5) * FINE) * FINE + Math.floor(((z - OZ) / (2 * EDGE) + .5) * FINE); now.deep[k] = map.desert ? Math.max(now.deep[k], 160) : 255; } }          // no trees and no water on a strip
  dampness(); if (map.desert) { fine = d.fine; for (const s of WATERS) s.h = heightAt(s.x, s.z); return build(d); }
  // one hangar of my own at the first strip, everything else where the photo shows it
  const [home] = STRIPS, [hx, hz] = world(home, -120, 54); HOUSES.push({x: hx, z: hz, turn: home.hdg * D, w: 14, l: 17, h: 4.6, kind: 3, roof: 'g'}); for (const [x, z, turn, l, w, h, kind, roof] of REAL) HOUSES.push({x: x + OX, z: z + OZ, turn: turn * D, w, l, h, kind, roof}); settle(); HOUSES.forEach((h, i) => h.seed = i); seat();
  const clear = (x, z, a, b, bare_ = bare) => { for (let i = -a; i <= a; i += 2) for (let j = -b; j <= b; j += 2) if (i * i / a / a + j * j / b / b <= 1) bare_.add(spot(x + i, z + j)); };
  for (const h of HOUSES) clear(h.x, h.z, h.l / 2 + 5, h.l / 2 + 5); { const v = STRIPS.find(s => s.village); for (let a = -150; a < 300; a += 2) for (let b = 20; b < 262; b += 2) { const q = ((a - 60) / 235) ** 2 + ((b - 130) / 128) ** 2, [x, z] = world(v, a - 60, -b); if (q < 1 && hash(Math.floor(x / 4), Math.floor(z / 4)) > .03 + .3 * smooth(.6, 1, q)) bare.add(spot(x, z)); } }
  for (const [n, e, , many] of HAMLETS) clear(n + OX, e + OZ, many * 11, many * 11); for (const [a, b] of OWN) { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 4); for (let k = 0; k <= n; k++) clear(mix(a[0], b[0], k / n), mix(a[1], b[1], k / n), 5, 5); } for (const [x, z, a, b] of YARDS) clear(x + OX, z + OZ, a, b); for (const [x, z, a, b] of GROVES) clear(x + OX, z + OZ, a, b, full); for (const l of LANES) for (let i = 1; i < l.length; i++) { const [p, q] = [l[i - 1], l[i]], n = Math.ceil(Math.hypot(q[0] - p[0], q[1] - p[1]) / 4); for (let k = 0; k <= n; k++) clear(p[0] + (q[0] - p[0]) * k / n + OX, p[1] + (q[1] - p[1]) * k / n + OZ, 4, 4); }
  for (const l of LANES) for (let i = 1; i < l.length; i++) ROADS.push([[l[i - 1][0] + OX, l[i - 1][1] + OZ], [l[i][0] + OX, l[i][1] + OZ], l[0][0] > 0 ? 2.6 : 2.1]); ROADS.push(...OWN);
}
/* ---- Moab: buildings, roads, bridges and power lines of the real place, from open maps */
const BUILT = {bridges: [], fields: [], power: []}, around = new Map(), ways = new Map(), HASH = 64, cell_ = (x, z) => Math.floor(x / HASH) * 65536 + Math.floor(z / HASH);          // around: buildings by square of 64 m, ways: pieces of road by square
const inside = (r, x, z) => { let on = false; for (let i = 0, j = r.length - 2; i < r.length; j = i, i += 2) if (r[i + 1] > z !== r[j + 1] > z && x < (r[j] - r[i]) * (z - r[i + 1]) / (r[j + 1] - r[i + 1]) + r[i]) on = !on; return on; };
const near_ = (r, x, z) => { const vx = r.b[0] - r.a[0], vz = r.b[1] - r.a[1], t = clamp(((x - r.a[0]) * vx + (z - r.a[1]) * vz) / (vx * vx + vz * vz), 0, 1); return Math.hypot(x - r.a[0] - vx * t, z - r.a[1] - vz * t); };
function roadAt(x, z, more = 0) { let best = null; for (const r of ways.get(cell_(x, z)) || []) if (near_(r, x, z) < r.w + more && (!best || r.kind > best.kind)) best = r; return best; }
const roadNear = (x, z, more) => { for (const r of ways.get(cell_(x, z)) || []) if (near_(r, x, z) < r.w + more) return true; return false; };
const root_ = typeof window !== 'undefined' ? window : globalThis;
async function unpackFine(d) {                               // sixteen pictures, one after the other, to need little memory
  if (!d || typeof OffscreenCanvas === 'undefined') return null; const {n, part, tiles: l} = d, o = new Uint8Array(n * n), c = new OffscreenCanvas(part, part).getContext('2d', {willReadFrequently: true}), many = n / part;
  for (let t = 0; t < l.length; t++) { const im = await createImageBitmap(new Blob([Uint8Array.from(atob(l[t]), c => c.charCodeAt(0))], {type: 'image/webp'}), {colorSpaceConversion: 'none'}); c.drawImage(im, 0, 0); im.close(); const px = c.getImageData(0, 0, part, part).data, a = Math.floor(t / many) * part, b = t % many * part; for (let i = 0; i < part; i++) for (let j = 0, k = i * part * 4 + 1, q = (a + i) * n + b; j < part; j++, k += 4) o[q + j] = px[k]; }
  return {n, d: o, most: d.most, bend: d.bend};
}
async function unpackMoab(d) {
  const [h, w, v, wood_, lush, damp, way, roads] = await Promise.all([d.h, d.w, d.v, d.wood, d.lush, d.damp, d.flow, d.roads].map(bytes)), M = (N - 1) / 2 + 1, n = way.length / 3, flow = new Uint8Array(n * 4); for (let k = 0; k < n; k++) for (let q = 0; q < 3; q++) flow[k * 4 + q] = way[k + q * n];
  const twice = a => { const o = new Uint8Array(N * N); for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) { const p = i >> 1, q = j >> 1, p1 = p + (i & 1), q1 = q + (j & 1); o[i * N + j] = (a[p * M + q] + a[p1 * M + q] + a[p * M + q1] + a[p1 * M + q1] + 2) >> 2; } return o; };          // plants are kept every 32 m
  return {flow, H: sums(h), W: sums(w), deep: v, wood: twice(wood_), ice: new Uint8Array(N * N), lush: twice(lush), damp: twice(damp), photo: d.photo, roads, things: d.things, fine: await unpackFine(root_.X1MOABFINE).catch(() => null)};
}
function build(d) {
  const T = d.things, put = (h, reach) => { HOUSES.push(h); for (let i = Math.floor((h.x - reach) / HASH); i <= (h.x + reach) / HASH; i++) for (let j = Math.floor((h.z - reach) / HASH); j <= (h.z + reach) / HASH; j++) { const k = i * 65536 + j; if (!around.has(k)) around.set(k, []); around.get(k).push(h); } }, colour = (c, i) => c ? c.map(v => v / 255) : [[.62, .60, .57], [.47, .40, .35], [.55, .36, .28], [.40, .39, .38], [.70, .68, .64], [.50, .44, .38]][Math.floor(6 * hash(i, 3.1))];
  T.houses.forEach(([x, z, turn, l, w, h, c], i) => { x += OX; z += OZ; if (STRIPS.some(s => inStrip(s, x, z, 4))) return; put({x, z, turn: turn * D, l, w, h, kind: 9, tone: colour(c, i), seed: i}, l / 2); });
  T.blocks.forEach(([x, z, turn, l, w, h, c, ring, tri], i) => { x += OX; z += OZ; if (STRIPS.some(s => inStrip(s, x, z, 4))) return; put({x, z, turn: turn * D, l, w, h, kind: 10, tone: colour(c, i), ring: ring.map((v, k) => v / 10 + (k % 2 ? z : x)), tri, seed: i + 9000}, Math.hypot(l, w) / 2); });
  for (const h of [...HOUSES]) { let y = 1e9, up = -1e9; for (const [a, b] of [[-.45, -.45], [.45, -.45], [.45, .45], [-.45, .45], [0, 0]]) { const c = Math.cos(h.turn), s = Math.sin(h.turn), g = heightAt(h.x + a * h.l * c - b * h.w * s, h.z + a * h.l * s + b * h.w * c); y = Math.min(y, g); up = Math.max(up, g); } h.y = y; h.top = h.kind === 9 ? h.h + h.w * .19 : h.h; h.rock = up - y > h.h + 1.5; }
  { const real_ = HOUSES.filter(h => !h.rock); HOUSES.length = 0; HOUSES.push(...real_); for (const [k, l] of around) around.set(k, l.filter(h => !h.rock)); }          // the maps were partly drawn by a computer that took some boulders on cliffs for houses
  // roads: head has the number of points, half the width and the kind; then the points in half metres
  const all = new DataView(d.roads.buffer), many = all.getUint32(0, true); let p = 4 + many * 4; for (let i = 0; i < many; i++) { const n = all.getUint16(4 + i * 4, true), q = all.getUint16(6 + i * 4, true), w = (q & 255) / 10, kind = q >> 8; let a = null; for (let k = 0; k < n; k++, p += 4) { const b = [all.getInt16(p, true) / 2 + OX, all.getInt16(p + 2, true) / 2 + OZ]; if (a && (a[0] !== b[0] || a[1] !== b[1])) { const r = {a, b, w, kind}, m = w + 2; for (let i_ = Math.floor((Math.min(a[0], b[0]) - m) / HASH); i_ <= (Math.max(a[0], b[0]) + m) / HASH; i_++) for (let j = Math.floor((Math.min(a[1], b[1]) - m) / HASH); j <= (Math.max(a[1], b[1]) + m) / HASH; j++) { const mx = clamp((i_ + .5) * HASH, Math.min(a[0], b[0]), Math.max(a[0], b[0])), k_ = i_ * 65536 + j; if (near_(r, (i_ + .5) * HASH, (j + .5) * HASH) > HASH * .72 + m) continue; if (!ways.has(k_)) ways.set(k_, []); ways.get(k_).push(r); } } a = b; } }
  // bridges carry the road level from bank to bank
  for (const [w, rail, y0, y1, ring] of T.bridges) { const P_ = []; for (let i = 0; i < ring.length; i += 2) P_.push([ring[i] + OX, ring[i + 1] + OZ]); const long = P_.reduce((l, q, i) => i ? l + Math.hypot(q[0] - P_[i - 1][0], q[1] - P_[i - 1][1]) : 0, 0), b = {w, rail, long, points: []}; let at_ = 0; P_.forEach((q, i) => { if (i) at_ += Math.hypot(q[0] - P_[i - 1][0], q[1] - P_[i - 1][1]); b.points.push([q[0], mix(y0, y1, at_ / long) - FLOOR + .5 + Math.min(2.2, long * .01) * Math.sin(Math.PI * at_ / long), q[1]]); }); BUILT.bridges.push(b);
    for (let i = 1; i < b.points.length; i++) { const u = b.points[i - 1], v = b.points[i], l = Math.hypot(v[0] - u[0], v[2] - u[2]); bump({x: (u[0] + v[0]) / 2, z: (u[2] + v[2]) / 2, turn: Math.atan2(v[2] - u[2], v[0] - u[0]), l, w: 2 * w, low: Math.min(u[1], v[1]) - 1.8, top: Math.max(u[1], v[1]) + .3, kind: 12}, l / 2 + w); } }
  for (const [volt, l] of T.power) { const q = []; for (let i = 0; i < l.length; i += 2) q.push([l[i] + OX, heightAt(l[i] + OX, l[i + 1] + OZ), l[i + 1] + OZ]); BUILT.power.push({volt, points: q}); }
  for (const [kind, r] of T.fields) BUILT.fields.push({kind, ring: r.map((v, k) => v + (k % 2 ? OZ : OX))});
  for (const h of HOUSES) for (let c = Math.cos(h.turn), s = Math.sin(h.turn), a = -h.l / 2 - 3; a <= h.l / 2 + 3; a += 3) for (let b = -h.w / 2 - 3; b <= h.w / 2 + 3; b += 3) bare.add(spot(h.x + a * c - b * s, h.z + a * s + b * c));          // no trees in the houses
}
function bump(h, reach) { for (let i = Math.floor((h.x - reach) / HASH); i <= (h.x + reach) / HASH; i++) for (let j = Math.floor((h.z - reach) / HASH); j <= (h.z + reach) / HASH; j++) { const k = i * 65536 + j; if (!around.has(k)) around.set(k, []); around.get(k).push(h); } }          // something solid that is not a house
/* chooses the place and empties everything that belongs to the last one */
function use(id = 'bc') {
  map = MAPS[id] || MAPS.bc; CELL = map.cell; HALF = EDGE / CELL; N = 2 * HALF + 1; FLOOR = map.floor; CRAG = map.crag; H = new Float32Array(N * N); W = new Float32Array(N * N).fill(-9999); G = new Float32Array(N * N); wood = new Float32Array(N * N); damp4 = fine = null; Object.assign(now, {floor: FLOOR, low: map.low, photo: null, deep: null, ice: null, lush: null, damp: null, flow: null});
  for (const l of [STRIPS, WATERS, PLACES, LAKES, HOUSES, ROADS, LAMPS, OWN, BUILT.bridges, BUILT.fields, BUILT.power]) l.length = 0; for (const l of [bare, full, tiles, around, ways]) l.clear();
  const place = (q, water) => { const s = {...q}; s.x += OX; s.z += OZ; s.h = (s.h ?? FLOOR) - FLOOR; s.slope = s.slope || 0; s.app = s.app || 115; s.c = Math.cos(s.hdg * D); s.s = Math.sin(s.hdg * D); s.down = !water && s.slope > .025; return s; };
  STRIPS.push(...map.strips.map(q => place(q))); WATERS.push(...map.waters.map(q => place(q, true))); PLACES.push(...STRIPS, ...WATERS); LAKES.push(...map.lakes.map(l => ({...l, x: l.x + OX, z: l.z + OZ}))); return map;
}
use();
const api = {MAPS, use, get map() { return map; }, get CELL() { return CELL; }, get N() { return N; }, get HALF() { return HALF; }, get H() { return H; }, get W() { return W; }, get G() { return G; }, get wood() { return wood; }, get fine() { return fine; }, set fine(f) { fine = f; }, STRIPS, WATERS, PLACES, HOUSES, ROADS, LAMPS, LAKES, BUILT, ways, HASH, bump, roadAt, EDGE, OX, OZ, TILE, D, heightAt, slopeAt, waterAt, surfaceAt, inStrip, local, world, noise, hash, trees, grow, hits, free, rock, ROCK, ROCKS, smooth, clamp, mix, now, unpack, lay, deepAt, flowAt};
root.X1Land = api; if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);