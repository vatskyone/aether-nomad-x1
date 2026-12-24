"""Makes the pictures of grass, flowers, ferns and bushes for the simulator from photo-scanned plants of Poly Haven (all CC0, https://polyhaven.com).

Each picture shows a small patch, put together from several scans and seen from the front. The simulator draws every patch as two crossed planes.
Fireweed, lupine, paintbrush, arnica and aster are not among the free scans: plants of the same build were taken and their petals coloured like the real ones.

Use: python3 make_meadow.py FOLDER, with one folder per plant in it (m.gltf at 1k, its .bin and colour picture, and alpha.png). Writes meadow.js. Needs numpy and Pillow.
"""
import base64, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

N, FINE = 320, 3
here = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
GRASS, DRY, SPIKE = 'grass_medium_01', 'grass_medium_02', 'shrub_03'


def recolour(kind, c, y, up, side, rnd):          # c: colours (linear), y: 0 at the foot, 1 at the top of the plant, up: number per plant, side: distance from its stem as a part of its height
    lum = c @ np.array([.3, .6, .1], np.float32); petal = (c[:, 0] > c[:, 1] * 1.12) & (c[:, 0] > .10); jit = rnd.normal(0, 1, len(c)).astype(np.float32); own = np.random.default_rng(int(up * 1e6)).normal(0, 1, 3).astype(np.float32)
    leaf = lum[:, None] * np.array([.62, 1., .36], np.float32) * .80 + c * .18
    def paint(mask, rgb, k=1.): out = c.copy(); out[mask] = np.clip(((.40 + .60 * lum[mask] / max(1e-3, lum[mask].mean() if mask.any() else 1)) * (1 + .16 * jit[mask]))[:, None] * np.array(rgb, np.float32) * (1 + .13 * own) * k, 0, 1); return out
    def spike(low, wide, rgb, pale):          # blossoms sit close to the stem, faded below, fresh in the middle, still green buds at the tip; the leaves stay leaves
        out = leaf.copy(); on = (y > low + .07 * up) & (side < wide * np.clip(1.25 - y * .55, .2, 1)); t = np.clip((y - low) / (1 - low), 0, 1)[:, None]; col = np.array(rgb, np.float32) * (1 - .35 * (1 - t)) + np.array(pale, np.float32) * np.clip(jit, 0, 2)[:, None] * .20; col = col * (1 + .14 * own) * (.45 + .55 * lum / max(1e-3, lum.mean()))[:, None]; bud = np.clip((t - .82) / .18, 0, 1) * .75; out[on] = np.clip(col * (1 - bud) + np.array([.10, .13, .05], np.float32) * bud, 0, 1)[on]; return out
    if kind == 'fireweed': return spike(.48, .068, (.30, .070, .19), (.42, .20, .34))
    if kind == 'lupine': return spike(.46, .075, (.105, .095, .27), (.32, .30, .46))
    if kind == 'paintbrush': return spike(.62, .080, (.34, .060, .030), (.42, .20, .06))
    if kind == 'herb': return leaf
    if kind == 'yellow': return paint(petal & (c[:, 2] < c[:, 0] * .5) & (y > .3), (.52, .33, .022))
    if kind == 'white': return paint(petal & (c[:, 2] < c[:, 0] * .5) & (y > .3), (.46, .46, .40))
    if kind == 'aster': return paint(petal & (c[:, 2] < c[:, 0] * .5) & (y > .3), (.24, .17, .37))
    if kind == 'fresh': k = np.clip(y, 0, 1)[:, None] ** 1.5 * (.5 + .5 * up); return c * (np.array([.92, 1.0, .72], np.float32) * (1 - .35 * k) + np.array([1.35, 1.12, .80], np.float32) * .35 * k) * (1.02 + .22 * own[0] * .6)
    if kind == 'pale': return c * .8
    if kind == 'willow': return (lum[:, None] * np.array([.70, 1.0, .42], np.float32) * .75 + c * .30)
    if kind in ('red', 'gold', 'grey', 'salal'):          # shrubs of the forest floor, each leaf a little different
        a, b = {'red': ((.150, .045, .026), (.100, .092, .030)), 'gold': ((.205, .135, .032), (.120, .125, .036)), 'grey': ((.120, .130, .092), (.085, .105, .062)), 'salal': ((.040, .072, .026), (.065, .088, .030))}[kind]; t = np.clip(.5 + .45 * np.sin(y * 9 + up * 40) + .25 * jit, 0, 1)[:, None]; return (np.array(a, np.float32) * t + np.array(b, np.float32) * (1 - t)) * (.40 + .60 * lum / max(1e-3, lum.mean()))[:, None]
    if kind == 'berry': return c * np.array([1.1, .9, .8], np.float32)
    return c


