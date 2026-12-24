/* Water under two floats. Each float is cut into slices; every slice floats, is lifted by the water it pushes down, and is held by its keel.
   Drag on the water follows the tank-test curve of analysis/concept/b3s.py. Axes as in physics.js: x forward, y up, z right. For exploring ideas only. */
(function (root) {
'use strict';
const G = 9.80665, RHO = 1000, D = Math.PI / 180, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), smooth = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
const interp = (x, X, Y) => { if (x <= X[0]) return Y[0]; for (let i = 1; i < X.length; i++) if (x <= X[i]) return Y[i - 1] + (Y[i] - Y[i - 1]) * (x - X[i - 1]) / (X[i] - X[i - 1]); return Y[Y.length - 1]; };
/* ---- small waves of the wind: the same sums are in the picture (WAVES in shaders.js). dir: turn against the wind, len: metres, part of the height */
const WAVES = [[.10, 1.00, .40], [-.42, .62, .24], [.55, .43, .15], [-.95, .29, .09], [.28, .77, .20], [-.16, .36, .11]];
/* height of the waves for a wind in m/s over a lake a few kilometres long, crest to trough, and the longest wave */
const sea = wind => { const u = Math.max(0, wind); return {high: u < 1.5 ? 0 : Math.min(.55, .023 * (u - 1.5) * Math.sqrt(Math.min(1, u / 8))), long: 1.2 + .62 * u}; };
function chop(x, z, t, wind, from) {                  // height of the water against still water, and its slope
  const s = sea(wind); if (!s.high) return [0, 0, 0]; let y = 0, gx = 0, gz = 0; const to = from + Math.PI;
  for (const [dir, len, part] of WAVES) { const L = s.long * len, k = 2 * Math.PI / L, w = Math.sqrt(G * k), cx = Math.cos(to + dir), cz = Math.sin(to + dir), a = s.high * part * .5, f = k * (x * cx + z * cz) - w * t; y += a * Math.sin(f); const c = a * k * Math.cos(f); gx += c * cx; gz += c * cz; }
  return [y, gx, gz];
}
class Floats {
  constructor(f) {
    this.f = f; const n = 11, L = f.fore + f.aft, b = f.beam; this.dx = L * b / n; this.S = [];          // slices from the bow to the stern
    for (let i = 0; i < n; i++) {
      const x = (i + .5) * L / n, front = x <= f.fore, half = Math.max(.02, front ? .5 * (1 - Math.max(0, 1 - x / 1.9) ** 2.4) : .5 - .28 * ((x - f.fore) / f.aft) ** 1.8), keel = front ? .74 * Math.max(0, 1 - x / 3) ** 2.6 : f.step + (x - f.fore) * Math.tan(f.tailUp * D);
      this.S.push({x: (f.fore - x) * b, keel: keel * b, half: half * b, deck: f.depth * b, front});          // x: ahead of the step, keel: above the keel at the step
    }
    this.fill = 1; const full = this.S.reduce((s, q) => s + this.area(q, 9)[0], 0) * this.dx; this.fill = f.volume * b ** 3 / full;
    this.wet = [0, 0]; this.water = 0; this.speed = 0; this.trim = 0; this.hit = 0; this.splash = 0; this.ground = 0; this.rudder = 0; this.down = 1; this.marks = [];
    const c = Math.cos(f.set * D), s = Math.sin(f.set * D), P = f.stepAt;          // the floats point `set` degrees lower than the body
    this.at = this.S.map(q => [P[0] + q.x * c + q.keel * s, P[1] - q.x * s + q.keel * c]); this.fwd = [c, -s]; this.up = [s, c]; this.stern = [P[0] - f.aft * b * c, P[1] + f.aft * b * s + .12];
  }
  area(q, d) {                                          // cross-section below the water for a keel that is d deep: area, half width at the water
    if (d <= 0) return [0, 0]; const slope = Math.tan(this.f.rise * D), v = q.half * slope, h = q.deck - q.keel, e = Math.min(d, h);
    return [this.fill * (e < v ? e * e / slope : q.half * v + 2 * q.half * (e - v)), e < v ? e / slope : d > h ? .1 * q.half : q.half];
  }
  curve(load, v, trim) {                                // N, both floats, from the tank tests
    const f = this.f, b = f.beam; if (load <= 0 || v < .05) return 0; const c = load / 2 / (RHO * G * b ** 3), cv = v / Math.sqrt(G * b), hump = 1 / (5.1 - .78 * (Math.min(c, 2.2) - .9));
    if (cv <= 3.5) return load * hump * interp(cv, [0, .8, 1.4, 2, 2.6, 3.1, 3.5], [0, .04, .22, .72, .97, 1, 1]);
    const x = Math.sqrt(c) / cv, a = interp(x, f.planeX, f.plane6), p = interp(x, f.planeX, f.plane8), fast = 1 / Math.max(.02, a + (p - a) * (clamp(trim, 4, 10) - 6) / 2), y = Math.min(1, (cv - 3.5) / 1.3); return load * ((1 - y) * hump + y * fast);
  }
  /* p: the aircraft. Adds to the forces F and moments M in body axes. Returns the load on the water. All speeds count against the water, so a stream carries the aircraft along (flowAt) */
  push(p, F, M, dt, cmd) {
    const f = this.f, o = p.o, dx = this.dx, R = p.R, cur = o.flowAt ? o.flowAt(p.x[0], p.x[2]) : [0, 0], v = [p.v[0] - cur[0], p.v[1], p.v[2] - cur[1]], W = p.toWorld(p.w), wind = o.wind + .3 * o.gust, from = o.windFrom; this.marks.length = 0; this.hit *= Math.exp(-dt * 3); const hit = this.hit; this.ground = 0;
    let load = 0, lift = 0, aft = 0; const hx = Math.cos(p.hdg), hz = Math.sin(p.hdg), u = v[0] * hx + v[2] * hz; this.wet = [0, 0]; const add = (at, fw) => { const b = p.toBody(fw); F[0] += b[0]; F[1] += b[1]; F[2] += b[2]; M[0] += at[1] * b[2] - at[2] * b[1]; M[1] += at[2] * b[0] - at[0] * b[2]; M[2] += at[0] * b[1] - at[1] * b[0]; };
    const nose = p.theta - f.set * D, trim = nose / D; this.trim = trim; this.speed = Math.max(0, u);
    for (const side of [0, 1]) {
      const z = (side ? 1 : -1) * f.gap / 2; let before = 0, deepest = 0, drive = 0;
      for (let i = 0; i < this.S.length; i++) {
        const q = this.S[i], at = [this.at[i][0], this.at[i][1], z], r = p.toWorld(at), wx = p.x[0] + r[0], wz = p.x[2] + r[2], y = p.x[1] + r[1], over = o.deepAt(wx, wz), still = o.heightAt(wx, wz); if (q.front !== (i && this.S[i - 1].front)) before = 0;
        const pv = [v[0] + W[1] * r[2] - W[2] * r[1], v[1] + W[2] * r[0] - W[0] * r[2], v[2] + W[0] * r[1] - W[1] * r[0]];
        if (over > -.02 || still - y > 2.5) {               // the keel is over land
          const pen = still - y; if (pen > 0) { const n = Math.max(0, 40000 * pen - 6000 * pv[1]), gx = pv[0] + cur[0], gz = pv[2] + cur[1], s = Math.hypot(gx, gz) || 1, k = -.5 * n * Math.min(1, s / .15) / s; add(at, [k * gx, n, k * gz]); load += n; this.ground += n; } before = 0; continue; }
        const calm = smooth(-.3, -2.5, over), [wy] = wind > 1.5 ? chop(wx, wz, p.t, wind * calm, from) : [0], d = still + wy - y, bed = still + over; if (bed > y) { const n = Math.max(0, 40000 * (bed - y) - 6000 * pv[1]), gx = pv[0] + cur[0], gz = pv[2] + cur[1], s = Math.hypot(gx, gz) || 1, k = -.45 * n * Math.min(1, s / .15) / s; add(at, [k * gx, n, k * gz]); load += n; this.ground += n; }
        const [A, hw] = this.area(q, d); if (d <= 0) { before = 0; continue; }
        const c = Math.min(q.half, hw * 1.5), ma = RHO * 1.3 * c * c, sink = -pv[1], vn = Math.max(0, u * Math.sin(Math.max(-.1, nose - (q.front ? 0 : f.tailUp * D) + (q.front && i < 4 ? .10 * (4 - i) : 0))) + .55 * sink);          // water pushed down by this slice
        let n = RHO * G * A * dx; const dry = q.front ? 1 : 1 - .75 * smooth(4, 9, u) ; n *= dry;          // behind the step the water leaves a hollow at speed
        let dyn = Math.max(0, u) * Math.max(0, ma * vn - before) * (q.front ? 1 : .35); before = Math.max(before, ma * vn);
        const slam = sink > 0 && hw < q.half * .98 ? RHO * Math.PI * c * 1.5 / Math.tan(f.rise * D) * sink * sink * dx * .5 : 0, damp = -(RHO * .9 * c * Math.abs(pv[1]) + 900 * hw) * pv[1] * dx;
        n = Math.max(0, n + dyn + slam + damp); lift += n; load += n; this.wet[side] += dx; deepest = Math.max(deepest, d); drive = Math.max(drive, n);
        const s = pv[2] * hx - pv[0] * hz, keep = -(RHO * .55 * d * Math.abs(s) + RHO * .30 * d * Math.abs(u)) * s * dx;          // the keel does not like to slide sideways
        add(at, [-keep * hz, n, keep * hx]);
        if (slam + dyn * .15 > 900 && sink > .35) this.hit = Math.max(this.hit, sink * Math.min(1, d / .1));
        this.marks.push([wx, wz, 2 * hw, d, sink, n / dx, side, i]);
      }
    }
    // drag of the water, as measured in the tank, and a little more when the nose is too high or too low
    const water = Math.max(0, lift), off = Math.max(0, Math.abs(trim - 7) - 3) / 5, back = f.worse * this.curve(water, Math.abs(u), trim) * (1 + off * off) * (u > 0 ? 1 : 1.5) + (water ? 60 * Math.abs(u) : 0) * smooth(2, .3, Math.abs(u));
    if (water) { const at = [f.stepAt[0] + .3 * f.beam, f.stepAt[1] + .12, 0], k = -Math.sign(u) * back, both = this.wet[0] + this.wet[1]; for (const side of [0, 1]) add([at[0], at[1], (side ? 1 : -1) * f.gap / 2], [k * hx * this.wet[side] / both, 0, k * hz * this.wet[side] / both]); aft = back; }
    // water rudders at the sterns: down when slow, up for take-off and landing
    if (o.easy && u > 7) p.c.waterRudder = false; else if (o.easy && u < 5 && p.c.throttle < .5) p.c.waterRudder = true;          // easy handling lifts them for take-off and lowers them after landing
    this.down += clamp((p.c.waterRudder ? 1 : 0) - this.down, -dt / .8, dt / .8);
    if (this.down > .1 && this.wet[0] + this.wet[1]) { const r = p.toWorld([this.stern[0], this.stern[1], 0]), slip = (v[2] + W[0] * r[1] - W[1] * r[0]) * hx - (v[0] + W[1] * r[2] - W[2] * r[1]) * hz, a = clamp(-28 * D * (cmd.rudder - (o.easy ? p.pull : 0)) - Math.atan2(slip, Math.max(.6, Math.abs(u))) * Math.sign(u || 1), -.5, .5), force = clamp(.5 * RHO * (u * u + .12 * Math.max(0, p.rpm)) * .085 * this.down * 2.6 * a, -2600, 2600); add([this.stern[0], this.stern[1] - .15, 0], [-force * hz, 0, force * hx]); }
    if (this.hit > hit + .05) this.splash = Math.max(this.splash, this.hit * Math.min(1, .35 + u / 25));          // for the picture and the sound: how hard it hit the water since they last looked
    this.water = water; this.drag = aft; return load;
  }
}
const api = {Floats, chop, sea, WAVES}; root.X1Floats = api; if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
