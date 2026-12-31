/* Controls, weather, camera and log. */
{
const {Plane, KT, clamp} = window.X1Physics, {View, D, LEVELS} = window.X1World, {surfaceAt, heightAt, slopeAt, waterAt, deepAt, flowAt, hits, now: land, PLACES, MAPS} = window.X1Land, Land = window.X1Land, {versions, refs} = window.X1Versions;
const $ = id => document.getElementById(id), KEY = 'portage-sim-1';
// the look of the film: name, label, least, most
const FX = [['fContrast', 'Contrast', -50, 100], ['fColour', 'Colour strength', -100, 100], ['fWarm', 'Cooler or warmer', -100, 100], ['fHue', 'Hue', -50, 50], ['fHigh', 'Bright parts', -100, 100], ['fDark', 'Dark parts', -100, 100], ['fSplit', 'Warm lights, cool shadows', 0, 100], ['fCorner', 'Darker corners', 0, 100], ['fLens', 'Lens bend', 0, 100], ['fFringe', 'Colour edges at the sides', 0, 100], ['fSoft', 'Soft edges', 0, 100], ['fFlare', 'Sun flare', 0, 100], ['fMotion', 'Movement blur', 0, 100], ['fGrain', 'Film grain', 0, 100]];
const LOOKS = {Natural: [18, 6, 4, 0, -10, 6, 15, 30, 20, 20, 15, 40, 35, 0], Cinema: [42, -6, 6, 0, -25, -8, 65, 55, 35, 40, 40, 60, 55, 12], Vivid: [34, 45, 6, 0, 12, 4, 20, 25, 15, 12, 0, 50, 30, 0], Golden: [22, 14, 60, 0, 10, 12, 35, 40, 20, 20, 20, 70, 35, 4], Cold: [28, -16, -55, 0, 8, -6, 25, 40, 20, 20, 15, 30, 35, 4], 'Old film': [-12, -38, 34, 0, -30, 40, 45, 75, 60, 70, 60, 60, 40, 45], Clean: [0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0]}, look = n => Object.fromEntries(FX.map(([k], i) => [k, LOOKS[n][i]]));
const KINDS = window.X1Sound.KINDS, MIX = Object.keys(KINDS), loud = k => 'mix_' + k, normal = () => Object.fromEntries(MIX.map(k => [loud(k), 1]));          // one slider for each kind of sound
const st = {...look('Natural'), ...normal(), ver: 1, strip: 0, people: 140, bags: 20, fuel: 70, dT: 0, wind: 0, from: 0, gust: 0, vis: 40, wet: false, easy: true, cam: 0, log: [], sound: true, volume: .7, round: false, touch: matchMedia('(pointer: coarse)').matches, page: 'fly', hour: 10, cover: .25, base: 1400, kind: 'mixed', rain: 0, bolts: 0, fall: 0, white: 0, lights: false, turbo: false, land: true, bar: true, belly: false, aim: 0, quality: 3, rate: false, day: 0, auto: true};
try { const kept = JSON.parse(localStorage.getItem(KEY) || '{}'); if (kept.wet && kept.rain === undefined && !kept.fall && kept.vis > 1) kept.rain = .5; if (kept.kind === 'storm' && kept.bolts === undefined) kept.bolts = .4; Object.assign(st, kept); } catch (e) { /* no storage: start fresh */ }          // before there was a slider for rain, wet meant rain
Object.assign(st, window.claude?.hot?.data ?? {}); st.ver = versions[st.ver] ? st.ver : 0; if (!MAPS[st.map]) { st.map = 'bc'; st.strip = 0; } Land.use(st.map); if (!PLACES[st.strip]) st.strip = 0;          // settings kept from an older map: start at the first strip
window.claude?.hot?.snapshot(() => st);
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* fine */ } };
let shownRate = 0, head = [0, 0, 0], view, dials, p, paused = false, msgT = 0, orbit = [0, .16], zoom = 1, eye = null, keys = {}, pad = null, foot = 0, sound = null, was = {};
const say = (t, s = 6) => { $('msg').textContent = t; $('msg').classList.toggle('on', !!t); msgT = s; };
const slider = (id, label, min, max, step, key, show, hard) => `<label for="${id}">${label} <output id="${id}o"></output></label><input id="${id}" type="range" min="${min}" max="${max}" step="${step}" data-k="${key}" data-hard="${hard ? 1 : ''}">`;
const fmt = {people: v => v + ' kg', bags: v => v + ' kg', fuel: v => v + ' L', volume: v => Math.round(v * 100) + ' %', dT: v => (v > 0 ? '+' : '') + v + ' °C against normal', wind: v => v + ' kt', from: v => String(v).padStart(3, '0') + '°', gust: v => v ? '± ' + v + ' kt' : 'none', vis: v => v + ' km', hour: v => String(Math.floor(v)).padStart(2, '0') + ':' + String(Math.round(v % 1 * 60)).padStart(2, '0'), cover: v => v <= .02 ? 'none' : v < .3 ? 'a few' : v < .6 ? 'many' : v < .85 ? 'mostly covered' : 'fully covered', base: v => v + ' m above the valley', rain: v => v <= 0 ? 'none' : v < .2 ? 'drizzle' : v < .4 ? 'light rain' : v < .65 ? 'rain' : v < .9 ? 'heavy rain' : 'thunderstorm downpour', bolts: v => v <= 0 ? 'none' : v < .3 ? 'now and then' : v < .7 ? 'often' : 'very often', fall: v => v <= 0 ? 'none' : v < .35 ? 'light' : v < .7 ? 'heavy' : v < .9 ? 'very heavy' : 'blizzard', white: v => v <= 0 ? 'none' : v < .35 ? 'a little' : v < .7 ? 'much' : 'deep', aim: v => v + '°', ...Object.fromEntries(FX.map(([k]) => [k, v => (v > 0 && FX.find(f => f[0] === k)[2] < 0 ? '+' : '') + v]))};
$('load').innerHTML = slider('people', 'People', 50, 220, 5, 'people', 0, 1) + slider('bags', 'Bags', 0, 70, 5, 'bags', 0, 1) + slider('fuel', 'Fuel', 10, 130, 5, 'fuel', 0, 1);
$('hours').innerHTML = slider('hour', 'Clock', 0, 23.75, .25, 'hour'); $('sky').innerHTML = slider('cover', 'Clouds', 0, 1, .05, 'cover') + slider('base', 'Height of the clouds', 300, 4000, 100, 'base');
$('beam').innerHTML = slider('aim', 'Belly light, up and down', -15, 15, 1, 'aim');
$('wx').innerHTML = slider('dT', 'Heat', -20, 30, 5, 'dT') + slider('wind', 'Wind', 0, 30, 1, 'wind') + slider('from', 'Wind comes from', 0, 350, 10, 'from') + slider('gust', 'Gusts', 0, 15, 1, 'gust') + slider('vis', 'You can see', 1, 40, 1, 'vis') + slider('rain', 'Rain', 0, 1, .05, 'rain') + slider('bolts', 'Lightning', 0, 1, .1, 'bolts') + slider('fall', 'Falling snow', 0, 1, .05, 'fall') + slider('white', 'Snow on the ground', 0, 1, .05, 'white') + '<div class="set one" style="margin-top:12px"><button id="wet" aria-pressed="false">Wet ground</button></div>';
$('fx').innerHTML = FX.map(([k, l, a, b]) => slider(k, l, a, b, 1, k)).join(''); $('looks').innerHTML = Object.keys(LOOKS).map(k => `<button>${k}</button>`).join('');
$('volume').dataset.k = 'volume'; for (const k of MIX) fmt[loud(k)] = fmt.volume;
for (const on of ['aircraft', 'nature']) $('mix_' + on).innerHTML = MIX.filter(k => KINDS[k].on === on).map(k => `<div class="mix"><div>${slider(loud(k), KINDS[k].name, 0, 2, .05, loud(k))}</div><button data-hear="${k}" title="Listen" aria-label="Listen: ${KINDS[k].name}"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z"/></svg></button></div>`).join('');
const TIMES = {Dawn: 6.25, Day: 11, Sunset: 17.75, Night: 23}; $('times').innerHTML = Object.keys(TIMES).map(k => `<button>${k}</button>`).join(''); $('qual').innerHTML = [['Low', 0], ['Medium', 1], ['High', 2], ['Ultra', 4], ['Automatic', 3]].map(([k, i]) => `<button data-q="${i}">${k}</button>`).join('');
const DAYS = [['Stands still', 0], ['Real', 1 / 3600], ['1 hour a minute', 1 / 60], ['1 hour in 10 s', .1]]; $('days').innerHTML = DAYS.map(([k], i) => `<button data-d="${i}">${k}</button>`).join('');
const PRESETS = {'Calm': {dT: 0, wind: 0, gust: 0, vis: 40, wet: false, cover: .2, base: 1400}, 'Crosswind': {wind: 14, gust: 4, vis: 40, wet: false, side: 90}, 'Hot day': {dT: 25, wind: 6, gust: 5, vis: 40, wet: false, side: 20}, 'Drizzle': {dT: -5, wind: 4, gust: 1, vis: 12, wet: true, rain: .1, side: 40, cover: 1, base: 600, kind: 'layer'}, 'Rain': {dT: -5, wind: 12, gust: 6, vis: 10, wet: true, rain: .5, side: 40, cover: 1, base: 700, kind: 'rain'}, 'Downpour': {dT: 5, wind: 18, gust: 12, vis: 8, wet: true, rain: 1, side: 40, cover: 1, base: 900, kind: 'storm', bolts: .6}, 'Thunderstorm': {dT: 5, wind: 14, gust: 9, vis: 25, wet: false, side: 40, cover: .55, base: 1300, kind: 'storm', bolts: .4}, 'Fog': {dT: -5, wind: 0, gust: 0, vis: 1, wet: true, cover: .6}, 'Winter day': {dT: -15, wind: 3, gust: 0, vis: 40, wet: false, side: 20, cover: .25, base: 1600, white: .9}, 'Snow': {dT: -15, wind: 6, gust: 2, vis: 5, wet: false, side: 40, cover: 1, base: 900, fall: .5, white: .7, kind: 'rain'}, 'Blizzard': {dT: -20, wind: 26, gust: 10, vis: 1, wet: false, side: 30, cover: 1, base: 600, fall: 1, white: 1, kind: 'rain'}, 'Mountain wind': {dT: 0, wind: 18, gust: 6, vis: 40, wet: false, side: 60, cover: .45, base: 2800}};
const SKIES = [['Mixed', 'mixed'], ['Small heaps', 'fair'], ['High towers', 'towers'], ['Flat layer', 'layer'], ['Rain clouds', 'rain'], ['Thunderstorms', 'storm']]; $('kinds').innerHTML = SKIES.map(([k, v]) => `<button data-c="${v}">${k}</button>`).join('');
$('presets').innerHTML = Object.keys(PRESETS).map(k => `<button>${k}</button>`).join('');
$('ver').innerHTML = versions.map((v, i) => `<button data-v="${i}">${v.name}</button>`).join(''); $('map').innerHTML = Object.entries(MAPS).map(([k, m]) => `<button data-m="${k}"><span>${m.name}</span><small>${m.about}</small></button>`).join('');
const listed = () => { $('strip').innerHTML = PLACES.map((s, i) => { const [name, ...more] = s.name.split(', '); return `<button data-s="${i}"><span>${name}</span><small>${more.join(', ')}</small></button>`; }).join(''); }; listed();
const fill = e => e.style.setProperty('--p', (e.value - e.min) / (e.max - e.min) * 100 + '%');          // the white part of a slider
const soaked = () => st.wet || st.rain > 0;
const weather = () => { if (!p) return; Object.assign(p.o, {elevation: land.floor, dT: st.dT, wind: st.wind * KT, windFrom: st.from * D, gust: st.gust * KT, wet: soaked(), easy: st.easy}); };
const cabin = () => document.body.classList.toggle('cabin', CAMS[st.cam] === 'pilot' && view.kind === 'b3');
const pressed = (id, v) => $(id).setAttribute('aria-pressed', !!v);
function sync() {
  const full = versions[st.ver].tank; $('fuel').max = full; st.fuel = Math.min(st.fuel, full);
  pressed('bLights', st.lights); pressed('lLand', st.land); pressed('lBar', st.bar); pressed('lBelly', st.belly); pressed('bRate', st.rate); pressed('bAuto', st.auto); for (const b of $('kinds').children) b.setAttribute('aria-pressed', b.dataset.c === st.kind); for (const b of $('days').children) b.setAttribute('aria-pressed', +b.dataset.d === st.day); $('rate').hidden = !st.rate; for (const b of $('qual').children) b.setAttribute('aria-pressed', +b.dataset.q === st.quality);
  for (const e of document.querySelectorAll('[data-k]')) { e.value = st[e.dataset.k]; fill(e); $(e.id + 'o').textContent = fmt[e.dataset.k](st[e.dataset.k]); }
  pressed('bBare', st.touch); document.body.classList.toggle('touch', !!st.touch); cabin();
  for (const b of $('map').children) b.setAttribute('aria-pressed', b.dataset.m === st.map); for (const e of document.querySelectorAll('[data-map]')) e.hidden = e.dataset.map !== st.map; for (const b of $('ver').children) b.setAttribute('aria-pressed', +b.dataset.v === st.ver); for (const b of $('strip').children) b.setAttribute('aria-pressed', +b.dataset.s === st.strip); for (const b of $('tabs').children) b.setAttribute('aria-selected', b.dataset.t === st.page); for (const e of $('pages').children) e.classList.toggle('on', e.dataset.p === st.page); for (const b of $('looks').children) b.setAttribute('aria-pressed', LOOKS[b.textContent].every((v, i) => v === st[FX[i][0]])); if (view) view.fx = st; $('where').textContent = versions[st.ver].name + ', ' + PLACES[st.strip].name.split(',')[0] + ', ' + MAPS[st.map].name.split(',')[0]; const wet_ = !!versions[st.ver].floats; for (const b of $('strip').children) b.disabled = !!PLACES[+b.dataset.s].water !== wet_; $('bTail').textContent = wet_ ? 'Water rudders' : 'Tail wheel'; $('bBrake').hidden = wet_;
  $('wet').setAttribute('aria-pressed', soaked()); $('wet').disabled = st.rain > 0; $('bEasy').setAttribute('aria-pressed', st.easy); $('bSound').setAttribute('aria-pressed', st.sound); pressed('mSound', st.sound); $('mSound').textContent = st.sound ? 'Sound is on' : 'Sound is off'; for (const b of document.querySelectorAll('[data-hear]')) b.disabled = !st.sound; $('mNormal').disabled = MIX.every(k => st[loud(k)] === 1); pressed('bDials', st.round); document.body.classList.toggle('dials', st.round); $('bEasy').textContent = st.easy ? 'Easy: helps you' : 'Bare aircraft';
  const v = versions[st.ver], tb = v.turbo && st.turbo ? v.turbo : null, m = v.empty + (tb ? tb.kg : 0) + st.people + st.bags + st.fuel * v.fuelDensity, r = refs[v.name];
  $('verNote').textContent = `${v.engine}. Weighs ${m.toFixed(0)} kg now, ${v.mtow} allowed${m > v.mtow ? ': too heavy by ' + (m - v.mtow).toFixed(0) + ' kg' : ''}. Plan at full weight: ${v.floats ? r.water.lake.toFixed(0) + ' m of water to take off from a lake at 1,500 m, ' + r.water.calm.toFixed(0) + ' m at sea level' : r.grass.toFixed(0) + ' m of grass to take off'}, stall at ${r.stall_ld.toFixed(0)} kt with landing flaps, cruise ${r.kt75.toFixed(0)} kt true speed at 2,440 m.`;
  $('bTurbo').disabled = !v.turbo; pressed('bTurbo', tb); $('bTurbo').textContent = !v.turbo ? 'Not drawn for this version' : tb ? 'Turbo is on' : 'Turbo is off'; $('turboNote').textContent = 'An optional mountain kit' + (v.turbo ? ' of about ' + v.turbo.kg + ' kg' : '') + '. It gives back the air that is missing up high, so the climb stays strong. It never pushes harder than at sea level. Key O switches it. Turning it on also counts its weight; real cooling limits are not in here.';
  $('log').innerHTML = '<tr><th>What</th><th>Aircraft</th><th>Surface</th><th>Run</th><th>Weather</th></tr>' + (st.log.length ? st.log.map(l => `<tr>${l.map(c => '<td>' + String(c).replace(/[&<>"']/g, '') + '</td>').join('')}</tr>`).join('') : '<tr><td colspan="5">Nothing yet. Your first take-off will appear here.</td></tr>');
  save();
}
const levers = () => { const c = p.c; $('oT').textContent = Math.round(c.throttle * 100) + ' %'; $('thr').value = c.throttle * 100; $('oF').textContent = Math.round(c.flap) + '°'; $('flp').value = c.flap; $('oR').textContent = Math.round(c.trim * 100); $('trm').value = c.trim * 100; $('bBrake').setAttribute('aria-pressed', c.brake > 0); $('bTail').setAttribute('aria-pressed', p.floats ? c.waterRudder : c.tailDown); $('bHold').setAttribute('aria-pressed', c.hold !== null); for (const k of ['thr', 'flp', 'trm']) fill($(k)); };
function cruise() {
  restart(false); const s = PLACES[st.strip], h = s.hdg * D; p.place(s.x, s.z, h, Math.max(300, 2440 - land.floor - heightAt(s.x, s.z)), 55); Object.assign(p.c, {throttle: 1, flap: 0, brake: 0, tailDown: false, hold: p.x[1]}); p.flap = 0; p.tail = p.tailPart = 0; p.rpm = 1; levers();
  say(st.easy ? 'Cruise at 2,440 m, height held for you. The plan expects ' + refs[versions[st.ver].name].kt75.toFixed(0) + ' kt true speed here.' : 'Cruise at 2,440 m. Holding the height needs Easy handling.', 9);
}
// the green lamp of the tail wheel lock, in words
function lock() {
  if (!p.a.tailGear || p.onGround) { was.lamp = p.lamp; was.short = false; return; }
  if (p.short && !was.short) { was.short = true; say('Too fast: the tail wheel hangs just short of its lock. The green lamp stays dark until you slow down.'); }
  if (p.lamp && was.lamp === false) { was.short = false; say('Green lamp: the tail wheel is down and locked.'); }
  was.lamp = p.lamp;
}
// says once per flight what keeps the aircraft slow
function slow() {
  const c = p.c; if (p.onGround || p.agl < 60 || c.throttle < .7) return;
  if (!was.flap && p.V > 33 && c.flap > 0) { was.flap = true; say('The flaps are still at ' + Math.round(c.flap) + '. Raise them to 0 to go faster.'); }
  else if (!was.fold && p.V > 42 && c.flap === 0 && c.tailDown) { was.fold = true; say('Fold the tail wheel for about 2 kt more.'); }
}
const ground = (x, z) => { const s = surfaceAt(x, z); return st.white > .3 && s !== 'paved' ? 'snow' : s; };        // the paved runway is kept clear
function restart(approach) {
  const v = versions[st.ver]; if (!!PLACES[st.strip].water !== !!v.floats) { st.strip = v.floats ? PLACES.findIndex(q => q.water) : 0; sync(); }          // floats start on a lake, wheels on a strip
  const s = PLACES[st.strip], h = s.hdg * D; st.fuel = Math.min(st.fuel, v.tank); p = new Plane(v, {people: st.people, bags: st.bags, fuel: st.fuel, surfaceAt: ground, heightAt, slopeAt, waterAt, deepAt, flowAt, hits, turbo: st.turbo, seed: 1 + Math.floor(Math.random() * 1e6)}); weather();
  // on a slope you take off downhill and land uphill, as pilots do in the mountains
  const down = (s.down || s.back) && !approach, far = approach ? s.len / 2 + 1500 : s.len / 2 - 12, k = down ? 1 : -1, x0 = s.x + k * Math.cos(h) * far, z0 = s.z + k * Math.sin(h) * far, from = s.h - s.slope * s.len / 2;
  p.place(x0, z0, down ? h + Math.PI : h, approach ? Math.max(40, from + s.app - heightAt(x0, z0)) : 0, approach ? 28 : 0);
  Object.assign(p.c, {throttle: approach ? .32 : 0, flap: approach ? 40 : 20, brake: approach || v.floats ? 0 : 1}); p.flap = p.c.flap; p.rpm = p.c.throttle; eye = null; acc = 0; if (speed > 1) setSpeed(1); view.setAircraft(v); levers(); was = {};
  say(approach ? (s.down ? 'You are lined up to land uphill. Hold about 50 kt, and keep some engine on: the ground rises to meet you.' : v.floats ? 'You are lined up with the lake. Hold about 50 kt, cut the engine just above the water and touch with the nose a little high.' : 'You are lined up. Hold about 50 kt and aim for the start of the strip.') : v.floats ? (st.touch ? 'You float. Engine to 100, and let it run up onto its steps.' : 'You float. Hold W for full engine and let it run up onto its steps; pull gently at about 45 kt. A and D turn it on the water.') : (down ? 'You are at the top, pointing downhill. ' : '') + (st.touch ? 'Engine to 100, then let the brakes go.' : 'Hold W for full engine, then press Space to let the brakes go. Arrow keys steer. Esc opens the menu.'), 10);
}
const cond = () => [st.wind ? st.wind + ' kt wind' : 'calm', st.dT ? (st.dT > 0 ? '+' : '') + st.dT + ' °C' : '', st.rain ? fmt.rain(st.rain) : st.wet ? 'wet' : '', st.fall ? 'snow falling' : '', st.bolts ? 'lightning' : ''].filter(Boolean).join(', ');
function events() {
  for (const e of p.ev.splice(0)) {
    const row = (what, run, surf) => { st.log.unshift([what + ', ' + p.mass.toFixed(0) + ' kg', versions[st.ver].name, surf, run, cond()]); st.log.length = Math.min(30, st.log.length); sync(); };
    if (e.type === 'lift') { say(`Flying. You used ${e.run.toFixed(0)} m of ${e.surface} and left at ${e.kt.toFixed(0)} kt.`); row('Take-off', e.run.toFixed(0) + ' m', e.surface); }
    if (e.type === 'over15') say(`15 m high after ${e.dist.toFixed(0)} m. Now gain speed, then raise the flaps.`);
    if (e.type === 'touch') sound?.touch(e.sink, e.surface, p.V / KT);
    if (e.type === 'touch') say(e.sink < 1 ? `Soft touch: ${e.sink.toFixed(1)} m/s.` : e.sink < p.a.sink ? `Touch at ${e.sink.toFixed(1)} m/s. The ${p.floats ? 'floats' : 'legs'} are planned for ${p.a.sink}.` : `Hard: ${e.sink.toFixed(1)} m/s. The ${p.floats ? 'floats' : 'legs'} are planned for ${p.a.sink}, so check them.`);
    if (e.type === 'stopped') { say(`Stopped ${e.run.toFixed(0)} m after touching ${e.surface}.`); row('Landing', e.run.toFixed(0) + ' m', e.surface); }
  }
}
/* flying faster than life: the same flight, worked out 2 to 16 times as often. It goes back to normal by itself near the ground */
let speed = 1;
const setSpeed = v => { v = clamp(v, 1, 16); if (v > 1 && low()) { say('Speed-up works in the air, more than 100 m above the ground, or in a climb.'); v = 1; } speed = v; pressed('bSpeed', v > 1); chip(); };
const chip = () => { $('chip').textContent = paused ? 'Paused' : speed > 1 ? speed + ' times faster' : ''; };
const low = () => p.onGround || p.agl < 100 && p.v[1] < .5 || p.agl < 30;
const CAMS = ['behind', 'pilot', 'side', 'ground'];
const n0 = () => CAMS[st.cam] === 'pilot'; let near = false;
function camera(dt) {
  near = false;
  const u = p.R[1], x = p.x, n = CAMS[st.cam];
  if (n === 'pilot') {
    // the head sways a little with the forces, and the view leans into where you look
    const pull = [clamp(-(p.gforce - 1) * .012, -.03, .03), clamp(p.be * .10, -.03, .03)]; head[0] += (pull[0] - head[0]) * Math.min(1, 5 * dt); head[1] += (pull[1] - head[1]) * Math.min(1, 4 * dt); const a = orbit[0] + .06, b = clamp(-orbit[1] - .03 - (p.onGround ? .75 * p.theta : 0), -1.3, 1.1), side = Math.sin(a), q = view.eye, e = p.toWorld([q[0] + .06 * (1 - Math.cos(a)), q[1] + head[0], q[2] + side * .10 + head[1]]).map((v, i) => v + x[i]), d = p.toWorld([Math.cos(a) * Math.cos(b), Math.sin(b), Math.sin(a) * Math.cos(b)]); return {eye: e, to: e.map((v, i) => v + d[i]), up: u, inside: true, near: true, fov: clamp(66 * zoom, 28, 92)};
  }
  if (n === 'ground') { const s = PLACES[st.strip], h = s.hdg * D; const gx = s.x - Math.sin(h) * (s.wide / 2 + 22), gz = s.z + Math.cos(h) * (s.wide / 2 + 22); return {eye: [gx, heightAt(gx, gz) + 2.6, gz], to: x, up: [0, 1, 0], fov: clamp(4200 / Math.hypot(x[0] - s.x, x[2] - s.z, 60), 8, 60)}; }
  // the camera hangs on a soft spring behind the aircraft: a gust moves the aircraft in the picture, not the whole world. Worked out exactly, so it does not depend on how long a picture takes
  const v = p.v, W0 = 6, turn = (q, t) => Math.atan2(Math.sin(t - q), Math.cos(t - q)); if (!eye) eye = {e: [0, 0, 0], v: [...v], yaw: p.hdg, up: 0}; const E = Math.exp(-W0 * dt);
  for (let i = 0; i < 3; i++) { const e = eye.e[i], w = eye.v[i] - v[i], m = w + W0 * e; eye.e[i] = (e + m * dt) * E; eye.v[i] = v[i] + (w - W0 * m * dt) * E; } const far = Math.hypot(...eye.e); if (far > 2.5) eye.e = eye.e.map(q => q * 2.5 / far); eye.yaw += turn(eye.yaw, p.hdg) * (1 - Math.exp(-dt * 3.2));
  const a = eye.yaw + orbit[0] + (n === 'side' ? Math.PI / 2 : Math.PI), r = 13 * zoom, b = clamp(orbit[1], -.05, 1.4), at = x.map((q, i) => q + eye.e[i]), to = [at[0] + r * Math.cos(b) * Math.cos(a), at[1] + r * Math.sin(b) + .8, at[2] + r * Math.cos(b) * Math.sin(a)];
  const need = Math.max(0, heightAt(to[0], to[2]) + .9 - to[1]); eye.up += (need - eye.up) * (1 - Math.exp(-dt * (need > eye.up ? 14 : 2.5))); to[1] += Math.max(eye.up, need - .5); near = true; return {eye: to, to: [at[0], at[1] + .5, at[2]], up: [0, 1, 0], near};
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
  $('gW').firstElementChild.textContent = p.gforce.toFixed(1); $('gW').classList.toggle('warn', p.load > p.a.limitG || p.load < -p.a.minG); $('gS').classList.toggle('warn', !p.onGround && p.V > 8 && p.stall - p.al < 4 * D);
  $('facts').innerHTML = [`${versions[st.ver].name}`, p.onGround ? 'on ' + p.surface : '', `engine ${p.power.toFixed(0)} kW, ${(Math.round(p.turns / 10) * 10)} rpm`, p.V > 8 ? `true speed ${(p.V / KT).toFixed(0)} kt` : '', `fuel ${p.fuel.toFixed(0)} L`, `${p.mass.toFixed(0)} kg`, `wind ${(Math.hypot(p.wind[0], p.wind[2]) / KT).toFixed(0)} kt`, !p.touch && p.onGround ? `run ${Math.hypot(p.x[0] - p.start[0], p.x[2] - p.start[1]).toFixed(0)} m` : ''].filter(Boolean).slice(0, 9).join(' &nbsp; ');
}
/* keeps the picture smooth, see pace.js */
let pacer = null, count = 0, spent = 0;
const applyPace = () => { view.quality(pacer.level); view.shrink = Math.round(pacer.share * 50) / 50; };
const applyQuality = () => { const own = st.quality !== 3, fit = st.fit || {}; pacer ??= new window.X1Pace(); pacer.set(own ? Math.min(3, st.quality) : fit.level ?? 1, own ? 1 : fit.share ?? .9, own); applyPace(); };
function pace(now, gap) {
  count++; spent += gap; if (now - shownRate > 500) { if (st.rate) $('rate').textContent = Math.round(1000 * count / spent) + ' pictures a second, ' + LEVELS[view.level].name + ' detail, ' + Math.round(view.shrink * 100) + ' % sharp' + (pacer.last ? ', graphics chip ' + pacer.load.toFixed(1) + ' ms' : ''); shownRate = now; count = spent = 0; }
  const chip = view.chip || 0; view.chip = 0; if (chip) pacer.last = chip; if (document.hidden) return; if (pacer.tick(now, gap, chip)) { applyPace(); if (!pacer.fixed) st.fit = {level: pacer.level, share: pacer.share}; }
}
let busy = false, last = 0, drawn = 0, acc = 0, over = false, before = null, beats = [], beat = 0, owed = 0;
/* The flight is worked out 240 times a second, pictures come when the screen wants them. So the picture shows the place between the last two steps; without this the world trembles */
const keep = () => { before = {p, x: [...p.x], v: [...p.v], R: p.R.map(r => [...r]), hdg: p.hdg, theta: p.theta}; };
function between(show) {
  const f = clamp(1 + acc * 240, 0, 1), b = before; if (!b || b.p !== p || f >= 1 || Math.hypot(...p.x.map((q, i) => q - b.x[i])) > 3) return show();
  const now = {x: p.x, v: p.v, R: p.R, hdg: p.hdg, theta: p.theta}, on = (u, w) => u.map((q, i) => q + (w[i] - q) * f), unit = u => { const l = Math.hypot(...u); return u.map(q => q / l); }, F = unit(on(b.R[0], p.R[0])), U0 = on(b.R[1], p.R[1]), k = F.reduce((q, w, i) => q + w * U0[i], 0), U = unit(U0.map((q, i) => q - k * F[i]));
  Object.assign(p, {x: on(b.x, p.x), v: on(b.v, p.v), R: [F, U, [F[1] * U[2] - F[2] * U[1], F[2] * U[0] - F[0] * U[2], F[0] * U[1] - F[1] * U[0]]], hdg: b.hdg + Math.atan2(Math.sin(p.hdg - b.hdg), Math.cos(p.hdg - b.hdg)) * f, theta: b.theta + (p.theta - b.theta) * f}); try { return show(); } finally { Object.assign(p, now); }
}
// the time between pictures jumps about by a millisecond or two although the screen is regular: count whole beats of the screen and pay back the rest slowly
function steady(gap) {
  if (!(gap > 0) || gap > 100) { owed = 0; return gap; } beats.push(gap); if (beats.length > 40) beats.shift(); if (beats.length % 8 === 0 || !beat) beat = [...beats].sort((a, b) => a - b)[beats.length >> 1];
  const n = Math.max(1, Math.round(gap / beat)), t = Math.abs(gap - n * beat) < .3 * beat ? n * beat : gap; owed += gap - t; const back = clamp(owed * .1, -.04 * beat, .04 * beat); owed -= back; return t + back;
}
function loop(now) {
  if (busy) { last = now; return requestAnimationFrame(loop); }          // another place is being unpacked
  const gap = now - last, dt = Math.min(.05, steady(gap) / 1000 || 0); last = now;
  if (!paused && !menu && !p.crash) { inputs(dt); if (speed > 1 && low()) { setSpeed(1); say('Close to the ground: back to normal speed.'); } acc += dt * speed; while (acc > 0 && !p.crash) { keep(); p.step(1 / 240); acc -= 1 / 240; if (speed > 1 && p.agl < 30) { acc = 0; } } events(); slow(); lock(); over = false; }
  if (p.crash && !over) { over = true; sound?.crash(); say(p.crash + ' Press Enter, or the round arrow at the top, to try again.', 1e9); }
  if (msgT > 0 && !paused && !menu && (msgT -= dt) <= 0) say('', 0);
  if (!was.g && p.gMax > p.a.limitG) { was.g = true; say(`${p.gMax.toFixed(1)} g: more than the ${p.a.limitG.toFixed(1)} the aircraft is planned for. A real one would need an inspection.`); }
  between(() => { picture(now, gap, dt); }); requestAnimationFrame(loop);
}
function picture(now, gap, dt) {
  const cam = camera(paused || menu ? 0 : dt), still = paused || menu || p.crash; const rush = Math.max(DAYS[st.day][1] * (st.day === 1 ? speed : 1), speed > 1 ? speed / 3600 : 0); if (rush && !still) { st.hour = (st.hour + dt * rush) % 24; if (now - shownRate > 450) $('houro').textContent = fmt.hour($('hour').value = st.hour); }
  if (st.fall > 0 && st.white < 1 && !still) { st.white = Math.min(1, st.white + dt * speed * st.fall / 300); if (now - shownRate > 450) { $('white').value = st.white; $('whiteo').textContent = fmt.white(st.white); } }        // it settles while you fly
  view.frame(p, cam, {vis: st.vis, wet: soaked(), rain: st.rain, bolts: st.bolts, auto: st.auto, strip: PLACES[st.strip], speed, hour: st.hour, cover: st.cover, base: st.base, kind: st.kind, fall: st.fall, white: st.white, ref: refs[versions[st.ver].name], lamps: {on: st.lights, land: st.land, bar: st.bar, belly: st.belly, aim: st.aim}}, still ? 0 : dt); pace(now, gap); if (now - drawn > 90) { gauges(); if (st.round) dials.frame(p, refs[versions[st.ver].name], (now - drawn) / 1000); drawn = now; }
  const booms = view.heard(); if (sound && st.sound && !still) for (const b of booms) sound.thunder(b.far, !!cam.inside, b.power);
  if (sound) { const d = Math.hypot(...cam.eye.map((v, i) => v - p.x[i])) || 1; sound.frame(p, {on: st.sound, paused: paused || menu, inside: !!cam.inside, distance: d, away: cam.near ? 0 : cam.eye.reduce((q, v, i) => q + (p.x[i] - v) * p.v[i], 0) / d, rain: view.raining || 0, snow: view.raining === 0 ? st.fall : 0, white: st.white, hour: st.hour, eye: cam.eye, look: cam.to.map((v, i) => v - cam.eye[i]), life: view.life, heard: view.heardLife, lights: `${st.lights}${st.land}${st.bar}${st.belly}`, volume: st.volume, mix: mixed()}, dt); } if (view.heardLife) view.heardLife.length = 0;
}
// browsers allow sound only after a click or a key
function wake() { if (!st.sound) return; try { sound ??= new window.X1Sound(); if (sound.x.state === 'suspended') sound.x.resume(); } catch (e) { sound = null; } }
for (const t of ['pointerdown', 'keydown']) addEventListener(t, wake);
document.addEventListener('visibilitychange', () => { if (sound) document.hidden ? sound.x.suspend() : sound.x.resume(); });
let menu = false, began = 'take-off', quiet = 0;
const start = how => { began = how; if (menu) toggle.bSetup(); if (paused) toggle.bPause(); how === 'cruise' ? cruise() : restart(how === 'approach'); };
// the tools at the top go away after a while, and come back when the mouse or a finger moves
const stir = () => { document.body.classList.remove('idle'); clearTimeout(quiet); quiet = setTimeout(() => { if (!menu && !paused && !p?.crash && !matchMedia('(pointer: coarse)').matches) document.body.classList.add('idle'); }, 4000); }; for (const t of ['pointermove', 'pointerdown', 'focusin']) addEventListener(t, stir);
const toggle = { bPause() { paused = !paused; pressed('bPause', paused); chip(); }, bCam() { st.cam = (st.cam + 1) % 4; orbit = [0, n0() ? 0 : .16]; zoom = 1; eye = null; sync(); }, bAgain: () => start(began), bReset: () => start('take-off'), bFinal: () => start('approach'), bCruise: () => start('cruise'), bHold() { const c = p.c; if (c.hold === null && !st.easy) return say('Holding the height needs Easy handling. It is in the menu, under Aircraft.'); if (c.hold === null && p.onGround) return say('Take off first, then hold the height.'); c.hold = c.hold === null ? p.x[1] : null; levers(); },
  bSetup() { menu = $('setup').classList.toggle('on'); document.body.classList.toggle('menu', menu); $('bSetup').setAttribute('aria-expanded', menu); keys = {}; if (menu) $('setup').focus({preventScroll: true}); }, close() { toggle.bSetup(); stir(); }, bBrake() { p.c.brake = p.c.brake ? 0 : 1; levers(); }, bTail() { if (p.floats) p.c.waterRudder = !p.c.waterRudder; else p.c.tailDown = !p.c.tailDown; levers(); }, bEasy() { st.easy = !st.easy; weather(); sync(); }, bTurbo() { if (!p.a.turbo) return say('The turbo kit is drawn for B3, B3 Plus and B3-S only.'); st.turbo = p.c.turbo = !st.turbo; sync(); say(st.turbo ? 'Turbo on: full power up to about ' + p.a.turbo.high.toLocaleString('en') + ' m, and ' + p.a.turbo.kg + ' kg heavier. Near sea level you gain nothing.' : 'Turbo off: the engine breathes the thin air as it is.'); },
  wet() { st.wet = !st.wet; weather(); sync(); }, bClear() { st.log = []; sync(); }, bLights() { st.lights = !st.lights; if (st.lights && !st.land && !st.bar && !st.belly) st.land = true; sync(); }, lLand() { st.land = !st.land; sync(); }, lBar() { st.bar = !st.bar; sync(); }, lBelly() { st.belly = !st.belly; sync(); }, bBare() { st.touch = !st.touch; sync(); }, bRate() { st.rate = !st.rate; sync(); }, bAuto() { st.auto = !st.auto; sync(); }, bSpeed() { setSpeed(speed >= 16 ? 1 : speed * 2); }, bSound() { st.sound = !st.sound; wake(); sync(); }, mSound() { toggle.bSound(); }, mNormal() { Object.assign(st, normal()); sync(); }, bDials() { st.round = !st.round; sync(); } };
