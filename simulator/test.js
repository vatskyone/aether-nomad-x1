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
for (const v of versions) {
  const r = refs[v.name];
  console.log('--', v.name);
  let p = takeoff(v, {}); check('take-off run, grass, m', p.lift || 999, r.grass, .20); console.log('   lifted off at', p.ev[0] && p.ev[0].kt.toFixed(0), 'kt, 15 m high after', p.over15 && p.over15.toFixed(0), 'm'); if (p.crash) console.log(p.crash);
  p = takeoff(v, {surfaceAt: () => 'soft sand'}); check('take-off run, soft sand, m', p.lift || 999, r.sand, .25); if (p.crash) console.log(p.crash);
  p = takeoff(v, {elevation: 2000, dT: 20}); check('take-off run, 2,000 m and hot, m', p.lift || 999, r.hot, .20); if (p.crash) console.log(p.crash);
  const m = v.mtow, best = Math.max(...Array.from({length: 40}, (_, i) => { const V = 22 + i, q = .6125 * V * V, cl = m * G / q / v.s, cd = v.f0 / v.s + cl * cl * v.s / (Math.PI * v.b ** 2 * v.e); return (thrust(v.pTo * 1000, V, 1.225, v) - q * v.s * cd) * V / m / G; }));
  check('climb, m/s', best, r.climb, .05);
  p = land(v, {}); check('landing run, grass, m', p.touch && p.touch.run || 999, r.landing, .30); console.log('   touchdown', p.touch && p.touch.sink.toFixed(2), 'm/s', p.touch && p.touch.kt.toFixed(0), 'kt', p.crash || '');
  let good = 0, runs = 0; for (let s = 1; s <= 20; s++) { p = land(v, {wind: 5, windFrom: Math.PI / 2, gust: 2, seed: 977 * s}); if (p.touch && p.touch.done) { good++; runs += p.touch.run; } }
  bad += good < 19; console.log(good < 19 ? 'BAD' : 'ok ', 'gusty 10 kt crosswind:', good, 'of 20 landings fine, mean run', (runs / good).toFixed(0), 'm');
  p = new Plane(v, full(v)); p.place(0, 0, 0, 1000, 50); p.c.throttle = .8; for (let t = 0; t < 240; t += dt) { p.c.stick = Math.max(-1, Math.min(1, .15 * (1000 - p.x[1]) - .8 * p.v[1])); p.step(dt); }
  console.log('   level flight at', p.power.toFixed(0), 'kW:', (p.V / KT).toFixed(0), 'kt', p.crash || '');
  p = new Plane(v, {...full(v), easy: false}); p.place(0, 0, 0, 500, 40); p.c.throttle = .5; for (let t = 0; t < 60; t += dt) p.step(dt);
  if (p.crash || Math.abs(p.theta) > .5) { bad++; console.log('BAD hands-off flight without help', p.crash, p.theta); } else console.log('ok  hands-off flight without help, bank', (p.phi * 57.3).toFixed(0));
}
if (bad) { console.log(bad + ' checks failed'); process.exit(1); }