def scatter(rnd, what, n, wide, scale, colour='', first=()):          # plants side by side over the width of the patch
    out = []
    for i in range(n):
        a, node = what[i % len(what)] if i >= len(first) else first[i]; x = ((i + .5 + rnd.uniform(-.45, .45)) / n - .5) * wide * .86
        out.append((a, node, x, rnd.uniform(-.2, .2) * wide, scale * rnd.uniform(.62, 1.20) * (1 - .55 * (2 * x / wide) ** 2),          # lower at the sides, so that patches run into each other
                     rnd.uniform(0, 360), colour))
    return out


def plan():
    r = np.random.default_rng(7); g = lambda *q: [(GRASS, i) for i in q]; d = lambda *q: [(DRY, i) for i in q]; s = [(SPIKE, i) for i in (0, 1, 2, 3)]
    low = lambda w, n=5: scatter(r, g(0, 6, 7, 9, 10), n, w, 1.5, 'fresh')
    return [
        ('grass', scatter(r, g(0, 7, 1, 6, 10, 0, 7), 13, .95, 1.9, 'fresh') + scatter(r, g(12, 13, 14), 7, .9, 2.5, 'fresh') + scatter(r, d(1, 3), 2, .8, 1.0)),
        ('grass', scatter(r, g(7, 0, 9, 6, 2), 12, .95, 1.8, 'fresh') + scatter(r, d(2, 3, 1), 4, .9, 1.1)),
        ('grass', scatter(r, g(10, 9, 0, 7), 13, .95, 1.8, 'fresh') + scatter(r, g(8, 5), 3, .7, 1.9, 'fresh') + scatter(r, d(4), 1, .5, 1.2)),
        ('seed heads', scatter(r, g(2, 8, 3, 5, 4), 13, .80, 2.3, 'fresh') + scatter(r, d(4, 3), 5, .8, 1.4) + low(.8, 6)),
        ('dry', scatter(r, d(1, 2, 3, 4), 10, .80, 1.5)), ('dry', scatter(r, d(4, 3, 2), 8, .80, 1.4) + scatter(r, g(0, 7), 4, .7, 1.7, 'pale')),
        ('fireweed', scatter(r, s, 5, .60, 2.6, 'fireweed') + low(.8, 7) + scatter(r, g(8, 2), 4, .8, 2.2, 'fresh')), ('lupine', scatter(r, s, 5, .55, 1.4, 'lupine') + low(.7, 7) + scatter(r, g(12, 13), 4, .7, 2.0, 'fresh')), ('paintbrush', scatter(r, s, 5, .48, .95, 'paintbrush') + low(.6, 6)),
        ('arnica', scatter(r, [('dandelion_01', 0), ('dandelion_01', 1), ('flower_ursinia', 1), ('dandelion_01', 2)], 5, .55, 1.25, 'yellow') + low(.7, 7)),
        ('white', scatter(r, [('flower_ursinia', 1), ('flower_ursinia', 2), ('flower_heliophila', 2), ('flower_ursinia', 0)], 6, .60, 1.05, 'white') + low(.7, 6)),
        ('aster', scatter(r, [('flower_ursinia', 1), ('flower_ursinia', 2), ('flower_ursinia', 0)], 5, .60, 1.1, 'aster') + low(.7, 6)),
        ('fern', scatter(r, [('fern_02', 0), ('fern_02', 2)], 2, .5, 1., 'fresh')), ('fern', scatter(r, [('fern_02', 1), ('fern_02', 3)], 3, .7, 1., 'fresh')),
        ('berries', scatter(r, s, 8, .60, .62, 'herb') + scatter(r, [('weed_plant_02', i) for i in range(5)], 5, .6, 1.7, 'berry') + low(.7, 4)), ('berries', scatter(r, s, 9, .65, .75, 'herb') + scatter(r, [('fern_02', 1)], 2, .5, .5, 'fresh') + low(.7, 4)),
        ('willow', scatter(r, [('shrub_02', i) for i in (0, 1, 3, 2)], 11, 1.1, 1., 'willow')), ('willow', scatter(r, [('shrub_02', i) for i in (2, 1, 0, 3)], 13, 1.5, .95, 'willow')),
        ('huckleberry', scatter(r, [('shrub_02', i) for i in (0, 1, 3, 2)], 12, .95, .52, 'red')), ('golden shrub', scatter(r, [('shrub_02', i) for i in (3, 1, 0, 2)], 12, .95, .62, 'gold')),
        ('young fir', 5), ('young fir', 0),
        ('grey shrub', scatter(r, [('shrub_02', i) for i in (2, 0, 3, 1)], 14, .95, .45, 'grey')), ('salal', scatter(r, s, 13, .9, .80, 'salal') + scatter(r, [('shrub_02', i) for i in (1, 0)], 4, .8, .5, 'salal'))]


