/* Run with node. Water has to lie level: lakes like a plane, streams level from bank to bank */
global.window = {}; require('./bc.js'); const L = require('./terrain.js');
(async () => {
  L.lay(await L.unpack(window.X1BC)); const {deep, flow} = L.now, n = 3072, size = 2 * L.EDGE / n, world = p => [((p / n | 0) + .5) * size - L.EDGE + L.OX, (p % n + .5) * size - L.EDGE + L.OZ];
  let lake = 0, leaning = 0, stream = 0, tilted = 0;
  for (let p = 0; p < n * n; p += 3) { if (deep[p] >= 128) continue; const q = ((p / n | 0) >> 1) * (n / 2) + ((p % n) >> 1), a = (flow[q * 4] - 128) / 127, b = (flow[q * 4 + 1] - 128) / 127, m = Math.hypot(a, b), [x, z] = world(p), [sx, sz] = L.slopeAt(x, z);
    if (m <= .05) { lake++; leaning += Math.hypot(sx, sz) > .02; } else { stream++; tilted += Math.abs(sz * a - sx * b) / m > .10; } }
  const one = 100 * leaning / lake, two = 100 * tilted / stream, bad = one > .3 || two > 8 || lake < 20000; console.log(bad ? 'BAD' : 'ok ', `water: ${one.toFixed(2)} % of the lakes and ${two.toFixed(1)} % of the streams still lean`);
  for (const l of L.LAKES) { const h = []; for (let p = 0; p < n * n; p += 7) if (deep[p] < 100) { const [x, z] = world(p); if (Math.hypot(x - l.x, z - l.z) < 700) h.push(L.heightAt(x, z)); } h.sort((a, b) => a - b); const d = h[Math.floor(h.length * .995)] - h[Math.floor(h.length * .005)]; if (!h.length || d > .1) { console.log('BAD', l.name, 'is not flat:', d); process.exitCode = 1; } else console.log('ok ', l.name, 'is flat, points looked at:', h.length); }
  if (bad) process.exitCode = 1;
})();
