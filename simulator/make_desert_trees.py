"""Pictures of the trees around Moab for the simulator: Utah juniper and pinyon pine (4), Fremont cottonwood (2), in the same form as make_trees.py makes them.

The trees are grown by simple rules, no photo and no scan: a trunk that forks, branches that bend, and tufts of scales, needles or leaves at the ends.
Use: python3 make_desert_trees.py [PREVIEW.png]. Writes desert-trees.js. Needs numpy and Pillow.
"""
import base64, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
preview = sys.argv[1:]; sys.argv = sys.argv[:1]
from make_trees import H, W, TALL, UP, picture, group, hull

# trunks (how many from the ground), lean, crown: half width, lowest leaves, how round; tuft: size, points; colours of leaves and bark
KINDS = [dict(seed=1, kind='juniper'), dict(seed=2, kind='juniper'), dict(seed=5, kind='pinyon'), dict(seed=7, kind='juniper'), dict(seed=11, kind='cottonwood'), dict(seed=14, kind='cottonwood')]
LOOK = {'juniper': dict(stems=4, spread=.42, half=.52, low=.07, tufts=1500, size=.036, leaf=[(.088, .118, .044), (.128, .155, .064), (.064, .092, .036)], bark=(.24, .175, .125)),
        'pinyon': dict(stems=1, spread=.30, half=.40, low=.14, tufts=1400, size=.034, leaf=[(.050, .085, .036), (.080, .115, .050), (.040, .066, .030)], bark=(.17, .12, .09)),
        'cottonwood': dict(stems=2, spread=.34, half=.43, low=.16, tufts=3000, size=.030, leaf=[(.110, .185, .034), (.165, .240, .050), (.080, .140, .028)], bark=(.27, .235, .19))}

