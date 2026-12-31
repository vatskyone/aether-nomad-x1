/* Run with node. Water has to lie level: lakes like a plane, streams level from bank to bank */
global.window = {}; const L = require('./terrain.js');
async function water(id) {
  const m = L.use(id); console.log(m.name); L.lay(await L.unpack(require('./' + m.file))); const {deep, flow} = L.now, n = 3072, size = 2 * L.EDGE / n, world = p => [((p / n | 0) + .5) * size - L.EDGE + L.OX, (p % n + .5) * size - L.EDGE + L.OZ];
  let lake = 0, leaning = 0, stream = 0, tilted = 0;
  for (let p = 0; p < n * n; p += 3) { if (deep[p] >= 128) continue; const q = ((p / n | 0) >> 1) * (n / 2) + ((p % n) >> 1), a = (flow[q * 4] - 128) / 127, b = (flow[q * 4 + 1] - 128) / 127, m = Math.hypot(a, b), [x, z] = world(p), [sx, sz] = L.slopeAt(x, z);
    if (m <= .05) { lake++; leaning += Math.hypot(sx, sz) > .02; } else { stream++; tilted += Math.abs(sz * a - sx * b) / m > .10; } }
  const one = 100 * leaning / lake, two = 100 * tilted / stream, bad = one > (id === 'bc' ? .3 : 7) || two > 8 || lake < (id === 'bc' ? 20000 : 500); console.log(bad ? 'BAD' : 'ok ', `water: ${one.toFixed(2)} % of the lakes and ${two.toFixed(1)} % of the streams still lean`);
  for (const l of L.LAKES) { const h = []; for (let p = 0; p < n * n; p += 7) if (deep[p] < 100) { const [x, z] = world(p); if (Math.hypot(x - l.x, z - l.z) < 700) h.push(L.heightAt(x, z)); } h.sort((a, b) => a - b); const d = h[Math.floor(h.length * .995)] - h[Math.floor(h.length * .005)]; if (!h.length || d > .1) { console.log('BAD', l.name, 'is not flat:', d); process.exitCode = 1; } else console.log('ok ', l.name, 'is flat, points looked at:', h.length); }
  if (bad) process.exitCode = 1;          // the salt ponds of Moab lie in steps, with narrow dams between them: their edges lean
}
const check = (good, ...t) => { console.log(good ? 'ok ' : 'BAD', ...t); if (!good) process.exitCode = 1; };
/* Moab: the real runways at their published heights, room to land and to leave, nothing built on a strip, the river runs downhill */
function moab() {
  const foot = .3048, [run] = L.STRIPS, end = (s, k) => L.heightAt(s.x + k * s.c * s.len / 2, s.z + k * s.s * s.len / 2) + L.now.floor, a = end(run, -1), b = end(run, 1); check(Math.abs(a - 4552.7 * foot) < 1 && Math.abs(b - 4557.9 * foot) < 1, 'Canyonlands Field: ends at', a.toFixed(1), 'and', b.toFixed(1), 'm, published', (4552.7 * foot).toFixed(1), 'and', (4557.9 * foot).toFixed(1));
  for (const s of L.PLACES) { let steep = 0, built = 0, wet = 0; for (let k = -s.len / 2; k <= s.len / 2; k += 5) { const [x, z] = L.world(s, k, 0), y = L.heightAt(x, z); built += !!L.hits(x, y + 1.5, z); wet += L.deepAt(x, z) < 0; } const n = Math.ceil(s.len / 5), low = s.h - s.slope * s.len / 2; for (let d = 100; d < 3000; d += 50) { const [x, z] = L.world(s, -s.len / 2 - d, 0); steep = Math.max(steep, Math.atan2(L.heightAt(x, z) - low, d) / L.D); }
    check(!built && steep < 4.5 && (s.water ? wet > .97 * n : !wet), s.name + ': way in is free above', steep.toFixed(1), 'degrees,', built, 'buildings on it,', wet, 'of', n, 'points under water'); }
  const [x0, z0] = [-7091 + L.OX, 1481 + L.OZ], [x1, z1] = [-9012 + L.OX, -3063 + L.OZ]; check(L.heightAt(x0, z0) >= L.heightAt(x1, z1) && L.flowAt(x0, z0)[0] < 0, 'the Colorado falls from the Portal to Amasa Back and runs that way'); check(L.HOUSES.length > 7000 && L.BUILT.bridges.length > 12 && L.ways.size > 20000, L.HOUSES.length, 'buildings,', L.BUILT.bridges.length, 'bridges');
  check(L.surfaceAt(run.x, run.z) === 'paved', 'the runway is paved');
}
water('bc').then(() => water('moab')).then(moab);