def load(a, cache={}):
    if a in cache: return cache[a]
    g = json.loads((here / a / 'm.gltf').read_text()); raw = (here / a / g['buffers'][0]['uri']).read_bytes()
    def get(i):
        q = g['accessors'][i]; v = g['bufferViews'][q['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[q['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[q['type']]; return np.frombuffer(raw, t, q['count'] * k, v.get('byteOffset', 0) + q.get('byteOffset', 0)).reshape(-1, k)
    col = (np.asarray(Image.open(next((here / a).glob('*diff*'))).convert('RGB')).astype(np.float32) / 255) ** 2.2; al = np.asarray(Image.open(here / a / 'alpha.png').convert('L').resize(col.shape[1::-1])).astype(np.float32) / 255; cache[a] = g, get, col, al; return cache[a]


def spin(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def picture(job):
    name, plants, seed = job
    if isinstance(plants, int):          # a young fir: one of the owner's tree pictures, 1.5 m high
        import make_trees_photo as T
        T.F = here; a, c, n, foot, top = T.cut_out('live', T.LIVE[plants]); c = T.grade(c, a, False) * 1.15; x0, x1 = T.LIVE[plants][:2]; a, c = a[:, x0:x1], c[:, x0:x1]; h, w = a.shape; k = int(w * N / h); f = np.dstack([np.asarray(Image.fromarray((v * a).astype(np.float32)).resize((k, N), Image.BOX)) for v in (c[..., 0], c[..., 1], c[..., 2], np.ones_like(a))]); full = np.zeros((N, N, 4), np.float32); x = (N - k) // 2; full[:, x:x + k] = f; mean = full[..., :3].sum((0, 1)) / full[..., 3].sum(); keep = np.where(full[..., 3:] > .05, full[..., :3] / np.maximum(full[..., 3:], 1e-3), mean); return name, 1.5, 1.5, mean, np.concatenate([keep, full[..., 3:]], 2)
    rnd = np.random.default_rng(seed); parts = []
    for a, node, x, z, scale, turn, colour in plants:
        g, get, col, al = load(a); n = g['nodes'][node]; c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn))
        for p in g['meshes'][n['mesh']]['primitives']:
            P = get(p['attributes']['POSITION']); P = P @ spin(n['rotation']).T if 'rotation' in n else P; lo, hi = P.min(0), P.max(0); y = (P[:, 1] - lo[1]) / (hi[1] - lo[1]); axis = np.array([np.median(P[(y >= a_) & (y <= a_ + .1)][:, [0, 2]], 0) if ((y >= a_) & (y <= a_ + .1)).any() else [np.nan, np.nan] for a_ in np.arange(0, 1, .05)]); good = ~np.isnan(axis[:, 0]); mid = np.stack([np.interp(y, np.arange(.05, 1.04, .05)[good], axis[good, i]) for i in (0, 1)], 1); side = np.hypot(*(P[:, [0, 2]] - mid).T) / (hi[1] - lo[1]); Q = (P - [(lo[0] + hi[0]) / 2, max(lo[1], 0) if lo[1] > 0 else 0, (lo[2] + hi[2]) / 2]) * scale; Q = Q @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]]).T + [x, 0, z]; parts.append((Q.astype(np.float32), np.stack([y, side], 1).astype(np.float32), get(p['attributes']['TEXCOORD_0']), get(p['indices']).reshape(-1, 3), col, al, colour, rnd.random()))
    wide = 2 * max(max(-q[0][:, 0].min(), q[0][:, 0].max()) for q in parts) * 1.02; high = max(q[0][:, 1].max() for q in parts) * 1.03; M = N * FINE; px = np.sqrt(wide * high) / M; out = []
    for Q, y, T, I, col, al, colour, up in parts:
        A, B, C = Q[I[:, 0]], Q[I[:, 1]], Q[I[:, 2]]; area = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2; k = np.repeat(np.arange(len(I)), np.floor(np.minimum(area / px ** 2 * 1.8, 4e4) + rnd.random(len(I))).astype(int)); u, v = rnd.random((2, len(k))).astype(np.float32); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; w = 1 - u - v
        mixed = lambda V: V[I[k, 0]] * w[:, None] + V[I[k, 1]] * u[:, None] + V[I[k, 2]] * v[:, None]; t = mixed(T); h, l = al.shape; b, a = (t[:, 1] % 1 * h).astype(int) % h, (t[:, 0] % 1 * l).astype(int) % l; ok = al[b, a] > .42; out.append((mixed(Q)[ok], recolour(colour, col[b, a][ok], *(e := mixed(y)[ok]).T[:1], up, e[:, 1], rnd)))
    P = np.concatenate([o[0] for o in out]); C = np.concatenate([o[1] for o in out]); deep = np.clip((P[:, 2] - P[:, 2].min()) / max(.01, np.ptp(P[:, 2])), 0, 1); C = C * ((.30 + .70 * np.clip(P[:, 1] / high * 1.7, 0, 1) ** .8) * (.62 + .38 * deep))[:, None]          # darker near the ground and behind
    i = ((P[:, 0] / wide + .5) * M).astype(int); j = ((1 - (P[:, 1] + P[:, 2] * -.10) / high) * M).astype(int); ok = (i >= 0) & (i < M) & (j >= 0) & (j < M); o = np.argsort(P[ok, 2], kind='stable'); full = np.zeros((M * M, 4), np.float32); k = (j * M + i)[ok][o]; full[k, :3] = C[ok][o]; full[k, 3] = 1
    f = full.reshape(N, FINE, N, FINE, 4).mean((1, 3)); a = f[..., 3:]; m = f[..., :3] / np.maximum(a, 1e-4); known = a[..., 0] > .02; keep = np.where(known[..., None], m, 0)          # colour runs on past the edge, so that no dark rim shows
    for _ in range(6):
        s_, w = keep * known[..., None], known.astype(np.float32)
        for ax in (0, 1): s_ = s_ + np.roll(s_, 1, ax) + np.roll(s_, -1, ax); w = w + np.roll(w, 1, ax) + np.roll(w, -1, ax)
        new = (w > 0) & ~known; keep[new] = s_[new] / w[new][..., None]; known |= new
    keep[~known] = (f[..., :3].sum((0, 1)) / a.sum()); mean = f[..., :3].sum((0, 1)) / a.sum(); return name, wide, high, mean, np.concatenate([keep, a], 2)


