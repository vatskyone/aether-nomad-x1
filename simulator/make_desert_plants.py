"""Pictures of the small plants around Moab for the simulator: dry bunchgrass, sagebrush, blackbrush, Mormon tea, rabbitbrush, saltbush, yucca, prickly pear, and tamarisk and willow for the river.

The plants are grown by simple rules, no photo and no scan. Same form as meadow.js: each picture shows one patch from the front, and the simulator draws it as two crossed planes.
Use: python3 make_desert_plants.py [PREVIEW.png]. Writes desert-plants.js. Needs numpy and Pillow.
"""
import base64, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

N, FINE, UP = 320, 3, np.array([0, 1., 0])
unit = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Plant:
    def __init__(self, seed): self.r = np.random.default_rng(seed); self.P, self.C = [], []

    def blades(self, foot, d, length, wide, bend, low, high, step=.0012, tip=.15):          # many thin blades or twigs at once: they start at foot, go along d and bend down; returns their ends
        n = len(foot); r = self.r; length = np.broadcast_to(length, n); m = np.maximum(8, (length / step * np.maximum(1, wide / step * .9)).astype(int)); i = np.repeat(np.arange(n), m); t = r.random(len(i)); l = length[i][:, None]; T = t[:, None]
        side = unit(np.cross(d, r.normal(0, 1, (n, 3))))[i]; g = np.broadcast_to(bend, n)[i][:, None]; p = foot[i] + d[i] * l * T - UP * g * l * T ** 2.2 + side * r.uniform(-.5, .5, (len(i), 1)) * wide * (1 - (1 - tip) * T)
        c = np.array(low) * (1 - T) + np.array(high) * T; self.P.append(p); self.C.append(c * (1 + .22 * r.normal(0, 1, (n, 1)))[i].clip(.4, 1.7)); return foot + d * length[:, None] - UP * (np.broadcast_to(bend, n) * length)[:, None]

    def leaves(self, at, long, wide, colours, each=26, up=.4, mix=.22):                        # small flat leaves
        r = self.r; n = len(at); a = unit(r.normal(0, 1, (n, 3)) + UP * up); b = unit(np.cross(a, r.normal(0, 1, (n, 3)))); i = np.repeat(np.arange(n), each); s = r.uniform(-1, 1, (len(i), 2)); s[:, 1] *= np.sqrt(np.maximum(0, 1 - s[:, 0] ** 2)); size = r.uniform(.6, 1.25, (n, 1))[i]
        self.P.append(at[i] + (a[i] * s[:, :1] * long + b[i] * s[:, 1:] * wide) * size / 2); q = np.array(colours)[r.integers(0, len(colours), n)] * (1 + mix * r.normal(0, 1, (n, 1))).clip(.45, 1.6); light = .72 + .5 * np.abs(np.cross(a, b) @ unit(np.array([-.4, .8, .45]))); self.C.append((q * light[:, None])[i])

    def spread(self, n, x, z=None): r = self.r; a, q = r.random(n) * 6.283, np.sqrt(r.random(n)); return np.stack([np.cos(a) * q * x, np.zeros(n), np.sin(a) * q * (z or x * .6)], 1)

    def ways(self, n, tilt): r = self.r; a, t = r.random(n) * 6.283, np.abs(r.normal(0, tilt, n)).clip(0, 1.45); return np.stack([np.sin(t) * np.cos(a), np.cos(t), np.sin(t) * np.sin(a)], 1)

    def mound(self, at, high, half, n, each, spread=.055, low=.06):                               # where the leaves of a low round shrub sit: in clumps over its whole shell, down to the ground
        r = self.r; a, y = r.random(n) * 6.283, r.random(n) ** .9; q = np.sqrt(1 - y ** 2 * .95) * r.uniform(.70, 1.05, n) * (.80 + .20 * np.sin(a * 3 + n)) * half; c = np.array(at) + np.stack([np.cos(a) * q, low + y * (high - low) * r.uniform(.82, 1.04, n), np.sin(a) * q], 1); return np.repeat(c, each, 0) + r.normal(0, spread, (n * each, 3))

    def bush(self, at, high, half, stems, bark, wide=.012, forks=3, tilt=.62, twigs=5):         # a shrub that forks from the ground; returns the ends of the twigs
        r = self.r; f = np.array(at) + self.spread(stems, half * .18); d = unit(self.ways(stems, tilt) * [half / high * 1.25, 1, half / high * 1.25]); l = high * .46 * r.uniform(.7, 1.15, stems); ends = []; w = wide
        for k in range(forks): e = self.blades(f, d, l, w, .02, bark, bark, tip=.7); ends.append(e); m = twigs if k == forks - 2 else 3; f = np.repeat(e, m, 0); d = unit(np.repeat(d, m, 0) + r.normal(0, .48, (len(f), 3)) + UP * .16); l = np.repeat(l, m) * r.uniform(.42, .72, len(f)); w = max(.0022, w * .55)
        return np.concatenate(ends[1:])


