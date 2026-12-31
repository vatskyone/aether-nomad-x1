/* Portage flight physics. Same thrust, drag and rolling formulas as analysis/concept/core.py, turned into a moving aircraft.
   World and body axes: x forward (east), y up, z right (south). SI units. Runs in a browser and in Node (see test.js).
   For exploring ideas only. It is not a training device and does not show how the real aircraft would handle. */
(function (root) {
'use strict';
const {Floats} = root.X1Floats || require('./floats.js');
const G = 9.80665, RHO0 = 1.225, KT = 0.514444, D = Math.PI / 180;
const clamp = (x, a, b) => Math.min(b, Math.max(a, x)), mix = (a, b, t) => a + (b - a) * clamp(t, 0, 1);
const MU = {'paved': .03, 'short grass': .05, 'long grass': .10, 'gravel': .06, 'rough dirt track': .06, 'firm sand': .08, 'soft wet ground': .18, 'soft sand': .22, 'snow': .10};
const FIRM = ['paved', 'short grass'];
const BUMP = {'paved': 0, 'short grass': .010, 'long grass': .02, 'gravel': .015, 'rough dirt track': .035, 'firm sand': .008, 'soft wet ground': .015, 'soft sand': .02, 'snow': .012};

const density = (h, dT) => { const t = 288.15 - .0065 * h; return 101325 * Math.pow(t / 288.15, 5.2559) / (287.053 * (t + dT)); };
const powerFactor = (rho, high) => { let s = rho / RHO0; if (high) s = Math.min(1, s / (density(high, 0) / RHO0)); return Math.max(0, s - (1 - s) / 7.55); };          // high: up to this height in m a turbo gives back the air that is missing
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

/* the wing in six sections: place along the half span, share of the lift, twist in degrees (the tips are set a little lower, so that they stall last) */
const PANELS = [[-5 / 6, .115, -1.07], [-.5, .18, 0], [-1 / 6, .205, .6], [1 / 6, .205, .6], [.5, .18, 0], [5 / 6, .115, -1.07]];
class Plane {
  constructor(version, o = {}) {
    this.a = version; this.o = Object.assign({people: 140, bags: 40, fuel: 90, surfaceAt: () => 'short grass', heightAt: () => 0, slopeAt: () => [0, 0], hits: () => null, waterAt: () => false, deepAt: () => 9, elevation: 0, dT: 0,
      wind: 0, windFrom: 0, gust: 0, wet: false, easy: true, seed: 5}, o);
    this.fuel = this.o.fuel; this.c = {stick: 0, roll: 0, rudder: 0, throttle: 0, flap: 0, brake: 0, turbo: !!o.turbo, tailDown: true, trim: 0, hold: null, waterRudder: true};
    this.floats = version.floats ? new Floats(version.floats) : null;
    this.caster = 0; this.held = true; this.flap = 0; this.tail = this.tailPart = version.floats ? 0 : 1; this.c.tailDown = !version.floats; this.rpm = 0; this.t = 0; this.gustV = [0, 0, 0, 0]; this.grip = [[0, 0], [0, 0], [0, 0]]; this.lee = [0, 1]; this.n = 0; this.rnd = this.o.seed; this.ev = []; this.wasAir = false; this.crash = null; this.assist = {theta: null, hdg: null, dir: null, i: 0};
    Object.assign(this, {V: 0, agl: 0, al: 0, be: 0, stall: .22, cl: 0, thrustN: 0, gforce: 1, wind: [0, 0, 0], ias: 0, onGround: true, contact: 7, compress: [0, 0, 0], lph: 0, power: 0, surface: 'short grass', dt: 1 / 240, moved: {stick: 0, roll: 0, rudder: 0}, turns: 750, inlet: 12, load: 1, gMax: 1, gMin: 1, pull: 0, twist: 0});
    this.place(0, 0, 0);
  }
  random() { this.rnd = (this.rnd * 16807) % 2147483647; return this.rnd / 2147483647; }
  get boost() { return this.c.turbo && this.a.turbo ? this.a.turbo : null; }
  get mass() { return this.a.empty + (this.boost ? this.boost.kg : 0) + this.o.people + this.o.bags + this.fuel * this.a.fuelDensity; }
  geometry() {
    const a = this.a, X = x => a.cg[0] - x, Y = z => z - a.cg[1];
    const down = [X(a.tail[0]), Y(a.tail[1])], up = [X(6.72), Y(1.31)];          // folded: the skid is the lowest point
    return {main: a.floats ? [a.floats.stepAt[0], a.floats.stepAt[1], a.floats.gap / 2] : [X(a.mainX), Y(a.legs ? -a.legs.free : 0), a.track / 2], tail: [mix(up[0], down[0], this.tail), mix(up[1], down[1], this.tail)], prop: [X(a.prop[0]), Y(a.prop[1])], tip: [X(2.4), Y(a.wing[1] + .15), a.b / 2]};
  }
  turned(v, dt) {                                       // the tail wheel turns freely: it trails behind the way the tail moves. Radians, seen from the nose, clockwise from above
    const c = Math.cos(this.hdg), s = Math.sin(this.hdg), f = v[0] * c + v[2] * s, o = v[2] * c - v[0] * s, V = Math.hypot(f, o); if (V < .03) return this.caster; const e = Math.atan2(o, f) - this.caster; return this.caster + Math.atan2(Math.sin(e), Math.cos(e)) * Math.min(1, dt * V / .08);
  }
  place(x, z, hdg, height = 0, speed = 0) {              // hdg: radians, 0 = +x, positive to the right
    const g = this.geometry(), [gx, gz] = this.o.slopeAt(x, z), hill = height > 0 ? 0 : Math.atan(gx * Math.cos(hdg) + gz * Math.sin(hdg)), nose = height > 0 ? .03 : hill + Math.atan2(g.tail[1] - g.main[1], g.main[0] - g.tail[0]);
    this.x = [x, this.o.heightAt(x, z) + (height || (-(g.main[1] * Math.cos(nose - hill) + g.main[0] * Math.sin(nose - hill)) - .05) / Math.cos(hill)), z];
    this.v = [speed * Math.cos(hdg), 0, speed * Math.sin(hdg)]; this.w = [0, 0, 0];
    const cy = Math.cos(-hdg / 2), sy = Math.sin(-hdg / 2), cz = Math.cos(nose / 2), sz = Math.sin(nose / 2);
    this.q = [cy * cz, sy * sz, sy * cz, cy * sz]; if (this.floats) this.settle(height, hdg); this.start = [x, z]; this.lift = null; this.over15 = null; this.touch = null; this.wasAir = height > 0; this.airT = height > 0 ? 9 : 0; this.matrix();
  }
  settle(height, hdg) {                                  // on the water: at the height and nose angle at which it floats
    const f = this.a.floats, n = height > 0 ? .03 : (f.set + f.rest) * D; this.q = [Math.cos(-hdg / 2) * Math.cos(n / 2), Math.sin(-hdg / 2) * Math.sin(n / 2), Math.sin(-hdg / 2) * Math.cos(n / 2), Math.cos(-hdg / 2) * Math.sin(n / 2)];
    if (!height) this.x[1] = this.o.heightAt(this.x[0], this.x[2]) - (f.stepAt[0] * Math.sin(n) + f.stepAt[1] * Math.cos(n)) - f.draft * Math.sqrt(this.mass / this.a.mtow);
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
    const wx = k * Math.cos(to), wz = k * Math.sin(to), rough = this.lee[1];
    // air follows the ground: it rises in front of a hill and sinks behind it, where it is also rougher
    return [wx + this.gustV[0] * rough, (this.gustV[1] * rough + this.lee[0]) * clamp(agl / 15, .1, 1), wz + this.gustV[2] * rough];
  }
  overHills(agl) {
    const o = this.o, to = o.windFrom + Math.PI, c = Math.cos(to), k = Math.sin(to), r = 160, [x, , z] = this.x, rise = (o.heightAt(x + r * c, z + r * k) - o.heightAt(x - r * c, z - r * k)) / (2 * r), fade = Math.exp(-Math.max(0, agl) / 380);
    this.lee = [clamp(o.wind * rise * .8 * fade, -5, 5), 1 + clamp(-rise * o.wind * .35, 0, 1.6) * fade];
  }
  helped(al, be, stall, qbar) {                           // easy handling: holds pitch, levels the wings, keeps the ball centred
    const c = this.c, s = this.assist; let {stick, roll, rudder} = c; stick += c.trim;
    const wy = this.w[1], on = this.onGround;
    if (!this.o.easy) return {stick, roll, rudder};
    if (on) {
      s.theta = null; s.i = 0; s.dir = null;
      if (Math.abs(rudder) > .02 || s.hdg === null) s.hdg = this.hdg;
      let e = this.hdg - s.hdg; e = Math.atan2(Math.sin(e), Math.cos(e));
      if (Math.abs(rudder) <= .02) rudder = clamp(-4 * e + 2.2 * wy + this.pull, -1, 1); else rudder = clamp(rudder + this.pull, -1, 1);
      roll = clamp(roll - 3 * this.phi - .8 * this.w[0], -1, 1);
      if (this.floats) { if (Math.abs(c.rudder) > .02) rudder *= 1 - .72 * clamp((this.V - 4.5) / 4, 0, 1); const nose = this.theta / D - this.a.floats.set, calm = -1.6 * this.w[2], free = Math.abs(c.stick) < .05 && this.V > 6; if (free) stick = c.trim + .22 * ((this.V < 21 ? 6.5 : 5.5) - nose); stick = Math.min(stick + calm, .30 * (10.5 - nose)); stick = Math.max(stick, .30 * (1.5 - nose)); }          // on the water it keeps the bows out and the tail dry, and stops rocking
    } else {
      s.hdg = null; if (s.theta === null) s.theta = this.floats && this.airT < 1 ? Math.min(this.theta, 7 * D) : this.theta;
      if (c.hold !== null && Math.abs(c.stick) < .03) {      // hold height: gentle climb or descent back to it; stick moves set a new height
        const up = clamp(.12 * (c.hold - this.x[1]), -3, 3); stick = clamp(2.5 * (up - this.v[1]) / Math.max(20, this.V), -.4, .4);
      } else if (c.hold !== null) c.hold = this.x[1] + 2 * this.v[1];
      s.theta = clamp(s.theta + stick * 14 * D * this.dt, -25 * D, 22 * D);
      s.theta = clamp(s.theta, this.theta - 8 * D, this.theta + 8 * D);
      let e = s.theta - this.theta; s.i = clamp(s.i + e * this.dt * 2.2, -.7, .7);
      stick = clamp(4.5 * e + s.i - 1.0 * this.w[2], -1, 1);
      if (al > stall - 2.5 * D) { stick = Math.min(stick, .55 - 9 * (al - stall + 2.5 * D)); s.theta = Math.min(s.theta, this.theta + .01); }
      let want = roll * 42 * D;                               // hands off and nearly level: it also keeps its direction
      if (Math.abs(c.roll) > .03 || Math.abs(c.rudder) > .03) s.dir = null; else if (s.dir === null && Math.abs(this.phi) < 4 * D) s.dir = this.hdg;
      if (s.dir !== null) want = clamp(1.1 * Math.atan2(Math.sin(s.dir - this.hdg), Math.cos(s.dir - this.hdg)), -7 * D, 7 * D);
      roll = clamp(2.6 * (want - this.phi) - .7 * this.w[0] + this.twist, -1, 1);
      const track = Math.atan2(this.v[2], this.v[0]), crab = Math.atan2(Math.sin(track - this.hdg), Math.cos(track - this.hdg)), low = Math.hypot(this.v[0], this.v[2]) > 12 ? clamp((4.5 - this.agl) / 3, 0, 1) : 0;   // just above the ground it points the wheels along the path
      rudder = clamp(rudder + this.pull + mix(2.0 * be, 2.6 * crab, low) + 1.0 * (wy + G / Math.max(15, Math.hypot(...this.v)) * Math.sin(this.phi)), -1, 1);
    }
    return {stick: clamp(stick, -1, 1), roll, rudder};
  }
  step(dt) {
    if (this.crash) return;
    this.dt = dt; this.t += dt; this.n++;
    const a = this.a, o = this.o, c = this.c, m = this.mass, gnd = o.heightAt(this.x[0], this.x[2]), agl = this.x[1] - gnd + this.geometry().main[1];
    this.flap += clamp(c.flap - this.flap, -12 * dt, 12 * dt);
    const T_ = a.tailGear, short = T_ && c.tailDown && this.tailPart < 1 && this.ias > T_.out;                       // too fast: the wind keeps the wheel just short of its lock
    this.tailPart = short ? Math.min(.94, this.tailPart + dt / 2.5) : clamp(this.tailPart + (c.tailDown ? 1 : -1) * dt / 2.5, 0, 1); this.tail = this.tailPart; this.lamp = !!T_ && this.tailPart === 1; this.short = short && this.tailPart >= .93;
    if (this.n % 16 === 1) this.overHills(agl);
    for (let i = 0; i < 4; i++) this.gustV[i] += -this.gustV[i] * dt / 2.2 + o.gust * .5 * Math.sqrt(2 * dt / 2.2) * (this.random() + this.random() + this.random() - 1.5) * 2 * (i === 1 ? .6 : 1);
    this.rho = density(o.elevation + this.x[1], o.dT);
    const wind = this.windNow(agl), air = this.toBody(this.v.map((v, i) => v - wind[i])), V = Math.hypot(...air) || 1e-6;
    const al = Math.atan2(-air[1], Math.max(.01, air[0])), be = V > 2 ? Math.asin(clamp(air[2] / V, -1, 1)) : 0, qb = .5 * this.rho * V * V;
    // each wing section meets its own air: this gives roll damping, a wing that drops in a stall, and rocking in gusts
    let lift = 0, rollM = 0, yawM = 0, clSum = 0, sepSum = 0, stall = .2; const spin = this.w[0] * .66 + this.gustV[3] * this.lee[1] * .45 / a.b;
    for (const [e, share, twist] of PANELS) {
      const z = e * a.b / 2, vx = air[0] + this.w[1] * z, vy = air[1] - spin * z, ai = Math.atan2(-vy, Math.max(.01, vx)) + twist * D, q = .5 * this.rho * (vx * vx + vy * vy + air[2] * air[2]), S = polar(a, ai, this.flap, agl + a.wing[1]), l = q * a.s * share * S.cl;
      lift += l; rollM -= l * z; yawM += q * a.s * share * z * .35 * S.sep; clSum += share * S.cl; sepSum += share * S.sep; stall = S.stall;
    }
    const ar = a.b * a.b / a.s, gr = (16 * Math.max(1, agl + a.wing[1]) / a.b) ** 2, f = flapped(a, this.flap);
    const P = {cl: clSum, stall, sep: sepSum, cd: a.f0 / a.s + f.dcd + gr / (1 + gr) * clSum * clSum / (Math.PI * ar * a.e) + .35 * sepSum + (al > .4 ? 1.2 * Math.sin(al) ** 2 : 0)};
    // engine
    this.rpm += clamp((this.fuel > 0 ? c.throttle : 0) - this.rpm, -1.2 * dt, .7 * dt);
    const pw = a.pTo * powerFactor(this.rho, this.boost && this.boost.high) * this.rpm; this.power = pw;
    const T = thrust(pw * 1000, Math.max(0, air[0]), this.rho, a) / (this.onGround ? 1.08 : 1) -   // real ground runs come out about 8 % longer than ideal ones
      (this.rpm < .05 ? .12 * qb : 0);
    const share = clamp(pw / a.pMc, .2, 1.25), sfc = a.bsfc * (this.boost ? this.boost.fuel : 1) * (1 + 1.2 * (share - .7) ** 2);
    this.lph = this.rpm > .02 ? Math.max(5, pw * sfc / a.fuelDensity) : 0; this.fuel = Math.max(0, this.fuel - this.lph * dt / 3600);
    // air forces
    const L = lift * Math.cos(be), Dr = qb * (a.s * P.cd + a.tailDrag * this.tail), F = [T, 0, 0], M = [0, 0, 0];
    F[0] += L * Math.sin(al) - Dr * air[0] / V; F[1] += L * Math.cos(al) - Dr * air[1] / V; F[2] += -Dr * air[2] / V - qb * a.s * .45 * be;
    // the propeller turns to the right: its wash and its torque pull the aircraft to the left at full power and low speed
    const wash = Math.max(0, T) / (Math.PI * a.propD ** 2 / 4), qt = qb + .75 * wash, half = 1 / (2 * Math.max(8, V)), foot = .020 * a.sv / 1.7 * (a.rudder || 24) / 24;
    // .025 and .045: ailerons and rudder are set so that it flies straight by itself in cruise
    this.pull = .30 * .75 * wash / Math.max(1, qt) + .5 * Math.max(0, T) * a.propD * .10 * Math.sin(clamp(al, 0, .4)) / Math.max(1, qt * a.s * a.b * foot);
    const turnsNow = Math.max(60, this.turns) / 60 * 2 * Math.PI, twistM = pw * 1000 / turnsNow; this.twist = clamp(twistM / Math.max(500, qb * a.s * a.b * .040) - .025, -.3, .3);
    const cmd = this.helped(al, be, P.stall, qb), wheelM = (a.blades === 2 ? 4.2 : 6.5) * turnsNow;
    this.moved = cmd;
    M[2] += a.s * a.chord * (-.7 * qb * (al - 2.5 * D) + .30 * (qb + .5 * wash) * cmd.stick) - 16 * qb * a.s * a.chord ** 2 * half * this.w[2];
    M[0] += qb * a.s * a.b * (.040 * (cmd.roll + .025) - .06 * be) + rollM - twistM;
    M[1] -= qb * a.s * a.b * (a.cnBeta * be) + qt * a.s * a.b * foot * (cmd.rudder - this.pull + .045) - qb * a.s * a.b * .006 * cmd.roll + .11 * qb * a.s * a.b ** 2 * half * this.w[1] - yawM + wheelM * this.w[2]; M[2] += wheelM * this.w[1];
    // ground
    const g = this.geometry(), pts = [[g.main[0], g.main[1], -g.main[2], 1], [g.main[0], g.main[1], g.main[2], 1], [g.tail[0], g.tail[1], 0, 0]];
    const [hx, hz] = o.slopeAt(this.x[0], this.x[2]), nose = this.theta - Math.atan(hx * Math.cos(this.hdg) + hz * Math.sin(this.hdg)), hold = o.easy ? clamp((nose - 2 * D) / (6 * D), 0, 1) : 1;      // easy handling: brakes ease off while the tail is high
    let load = 0, contact = 0; this.compress = [0, 0, 0]; const [sx, sz] = o.slopeAt(this.x[0], this.x[2]), vsink = -(this.v[1] - this.v[0] * sx - this.v[2] * sz) / Math.hypot(1, sx, sz);
    this.surface = o.surfaceAt(this.x[0], this.x[2]);
    // the tail wheel does not steer: at low speed a full pedal also brakes the wheel on its own side
    const press = a.tailGear && this.tail > .5 ? clamp((Math.abs(cmd.rudder) - .6) / .4, 0, 1) * clamp((11 - this.V) / 3, 0, 1) * .7 : 0, toe = cmd.rudder > 0 ? [0, press] : [press, 0];
    if (this.floats) { load = this.floats.push(this, F, M, dt, cmd); contact = load > 0 ? 7 : 0; this.surface = this.o.deepAt(this.x[0], this.x[2]) < 0 ? 'water' : this.surface; }
    else pts.forEach((p, i) => {
      const r = this.toWorld(p), wx = this.x[0] + r[0], wz = this.x[2] + r[2], surf = o.surfaceAt(wx, wz), b = BUMP[surf];
      const h = o.heightAt(wx, wz) + b * (Math.sin(wx * 1.3 + i) * Math.sin(wz * 1.7) + .5 * Math.sin(wx * 3.1 + 2 * i)), [gx, gz] = o.slopeAt(wx, wz), up = 1 / Math.hypot(gx, 1, gz), N = [-gx * up, up, -gz * up], d = (h - (this.x[1] + r[1])) * up, s = this.grip[i];
      if (d <= 0) { s[0] = s[1] = 0; return; }
      const wv = this.toWorld(this.w), pv = [this.v[0] + wv[1] * r[2] - wv[2] * r[1], this.v[1] + wv[2] * r[0] - wv[0] * r[2], this.v[2] + wv[0] * r[1] - wv[1] * r[0]], vn = pv[0] * N[0] + pv[1] * N[1] + pv[2] * N[2];
      const T = !p[3] && this.tail > .5 && a.tailGear, at = T ? Math.min(d * 100, T.force.length - 1.001) : 0, row = q => mix(q[at | 0], q[(at | 0) + 1], at % 1), stop = p[3] && d > .30 ? 4e5 * (d - .30) : T && d > .16 ? 2e5 * (d - .16) : 0;
      const L_ = p[3] && a.legs, soak = L_ ? L_.preload / L_.tyre : 0, arm = L_ ? L_.spring * L_.tyre / (L_.spring + L_.tyre) : 0, over = L_ ? Math.max(0, d - soak - (L_.stopAt + (L_.preload + L_.spring * L_.stopAt) / L_.tyre - soak)) : 0;          // first the tyre alone, then arm and tyre, then the long rubber stop
      const n = L_ ? Math.max(0, d < soak ? L_.tyre * d - 900 * vn : L_.preload + arm * (d - soak) + over * L_.stop * .5 + (d > .40 ? 5e5 * (d - .40) : 0) + clamp(-L_.damp * vn * (vn > 0 ? 1.6 : 1), -.8 * L_.blow, L_.blow)) : T ? Math.max(0, row(T.force) + clamp(-row(T.damp) * vn, -row(T.force), row(T.most)) + stop) : Math.max(0, (p[3] ? 52000 : 22000) * d - (p[3] ? 4600 : 1700) * vn + stop);        // the ground pushes at right angles to the slope
      this.compress[i] = Math.min(d, p[3] && a.legs ? .42 : .34); load += n; contact |= 1 << i;
      const steer = p[3] ? 0 : (T ? this.caster = this.held ? 0 : this.turned(pv, dt) : this.tail > .5 ? -.45 * (cmd.rudder - this.pull * (o.easy ? 1 : 0)) : 0), hd = this.hdg + steer, fx = Math.cos(hd), fz = Math.sin(hd), dip = fx * N[0] + fz * N[2], q = 1 / Math.sqrt(1 - dip * dip), A = [(fx - N[0] * dip) * q, -N[1] * dip * q, (fz - N[2] * dip) * q], B = [A[1] * N[2] - A[2] * N[1], A[2] * N[0] - A[0] * N[2], A[0] * N[1] - A[1] * N[0]];
      const vl = pv[0] * A[0] + pv[1] * A[1] + pv[2] * A[2], vs = pv[0] * B[0] + pv[1] * B[1] + pv[2] * B[2], skid = !p[3] && this.tail < .5, wet = o.wet ? .65 : 1, grip = (surf === 'paved' ? .30 : surf === 'snow' ? .10 : .19) * wet;
      const roll = skid ? .35 : rolling(surf, a, m), mu = p[3] ? Math.max(roll, Math.max(mix(roll, Math.max(grip, roll + .06), c.brake * hold), mix(roll, .34 * wet * (surf === 'snow' ? .4 : 1), p[3] ? toe[i] : 0))) : roll;
      // the tyre bends a little before it slides, so the aircraft can stand still on a slope with the brakes on
      const tyre = p[3] ? 70000 : 25000, soft = p[3] ? 5000 : 1500, side = (p[3] ? .45 : .38) * wet * (surf === 'snow' ? .6 : 1) * Math.sqrt(Math.max(.15, 1 - (mu / .62) ** 2)), pull = (j, v, most) => { s[j] = clamp(s[j] + v * dt, -most / tyre, most / tyre); return clamp(-tyre * s[j] - soft * v, -most, most); };
      const fl = pull(0, vl, n * mu), fs = pull(1, vs, n * side), fb = this.toBody([0, 1, 2].map(j => N[j] * n + A[j] * fl + B[j] * fs));
      if (T) { const free = Math.abs(cmd.rudder) > .6 && this.V < 9; this.held = this.held ? !free && Math.abs(fs) * T.trail < T.hold : !free && Math.abs(this.caster) < .04; }      // a pin locks it straight. The pilot frees it with a small lever for tight turns: here a full pedal at low speed does that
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
    this.inlet = 29.92 * (this.boost ? Math.min(1, this.rho / density(this.boost.high, 0)) : this.rho / RHO0) * (this.rpm < .02 ? .38 : .42 + .55 * this.rpm);
    this.load = L / (m * G); if (this.wasAir && this.airT > .5) { this.gMax = Math.max(this.gMax, this.load); this.gMin = Math.min(this.gMin, this.load); if (this.load > 1.5 * a.limitG || this.load < -1.5 * a.minG) this.crash = 'The wing would break at ' + this.load.toFixed(1) + ' g. It is planned for ' + a.limitG.toFixed(1) + ', with a safety factor of 1.5.'; }
    this.watch(dt, vsink, g);
  }
  watch(dt, sink, g) {
    const gs = Math.hypot(this.v[0], this.v[2]), dist = p => Math.hypot(this.x[0] - p[0], this.x[2] - p[1]);
    if (this.onGround) {
      if (this.wasAir && this.airT > 1.2) { this.touch = {at: [this.x[0], this.x[2]], sink, kt: this.V / KT, surface: this.surface, done: false}; this.ev.push({type: 'touch', sink, surface: this.surface}); if (sink > this.a.sink + 1.5) this.crash = (this.floats ? 'The floats broke: you hit the water at ' : 'The legs broke: you came down at ') + sink.toFixed(1) + ' m/s.'; }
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
    if (low([g.prop[0], g.prop[1] - this.a.propD / 2, 0]) < 0) this.crash = this.floats && this.surface === 'water' ? 'The propeller hit the water. Keep the nose a little higher.' : 'The propeller hit the ground. Pull back gently when you brake.';
    for (const s of [-1, 1]) if (low([g.tip[0], g.tip[1], s * g.tip[2]]) < 0) this.crash = this.surface === 'water' ? 'A wing tip hit the water.' : 'A wing tip hit the ground.';
    if (low([0, -.6, 0]) < 0) this.crash = 'You hit the ground.';
    if (this.floats) { if (this.floats.ground > 0 && gs > 5) this.crash = this.o.deepAt(this.x[0], this.x[2]) < .3 ? 'The floats hit the bottom or the shore too fast.' : 'Floats need water. This version has no wheels.'; }
    else if (this.agl < .1 && this.o.waterAt(this.x[0], this.x[2])) this.crash = 'You are in the water. Choose B3-S, the version on floats, for the lakes.';
    if (this.agl < 24 && this.n % 6 === 0) for (const q of [[0, 0, 0], [g.prop[0], g.prop[1], 0], [g.tip[0], g.tip[1], g.tip[2]], [g.tip[0], g.tip[1], -g.tip[2]], [g.tip[0], g.tip[1], g.tip[2] / 2], [g.tip[0], g.tip[1], -g.tip[2] / 2], [g.tail[0], .3, 0]]) { const r = this.toWorld(q), hit = this.o.hits(this.x[0] + r[0], this.x[1] + r[1], this.x[2] + r[2]); if (hit) { this.crash = hit === 'tree' ? 'You hit a tree.' : hit === 'rock' ? 'You hit the rock.' : 'You hit a building.'; break; } }
  }
}
const api = {Plane, density, powerFactor, thrust, polar, flapped, rolling, MU, G, KT, RHO0, clamp, mix};
root.X1Physics = api;
if (typeof module !== 'undefined') module.exports = api;
})(typeof window !== 'undefined' ? window : globalThis);
