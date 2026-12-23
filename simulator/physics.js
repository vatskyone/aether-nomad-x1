/* Portage flight physics. Same thrust, drag and rolling formulas as analysis/concept/core.py, turned into a moving aircraft.
   World and body axes: x forward (east), y up, z right (south). SI units. Runs in a browser and in Node (see test.js).
   For exploring ideas only. It is not a training device and does not show how the real aircraft would handle. */
(function (root) {
'use strict';
const G = 9.80665, RHO0 = 1.225, KT = 0.514444, D = Math.PI / 180;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * clamp(t, 0, 1);
const MU = {'paved': .03, 'short grass': .05, 'long grass': .10, 'gravel': .06, 'rough dirt track': .06, 'firm sand': .08, 'soft wet ground': .18, 'soft sand': .22};
const FIRM = ['paved', 'short grass'];
const BUMP = {'paved': 0, 'short grass': .010, 'long grass': .02, 'gravel': .015, 'rough dirt track': .035, 'firm sand': .008, 'soft wet ground': .015, 'soft sand': .02};

const density = (h, dT) => { const t = 288.15 - .0065 * h; return 101325 * Math.pow(t / 288.15, 5.2559) / (287.053 * (t + dT)); };
const powerFactor = rho => { const s = rho / RHO0; return Math.max(0, s - (1 - s) / 7.55); };
function thrust(p, v, rho, a) {                       // p: shaft power, W
  const x = Math.min(1, v / 45), eta = (a.auto ? .72 + .16 * x : .64 + .21 * x) * a.install;
  const hold = a.auto ? 1 : .80 + .20 * Math.min(1, v / 60), pw = p * eta * hold;
  if (pw <= 0) return 0;
  const k = pw / (2 * rho * Math.PI * a.propD ** 2 / 4);
  let u = Math.max(v, Math.cbrt(k)) + .3 * v;
  for (let i = 0; i < 10; i++) u -= (u ** 3 - v * u * u - k) / (3 * u * u - 2 * v * u);
  return pw / u;
}
function rolling(surface, a, m) {
  const mu = MU[surface];
  return FIRM.includes(surface) ? mu : .04 + (mu - .04) * (m / 920) * .1 / (a.tyre[0] * a.tyre[1]);
}
/* lift, drag for body angle of attack al (rad) and flap angle in degrees */
function flapped(a, deg) {
  const t = deg / 20;
  return t <= 1 ? {max: mix(a.clClean, a.clTo, t), dcd: a.dcdTo * t} : {max: mix(a.clTo, a.clLd, t - 1), dcd: mix(a.dcdTo, a.dcdLd, t - 1)};
}
function polar(a, al, deg, height) {
  const f = flapped(a, deg), ar = a.b * a.b / a.s, slope = 2 * Math.PI * ar / (2 + Math.sqrt(4 + ar * ar)), cl0 = .35 + f.max - a.clClean;
  const stall = (f.max - cl0) / slope;
  let cl = cl0 + slope * al, sep = 0;
  if (al > stall) { sep = clamp((al - stall) / (10 * D), 0, 1); cl = f.max * (1 - .35 * sep) * (al > .6 ? Math.max(0, Math.cos(al)) : 1); }
  const low = -.9 / slope - cl0 / slope; if (al < low) cl = -.9;
  const r = (16 * Math.max(1, height) / a.b) ** 2, ground = r / (1 + r);
  return {cl, cd: a.f0 / a.s + f.dcd + ground * cl * cl / (Math.PI * ar * a.e) + .35 * sep + (al > .4 ? 1.2 * Math.sin(al) ** 2 : 0), stall, sep};
}

class Plane {
  constructor(version, o = {}) {
    this.a = version; this.o = Object.assign({people: 140, bags: 40, fuel: 90, surfaceAt: () => 'short grass', heightAt: () => 0, waterAt: () => false, elevation: 0, dT: 0,
      wind: 0, windFrom: 0, gust: 0, wet: false, easy: true, seed: 5}, o);
    this.fuel = this.o.fuel; this.c = {stick: 0, roll: 0, rudder: 0, throttle: 0, flap: 0, brake: 0, tailDown: true, trim: 0, hold: null};
    this.flap = 0; this.tail = 1; this.tailPart = 1; this.rpm = 0; this.t = 0; this.gustV = [0, 0, 0]; this.rnd = this.o.seed; this.ev = []; this.wasAir = false; this.crash = null; this.assist = {theta: null, hdg: null, i: 0};
    Object.assign(this, {V: 0, agl: 0, al: 0, be: 0, stall: .22, cl: 0, thrustN: 0, gforce: 1, wind: [0, 0, 0], ias: 0, onGround: true, contact: 7, compress: [0, 0, 0], lph: 0, power: 0, surface: 'short grass', dt: 1 / 240, moved: {stick: 0, roll: 0, rudder: 0}, turns: 750, inlet: 12, load: 1, gMax: 1, gMin: 1});
    this.place(0, 0, 0);
  }
  random() { this.rnd = (this.rnd * 16807) % 2147483647; return this.rnd / 2147483647; }
  get mass() { return this.a.empty + this.o.people + this.o.bags + this.fuel * this.a.fuelDensity; }
  geometry() {
    const a = this.a, X = x => a.cg[0] - x, Y = z => z - a.cg[1];
    const down = [X(a.tail[0]), Y(a.tail[1])], up = [X(6.72), Y(1.31)];          // folded: the skid is the lowest point
    return {main: [X(a.mainX), Y(0), a.track / 2], tail: [mix(up[0], down[0], this.tail), mix(up[1], down[1], this.tail)], prop: [X(a.prop[0]), Y(a.prop[1])], tip: [X(2.4), Y(a.wing[1] + .15), a.b / 2]};
  }
  place(x, z, hdg, height = 0, speed = 0) {              // hdg: radians, 0 = +x, positive to the right
    const g = this.geometry(), nose = height > 0 ? .03 : Math.atan2(g.tail[1] - g.main[1], g.main[0] - g.tail[0]);
    this.x = [x, this.o.heightAt(x, z) + (height || -(g.main[1] * Math.cos(nose) + g.main[0] * Math.sin(nose)) - .05), z];
    this.v = [speed * Math.cos(hdg), 0, speed * Math.sin(hdg)]; this.w = [0, 0, 0];
    const cy = Math.cos(-hdg / 2), sy = Math.sin(-hdg / 2), cz = Math.cos(nose / 2), sz = Math.sin(nose / 2);
    this.q = [cy * cz, sy * sz, sy * cz, cy * sz]; this.start = [x, z]; this.lift = null; this.over15 = null; this.touch = null; this.wasAir = height > 0; this.airT = height > 0 ? 9 : 0; this.matrix();
  }
  matrix() {
    const [w, x, y, z] = this.q;                          // columns: forward, up, right
    this.R = [[1 - 2 * (y * y + z * z), 2 * (x * y + w * z), 2 * (x * z - w * y)], [2 * (x * y - w * z), 1 - 2 * (x * x + z * z), 2 * (y * z + w * x)], [2 * (x * z + w * y), 2 * (y * z - w * x), 1 - 2 * (x * x + y * y)]];
    const [f, u, r] = this.R;
    this.theta = Math.asin(clamp(f[1], -1, 1)); this.phi = Math.atan2(-r[1], u[1]); this.hdg = Math.atan2(f[2], f[0]);
  }
  toWorld(b) { const [f, u, r] = this.R; return [0, 1, 2].map(i => f[i] * b[0] + u[i] * b[1] + r[i] * b[2]); }
  toBody(w) { return this.R.map(c => c[0] * w[0] + c[1] * w[1] + c[2] * w[2]); }
  windNow(agl) {
    const o = this.o, k = (.75 + .25 * clamp(agl / 30, 0, 1)) * o.wind, to = o.windFrom + Math.PI;
    return [k * Math.cos(to) + this.gustV[0], this.gustV[1] * clamp(agl / 15, .1, 1), k * Math.sin(to) + this.gustV[2]];
  }
  helped(al, be, stall, qbar) {                           // easy handling: holds pitch, levels the wings, keeps the ball centred
    const c = this.c, s = this.assist; let {stick, roll, rudder} = c; stick += c.trim;
    const wy = this.w[1], on = this.onGround;
    if (!this.o.easy) return {stick, roll, rudder};
    if (on) {
      s.theta = null; s.i = 0;
      if (Math.abs(rudder) > .02 || s.hdg === null) s.hdg = this.hdg;
      let e = this.hdg - s.hdg; e = Math.atan2(Math.sin(e), Math.cos(e));
      if (Math.abs(rudder) <= .02) rudder = clamp(-4 * e + 2.2 * wy, -1, 1);
      roll = clamp(roll - 3 * this.phi - .8 * this.w[0], -1, 1);
    } else {
      s.hdg = null; if (s.theta === null) s.theta = this.theta;
      if (c.hold !== null && Math.abs(c.stick) < .03) {      // hold height: gentle climb or descent back to it; stick moves set a new height
        const up = clamp(.12 * (c.hold - this.x[1]), -3, 3); stick = clamp(2.5 * (up - this.v[1]) / Math.max(20, this.V), -.4, .4);
      } else if (c.hold !== null) c.hold = this.x[1] + 2 * this.v[1];
      s.theta = clamp(s.theta + stick * 14 * D * this.dt, -25 * D, 22 * D);
      s.theta = clamp(s.theta, this.theta - 8 * D, this.theta + 8 * D);
      let e = s.theta - this.theta; s.i = clamp(s.i + e * this.dt * 2.2, -.7, .7);
      stick = clamp(4.5 * e + s.i - 1.0 * this.w[2], -1, 1);
      if (al > stall - 2.5 * D) { stick = Math.min(stick, .55 - 9 * (al - stall + 2.5 * D)); s.theta = Math.min(s.theta, this.theta + .01); }
      const want = roll * 42 * D; roll = clamp(2.2 * (want - this.phi) - .7 * this.w[0], -1, 1);
      rudder = clamp(rudder + 2.0 * be + 1.0 * (wy + G / Math.max(15, Math.hypot(...this.v)) * Math.sin(this.phi)), -1, 1);
    }
    return {stick: clamp(stick, -1, 1), roll, rudder};
  }
  step(dt) {
    if (this.crash) return;
    this.dt = dt; this.t += dt;
    const a = this.a, o = this.o, c = this.c, m = this.mass, gnd = o.heightAt(this.x[0], this.x[2]), agl = this.x[1] - gnd + this.geometry().main[1];
    this.flap += clamp(c.flap - this.flap, -12 * dt, 12 * dt);
    this.tailPart = clamp(this.tailPart + (c.tailDown ? 1 : -1) * dt / 2.5, 0, 1); this.tail = this.tailPart;
    for (let i = 0; i < 3; i++) this.gustV[i] += -this.gustV[i] * dt / 2.2 + o.gust * .5 * Math.sqrt(2 * dt / 2.2) * (this.random() + this.random() + this.random() - 1.5) * 2 * (i === 1 ? .6 : 1);
    this.rho = density(o.elevation + this.x[1], o.dT);
    const wind = this.windNow(agl), air = this.toBody(this.v.map((v, i) => v - wind[i])), V = Math.hypot(...air) || 1e-6;
    const al = Math.atan2(-air[1], Math.max(.01, air[0])), be = V > 2 ? Math.asin(clamp(air[2] / V, -1, 1)) : 0, qb = .5 * this.rho * V * V;
    const P = polar(a, al, this.flap, agl + a.wing[1]);
    // engine
    this.rpm += clamp((this.fuel > 0 ? c.throttle : 0) - this.rpm, -1.2 * dt, .7 * dt);
    const pw = a.pTo * powerFactor(this.rho) * this.rpm; this.power = pw;
    const T = thrust(pw * 1000, Math.max(0, air[0]), this.rho, a) / (this.onGround ? 1.08 : 1) -   // real ground runs come out about 8 % longer than ideal ones
      (this.rpm < .05 ? .12 * qb : 0);
    const share = clamp(pw / a.pMc, .2, 1.25), sfc = a.bsfc * (1 + 1.2 * (share - .7) ** 2);
    this.lph = this.rpm > .02 ? Math.max(5, pw * sfc / a.fuelDensity) : 0; this.fuel = Math.max(0, this.fuel - this.lph * dt / 3600);
    // air forces
    const L = qb * a.s * P.cl * Math.cos(be), Dr = qb * (a.s * P.cd + a.tailDrag * this.tail), F = [T, 0, 0], M = [0, 0, 0];
    F[0] += L * Math.sin(al) - Dr * air[0] / V; F[1] += L * Math.cos(al) - Dr * air[1] / V; F[2] += -Dr * air[2] / V - qb * a.s * .45 * be;
    const cmd = this.helped(al, be, P.stall, qb), wash = Math.max(0, T) / (Math.PI * a.propD ** 2 / 4), qt = qb + .75 * wash, half = 1 / (2 * Math.max(8, V));
    this.moved = cmd;
    M[2] += a.s * a.chord * (-.7 * qb * (al - 2.5 * D) + .30 * qt * cmd.stick) - 16 * qb * a.s * a.chord ** 2 * half * this.w[2];
    M[0] += qb * a.s * a.b * (.040 * cmd.roll - .06 * be) - .50 * qb * a.s * a.b ** 2 * half * this.w[0] + (P.sep > 0 ? qb * a.s * a.b * .012 * P.sep * Math.sin(this.t * 1.7) : 0);
    M[1] -= qb * a.s * a.b * (a.cnBeta * be) + qt * a.s * a.b * .020 * a.sv / 1.7 * cmd.rudder - qb * a.s * a.b * .006 * cmd.roll + .11 * qb * a.s * a.b ** 2 * half * this.w[1] * 1;
    // ground
    const g = this.geometry(), pts = [[g.main[0], g.main[1], -g.main[2], 1], [g.main[0], g.main[1], g.main[2], 1], [g.tail[0], g.tail[1], 0, 0]];
    const hold = o.easy ? clamp((this.theta - 2 * D) / (6 * D), 0, 1) : 1;      // easy handling: brakes ease off while the tail is high
    let load = 0, contact = 0; this.compress = [0, 0, 0]; const vsink = -this.v[1];
    this.surface = o.surfaceAt(this.x[0], this.x[2]);
    pts.forEach((p, i) => {
      const r = this.toWorld(p), wx = this.x[0] + r[0], wz = this.x[2] + r[2], surf = o.surfaceAt(wx, wz), b = BUMP[surf];
      const h = o.heightAt(wx, wz) + b * (Math.sin(wx * 1.3 + i) * Math.sin(wz * 1.7) + .5 * Math.sin(wx * 3.1 + 2 * i)), d = h - (this.x[1] + r[1]);
      if (d <= 0) return;
      const wv = this.toWorld(this.w), pv = [this.v[0] + wv[1] * r[2] - wv[2] * r[1], this.v[1] + wv[2] * r[0] - wv[0] * r[2], this.v[2] + wv[0] * r[1] - wv[1] * r[0]];
      const k = p[3] ? 52000 : 22000, cc = p[3] ? 4600 : 1700, stop = p[3] && d > .30 ? 4e5 * (d - .30) : 0, n = Math.max(0, k * d - cc * pv[1] + stop);
      this.compress[i] = Math.min(d, .34); load += n; contact |= 1 << i;
      const steer = p[3] ? 0 : (this.tail > .5 ? -.45 * cmd.rudder : 0), hd = this.hdg + steer, fx = Math.cos(hd), fz = Math.sin(hd), vl = pv[0] * fx + pv[2] * fz, vs = -pv[0] * fz + pv[2] * fx;
      const skid = !p[3] && this.tail < .5, wet = o.wet ? .65 : 1, grip = (surf === 'paved' ? .30 : .19) * wet;
      const roll = skid ? .35 : rolling(surf, a, m), mu = p[3] ? Math.max(roll, mix(roll, Math.max(grip, roll + .06), c.brake * hold)) : roll;
      const fl = -n * mu * Math.tanh(vl / .25), fs = -n * (p[3] ? .55 : .45) * wet * Math.tanh(vs / (.10 * Math.abs(vl) + .35)), fw = [fl * fx - fs * fz, n, fl * fz + fs * fx], fb = this.toBody(fw);
      for (let j = 0; j < 3; j++) F[j] += fb[j];
      M[0] += p[1] * fb[2] - p[2] * fb[1]; M[1] += p[2] * fb[0] - p[0] * fb[2]; M[2] += p[0] * fb[1] - p[1] * fb[0];
    });
    this.onGround = (contact & 3) > 0; this.contact = contact;
    const k = m / 900, I = [1350 * k, 2800 * k, 1750 * k], w = this.w, Fw = this.toWorld(F);
    const dw = [(M[0] - (I[2] - I[1]) * w[1] * w[2]) / I[0], (M[1] - (I[0] - I[2]) * w[2] * w[0]) / I[1], (M[2] - (I[1] - I[0]) * w[0] * w[1]) / I[2]];
    for (let i = 0; i < 3; i++) { this.v[i] += dt * (Fw[i] / m - (i === 1 ? G : 0)); this.w[i] = clamp(w[i] + dt * dw[i], -4, 4); }
    for (let i = 0; i < 3; i++) this.x[i] += dt * this.v[i];
    const [q0, q1, q2, q3] = this.q, [p, y, z] = this.w, h = dt / 2, q = [q0 - h * (q1 * p + q2 * y + q3 * z), q1 + h * (q0 * p + q2 * z - q3 * y), q2 + h * (q0 * y - q1 * z + q3 * p), q3 + h * (q0 * z + q1 * y - q2 * p)], n = Math.hypot(...q);
    this.q = q.map(e => e / n); this.matrix();
    Object.assign(this, {V, al, be, agl, stall: P.stall, cl: P.cl, thrustN: T, gforce: (L + load) / (m * G), wind, ias: V * Math.sqrt(this.rho / RHO0)});
    // instruments: a simple estimate of engine speed and inlet pressure, for display and sound only
    const part = Math.cbrt(Math.max(0, this.rpm)), full = 2700, turns = this.rpm < .02 ? (this.fuel > 0 ? 750 : 0) : a.auto ? Math.min(c.throttle > .85 ? full : 2450, full * 1.12 * part * (.88 + .12 * Math.min(1, V / 40))) : full * part * (.82 + .18 * Math.min(1, V / 58));
    this.turns += (Math.max(this.fuel > 0 ? 750 : 0, turns) - this.turns) * Math.min(1, 3 * dt);
    this.inlet = 29.92 * this.rho / RHO0 * (this.rpm < .02 ? .38 : .42 + .55 * this.rpm);
    this.load = L / (m * G); if (this.wasAir && this.airT > .5) { this.gMax = Math.max(this.gMax, this.load); this.gMin = Math.min(this.gMin, this.load); if (this.load > 5.7 || this.load < -2.25) this.crash = 'The wing would break at ' + this.load.toFixed(1) + ' g. It is planned for 3.8, with a safety factor of 1.5.'; }
    this.watch(dt, vsink, g);
  }
  watch(dt, sink, g) {
    const gs = Math.hypot(this.v[0], this.v[2]), dist = p => Math.hypot(this.x[0] - p[0], this.x[2] - p[1]);
    if (this.onGround) {
      if (this.wasAir && this.airT > 1.2) { this.touch = {at: [this.x[0], this.x[2]], sink, kt: this.V / KT, surface: this.surface, done: false}; this.ev.push({type: 'touch', sink, surface: this.surface}); if (sink > 5.5) this.crash = 'The legs broke: you came down at ' + sink.toFixed(1) + ' m/s.'; }
      this.airT = 0; this.wasAir = false;
      if (this.touch && !this.touch.done && gs < .8) { this.touch.done = true; this.touch.run = dist(this.touch.at); this.ev.push({type: 'stopped', ...this.touch}); this.start = [this.x[0], this.x[2]]; this.lift = null; this.over15 = null; }
      if (!this.touch && gs < .3 && this.c.throttle < .1) this.start = [this.x[0], this.x[2]];
    } else {
      this.airT += dt;
      if (this.airT > 1.2 && !this.wasAir) { this.wasAir = true; if (!this.touch || this.touch.done) { this.lift = this.liftAt; this.ev.push({type: 'lift', run: this.lift, kt: this.V / KT, surface: this.liftSurface}); } this.touch = null; }
      if (this.lift && !this.over15 && this.agl > 15.24) { this.over15 = dist(this.start); this.ev.push({type: 'over15', dist: this.over15}); }
    }
    if (this.onGround) { this.liftAt = dist(this.start); this.liftSurface = this.surface; }
    const low = b => { const r = this.toWorld(b); return this.x[1] + r[1] - this.o.heightAt(this.x[0] + r[0], this.x[2] + r[2]); };
    if (low([g.prop[0], g.prop[1] - this.a.propD / 2, 0]) < 0) this.crash = 'The propeller hit the ground. Pull back gently when you brake.';
    for (const s of [-1, 1]) if (low([g.tip[0], g.tip[1], s * g.tip[2]]) < 0) this.crash = 'A wing tip hit the ground.';
    if (low([0, -.6, 0]) < 0) this.crash = 'You hit the ground.';
    if (this.agl < .1 && this.o.waterAt(this.x[0], this.x[2])) this.crash = 'You are in the lake. This version has no floats yet.';
  }
}
const api = {Plane, density, powerFactor, thrust, polar, rolling, MU, G, KT, RHO0, clamp, mix};
root.X1Physics = api;
if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