def tufts(p, n, half, high, blades, low, tip, seeds=None, bend=.34, tilt=.62, wide=.0046):   # bunchgrass: separate tussocks
    for c in p.spread(n, half): 
        h = high * p.r.uniform(.6, 1.15); f = c + p.spread(blades, .030); e = p.blades(f, p.ways(blades, tilt), h * p.r.uniform(.45, 1.05, blades), wide, bend, low, tip)
        if seeds: k = p.r.random(blades) < .30; k = e[k & (e[:, 1] > h * .55)]; p.leaves(np.repeat(k, 7, 0) + p.r.normal(0, .016, (len(k) * 7, 3)), .010, .004, seeds, 16)


def grow(job):
    name, seed = job; p = Plant(seed); r = p.r; more = lambda e, k, s: np.repeat(e, k, 0) + r.normal(0, s, (len(e) * k, 3))
    if name == 'field': p.blades(p.spread(900, .48), p.ways(900, .28), r.uniform(.12, .36, 900), .005, .22, (.045, .085, .020), (.115, .175, .045)); 
    elif name == 'alfalfa': e = p.blades(p.spread(260, .46), p.ways(260, .25), r.uniform(.18, .42, 260), .003, .06, (.05, .09, .025), (.08, .13, .035)); p.leaves(more(e, 14, .038), .020, .009, [(.065, .120, .028), (.090, .150, .040), (.045, .088, .022)])
    elif name == 'river grass': p.blades(p.spread(620, .46), p.ways(620, .16), r.uniform(.5, 1.25, 620), .007, .14, (.12, .13, .050), (.20, .20, .085)); 
    elif name == 'galleta': tufts(p, 5, .36, .34, 75, (.17, .130, .068), (.37, .29, .16), [(.42, .35, .22)])
    elif name == 'ricegrass': tufts(p, 3, .30, .52, 95, (.165, .145, .066), (.38, .31, .17), [(.50, .43, .29), (.40, .33, .20)], bend=.22)
    elif name == 'cheatgrass': p.blades(p.spread(260, .44), p.ways(260, .60), r.uniform(.08, .30, 260), .0046, .40, (.20, .135, .070), (.36, .26, .14))
    elif name in ('sagebrush', 'old sagebrush'):
        for c, h in (((0, 0, 0), 1.),) if name == 'sagebrush' else (((-.30, 0, 0), .85), ((.36, 0, .1), .68)): e = p.bush(c, .86 * h, .62 * h, 9, (.13, .105, .080), .020); e = e[e[:, 1] > .16 * h]; p.leaves(more(e, 26, .032), .030, .0085, [(.185, .205, .150), (.225, .245, .185), (.150, .172, .118)], 26, 1.2); m = p.mound(c, .84 * h, .60 * h, 120, 60, .040); p.leaves(m, .032, .009, [(.185, .205, .150), (.225, .245, .185), (.150, .172, .118)], 26, 1.2); k = np.concatenate([m[m[:, 1] > .5 * h][::40], e[e[:, 1] > .5 * h][::3]]); p.blades(k, unit(p.ways(len(k), .2)), .16, .003, .02, (.21, .20, .13), (.30, .26, .16))
    elif name == 'blackbrush': e = p.bush((0, 0, 0), .56, .54, 12, (.115, .100, .088), .012, 4, .80, 4); p.leaves(more(e, 5, .014), .013, .005, [(.100, .108, .060), (.130, .132, .078), (.080, .086, .050)], 14); m = p.mound((0, 0, 0), .50, .50, 130, 26, .032); p.blades(m[::2], p.ways(len(m[::2]), .9), .07, .0026, 0, (.150, .135, .118), (.190, .172, .150)); p.leaves(m, .017, .0065, [(.100, .108, .060), (.130, .132, .078), (.080, .086, .050)], 14)
    elif name == 'mormon tea': 
        f = p.spread(26, .16); e = p.blades(f, p.ways(26, .62), r.uniform(.18, .38, 26), .010, .02, (.17, .15, .085), (.16, .175, .075), tip=.7)
        for k in (9, 4): f = np.repeat(e, k, 0); d = unit(r.normal(0, .42, (len(f), 3)) + UP + f * [.9, 0, .9]); e = p.blades(f, d, r.uniform(.12, .30, len(f)), .0042, .0, (.135, .160, .062), (.205, .225, .095), tip=.7)
    elif name == 'rabbitbrush': f = p.spread(330, .14); d = unit(p.ways(330, .55)); e = p.blades(f, d, r.uniform(.42, .86, 330), .0036, .05, (.17, .17, .115), (.20, .22, .14)); p.leaves(np.concatenate([more(e, 9, .026), more(f + (e - f) * r.uniform(.45, .95, (330, 1)), 12, .024)]), .040, .0035, [(.175, .200, .120), (.215, .235, .150)], 18, 2.); k = e[e[:, 1] > .42]; p.leaves(more(k, 12, .020), .012, .007, [(.36, .28, .125), (.42, .34, .18), (.33, .27, .16)], 16)
    elif name == 'saltbush': e = p.bush((0, 0, 0), .74, .66, 12, (.24, .21, .165), .012, 4, .72, 4); p.leaves(more(e, 11, .026), .022, .0075, [(.255, .265, .200), (.215, .230, .165), (.300, .300, .225)], 20); p.leaves(p.mound((0, 0, 0), .70, .58, 130, 60, .042), .024, .0085, [(.255, .265, .200), (.215, .230, .165), (.300, .300, .225)], 20)
    elif name == 'yucca':
        for c, n, h in (((-.10, 0, 0), 150, .50), ((.28, 0, .1), 90, .38)): a = r.random(n) * 6.283; t = r.uniform(.05, 1.35, n); d = np.stack([np.sin(t) * np.cos(a), np.cos(t), np.sin(t) * np.sin(a)], 1); old = t > 1.12; f = np.array(c) + d * .02 + UP * .03; p.blades(f[~old], d[~old], h * r.uniform(.75, 1.05, (~old).sum()), .0095, .04, (.090, .125, .062), (.190, .215, .115), tip=.12); p.blades(f[old], d[old], h * .8, .009, .10, (.24, .19, .12), (.36, .30, .20), tip=.12)
        p.blades(np.array([[-.10, 0, 0.]]), np.array([[.06, .998, 0]]), 1.0, .011, .0, (.30, .25, .16), (.36, .30, .20)); p.leaves(np.array([-.045, .84, 0]) + r.normal(0, 1, (16, 3)) * [.03, .10, .03], .055, .030, [(.26, .20, .13), (.33, .27, .18)], 220)
    elif name == 'prickly pear':
        pads = [(c, unit(np.array([r.normal(0, .5), .8, r.normal(0, .3)])), 0) for c in p.spread(15, .42, .22)]
        while pads:
            c, d, k = pads.pop(); s = r.uniform(.085, .135) * (1 - .12 * k); b = unit(np.cross(d, unit(np.array([r.normal(0, .45), 0, 1.])))); q = unit(np.cross(d, b)); q = q if q[2] > 0 else -q; n = 42000; u = r.uniform(-1, 1, (n, 2)); u = u[(u ** 2).sum(1) < 1]; y = (u[:, 1:] + 1) / 2; bulge = np.sqrt(1 - (u ** 2).sum(1))[:, None]; pos = c + d * y * s * 1.25 + b * u[:, :1] * s * .5 * (.70 + .45 * y) + q * bulge * s * .10; nor = unit(q * bulge + b * u[:, :1] * .8 + d * u[:, 1:] * .6); l = .55 + .75 * np.maximum(0, nor @ unit(np.array([-.45, .8, .5])))[:, None]; w = r.uniform(0, 1); col = np.array([.125, .170, .075]) * (1 - w * .45) + np.array([.21, .15, .095]) * w * .45; p.P.append(pos); p.C.append(col * l)
            g = np.stack(np.meshgrid(np.arange(-2, 3), np.arange(-2, 3)), -1).reshape(-1, 2) * .36; g = g + (g[:, 1:] / .36 % 2) * [.18, 0]; g = g[(g ** 2).sum(1) < .85]; at = c + d * (g[:, 1:] + 1) / 2 * s * 1.25 + b * g[:, :1] * s * .5 * (.70 + .45 * (g[:, 1:] + 1) / 2) + q * s * .10; p.blades(np.repeat(at, 4, 0), unit(q + r.normal(0, .7, (len(at) * 4, 3))), .028, .0016, 0, (.40, .33, .22), (.55, .50, .40), .0008)
            if k < 2: pads += [(c + d * s * 1.15 + b * s * .3 * v, unit(d + b * v * r.uniform(.4, .9) + UP * .25), k + 1) for v in ((-1, 1) if r.random() < .45 else (r.choice([-1, 1]),)) if r.random() < .72 - .22 * k]
    elif name == 'tamarisk': e = p.bush((0, 0, 0), 2.7, 1.25, 13, (.165, .100, .075), .035, 4, .42, 5); e = e[e[:, 1] > .45]; k = more(e, 5, .10); p.blades(k, unit(p.ways(len(k), .9)), r.uniform(.14, .34, len(k)), .016, .35, (.090, .115, .058), (.165, .185, .095), .004)
    elif name == 'coyote willow':
        f = p.spread(46, .85, .5); d = p.ways(46, .16); l = r.uniform(1.3, 2.7, 46); p.blades(f, d, l, .014, .04, (.21, .13, .085), (.24, .17, .09)); i = r.integers(0, 46, 4200); t = r.uniform(.22, 1.02, (4200, 1)); p.leaves(f[i] + d[i] * l[i][:, None] * t + r.normal(0, .06, (4200, 3)), .100, .011, [(.120, .155, .062), (.155, .190, .085), (.090, .122, .048)], 44, .9)
    elif name == 'snakeweed': f = p.spread(420, .07); d = p.ways(420, .72); e = p.blades(f, d, r.uniform(.16, .34, 420), .0026, .02, (.17, .145, .080), (.185, .200, .080)); p.leaves(more(e, 7, .012), .009, .005, [(.30, .25, .080), (.21, .215, .090)], 12)
    elif name == 'dead shrub': p.bush((0, 0, 0), .55, .62, 16, (.27, .235, .200), .012, 4, .85, 4)
    return picture(name, np.concatenate(p.P), np.concatenate(p.C), r)


