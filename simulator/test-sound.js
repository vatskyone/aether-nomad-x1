/* Checks that every recording the sound engine asks for exists, that none is unused, and that each has a credit. node simulator/test-sound.js */
const fs = require('fs'), at = f => fs.readFileSync(__dirname + '/' + f, 'utf8'); globalThis.window = globalThis; require('./sounds.js'); const all = window.X1SOUNDS.all, code = at('sound.js'), list = at('sounds.md'); let bad = 0;
const check = (name, ok) => { bad += !ok; console.log((ok ? 'ok  ' : 'BAD ') + name); };
const words = new Set([...code.matchAll(/'([a-z]+\d?)'/g)].map(m => m[1])), asked = [...code.matchAll(/(?:R|play)\('([a-z]+\d?)'/g)].map(m => m[1]), clips = [...code.matchAll(/clips: \[([^\]]+)\]/g)].flatMap(m => m[1].match(/[a-z]+\d?/g));
const lost = [...new Set([...asked, ...clips])].filter(k => !all[k]), idle = Object.keys(all).filter(k => !words.has(k));
check('every recording that is asked for is there ' + lost, !lost.length); check('no recording lies there unused ' + idle, !idle.length); check('all have a length and sound data', Object.values(all).every(([, s, d]) => s > .02 && d.length > 200)); check('the list of credits names the National Park Service and the licences', /National Park Service/.test(list) && /CC0|[Pp]ublic domain|CC BY/.test(list));
process.exit(bad ? 1 : 0);
