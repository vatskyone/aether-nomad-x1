/* Flies each version with a simple pilot and compares it with the performance model. node simulator/test.js */
const {Plane, KT, G, polar, thrust, density, powerFactor} = require('./physics.js'), {versions, refs} = require('./versions.js');
const dt = 1 / 240, near = (a, b, tol) => Math.abs(a / b - 1) <= tol;
let bad = 0;
const check = (name, got, want, tol) => { const ok = near(got, want, tol); bad += !ok; console.log(`${ok ? 'ok ' : 'BAD'} ${name}: ${got.toFixed(1)} (model ${want.toFixed(1)}, allowed ${100 * tol} %)`); };
const full = v => ({people: 140, bags: 40, fuel: Math.min(v.tank, (v.mtow - v.empty - 180) / v.fuelDensity)});
function takeoff(v, o) {
  const p = new Plane(v, {...full(v), ...o}), c = p.c; c.flap = 20; p.flap = 20; c.brake = 1;
  const vs = Math.sqrt(2 * p.mass * G / (density(o.elevation || 0, o.dT || 0) * v.s * v.clTo));
  for (let t = 0; t < 90 && !p.over15 && !p.crash; t += dt) {
    if (t > 2) { c.throttle = 1; c.brake = p.rpm > .9 ? 0 : 1; }
    if (p.onGround) c.stick = p.V < .45 * vs ? .3 : p.V < 1.10 * vs ? Math.max(-.8, Math.min(.5, 3 * (.03 - p.theta))) : .5;
    else c.stick = Math.max(-1, Math.min(1, .25 * (p.V - 1.18 * vs) * .6));
    p.step(dt);
  }
  return p;
}
function land(v, o) {
  const p = new Plane(v, {...full(v), ...o}), c = p.c; p.place(0, 0, 0, 60, 27); c.flap = 40; p.flap = 40;
  const vs = Math.sqrt(2 * p.mass * G / (1.225 * v.s * v.clLd)), va = 1.35 * vs;
  for (let t = 0; t < 120 && !p.crash && !(p.touch && p.touch.done); t += dt) {
    if (!p.onGround) {
      const want = p.agl > 18 ? -.075 * p.V : -(.25 + .09 * p.agl);
      c.throttle = p.agl < 1.5 ? 0 : Math.max(0, Math.min(1, (v.auto ? .22 : .28) + .15 * (va - p.V)));
      c.stick = Math.max(-1, Math.min(1, 10 * (want - p.v[1]) / p.V));
    }
    else { c.throttle = 0; c.stick = p.V > 19 ? .15 : 1; c.brake = p.V > 19 ? 0 : .9; }
    p.step(dt);
  }
  return p;
}
/* the real land: every strip, brakes on a slope, take-off and landing. node test.js land */
async function mountains() {
  globalThis.window ||= {}; const L = require('./terrain.js'); L.lay(await L.unpack(require('./bc.js'))); const {STRIPS} = L, high = L.now.floor,  v = versions.find(q => q.name === 'B3'), land = {surfaceAt: L.surfaceAt, heightAt: L.heightAt, slopeAt: L.slopeAt, waterAt: L.waterAt, hits: L.hits}, say = (ok, ...t) => { bad += !ok; console.log(ok ? 'ok ' : 'BAD', ...t); };
  for (const s of STRIPS) {
    const h = s.hdg * Math.PI / 180, turn = a => Math.atan2(Math.sin(a), Math.cos(a)), k = s.down ? 1 : -1, load = {people: 140, bags: 20, fuel: 70}, dir = s.down ? h + Math.PI : h;
    // stands still on the brakes, then takes off as the start button places it
    let p = new Plane(v, {...load, ...land, elevation: high}), c = p.c; p.place(s.x + k * s.c * (s.len / 2 - 12), s.z + k * s.s * (s.len / 2 - 12), dir); c.flap = 20; p.flap = 20; c.brake = 1; for (let t = 0; t < 6; t += dt) p.step(dt); const crept = Math.hypot(p.x[0] - p.start[0], p.x[2] - p.start[1]);
    const vs = Math.sqrt(2 * p.mass * G / (density(p.x[1] + high, 0) * v.s * v.clTo)), from = [p.x[0], p.x[2]]; let clear = 1e9, off = 0;
    for (let t = 0; t < 40 && !p.crash; t += dt) { c.throttle = 1; if (p.rpm > .9) c.brake = 0; const run = -Math.sin(dir) * (p.x[0] - from[0]) + Math.cos(dir) * (p.x[2] - from[1]); if (p.onGround) { c.rudder = Math.max(-1, Math.min(1, -.05 * run - 1.5 * turn(p.hdg - dir))); c.stick = p.V < .45 * vs ? .3 : p.V < 1.1 * vs ? Math.max(-.8, Math.min(.5, 3 * (.03 + (s.down ? -Math.atan(s.slope) : Math.atan(s.slope)) - p.theta))) : .5; } else { c.rudder = 0; c.stick = Math.max(-1, Math.min(1, .15 * (p.V - 1.25 * vs))); if (!off) off = p.V; if (p.airT > 4) clear = Math.min(clear, p.agl); } p.step(dt); }
    say(crept < .6 && !p.crash && p.lift && p.lift < s.len - 15, s.name, '| holds on the brakes, creeps', crept.toFixed(2), 'm | take-off run', p.lift ? p.lift.toFixed(0) : '-', 'm | after 40 s', (p.agl).toFixed(0), 'm above ground', p.crash || '');
    // lands uphill from the approach start
    p = new Plane(v, {...load, ...land, elevation: high}); c = p.c; const x0 = s.x - s.c * (s.len / 2 + 1500), z0 = s.z - s.s * (s.len / 2 + 1500), base = s.h - s.slope * s.len / 2; p.place(x0, z0, h, Math.max(40, base + s.app - L.heightAt(x0, z0)), 28); c.flap = 40; p.flap = 40; c.throttle = .32; const sl = Math.sqrt(2 * p.mass * G / (density(s.h + high, 0) * v.s * v.clLd));
    for (let t = 0; t < 160 && !p.crash && !(p.touch && p.touch.done); t += dt) { const [a, b] = L.local(s, p.x[0], p.x[2]), togo = -s.len / 2 + 45 - a, V = Math.hypot(p.v[0], p.v[2]), up = Math.atan(s.slope), aim = p.x[1] - (base + 1.3); const want = Math.max(-1, Math.min(1, -.010 * b - .06 * (p.v[0] * -s.s + p.v[2] * s.c) )); c.roll = p.onGround ? 0 : Math.max(-.6, Math.min(.6, want)); c.rudder = p.onGround ? Math.max(-1, Math.min(1, -.05 * b - 1.5 * turn(p.hdg - h))) : 0;
      if (!p.onGround) { const flare = p.agl < (s.tight ? 13 : 7) + 90 * s.slope, sink = flare ? V * s.slope - (.35 + .11 * p.agl) : -V * Math.max(-.02, aim - 3) / Math.max(60, togo), va = (flare && s.slope > .03 ? 1.12 + 1.2 * s.slope : 1.35 + 1.1 * s.slope) * sl; c.throttle = Math.max(0, Math.min(1, (flare ? (s.slope > .03 ? .08 + 2.4 * s.slope : 0) : .22) + .15 * (va - p.V) * (flare ? .5 : 1))); if (flare && p.agl < (s.slope > .03 ? .9 : 1.5)) c.throttle = 0; c.stick = Math.max(-1, Math.min(1, 10 * (sink - p.v[1]) / p.V - 1.6 * p.w[2])); }
      else { c.throttle = 0; c.stick = p.V > 19 ? .15 : 1; c.brake = p.V > 19 ? 0 : .9; } p.step(dt); }
    const e = L.local(s, p.x[0], p.x[2]); say(p.touch && p.touch.done && Math.abs(e[0]) < s.len / 2 + 5 && Math.abs(e[1]) < s.wide / 2 + 3, '   landing: touched at', p.touch ? p.touch.sink.toFixed(1) : '-', 'm/s, stopped after', p.touch && p.touch.run ? p.touch.run.toFixed(0) : '-', 'm,', (s.len / 2 - e[0]).toFixed(0), 'm of strip left', p.crash || '');
  }
}
if (!process.argv[2] || process.argv[2] === 'land') mountains().then(() => { if (bad) process.exitCode = 1; });
for (const v of versions) {
  const r = refs[v.name];
  if (process.argv[2] && process.argv[2] !== v.name) continue;
  if (v.floats) continue;                                  // the version on floats has its own tests: test-water.js
  console.log('--', v.name);
  let p = takeoff(v, {}); check('take-off run, grass, m', p.lift || 999, r.grass, .20); console.log('   lifted off at', p.ev[0] && p.ev[0].kt.toFixed(0), 'kt, 15 m high after', p.over15 && p.over15.toFixed(0), 'm'); if (p.crash) console.log(p.crash);
  p = takeoff(v, {surfaceAt: () => 'soft sand'}); check('take-off run, soft sand, m', p.lift || 999, r.sand, .25); if (p.crash) console.log(p.crash);
  p = takeoff(v, {elevation: 2000, dT: 20}); check('take-off run, 2,000 m and hot, m', p.lift || 999, r.hot, .25); if (p.crash) console.log(p.crash);
  const m = v.mtow, best = Math.max(...Array.from({length: 40}, (_, i) => { const V = 22 + i, q = .6125 * V * V, cl = m * G / q / v.s, cd = v.f0 / v.s + cl * cl * v.s / (Math.PI * v.b ** 2 * v.e); return (thrust(v.pTo * 1000, V, 1.225, v) - q * v.s * cd) * V / m / G; }));
  check('climb, m/s', best, r.climb, .05);
  p = land(v, {}); check('landing run, grass, m', p.touch && p.touch.run || 999, r.landing, .33); console.log('   touchdown', p.touch && p.touch.sink.toFixed(2), 'm/s', p.touch && p.touch.kt.toFixed(0), 'kt', p.crash || '');
  let good = 0, runs = 0; for (let s = 1; s <= 40; s++) { p = land(v, {wind: 5, windFrom: Math.PI / 2, gust: 2, seed: 977 * s}); if (p.touch && p.touch.done) { good++; runs += p.touch.run; } }
  bad += good < 38; console.log(good < 38 ? 'BAD' : 'ok ', 'gusty 10 kt crosswind:', good, 'of 40 landings fine, mean run', (runs / good).toFixed(0), 'm');
  // speed: hold a height with the engine at full, clean, tail wheel folded; the plan's cruise is the true speed at 2,440 m
  const drag = (V, rho, m) => { const q = .5 * rho * V * V, cl = m * G / q / v.s; return q * v.s * (v.f0 / v.s + cl * cl * v.s / (Math.PI * v.b ** 2 * v.e)); };
  for (const h of [100, 2440]) {
    p = new Plane(v, full(v)); p.place(0, 0, 0, h, 31); Object.assign(p.c, {throttle: 1, tailDown: false, hold: h}); let t110 = 0;
    for (let t = 0; t < 240; t += dt) { p.step(dt); if (!t110 && p.V / KT >= 110) t110 = t; }
    const rho = density(p.x[1], 0), pw = v.pTo * 1000 * powerFactor(rho); let V = 80; while (thrust(pw, V, rho, v) < drag(V, rho, p.mass)) V -= .02;
    check(`full engine at ${h} m, true kt`, p.V / KT, h === 2440 ? r.kt75 : V / KT, .03); check('   height held, m', p.x[1], h, .05);
    console.log('   the needle shows', (p.ias / KT).toFixed(0), 'kt;', t110 ? '110 kt reached after ' + t110.toFixed(0) + ' s from 60 kt' : 'never reaches 110 kt');
  }
  if (v.turbo) {           // the turbo kit: no gain at sea level, the same power up high, and its own weight
    const w = [0, 1].map(turbo => { const q = new Plane(v, {...full(v), turbo}); q.place(0, 0, 0, 3000, 40); Object.assign(q.c, {throttle: 1, tailDown: false}); for (let t = 0; t < 8; t += dt) q.step(dt); return [q.power, q.mass, powerFactor(1.225, turbo && v.turbo.high), powerFactor(density(3000, 0), turbo && v.turbo.high)]; });
    const ok = w[1][0] > 1.35 * w[0][0] && Math.abs(w[1][1] - w[0][1] - v.turbo.kg) < 1 && w[0][2] === 1 && w[1][2] === 1 && w[1][3] === 1; bad += !ok; console.log(ok ? 'ok ' : 'BAD', 'turbo at 3,000 m:', w[0][0].toFixed(0), 'kW without,', w[1][0].toFixed(0), 'with');
  }
  if (v.legs) {            // a hard landing at the speed the legs are made for: they give, nothing breaks
    const q = new Plane(v, full(v)); q.place(0, 0, 0, 2.2, 25); q.v = [25, -v.sink, 0]; let g = 0; for (let t = 0; t < 1 && !q.crash; t += dt) { q.step(dt); g = Math.max(g, q.gforce); }
    const ok = !q.crash && g < 6; bad += !ok; console.log(ok ? 'ok ' : 'BAD', 'touch-down at', v.sink, 'm/s:', g.toFixed(1), 'g', q.crash || '');
  }
  p = new Plane(v, {...full(v), easy: false}); p.place(0, 0, 0, 500, 40); p.c.throttle = .5; for (let t = 0; t < 60; t += dt) p.step(dt);
  if (p.crash || Math.abs(p.theta) > .5) { bad++; console.log('BAD hands-off flight without help', p.crash, p.theta); } else console.log('ok  hands-off flight without help, bank', (p.phi * 57.3).toFixed(0));
  if (v.tailGear) {        // the green lamp: dark when folded, dark when lowered too fast, lit once slower, dark again after folding
    p = new Plane(v, full(v)); p.place(0, 0, 0, 500, 52); Object.assign(p.c, {throttle: 1, tailDown: false, hold: 500}); const seen = [], fly = s => { for (let t = 0; t < s; t += dt) p.step(dt); seen.push(+p.lamp); };
    fly(5); p.c.tailDown = true; fly(5); p.c.throttle = .15; fly(25); p.c.tailDown = false; fly(1); const right = seen.join('') === '0010'; bad += !right; console.log(right ? 'ok ' : 'BAD', 'lock lamp folded, too fast, slower, folding:', seen.join(' '));
  }
}
/* what turns must sit on its axle in the 3D model, or it swings round it */
{ global.window = {}; require('./model.js'); const groups = window.X1Model.groups;
  for (const [name, flat] of Object.entries({wheel: [0, 2], tail_wheel: [0, 2], spinner: [1, 2], propeller: [1, 2]})) {
    const b = Buffer.from(groups[name].p, 'base64'), lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9]; for (let i = 0; i < b.length / 2; i++) { const v = b.readInt16LE(2 * i) / 4, k = i % 3; lo[k] = Math.min(lo[k], v); hi[k] = Math.max(hi[k], v); }
    const off = Math.max(...flat.map(k => Math.abs(lo[k] + hi[k]) / 2)), ok = off < 2; bad += !ok; console.log(`${ok ? 'ok ' : 'BAD'} ${name} on its axle: ${off.toFixed(1)} mm off (allowed 2)`); } }
if (bad) { console.log(bad + ' checks failed'); process.exit(1); }
