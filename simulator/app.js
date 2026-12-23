/* Controls, weather, camera and log. */
{
const {Plane, KT, clamp} = window.X1Physics, {STRIPS, surfaceAt, heightAt, waterAt, View, D} = window.X1World, {versions, refs} = window.X1Versions;
const $ = id => document.getElementById(id), KEY = 'portage-sim-1';
const st = {ver: 1, strip: 0, people: 140, bags: 20, fuel: 70, elev: 0, dT: 0, wind: 0, from: 0, gust: 0, vis: 40, wet: false, easy: true, cam: 0, log: [], sound: true, volume: .7, dials: innerWidth > 760};
try { Object.assign(st, JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { /* no storage: start fresh */ }
Object.assign(st, window.claude?.hot?.data ?? {}); st.ver = versions[st.ver] ? st.ver : 0; st.strip = STRIPS[st.strip] ? st.strip : 0;
window.claude?.hot?.snapshot(() => st);
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* fine */ } };
let view, dials, p, paused = false, msgT = 0, orbit = [0, .16], zoom = 1, eye = null, keys = {}, pad = null, foot = 0, sound = null, was = {};
const say = (t, s = 6) => { $('msg').textContent = t; $('msg').classList.toggle('on', !!t); msgT = s; };
const slider = (id, label, min, max, step, key, show, hard) => `<label for="${id}">${label} <output id="${id}o"></output></label><input id="${id}" type="range" min="${min}" max="${max}" step="${step}" data-k="${key}" data-hard="${hard ? 1 : ''}">`;
const fmt = {people: v => v + ' kg', bags: v => v + ' kg', fuel: v => v + ' L', elev: v => v + ' m', volume: v => Math.round(v * 100) + ' %', dT: v => (v > 0 ? '+' : '') + v + ' °C against normal', wind: v => v + ' kt', from: v => String(v).padStart(3, '0') + '°', gust: v => v ? '± ' + v + ' kt' : 'none', vis: v => v + ' km'};
$('load').innerHTML = slider('people', 'People', 50, 220, 5, 'people', 0, 1) + slider('bags', 'Bags', 0, 70, 5, 'bags', 0, 1) + slider('fuel', 'Fuel', 10, 130, 5, 'fuel', 0, 1);
$('wx').innerHTML = slider('dT', 'Heat', -20, 30, 5, 'dT') + slider('wind', 'Wind', 0, 30, 1, 'wind') + slider('from', 'Wind comes from', 0, 350, 10, 'from') + slider('gust', 'Gusts', 0, 15, 1, 'gust') + slider('vis', 'You can see', 1, 40, 1, 'vis') + '<div class="row"><button id="wet" aria-pressed="false">Rain, wet ground</button></div>';
$('elev').dataset.k = 'elev'; $('oE').id = 'elevo'; $('volume').dataset.k = 'volume';
const PRESETS = {'Calm': {dT: 0, wind: 0, gust: 0, vis: 40, wet: false, elev: 0}, 'Crosswind': {wind: 14, gust: 4, vis: 40, wet: false, side: 90}, 'Desert heat': {dT: 25, elev: 600, wind: 6, gust: 5, vis: 40, wet: false, side: 20}, 'High and hot': {dT: 20, elev: 2000, wind: 0, gust: 2, vis: 40, wet: false}, 'Rain': {dT: -5, wind: 12, gust: 6, vis: 5, wet: true, side: 40}, 'Fog': {dT: -5, wind: 0, gust: 0, vis: 1, wet: true}};
$('presets').innerHTML = Object.keys(PRESETS).map(k => `<button>${k}</button>`).join('');
$('ver').innerHTML = versions.map((v, i) => `<option value="${i}">${v.name}</option>`).join(''); $('strip').innerHTML = STRIPS.map((s, i) => `<option value="${i}">${s.name}</option>`).join('');
const weather = () => { if (!p) return; Object.assign(p.o, {elevation: st.elev, dT: st.dT, wind: st.wind * KT, windFrom: st.from * D, gust: st.gust * KT, wet: st.wet, easy: st.easy}); };
function sync() {
  for (const e of document.querySelectorAll('[data-k]')) { e.value = st[e.dataset.k]; $(e.id + 'o').textContent = fmt[e.dataset.k](st[e.dataset.k]); }
  $('ver').value = st.ver; $('strip').value = st.strip; $('wet').setAttribute('aria-pressed', st.wet); $('bEasy').setAttribute('aria-pressed', st.easy); $('bSound').setAttribute('aria-pressed', st.sound); $('bSound').textContent = st.sound ? 'Sound on' : 'Sound off'; $('bDials').setAttribute('aria-pressed', st.dials); document.body.classList.toggle('dials', st.dials); $('bEasy').textContent = st.easy ? 'Easy: helps you' : 'Bare aircraft';
  const v = versions[st.ver], m = v.empty + st.people + st.bags + st.fuel * v.fuelDensity, r = refs[v.name];
  $('verNote').textContent = `${v.engine}. Weighs ${m.toFixed(0)} kg now, ${v.mtow} allowed${m > v.mtow ? ': too heavy by ' + (m - v.mtow).toFixed(0) + ' kg' : ''}. Plan at full weight: ${r.grass.toFixed(0)} m of grass to take off, stall at ${r.stall_ld.toFixed(0)} kt with landing flaps, cruise ${r.kt75.toFixed(0)} kt true speed at 2,440 m.`;
  $('log').innerHTML = '<tr><th>What</th><th>Aircraft</th><th>Surface</th><th>Run</th><th>Weather</th></tr>' + (st.log.length ? st.log.map(l => `<tr>${l.map(c => '<td>' + String(c).replace(/[&<>"']/g, '') + '</td>').join('')}</tr>`).join('') : '<tr><td colspan="5">Nothing yet. Your first take-off will appear here.</td></tr>');
  save();
}
const levers = () => { const c = p.c; $('oT').textContent = Math.round(c.throttle * 100) + ' %'; $('thr').value = c.throttle * 100; $('oF').textContent = Math.round(c.flap) + '°'; $('flp').value = c.flap; $('oR').textContent = Math.round(c.trim * 100); $('trm').value = c.trim * 100; $('bBrake').setAttribute('aria-pressed', c.brake > 0); $('bTail').setAttribute('aria-pressed', c.tailDown); $('bTail').textContent = c.tailDown ? 'Tail wheel down' : 'Tail wheel folded'; $('bHold').setAttribute('aria-pressed', c.hold !== null); };
function cruise() {
  restart(false); const s = STRIPS[st.strip], h = s.hdg * D; p.place(s.x, s.z, h, Math.max(300, 2440 - st.elev), 55); Object.assign(p.c, {throttle: 1, flap: 0, brake: 0, tailDown: false, hold: p.x[1]}); p.flap = 0; p.tail = p.tailPart = 0; p.rpm = 1; levers();
  say(st.easy ? 'Cruise at 2,440 m, height held for you. The plan expects ' + refs[versions[st.ver].name].kt75.toFixed(0) + ' kt true speed here.' : 'Cruise at 2,440 m. Holding the height needs Easy handling.', 9);
}
// says once per flight what keeps the aircraft slow
function slow() {
  const c = p.c; if (p.onGround || p.agl < 60 || c.throttle < .7) return;
  if (!was.flap && p.V > 33 && c.flap > 0) { was.flap = true; say('The flaps are still at ' + Math.round(c.flap) + '. Raise them to 0 to go faster.'); }
  else if (!was.fold && p.V > 42 && c.flap === 0 && c.tailDown) { was.fold = true; say('Fold the tail wheel for about 2 kt more.'); }
}
function restart(approach) {
  const v = versions[st.ver], s = STRIPS[st.strip], h = s.hdg * D; p = new Plane(v, {people: st.people, bags: st.bags, fuel: st.fuel, surfaceAt, heightAt, waterAt, seed: 1 + Math.floor(Math.random() * 1e6)}); weather();
  const far = approach ? s.len / 2 + 1500 : s.len / 2 - 12; p.place(s.x - Math.cos(h) * far, s.z - Math.sin(h) * far, h, approach ? 115 : 0, approach ? 28 : 0);
  Object.assign(p.c, {throttle: approach ? .32 : 0, flap: approach ? 40 : 20, brake: approach ? 0 : 1}); p.flap = p.c.flap; p.rpm = p.c.throttle; eye = null; view.setAircraft(v); levers(); was = {};
  say(approach ? 'You are lined up. Hold about 50 kt and aim for the start of the strip.' : 'Engine to 100, then let the brakes go.', 7);
}
const cond = () => [st.wind ? st.wind + ' kt wind' : 'calm', st.elev ? st.elev + ' m' : '', st.dT ? (st.dT > 0 ? '+' : '') + st.dT + ' °C' : '', st.wet ? 'wet' : ''].filter(Boolean).join(', ');
function events() {
  for (const e of p.ev.splice(0)) {
    const row = (what, run, surf) => { st.log.unshift([what + ', ' + p.mass.toFixed(0) + ' kg', versions[st.ver].name, surf, run, cond()]); st.log.length = Math.min(30, st.log.length); sync(); };
    if (e.type === 'lift') { say(`Flying. You used ${e.run.toFixed(0)} m of ${e.surface} and left at ${e.kt.toFixed(0)} kt.`); row('Take-off', e.run.toFixed(0) + ' m', e.surface); }
    if (e.type === 'over15') say(`15 m high after ${e.dist.toFixed(0)} m. Now gain speed, then raise the flaps.`);
    if (e.type === 'touch') sound?.touch(e.sink, e.surface, p.V / KT);
    if (e.type === 'touch') say(e.sink < 1 ? `Soft touch: ${e.sink.toFixed(1)} m/s.` : e.sink < 3.2 ? `Touch at ${e.sink.toFixed(1)} m/s. The legs are planned for 3.2.` : `Hard: ${e.sink.toFixed(1)} m/s. The legs are planned for 3.2, so check them.`);
    if (e.type === 'stopped') { say(`Stopped ${e.run.toFixed(0)} m after touching ${e.surface}.`); row('Landing', e.run.toFixed(0) + ' m', e.surface); }
  }
}
const CAMS = ['behind', 'pilot', 'side', 'ground'];
let near = false;
function camera(dt) {
  near = false;
  const u = p.R[1], x = p.x, n = CAMS[st.cam];
  if (n === 'pilot') { const e = p.toWorld(view.A.eye).map((v, i) => v + x[i]), a = orbit[0], b = -orbit[1] + .10, d = p.toWorld([Math.cos(a) * Math.cos(b), Math.sin(b), Math.sin(a) * Math.cos(b)]); return {eye: e, to: e.map((v, i) => v + d[i]), up: u, inside: true, near: true, fov: 68}; }
  if (n === 'ground') { const s = STRIPS[st.strip], h = s.hdg * D; return {eye: [s.x - Math.sin(h) * 45, 3, s.z + Math.cos(h) * 45], to: x, up: [0, 1, 0], fov: clamp(4200 / Math.hypot(x[0] - s.x, x[2] - s.z, 60), 8, 60)}; }
  const a = p.hdg + orbit[0] + (n === 'side' ? Math.PI / 2 : Math.PI), r = 13 * zoom, b = clamp(orbit[1], -.05, 1.4), want = [x[0] + r * Math.cos(b) * Math.cos(a), x[1] + r * Math.sin(b) + .8, x[2] + r * Math.cos(b) * Math.sin(a)];
  if (!eye) eye = want; const k = 1 - Math.exp(-dt * 5), off = eye.map((v, i) => v - (want[i])); eye = want.map((v, i) => v + off[i] * (1 - k)); eye = eye.map((v, i) => clamp(v, want[i] - 4, want[i] + 4)); near = true; eye[1] = Math.max(eye[1], heightAt(eye[0], eye[2]) + .7); return {eye, to: [x[0], x[1] + .5, x[2]], up: [0, 1, 0], near};
}
function inputs(dt) {
  const c = p.c, k = keys, to = (key, want, rate) => { c[key] += clamp(want - c[key], -rate * dt, rate * dt); };
  if (pad) { c.roll = pad[0]; c.stick = pad[1]; } else { to('roll', (k.ArrowRight ? 1 : 0) - (k.ArrowLeft ? 1 : 0), 4); to('stick', (k.ArrowDown ? 1 : 0) - (k.ArrowUp ? 1 : 0), 3.2); }
  to('rudder', clamp((k.d ? 1 : 0) - (k.a ? 1 : 0) + foot, -1, 1), 3.5);
  if (k.w || k.s) { c.throttle = clamp(c.throttle + (k.w ? 1 : -1) * .55 * dt, 0, 1); levers(); }
  const i = $('pad').querySelector('i'); i.style.left = 50 + 36 * c.roll + '%'; i.style.top = 50 + 36 * c.stick + '%';
}
function gauges() {
  $('gS').firstElementChild.textContent = p.V < 1.5 ? 0 : (p.ias / KT).toFixed(0); $('gA').textContent = Math.max(0, p.onGround ? 0 : p.agl).toFixed(p.agl < 10 ? 1 : 0); $('gC').textContent = Math.abs(p.v[1]) < .05 ? '0.0' : p.v[1].toFixed(1); $('gH').textContent = String(Math.round((p.hdg / D + 360) % 360)).padStart(3, '0');
  $('gW').firstElementChild.textContent = p.gforce.toFixed(1); $('gW').classList.toggle('warn', p.load > 3.8 || p.load < -1.5); $('gS').classList.toggle('warn', !p.onGround && p.V > 8 && p.stall - p.al < 4 * D);
  $('facts').innerHTML = [`${versions[st.ver].name}`, p.onGround ? 'on ' + p.surface : 'flying', `engine ${p.power.toFixed(0)} kW at ${(Math.round(p.turns / 10) * 10)} rpm`, `${p.a.auto ? 'automatic' : 'simple'} propeller`, p.V > 8 ? `true speed ${(p.V / KT).toFixed(0)} kt` : '', `fuel ${p.fuel.toFixed(0)} L, weight ${p.mass.toFixed(0)} kg`, `wind ${(Math.hypot(p.wind[0], p.wind[2]) / KT).toFixed(0)} kt`, !p.touch && p.onGround ? `run ${Math.hypot(p.x[0] - p.start[0], p.x[2] - p.start[1]).toFixed(0)} m` : ''].filter(Boolean).join('<br>');
}
let last = 0, drawn = 0, acc = 0, over = false;
function loop(now) {
  const dt = Math.min(.05, (now - last) / 1000 || 0); last = now;
  if (!paused && !p.crash) { inputs(dt); acc += dt; while (acc > 0) { p.step(1 / 240); acc -= 1 / 240; } events(); slow(); over = false; }
  if (p.crash && !over) { over = true; sound?.crash(); say(p.crash + ' Press Restart to try again.', 1e9); }
  if (msgT > 0 && !paused && (msgT -= dt) <= 0) say('', 0);
  if (!was.g && p.gMax > 3.8) { was.g = true; say(`${p.gMax.toFixed(1)} g: more than the 3.8 the aircraft is planned for. A real one would need an inspection.`); }
  if (sound && was.tail !== undefined && was.tail !== p.tail && (p.tail === 0 || p.tail === 1)) sound.clunk(); was.tail = p.tail;
  const cam = camera(dt), still = paused || p.crash; view.frame(p, cam, {vis: st.vis, wet: st.wet, strip: STRIPS[st.strip]}, still ? 0 : dt); if (now - drawn > 45) { gauges(); if (st.dials) dials.frame(p, refs[versions[st.ver].name], (now - drawn) / 1000); drawn = now; }
  if (sound) { const d = Math.hypot(...cam.eye.map((v, i) => v - p.x[i])) || 1; sound.frame(p, {on: st.sound, paused, inside: !!cam.inside, distance: d, away: cam.near ? 0 : cam.eye.reduce((q, v, i) => q + (p.x[i] - v) * p.v[i], 0) / d, wet: st.wet, volume: st.volume}, dt); }
  requestAnimationFrame(loop);
}
// browsers allow sound only after a click or a key
function wake() { if (!st.sound) return; try { sound ??= new window.X1Sound(); if (sound.x.state === 'suspended') sound.x.resume(); } catch (e) { sound = null; } }
for (const t of ['pointerdown', 'keydown']) addEventListener(t, wake);
document.addEventListener('visibilitychange', () => { if (sound) document.hidden ? sound.x.suspend() : sound.x.resume(); });
const toggle = { bPause() { paused = !paused; $('bPause').setAttribute('aria-pressed', paused); }, bCam() { st.cam = (st.cam + 1) % 4; orbit = [0, .16]; eye = null; $('bCam').textContent = 'View: ' + CAMS[st.cam]; save(); }, bReset: () => restart(false), bFinal: () => restart(true), bCruise: cruise, bHold() { const c = p.c; if (c.hold === null && !st.easy) return say('Holding the height needs Easy handling. It is under Aircraft and weather.'); if (c.hold === null && p.onGround) return say('Take off first, then hold the height.'); c.hold = c.hold === null ? p.x[1] : null; levers(); },
  bSetup() { const o = $('setup').classList.toggle('on'); $('bSetup').setAttribute('aria-expanded', o); }, close() { toggle.bSetup(); $('bSetup').focus(); }, bBrake() { p.c.brake = p.c.brake ? 0 : 1; levers(); }, bTail() { p.c.tailDown = !p.c.tailDown; levers(); }, bEasy() { st.easy = !st.easy; weather(); sync(); },
  wet() { st.wet = !st.wet; weather(); sync(); }, bClear() { st.log = []; sync(); }, bSound() { st.sound = !st.sound; wake(); sync(); }, bDials() { st.dials = !st.dials; sync(); } };
for (const [id, fn] of Object.entries(toggle)) $(id).addEventListener('click', e => { fn(); if (e.detail) e.currentTarget.blur(); });
document.querySelectorAll('[data-k]').forEach(e => { e.addEventListener('input', () => { st[e.dataset.k] = +e.value; weather(); sync(); }); if (e.dataset.hard) e.addEventListener('change', () => restart(false)); });
$('ver').addEventListener('change', e => { st.ver = +e.target.value; sync(); restart(false); }); $('strip').addEventListener('change', e => { st.strip = +e.target.value; sync(); restart(false); });
$('presets').addEventListener('click', e => { const q = PRESETS[e.target.textContent]; if (!q) return; const {side, ...rest} = q; Object.assign(st, rest); if (side !== undefined) st.from = Math.round((STRIPS[st.strip].hdg + side) / 10) * 10 % 360; weather(); sync(); });
$('thr').addEventListener('input', e => { p.c.throttle = e.target.value / 100; levers(); }); $('flp').addEventListener('input', e => { p.c.flap = +e.target.value; levers(); }); $('trm').addEventListener('input', e => { p.c.trim = e.target.value / 100; levers(); });
for (const [id, s] of [['rL', -1], ['rR', 1]]) { $(id).addEventListener('pointerdown', e => { foot = s; e.currentTarget.setPointerCapture(e.pointerId); }); for (const t of ['pointerup', 'pointercancel']) $(id).addEventListener(t, () => { foot = 0; }); }
const stick = e => { const r = $('pad').getBoundingClientRect(), q = [(e.clientX - r.left) / r.width * 2 - 1, (e.clientY - r.top) / r.height * 2 - 1].map(v => clamp(v / .72, -1, 1)); pad = q.map(v => Math.sign(v) * Math.abs(v) ** 1.5); };
$('pad').addEventListener('pointerdown', e => { $('pad').setPointerCapture(e.pointerId); stick(e); }); $('pad').addEventListener('pointermove', e => { if (pad) stick(e); }); for (const t of ['pointerup', 'pointercancel']) $('pad').addEventListener(t, () => { pad = null; });
let drag = null; $('view').addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; $('view').setPointerCapture(e.pointerId); }); $('view').addEventListener('pointermove', e => { if (!drag) return; orbit[0] += (e.clientX - drag[0]) * .006; orbit[1] = clamp(orbit[1] + (e.clientY - drag[1]) * .005, -.6, 1.4); drag = [e.clientX, e.clientY]; }); $('view').addEventListener('pointerup', () => { drag = null; }); $('view').addEventListener('wheel', e => { zoom = clamp(zoom * Math.exp(e.deltaY * .001), .5, 6); }, {passive: true});
addEventListener('keydown', e => {
  if (e.target.matches('select,input') || e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if (k === ' ' && e.target.matches('button')) return; if (/^Arrow/.test(k) || k === ' ') e.preventDefault(); if (e.repeat && !/^Arrow|[adws]/.test(k)) return; keys[k] = true;
  if (k === 'f') p.c.flap = Math.min(40, p.c.flap + 10); if (k === 'r') p.c.flap = Math.max(0, p.c.flap - 10); if (k === 't') p.c.tailDown = !p.c.tailDown; if (k === ' ') p.c.brake = p.c.brake ? 0 : 1; if (k === 'b') p.c.brake = 1; if (k === 'c') toggle.bCam(); if (k === 'p') toggle.bPause(); if (k === 'i') toggle.bDials(); if (k === 'm') toggle.bSound(); if (k === 'h') toggle.bHold(); levers();
});
addEventListener('keyup', e => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; keys[k] = false; if (k === 'b') { p.c.brake = 0; levers(); } }); addEventListener('blur', () => { keys = {}; });
try { view = new View($('view')); dials = new window.X1Gauges($('dials')); restart(false); $('bCam').textContent = 'View: ' + CAMS[st.cam]; sync(); requestAnimationFrame(loop); window.portage = {get plane() { return p; }, get sound() { return sound; }, view, st, sync, restart, weather}; }
catch (e) { say('This browser cannot show 3D here. Try another browser or device.', 1e9); console.error(e); }
}