def picture(name, P, C, r):
    ok = P[:, 1] > -.01; P, C = P[ok], C[ok]; wide = 2 * np.abs(P[:, 0]).max() * 1.03; high = P[:, 1].max() * 1.03; M = N * FINE
    G = 40; at = np.clip(((P - [-wide / 2, 0, -wide / 2]) / [wide, high, wide] * G).astype(int), 0, G - 1); full = np.zeros((G, G, G), 'f4'); np.add.at(full, tuple(at.T), 1); full = np.minimum(full / max(1, np.percentile(full[full > 0], 75)), 1.5); over = np.cumsum(full[:, ::-1], 1)[:, ::-1] - full * .6; front = np.cumsum(full[:, :, ::-1], 2)[:, :, ::-1] - full * .6; shade = (.30 + .70 * np.exp(-.13 * over)) * (.55 + .45 * np.exp(-.16 * front)); C = C * shade[tuple(at.T)][:, None]          # darker inside, below and behind
    i = ((P[:, 0] / wide + .5) * M).astype(int); j = ((1 - (P[:, 1] - P[:, 2] * .08) / high) * M).astype(int); ok = (i >= 0) & (i < M) & (j >= 0) & (j < M); o = np.argsort(P[ok, 2], kind='stable'); sheet = np.zeros((M * M, 4), 'f4'); k = (j * M + i)[ok][o]; sheet[k, :3] = C[ok][o]; sheet[k, 3] = 1
    f = sheet.reshape(N, FINE, N, FINE, 4).mean((1, 3)); a = f[..., 3:]; m = f[..., :3] / np.maximum(a, 1e-4); known = a[..., 0] > .02; keep = np.where(known[..., None], m, 0)          # colour runs on past the edge, so that no dark rim shows
    for _ in range(6):
        s, w = keep * known[..., None], known.astype('f4')
        for ax in (0, 1): s = s + np.roll(s, 1, ax) + np.roll(s, -1, ax); w = w + np.roll(w, 1, ax) + np.roll(w, -1, ax)
        new = (w > 0) & ~known; keep[new] = s[new] / w[new][..., None]; known |= new
    mean = f[..., :3].sum((0, 1)) / a.sum(); keep[~known] = mean; return name, wide, high, mean, np.concatenate([keep, np.minimum(1, a * 1.25)], 2)