if __name__ == '__main__':
    with ProcessPoolExecutor(4) as pool: got = list(pool.map(picture, [(n, p, i) for i, (n, p) in enumerate(plan())]))
    W = 6; H = -(-len(got) // W); sheet = np.zeros((H * N, W * N, 4), np.float32)
    for i, g in enumerate(got): sheet[i // W * N:(i // W + 1) * N, i % W * N:(i % W + 1) * N] = g[4]; print(i, g[0], f'{g[1]:.2f} x {g[2]:.2f} m', np.round(g[3], 3))
    byte = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8); im = Image.fromarray(np.dstack([byte(sheet[..., :3] ** (1 / 2.2)), byte(sheet[..., 3])]), 'RGBA'); b = io.BytesIO(); im.save(b, 'WEBP', quality=80, method=5, alpha_quality=80); print(im.size, len(b.getvalue()) // 1024, 'KB')
    Path(__file__).with_name('meadow.js').write_text('/* Pictures of grass, flowers, ferns and bushes, made by make_meadow.py from scanned plants of Poly Haven (CC0). */\n(typeof window !== \'undefined\' ? window : globalThis).X1MEADOW = ' + json.dumps({'n': N, 'across': W, 'kinds': [[g[0], round(float(g[1]), 3), round(float(g[2]), 3), round(float(np.dot(g[3], [.3, .6, .1])), 4)] for g in got], 'colour': base64.b64encode(b.getvalue()).decode()}) + ';\n')
    if len(sys.argv) > 2: g = Image.new('RGB', im.size, (150, 175, 200)); g.paste(im, mask=im.getchannel('A')); g.resize((g.width * 3 // 4, g.height * 3 // 4)).save(sys.argv[2])