def grow(job):
    q = LOOK[job['kind']]; r = np.random.default_rng(job['seed']); P, N, C, K = [], [], [], []; ends = []
    def limb(a, d, l, w, deep):
        n = 7; pts = [a]; d = d / np.linalg.norm(d)
        for i in range(n): d = d + r.normal(0, .16, 3) + [0, .05, 0]; d /= np.linalg.norm(d); pts.append(pts[-1] + d * l / n)
        pts = np.array(pts); m = int(l * w * 1.5e6) + 200; t = r.random(m) * n; i = np.minimum(t.astype(int), n - 1); f = (t - i)[:, None]; c = pts[i] * (1 - f) + pts[i + 1] * f; ax = pts[i + 1] - pts[i]; ax /= np.linalg.norm(ax, axis=1)[:, None]; o = r.normal(0, 1, (m, 3)); o -= (o * ax).sum(1)[:, None] * ax; o /= np.linalg.norm(o, axis=1)[:, None]; rad = w * (1 - .45 * t / n)[:, None]
        P.append(c + o * rad); N.append(o); C.append(np.array(q['bark']) * (.75 + .5 * r.random((m, 1)))); K.append(np.zeros(m, bool)); ends.extend(pts[3:])
        if deep: 
            for _ in range(4 if deep > 1 else 3): s = r.integers(2, n + 1); e = d + r.normal(0, .75, 3); e[1] = abs(e[1]) * .7 + .12; limb(pts[s], e, l * r.uniform(.5, .75), w * .58, deep - 1)
    for k in range(q['stems']): a = 2 * np.pi * (k + r.random() * .6) / q['stems']; tilt = q['spread'] * (r.uniform(.6, 1.2) if q['stems'] > 1 else .15); limb(np.array([.012 * np.cos(a), -.01, .012 * np.sin(a)]), np.array([np.sin(tilt) * np.cos(a), np.cos(tilt), np.sin(tilt) * np.sin(a)]), .46, .030 if job['kind'] != 'cottonwood' else .034, 2)
    ends = np.array(ends)
    # clumps fill a lumpy crown: tufts sit at the ends of the branches and in the outer shell
    balls = []; 
    for _ in range(26 if job['kind'] != 'cottonwood' else 34):
        a, y = r.random() * 6.283, r.uniform(q['low'] + .10, .90); prof = q['half'] * np.sqrt(max(.02, 1 - ((y - .42) / .56) ** 2)) * (1 if job['kind'] != 'pinyon' else 1.1 - .6 * y); rr = prof * np.sqrt(r.random()) * .78; balls.append((rr * np.cos(a), y, rr * np.sin(a), r.uniform(.09, .17) * (1.15 - .4 * y)))
    B = np.array(balls); n = q['tufts']; b = B[r.integers(0, len(B), n)]; d = r.normal(0, 1, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; c = b[:, :3] + d * b[:, 3:4] * r.uniform(.72, 1.05, (n, 1)) * [1.15, .80, 1.15]; near = r.random(n) < .22; c[near] = ends[r.integers(0, len(ends), near.sum())] + r.normal(0, .02, (near.sum(), 3)); ok = (c[:, 1] > q['low']) & (c[:, 1] < .985); c, d = c[ok], d[ok]
    each = 1500 if job['kind'] != 'cottonwood' else 800; i = np.repeat(np.arange(len(c)), each); o = r.normal(0, 1, (len(i), 3)); o /= np.maximum(np.linalg.norm(o, axis=1), 1e-6)[:, None]; way = d[i] * .6 + o; way /= np.linalg.norm(way, axis=1)[:, None]
    # sprays: points along short twigs of one tuft, so that light falls through
    twig = r.integers(0, 14, len(i)); rng = np.random.default_rng(job['seed'] + 100); dirs = rng.normal(0, 1, (len(c), 14, 3)); dirs += d[:, None] * .8; dirs /= np.linalg.norm(dirs, axis=2)[..., None]; t = r.random(len(i))[:, None]; p = c[i] + dirs[i, twig] * t * q['size'] * 1.25 + r.normal(0, q['size'] * (.10 if job['kind'] != 'cottonwood' else .17), (len(i), 3))
    tone = rng.random((len(c), 1)); mix = np.array(q['leaf']); col = np.where(tone < .4, mix[0], np.where(tone < .7, mix[1], mix[2]))[i] * (.72 + .56 * r.random((len(i), 1))) * (.75 + .45 * t); P.append(p); N.append(way); C.append(col); K.append(np.ones(len(i), bool))
    if job['kind'] == 'juniper': m = 9000; k = r.integers(0, len(c), m // 60).repeat(60); P.append(c[k] + r.normal(0, q['size'] * .8, (len(k), 3))); N.append(d[k]); C.append(np.tile([.20, .22, .20], (len(k), 1))); K.append(np.ones(len(k), bool))          # blue berries
    P, N, C, K = np.concatenate(P), np.concatenate(N), np.concatenate(C), np.concatenate(K); hi = np.percentile(P[K][:, 1], 99.95); P = P / hi; q_ = (P[:, 1] < 1.01) & (P[:, 1] > -.012); P, N, C, K = P[q_], N[q_], C[q_], K[q_]
    # how much sky each point sees: the leaves above and beside it
    G = 56; at = lambda Q: tuple(np.clip(((Q + [.6, 0, .6]) / 1.2 * G).astype(int), 0, G - 1).T); full = np.zeros((G,) * 3, 'f4'); np.add.at(full, at(P[K]), 1); full /= max(1, np.percentile(full[full > 0], 80)); light = np.zeros_like(full); total = 0
    for a, up, w in [(0, 9, 1.5)] + [(k * 1.257, .6, 1) for k in range(5)] + [(k * 1.571 + .4, .05, .5) for k in range(4)]:
        v = np.array([np.cos(a), up, np.sin(a)]); v /= np.linalg.norm(v); deep = np.zeros_like(full)
        for t_ in range(1, 12): m = np.round(v * t_ * 1.2).astype(int); deep += np.roll(np.pad(full, 14), [-e for e in m], (0, 1, 2))[14:-14, 14:-14, 14:-14]
        light += w * np.exp(-.50 * deep); total += w
    s = (light / total)[at(P + r.normal(0, .01, P.shape))]; lo, hi = np.percentile(s[K], [3, 97]); s = np.clip((s - lo) / (hi - lo), 0, 1); mid = np.array([0, .45, 0]); out = P - mid; out /= np.maximum(np.linalg.norm(out, axis=1), 1e-6)[:, None]; N = np.where(K[:, None], N * .5 + out * .7, N); N /= np.linalg.norm(N, axis=1)[:, None]
    P = P * [.5, 1, 1]          # these crowns are as wide as they are tall: squeezed into the narrow picture, and pulled wide again by 'wide'
    return [picture(P.astype('f4'), N.astype('f4'), C.astype('f4'), np.where(K, .10 + .90 * s, .2 + .6 * s).astype('f4'), 0, u) for u in UP]

if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool: cells = list(pool.map(grow, KINDS))
    rows = [[c[u] for c in cells] for u in range(4)]; groups = [group([cells[k]] if k > 3 else [cells[k], cells[(k + 1) % 4], cells[(k + 3) % 4]], k) for k in range(6)]; rows += [[g[u] for g in groups] for u in range(4)]
    all_ = np.concatenate([np.concatenate(r, 1) for r in rows]); byte = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8); colour = Image.fromarray(np.dstack([byte(all_[..., :3] ** (1 / 2.2)), byte(all_[..., 3])]), 'RGBA'); shape = Image.fromarray(np.dstack([byte(all_[..., 4:6] * .5 + .5), byte(all_[..., 7])]), 'RGB'); parts = {}
    for name, im, q in (('colour', colour, 62), ('shape', shape, 50)): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=4, alpha_quality=45); parts[name] = base64.b64encode(b.getvalue()).decode(); print(name, im.size, len(b.getvalue()) // 1024, 'KB')
    flat = [p for r in rows for p in r]; Path(__file__).with_name('desert-trees.js').write_text('/* Junipers, pinyon pines and cottonwoods from four heights, made by make_desert_trees.py. */\n(typeof window !== \'undefined\' ? window : globalThis).X1DESERT = ' + json.dumps({'w': W, 'h': H, 'sides': 6, 'up': UP, 'living': 6, 'groups': 6, 'across': 6, 'count': len(flat), 'wide': 2.0, 'tall': TALL, 'fit': [hull(q[..., 3]) for q in flat], **parts}) + ';\n')
    if preview: q = np.asarray(colour).astype('f4'); q[..., :3] *= (.25 + .95 * np.asarray(shape)[..., 2:] / 255) ** .6; c = Image.fromarray(q.clip(0, 255).astype('u1'), 'RGBA'); g = Image.new('RGB', c.size, (205, 165, 135)); g.paste(c, mask=c.getchannel('A')); g.resize((g.width // 2, g.height // 2)).save(preview[0])