KINDS = ['field', 'alfalfa', 'river grass', 'galleta', 'ricegrass', 'cheatgrass', 'sagebrush', 'old sagebrush', 'blackbrush', 'mormon tea', 'rabbitbrush', 'saltbush', 'yucca', 'prickly pear', 'tamarisk', 'coyote willow', 'snakeweed', 'dead shrub']

if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool: got = list(pool.map(grow, [(k, i + 3) for i, k in enumerate(KINDS)]))
    W = 6; H = -(-len(got) // W); sheet = np.zeros((H * N, W * N, 4), 'f4')
    for i, g in enumerate(got): sheet[i // W * N:(i // W + 1) * N, i % W * N:(i % W + 1) * N] = g[4]; print(i, g[0], f'{g[1]:.2f} x {g[2]:.2f} m', np.round(g[3], 3))
    byte = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8); im = Image.fromarray(np.dstack([byte(sheet[..., :3] ** (1 / 2.2)), byte(sheet[..., 3])]), 'RGBA'); b = io.BytesIO(); im.save(b, 'WEBP', quality=80, method=5, alpha_quality=80); print(im.size, len(b.getvalue()) // 1024, 'KB')
    Path(__file__).with_name('desert-plants.js').write_text('/* Pictures of the small plants around Moab, made by make_desert_plants.py. */\n(typeof window !== \'undefined\' ? window : globalThis).X1DESERTPLANTS = ' + json.dumps({'n': N, 'across': W, 'kinds': [[g[0], round(float(g[1]), 3), round(float(g[2]), 3), round(float(np.dot(g[3], [.3, .6, .1])), 4)] for g in got], 'colour': base64.b64encode(b.getvalue()).decode()}) + ';\n')
    if len(sys.argv) > 1: g = Image.new('RGB', im.size, (205, 160, 125)); g.paste(im, mask=im.getchannel('A')); g.save(sys.argv[1])
