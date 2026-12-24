/* B3-S on flat water: floats still, takes off, lands, turns. node simulator/test-water.js */
const {Plane, KT, G, density} = require('./physics.js'), {versions, refs} = require('./versions.js'), v = versions.find(q => q.name === 'B3-S'), r = refs['B3-S'], dt = 1 / 240, D = Math.PI / 180, bound = (x, a, b) => Math.min(b, Math.max(a, x));
const lake = {deepAt: () => -20, waterAt: () => true, surfaceAt: () => 'gravel'}, load = {people: 140, bags: 40, fuel: Math.min(v.tank, (v.mtow - v.empty - 180) / v.fuelDensity)}; let bad = 0;
const say = (ok, ...t) => { bad += !ok; console.log(ok ? 'ok ' : 'BAD', ...t); };
const talk = () => process.argv.includes('talk');
function rest(o = {}) { const p = new Plane(v, {...load, ...lake, ...o}); p.c.stick = o.stick || 0; for (let t = 0; t < 15; t += dt) p.step(dt); return p; }
function takeoff(o = {}) {
  const p = new Plane(v, {...load, ...lake, ...o}), c = p.c; c.flap = 20; p.flap = 20; c.waterRudder = false; const vs = Math.sqrt(2 * p.mass * G / (density(o.elevation || 0, o.dT || 0) * v.s * v.clTo)); let most = 0, k = 0;
  for (let t = 0; t < 90 && !p.over15 && !p.crash; t += dt) {
    c.throttle = Math.min(1, t / 2); const nose = p.theta / D - v.floats.set; most = Math.max(most, nose);
    if (p.onGround) c.stick = p.V < .30 * vs ? .6 : p.V > 1.02 * vs ? .6 : 0; else c.stick = bound(.15 * (p.V - 1.18 * vs), -1, 1);
    p.step(dt); if (talk() && k++ % 240 === 0) console.log(t.toFixed(0), 's V', p.V.toFixed(1), 'nose', nose.toFixed(1), 'bank', (p.phi / D).toFixed(1), 'load', (p.floats.water / p.mass / G).toFixed(2), 'drag', p.floats.drag.toFixed(0), 'T', p.thrustN.toFixed(0), 'agl', p.agl.toFixed(2), 'stick', c.stick.toFixed(2), 'v', p.v[1].toFixed(2));
  } p.most = most; return p;
}
/* side wind, as pilots do it: lean into the wind so that the aircraft does not drift, keep the nose along the path with the pedals, on the water keep the wings level */
function hands(p) { const c = p.c, lean = p.onGround ? 0 : bound(-.06 * p.v[2], -.14, .14), turn = Math.atan2(Math.sin(p.hdg), Math.cos(p.hdg)); c.roll = bound(5 * (lean - p.phi) - 1.2 * p.w[0], -1, 1); c.rudder = bound(2.5 * turn - 1.2 * p.w[1], -1, 1); }
function land(o = {}, sinkRate = .25) {
  const p = new Plane(v, {...load, ...lake, ...o}), c = p.c; p.place(0, 0, 0, 60, 27); c.flap = 40; p.flap = 40; c.waterRudder = false; const vs = Math.sqrt(2 * p.mass * G / (1.225 * v.s * v.clLd)), va = 1.35 * vs; let k = 0;
  for (let t = 0; t < 120 && !p.crash && !(p.touch && Math.hypot(p.v[0], p.v[2]) < 2.5); t += dt) {
    if (!p.onGround) { const want = p.agl > 18 ? -.075 * p.V : -(sinkRate + .09 * p.agl); c.throttle = p.agl < 1.5 && !p.touch ? 0 : p.touch ? 0 : bound(.22 + .15 * (va - p.V), 0, 1); c.stick = bound(4 * (want - p.v[1]) / p.V - 1.6 * p.w[2], -1, 1); }
    else { c.throttle = 0; c.stick = p.V > 8 ? bound(.3 * (6 - (p.theta / D - v.floats.set)), -.5, .7) : .8; } if (o.windFrom) hands(p); p.step(dt); if (talk() && k++ % 240 === 0) console.log(t.toFixed(0), 's V', p.V.toFixed(1), 'nose', (p.theta / D - 3).toFixed(1), 'load', (p.floats.water / p.mass / G).toFixed(2), 'agl', p.agl.toFixed(2), 'v', p.v[1].toFixed(2));
  } return p;
}
/* thrown at the water: speed, sink rate, nose of the floats in degrees */
function drop(V, sink, nose, o = {}) {
  const p = new Plane(v, {...load, ...lake, ...o}), a = (nose + v.floats.set) * D; p.place(0, 0, 0, 1, V); p.q = [Math.cos(a / 2), 0, 0, Math.sin(a / 2)]; p.matrix(); p.v = [V, -sink, 0]; p.c.flap = p.flap = 40; p.c.waterRudder = false; p.x[1] = 1.64 + Math.max(0, -nose) * .045; p.airT = 5;
  for (let t = 0; t < 12 && !p.crash; t += dt) p.step(dt); return p;
}
/* the two real lakes: float, turn round, take off, land, and look how deep they are */
async function lakes() {
  globalThis.window ||= {}; const L = require('./terrain.js'); L.lay(await L.unpack(require('./bc.js'))); const real = {surfaceAt: L.surfaceAt, heightAt: L.heightAt, slopeAt: L.slopeAt, waterAt: L.waterAt, deepAt: L.deepAt, flowAt: L.flowAt, elevation: L.now.floor};
  for (const s of L.PLACES.slice(L.STRIPS.length)) {
    const deep = [], h = Math.atan2(s.s, s.c), at = (k, side = 0) => [s.x + s.c * k - s.s * side, s.z + s.s * k + s.c * side]; for (let k = -s.len / 2; k <= s.len / 2; k += 20) deep.push(-L.deepAt(...at(k))); const mid = deep[deep.length >> 1];
    say(Math.min(...deep) > .8 && mid > 10, s.name + ': depth along the run', Math.min(...deep).toFixed(1), 'to', Math.max(...deep).toFixed(1), 'm, in the middle', mid.toFixed(1), 'm');
    const p = new Plane(v, {...load, ...real}), c = p.c; p.place(...at(-s.len / 2 + 15), h); c.flap = p.flap = 20; let t = 0, k; const vs = Math.sqrt(2 * p.mass * G / (density(p.o.elevation, 0) * v.s * v.clTo));
    for (; t < 90 && !p.over15 && !p.crash; t += dt) { c.throttle = Math.min(1, t / 2); c.stick = p.onGround ? p.V < .30 * vs || p.V > 1.02 * vs ? .6 : 0 : bound(.15 * (p.V - 1.18 * vs), -1, 1); p.step(dt); } say(!p.crash && p.lift && p.lift < s.len * .8, s.name + ': took off after', p.lift ? p.lift.toFixed(0) : '-', 'm of', s.len, p.crash || '');
    const q = new Plane(v, {...load, ...real}), b = at(-s.len / 2 + 120), w = L.heightAt(...at(0)); q.place(...b, h, 25, 27); q.V = 27; q.c.flap = q.flap = 40; q.c.waterRudder = false; for (t = 0; t < 90 && !q.crash && !(q.touch && q.V < 3); t += dt) { const e = q.c, up = q.x[1] - w - 1.6; if (!q.touch) { e.throttle = up < 1.5 ? 0 : bound(.22 + .15 * (26.5 - q.V), 0, 1); e.stick = bound(4 * ((up > 18 ? -.075 * q.V : -(.25 + .09 * up)) - q.v[1]) / q.V - 1.6 * q.w[2], -1, 1); } else { e.throttle = 0; e.stick = .5; } q.step(dt); }
    say(!q.crash && q.touch, s.name + ': landed at', q.touch ? q.touch.sink.toFixed(1) : '-', 'm/s,', q.touch ? Math.hypot(q.x[0] - q.touch.at[0], q.x[2] - q.touch.at[1]).toFixed(0) : '-', 'm on the water', q.crash || '');
  }
}
module.exports = {rest, drop, lakes, takeoff, land, v, r, lake, load};
if (require.main === module) {
  let p = rest(); const nose = p.theta / D - v.floats.set; say(!p.crash && Math.abs(nose - v.floats.rest) < 1.5 && Math.abs(p.phi / D) < 1, 'floats still, floats', nose.toFixed(1), 'degrees nose up (plan', v.floats.rest.toFixed(1) + '), lean', (p.phi / D).toFixed(1), p.crash || '');
  for (const [name, o, want] of [['calm, sea level', {}, r.water.calm], ['lake at 1,500 m', {elevation: 1500}, r.water.lake], ['lake at 1,500 m, 20 warmer', {elevation: 1500, dT: 20}, r.water.hot]]) { p = takeoff(o); say(!p.crash && p.lift && Math.abs(p.lift / want - 1) < .25, 'take-off from water,', name + ':', p.lift ? p.lift.toFixed(0) : '-', 'm run (plan', want.toFixed(0) + '), nose at most', p.most.toFixed(1), '| 15 m high after', p.over15 ? p.over15.toFixed(0) : '-', 'm', p.crash || ''); }
  p = land(); say(!p.crash && p.touch, 'landing: touched at', p.touch ? p.touch.sink.toFixed(2) : '-', 'm/s, slow after', p.touch ? Math.hypot(p.x[0] - p.touch.at[0], p.x[2] - p.touch.at[1]).toFixed(0) : '-', 'm (plan', r.waterLanding.toFixed(0) + ')', p.crash || '');
  const broke = []; for (const V of [19, 23]) for (const s of [.5, 1.2, 2, 3]) for (const n of [-3, 0, 4, 8]) { p = drop(V, s, n); if (p.crash) broke.push([V, s, n, p.crash].join(' ')); } say(!broke.length, 'hard touch-downs: 32 with up to 3 m/s, from 3 degrees nose down to 8 up', broke.join(' | '));
  p = drop(23, 6, 4); say(p.crash, 'far too hard, 6 m/s:', p.crash);
  for (const w of [5, 8]) for (const from of [0, 90]) { const o = {wind: w, windFrom: from * D, gust: w / 4}, a = rest(o), b = takeoff(o), c = land(o); say(!a.crash && b.lift && !b.crash && c.touch && !c.crash, 'wind of', w, 'm/s from', from ? 'the side:' : 'ahead:', 'floats, takes off in', b.lift ? b.lift.toFixed(0) : '-', 'm, lands', a.crash || b.crash || c.crash || ''); }
  { let good = 0; for (let k = 0; k < 20; k++) { const p = land({wind: 8, gust: 2, windFrom: (k % 2 ? 90 : -90) * D, seed: 1 + 7 * k}); good += !!p.touch && !p.crash; } say(good === 20, 'gusty 8 m/s from the side:', good, 'of 20 landings fine'); }
  for (const [gas, foot] of [[.15, 1], [.3, -1], [1, 1]]) { p = new Plane(v, {...load, ...lake}); let lean = 0; for (let t = 0; t < 20 && !p.crash; t += dt) { p.c.throttle = gas; p.c.rudder = foot; p.step(dt); lean = Math.max(lean, Math.abs(p.phi / D)); } const round = Math.hypot(p.v[0], p.v[2]) / Math.abs(p.w[1]); say(!p.crash && lean < 15 && (gas > .5 || round < 25), 'turning with', 100 * gas, '% power and full pedal: circle of', (2 * round).toFixed(0), 'm, leans', lean.toFixed(0), 'degrees', p.crash || ''); }
  lakes().then(() => { if (bad) { console.log(bad + ' checks failed'); process.exitCode = 1; } });
}