for (const [id, fn] of Object.entries(toggle)) $(id).addEventListener('click', e => { fn(); if (e.detail) e.currentTarget.blur(); });
document.querySelectorAll('[data-k]').forEach(e => { e.addEventListener('input', () => { const k = e.dataset.k; st[k] = +e.value; if (k === 'rain' && st.rain > 0) { st.fall = 0; st.wet = true; st.cover = Math.max(st.cover, Math.min(1, .6 + .8 * st.rain)); } if (k === 'fall' && st.fall > 0) st.rain = 0; if (k === 'bolts' && st.bolts > 0) { st.kind = 'storm'; st.cover = Math.max(st.cover, .4); } weather(); sync(); }); if (e.dataset.hard) e.addEventListener('change', () => restart(false)); });
$('map').addEventListener('click', e => { const b = e.target.closest('button'); if (b && !busy && b.dataset.m !== st.map) travel(b.dataset.m); }); $('ver').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.ver = +b.dataset.v; restart(false); sync(); }); $('strip').addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; st.strip = +b.dataset.s; sync(); restart(false); });
const mixed = () => Object.fromEntries(MIX.map(k => [k, st[loud(k)]])), hear = k => { if (!st.sound) return; wake(); if (!sound) return; sound.mix = mixed(); sound.listen(k, st.volume); };
$('pages').addEventListener('click', e => { const b = e.target.closest('[data-hear]'); if (b) hear(b.dataset.hear); }); for (const k of MIX) $(loud(k)).addEventListener('change', () => hear(k)); $('volume').addEventListener('change', () => hear('engine'));          // let go of a slider and you hear it
$('tabs').addEventListener('click', e => { if (!e.target.dataset.t) return; st.page = e.target.dataset.t; $('pages').scrollTop = 0; sync(); });
$('presets').addEventListener('click', e => { const q = PRESETS[e.target.textContent]; if (!q) return; const {side, ...rest} = q; Object.assign(st, {rain: 0, bolts: 0, fall: 0, white: 0, kind: 'mixed'}, rest); if (side !== undefined) st.from = Math.round((PLACES[st.strip].hdg + side) / 10) * 10 % 360; weather(); sync(); });
$('looks').addEventListener('click', e => { if (LOOKS[e.target.textContent]) { Object.assign(st, look(e.target.textContent)); sync(); } });
$('kinds').addEventListener('click', e => { const k = e.target.dataset.c; if (!k) return; st.bolts = k !== 'storm' ? 0 : st.bolts || .4; st.kind = k; if (k === 'storm' || k === 'towers') st.cover = Math.max(st.cover, .4); if (k === 'layer' || k === 'rain') st.cover = Math.max(st.cover, .85); sync(); });
$('days').addEventListener('click', e => { if (e.target.dataset.d === undefined) return; st.day = +e.target.dataset.d; sync(); });
$('times').addEventListener('click', e => { const h = TIMES[e.target.textContent]; if (h === undefined) return; st.hour = h; if (h > 20 && !st.lights) { st.lights = true; } sync(); }); $('qual').addEventListener('click', e => { if (e.target.dataset.q === undefined) return; st.quality = +e.target.dataset.q; applyQuality(); sync(); });
$('thr').addEventListener('input', e => { p.c.throttle = e.target.value / 100; levers(); }); $('flp').addEventListener('input', e => { p.c.flap = +e.target.value; levers(); }); $('trm').addEventListener('input', e => { p.c.trim = e.target.value / 100; levers(); });
for (const [id, s] of [['rL', -1], ['rR', 1]]) { $(id).addEventListener('pointerdown', e => { foot = s; e.currentTarget.setPointerCapture(e.pointerId); }); for (const t of ['pointerup', 'pointercancel']) $(id).addEventListener(t, () => { foot = 0; }); }
const stick = e => { const r = $('pad').getBoundingClientRect(), q = [(e.clientX - r.left) / r.width * 2 - 1, (e.clientY - r.top) / r.height * 2 - 1].map(v => clamp(v / .72, -1, 1)); pad = q.map(v => Math.sign(v) * Math.abs(v) ** 1.5); };
$('pad').addEventListener('pointerdown', e => { $('pad').setPointerCapture(e.pointerId); stick(e); }); $('pad').addEventListener('pointermove', e => { if (pad) stick(e); }); for (const t of ['pointerup', 'pointercancel']) $('pad').addEventListener(t, () => { pad = null; });
// each place gets a fresh canvas, so its listeners are set again
let drag = null; const hold = () => { $('view').addEventListener('pointerdown', e => { drag = [e.clientX, e.clientY]; $('view').setPointerCapture(e.pointerId); }); $('view').addEventListener('pointermove', e => { if (!drag) return; orbit[0] += (e.clientX - drag[0]) * .006; orbit[1] = clamp(orbit[1] + (e.clientY - drag[1]) * .005, n0() ? -1 : -.6, 1.4); drag = [e.clientX, e.clientY]; }); $('view').addEventListener('pointerup', () => { drag = null; }); $('view').addEventListener('wheel', e => { zoom = clamp(zoom * Math.exp(e.deltaY * .001), .5, 6); }, {passive: true}); const mine = $('view'); mine.addEventListener('webglcontextlost', () => { if (mine !== $('view')) return; paused = true; say('The graphics chip stopped. Please reload the page.', 1e9); }); };
addEventListener('keydown', e => {
  if (e.key === 'Escape' && !e.repeat) return toggle.bSetup(); if (menu || e.ctrlKey || e.metaKey || e.altKey) return; const k = e.key.length === 1 ? e.key.toLowerCase() : e.key;
  if ((k === ' ' || k === 'Enter') && e.target.matches('button')) return; if (e.target.matches('input')) e.target.blur(); if (k === 'Enter') toggle.bAgain(); if (/^Arrow/.test(k) || k === ' ') e.preventDefault(); if (e.repeat && !/^Arrow|[adws]/.test(k)) return; keys[k] = true;
  if (k === 'f') p.c.flap = Math.min(40, p.c.flap + 20); if (k === 'r') p.c.flap = Math.max(0, p.c.flap - 20); if (k === 't') return toggle.bTail(); if (k === ' ') p.c.brake = p.c.brake ? 0 : 1; if (k === 'b') p.c.brake = 1; if (k === 'c') toggle.bCam(); if (k === 'p') toggle.bPause(); if (k === 'i') toggle.bDials(); if (k === 'm') toggle.bSound(); if (k === 'h') toggle.bHold(); if (k === 'l') toggle.bLights(); if (k === 'o') toggle.bTurbo(); if (k === '.' || k === '+') setSpeed(speed * 2); if (k === ',' || k === '-') setSpeed(speed / 2); if (k === 'u') toggle.bBare(); if (k === 'v') { orbit = [0, n0() ? 0 : .16]; zoom = 1; eye = null; } levers();
});
addEventListener('keyup', e => { const k = e.key.length === 1 ? e.key.toLowerCase() : e.key; keys[k] = false; if (k === 'b') { p.c.brake = 0; levers(); } }); addEventListener('blur', () => { keys = {}; });
/* ---- the place to fly over. Its numbers are loaded when it is chosen, and kept, so going back is quick */
const wait = t => { $('wait').lastElementChild.textContent = t; }, soon = () => new Promise(r => setTimeout(r, 40));
const fetched = (file, has) => new Promise((done, fail) => { if (window[has]) return done(); const e = document.createElement('script'); e.src = file; e.onload = () => window[has] ? done() : fail(new Error(file)); e.onerror = () => { e.remove(); fail(new Error(file)); }; document.head.append(e); });
async function settle(id) {
  const m = MAPS[id]; await Promise.all([fetched(m.file, m.data), ...(m.desert ? [fetched('desert-trees.js', 'X1DESERT'), fetched('desert-plants.js', 'X1DESERTPLANTS')] : [])]).catch(e => { throw Object.assign(e, {missing: true}); });
  Land.use(id); const [d, firs] = await Promise.all([Land.unpack(window[m.data]), View.firs()]); Land.lay(d); await soon(); view = new View($('view'), await View.photo(), firs); applyQuality(); hold();
}
/* to another place: the old picture is given back to the graphics chip first */
async function travel(id) {
  const from = st.map, spot = st.strip; busy = true; $('wait').hidden = false; wait('Travelling to ' + MAPS[id].name + '. This takes a few seconds.'); await soon();
  const leave = () => { view.gl.getExtension('WEBGL_lose_context')?.loseContext(); const old = $('view'), c = old.cloneNode(false); old.replaceWith(c); };
  try { await Promise.all([fetched(MAPS[id].file, MAPS[id].data), ...(MAPS[id].desert ? [fetched('desert-trees.js', 'X1DESERT'), fetched('desert-plants.js', 'X1DESERTPLANTS')] : [])]); }          // nothing is changed before the new place has arrived
  catch (e) { busy = false; $('wait').hidden = true; return say('That map did not arrive. Please check the connection and try again.', 9); }
  try { leave(); st.map = id; st.strip = 0; await settle(id); }
  catch (e) { console.error(e); leave(); st.map = from; st.strip = spot; await settle(from); say('This device could not open that map.', 9); }
  listed(); window.portage.view = view; orbit = [0, n0() ? 0 : .16]; weather(); restart(false); sync(); busy = false; $('wait').hidden = true;
}
// the land is made when the page opens; let the message appear first
setTimeout(async () => {
try {
  if (!window.X1TREES || !window.X1MEADOW) return wait('The map did not arrive. Please check the connection and reload the page.');
  try { await settle(st.map); } catch (e) { if (e.missing) return wait('The map did not arrive. Please check the connection and reload the page.'); throw e; }
  dials = new window.X1Gauges($('dials')); orbit = [0, n0() ? 0 : .16]; restart(false); sync(); stir(); $('wait').hidden = true; requestAnimationFrame(loop); window.portage = {get plane() { return p; }, get sound() { return sound; }, get pacer() { return pacer; }, get busy() { return busy; }, view, st, sync, restart, weather, applyQuality, travel, look(a, b, z = 1) { orbit = [a, b]; zoom = z; eye = null; }};
}
catch (e) { $('wait')?.remove(); say('This browser cannot show 3D here. Try another browser or device.', 1e9); console.error(e); }
}, 30);
}
