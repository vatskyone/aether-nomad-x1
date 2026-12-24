"""Turns the photo-scanned fir of Poly Haven (Fir Tree 01, CC0, https://polyhaven.com/a/fir_tree_01) into small pictures for the simulator.

A scanned tree has millions of triangles. The simulator draws two flat planes per tree instead, and this tool makes what is on them:
six firs (three scans, two sides each) seen from four heights (level, 30, 60 and 88 degrees from above), and below them groups of four firs for forest further away. Two pictures come out:
colour with a cut-out, and the direction of the surface with how open the place is to the sky, so that sun, clouds and lamps light the tree correctly.

Use: python3 make_trees.py FOLDER, with the 1k glTF files and the twig_alpha picture (as alpha.png) of the tree in FOLDER. Writes trees.js. Needs numpy and Pillow.
"""
import base64, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image

W, H, FINE = 320, 640, 3                 # one picture, and how much finer it is worked out
TALL = 1.12                              # height of the picture in tree heights
UP = [0, 30, 60, 88]                     # seen from this many degrees above
SIDES = [(0, 20), (1, 75), (2, 140), (0, 200), (1, 260), (2, 320)]       # which scan, turned how far
# the scans come from a dense forest, with bare trunks. Copies of the crown further down give the fuller trees of open valleys: (down m, wider, turned)
FILL = {0: [(0, 1, 0), (3.2, 1, 70), (6.4, 1, 200)], 1: [(0, 1, 0), (2.0, 1, 80), (4.6, 1, 190)], 2: [(0, 1, 0), (0, 1, 130), (.7, 1, 250), (3.3, 1, 65), (3.9, 1, 300), (6.0, 1, 190), (5.6, 1, 20)]}
WIDE = {0: .150, 1: .172, 2: .160}      # half width of the crown at the foot, in tree heights: mountain firs are narrow spires
here = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')


def scan():
    g = json.loads((here / 'fir_tree_01_1k.gltf').read_text()); raw = np.memmap(here / 'fir_tree_01.bin', np.uint8, 'r')
    def get(i):
        a = g['accessors'][i]; v = g['bufferViews'][a['bufferView']]; t = {5126: np.float32, 5125: np.uint32, 5123: np.uint16}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); return np.frombuffer(raw[o:o + a['count'] * k * t().nbytes], t).reshape(-1, k)
    pic = {}
    for i, m in enumerate(g['materials']):
        n = m['pbrMetallicRoughness']['baseColorTexture']; f = here / g['images'][g['textures'][n['index']]['source']]['uri'].split('/')[-1]
        a = np.asarray(Image.open(f).convert('RGB')).astype(np.float32) / 255; al = np.asarray(Image.open(here / 'alpha.png').convert('L')).astype(np.float32) / 255 if 'twig' in f.name else np.ones(a.shape[:2], np.float32)
        x = n.get('extensions', {}).get('KHR_texture_transform', {}); pic[i] = (a ** 2.2, al, x.get('offset', [0, 0]), x.get('scale', [1, 1]))
    return g, get, pic


def points(which, fill):
    """The tree as a cloud of coloured points, a few for every pixel."""
    g, get, pic = scan(); rnd = np.random.default_rng(which); out = []; top = max(g['accessors'][p['attributes']['POSITION']]['max'][1] for p in g['meshes'][which]['primitives']); px = top * TALL / H / FINE
    for p in g['meshes'][which]['primitives']:
        a = p['attributes']; twig = p['material'] in (2,); P = get(a['POSITION']); N = get(a['NORMAL']); T = get(a['TEXCOORD_0']) if 'TEXCOORD_0' in a else P[:, :2] * .5; I = get(p['indices']).reshape(-1, 3); col, al, off, sc = pic[p['material']]
        A, B, C = P[I[:, 0]], P[I[:, 1]], P[I[:, 2]]; area = np.linalg.norm(np.cross(B - A, C - A), axis=1) / 2; want = area / px ** 2 * 1.6; n = np.floor(want + rnd.random(len(want))).astype(int); k = np.repeat(np.arange(len(I)), n); u, v = rnd.random((2, len(k))).astype(np.float32); s = u + v > 1; u[s], v[s] = 1 - u[s], 1 - v[s]; w = 1 - u - v
        mixed = lambda Q: Q[I[k, 0]] * w[:, None] + Q[I[k, 1]] * u[:, None] + Q[I[k, 2]] * v[:, None]
        t = mixed(T) * sc + off; h, l = al.shape; y, x = (t[:, 1] % 1 * h).astype(int) % h, (t[:, 0] % 1 * l).astype(int) % l; keep = al[y, x] > .45; out.append((mixed(P)[keep], mixed(N)[keep], col[y, x][keep], np.full(keep.sum(), twig)))
    P, N, C, K = (np.concatenate(q) for q in zip(*out)); parts = []
    for down, wide, turn in fill:
        q = np.ones(len(P), bool) if down == 0 else K & (P[:, 1] - down > .03 * top); c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); M = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]], np.float32)
        parts.append(((P[q] * [wide, 1, wide] - [0, down, 0]).astype(np.float32) @ M.T, N[q] @ M.T, C[q], K[q]))
    P, N, C, K = (np.concatenate(q) for q in zip(*parts)); q = K | (P[:, 1] > .012 * top); P, N, C, K = P[q], N[q], C[q], K[q]; print('scan', which, len(P) // 1000, 'thousand points', flush=True)
    # the crown as a spire: every height gets the width it should have
    def width():
        r = np.hypot(P[:, 0], P[:, 2]); b = np.clip((P[:, 1] / top * 40).astype(int), 0, 40); e = np.array([np.percentile(r[(b == i) & K], 97) if ((b == i) & K).sum() > 50 else np.nan for i in range(41)]); i = np.arange(41); ok = ~np.isnan(e); e = np.interp(i, i[ok], e[ok]); return r, np.maximum(np.interp(P[:, 1] / top * 40 - .5, i, np.convolve(np.pad(e, 2, 'edge'), np.ones(5) / 5, 'valid')), .08)
    r, edge = width(); h = P[:, 1] / top; aim = top * (WIDE[which] * np.clip(1 - h, 0, 1) ** .80 * np.clip(.55 + 4 * h, 0, 1) + .012); twigs = np.clip((r - .022 * top * (1 - h) - .05) / .25, 0, 1); f = np.where(K, 1, np.where(r > edge, .85, 1)) * np.clip(aim / edge, .22, 1.5); f = np.where(K, f, 1 + (f - 1) * twigs)[:, None]; P[:, [0, 2]] *= f; r, edge = width(); o = np.clip(r / edge, 0, 1)
    # how much light of the sky reaches each twig: through the needles above and beside it, in seven directions
    G = 150; size = top / G; M = 90; at = lambda Q: (np.clip((Q[:, 0] / size + M / 2).astype(int), 0, M - 1), np.clip((Q[:, 1] / size).astype(int), 0, G - 1), np.clip((Q[:, 2] / size + M / 2).astype(int), 0, M - 1)); ix = at(P); full = np.bincount(np.ravel_multi_index(ix, (M, G, M)), weights=K.astype(np.float32), minlength=M * G * M).reshape(M, G, M).astype(np.float32) * (px / size) ** 2 / 1.6; light = np.zeros_like(full); total = 0
    for a, up, w in [(0, 1, 1.4)] + [(k * 1.257 + .3, .55, 1) for k in range(5)] + [(k * 1.571, .05, .45) for k in range(4)]:
        d = np.array([np.cos(a), up, np.sin(a)]) if up < 1 else np.array([0, 1, 0]); d = d / np.linalg.norm(d); deep = np.zeros_like(full)
        for t in range(1, 15):
            m = np.round(d * t * 1.15).astype(int); deep += np.roll(np.pad(full, 18), [-v for v in m], (0, 1, 2))[18:-18, 18:-18, 18:-18]
        light += w * np.exp(-.42 * deep); total += w
    shine = (light / total)[at(P + np.random.default_rng(5).normal(0, size * .5, P.shape))]; lo, hi = np.percentile(shine[K], [3, 97]); shine = np.clip((shine - lo) / (hi - lo), 0, 1); C = np.where(K[:, None], C * (.72 + .55 * o[:, None] ** 2), C)          # young needles at the tips are lighter
    out_ = np.stack([P[:, 0] / np.maximum(r, .01), np.full(len(r), .45), P[:, 2] / np.maximum(r, .01)], 1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-6); N = np.where((N * out_).sum(1, keepdims=True) < 0, -N, N); N = np.where(K[:, None], N * .45 + out_ * .75, N); N /= np.linalg.norm(N, axis=1, keepdims=True)
    return P / top, N, C, np.where(K, .06 + .94 * shine ** .9, .12 + .6 * shine)


def picture(P, N, C, O, turn, up):
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); ce, se = np.cos(np.radians(up)), np.sin(np.radians(up)); right = np.array([c, 0, -s]); back = np.array([s * ce, se, c * ce]); top = np.cross(back, right)
    Q = P - [0, .5, 0]; x = ((Q @ right) / TALL * H * FINE + W * FINE / 2).astype(int); y = (H * FINE / 2 - (Q @ top) / TALL * H * FINE).astype(int); z = Q @ back; ok = (x >= 0) & (x < W * FINE) & (y >= 0) & (y < H * FINE); k = (y * W * FINE + x)[ok]; o = np.argsort(z[ok], kind='stable'); k = k[o]; put = np.nonzero(ok)[0][o]
    n = W * H * FINE * FINE; near = np.full(n, -1, np.int64); near[k] = put; hit = near >= 0; near = near[hit]; full = np.zeros((n, 8), np.float32); full[hit, 0:3] = C[near]; full[hit, 3] = 1; full[hit, 4] = N[near] @ right; full[hit, 5] = N[near] @ top; full[hit, 6] = N[near] @ back; full[hit, 7] = O[near]
    f = full.reshape(H, FINE, W, FINE, 8).mean((1, 3)); a = f[..., 3:4]; m = f / np.maximum(a, 1e-4); m[..., 3] = a[..., 0]
    known = a[..., 0] > .02; m[~known] = 0; w = known.astype(np.float32)          # colour runs on past the edge, so that no dark rim shows
    keep = m.copy(); s_ = m * w[..., None]
    for _ in range(5):
        for ax in (0, 1): s_ = s_ + np.roll(s_, 1, ax) + np.roll(s_, -1, ax); w = w + np.roll(w, 1, ax) + np.roll(w, -1, ax)
        e = w > 0; g = np.zeros_like(s_); g[e] = s_[e] / w[e][..., None]; new = e & ~known; keep[new] = g[new]; known = known | e; s_ = keep * known[..., None]; w = known.astype(np.float32)
    rest = ~known; keep[rest] = (m * a).sum((0, 1)) / a.sum(); keep[..., 3] = a[..., 0]; return keep


def group(cells, k):
    """Four firs side by side on a picture twice as wide (squeezed to the same size), for forest further away."""
    out = []; r = np.random.default_rng(40 + k); spots = sorted([(x + r.uniform(-.05, .05), z + r.uniform(-.05, .05), q * r.uniform(.92, 1.0)) for x, z, q in ((-.27, .08, .88), (.0, -.10, 1.), (.27, .04, .84), (.12, .22, .70))], key=lambda s: s[1])
    for u, up in enumerate(UP):
        s, c = np.sin(np.radians(up)), np.cos(np.radians(up)); full = np.zeros((H, 2 * W, 8), np.float32)
        for i, (x, z, q) in enumerate(spots):
            p = cells[(k + i * 2 + i // 3) % len(cells)][u]; w, h = int(W * q), int(H * q); a = p[..., 3:4]; m = np.concatenate([p[..., :3] * a, a, p[..., 4:] * a], 2); m = np.dstack([np.asarray(Image.fromarray(m[..., j]).resize((w, h), Image.BOX)) for j in range(8)])
            cx = W + x / TALL * H - w / 2; cy = H / 2 - ((q / 2 - .5) * c - z * s) / TALL * H - h / 2; x0, y0 = int(round(cx)), int(round(cy)); X0, Y0, X1, Y1 = max(0, x0), max(0, y0), min(2 * W, x0 + w), min(H, y0 + h); m = m[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; v = full[Y0:Y1, X0:X1]; full[Y0:Y1, X0:X1] = m + v * (1 - m[..., 3:4])
        f = full.reshape(H, W, 2, 8).mean(2); a = f[..., 3:4]; mean = f.sum((0, 1)) / a.sum(); g = np.where(a > .02, f / np.maximum(a, 1e-4), mean); g[..., 3] = a[..., 0]; out.append(g)
    return out


def hull(alpha):
    """The smallest frame with five corners around a tree: half width at the foot, at the widest place and where that is, how high the point is, where the foot is."""
    a = alpha[::-1] > .16; ys = np.nonzero(a.sum(1) > 1)[0]; lo, hi = ys[0] / H, (ys[-1] + 1) / H; v = (np.arange(H) + .5) / H; half = np.array([np.sort(np.abs(np.nonzero(q)[0] + .5 - W / 2))[-1 if q.sum() < 12 else -2] / W + 1.5 / W if q.any() else 0 for q in a]); best = None
    for mid in np.linspace(lo, hi - .1, 26):
        for top in np.linspace(hi + .004, hi + .5, 26):
            up = v > mid; m = float(np.max(half[up & (v < hi)] * (top - mid) / (top - v[up & (v < hi)]))); down = (v >= lo) & (v <= mid); k = (mid - v[down]) / max(mid - lo, 1e-6); far = k > .02; f = max(.01, float(np.max((half[down][far] - m * (1 - k[far])) / k[far]))) if far.any() else m; m = max(m, float(half[down].max()) if down.any() and not far.any() else 0)
            area = (f + m) * (mid - lo) + m * (top - mid)
            if m <= .62 and f <= .62 and (best is None or area < best[0]): best = (area, f, m, mid, top, lo)
    return [round(float(x), 4) for x in best[1:]]


def tree(job):
    which, turns = job; pts = points(which, FILL[which]); return [[picture(*pts, t, u) for u in UP] for t in turns]


if __name__ == '__main__':
    with ProcessPoolExecutor(3) as pool: got = dict(zip((0, 1, 2), pool.map(tree, [(w, [t for q, t in SIDES if q == w]) for w in (0, 1, 2)])))
    rows = [[] for _ in range(2 * len(UP))]; used = {0: 0, 1: 0, 2: 0}
    for w, _ in SIDES:
        for r, p in zip(rows, got[w][used[w]]): r.append(p)
        used[w] += 1
    cells = list(zip(*rows[:len(UP)]))
    for k in range(len(SIDES)):
        for r, p in zip(rows[len(UP):], group(cells, k)): r.append(p)
    all_ = np.concatenate([np.concatenate(r, 1) for r in rows]); byte = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8)
    colour = Image.fromarray(np.dstack([byte(all_[..., :3] ** (1 / 2.2)), byte(all_[..., 3])]), 'RGBA'); shape = Image.fromarray(np.dstack([byte(all_[..., 4:6] * .5 + .5), byte(all_[..., 7])]), 'RGB')
    cells = [all_[r * H:(r + 1) * H, k * W:(k + 1) * W] for r in range(2 * len(UP)) for k in range(len(SIDES))]
    parts = {}
    for name, im, q in (('colour', colour, 82), ('shape', shape, 78)):
        b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=5, alpha_quality=85); parts[name] = base64.b64encode(b.getvalue()).decode(); print(name, im.size, len(b.getvalue()) // 1024, 'KB')
    Path(__file__).with_name('trees.js').write_text('/* Pictures of six firs from four heights, made by make_trees.py from "Fir Tree 01" of Poly Haven (CC0). */\n(typeof window !== \'undefined\' ? window : globalThis).X1TREES = ' + json.dumps({'w': W, 'h': H, 'sides': len(SIDES), 'up': UP, 'living': len(SIDES), 'groups': len(SIDES), 'across': len(SIDES), 'count': len(cells), 'wide': 1.18, 'tall': TALL, 'fit': [hull(q[..., 3]) for q in cells], **parts}) + ';\n')
    if len(sys.argv) > 2: q = np.asarray(colour).astype(np.float32); q[..., :3] *= (.25 + .95 * np.asarray(shape)[..., 2:] / 255) ** .6; colour = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), 'RGBA'); g = Image.new('RGB', colour.size, (150, 175, 200)); g.paste(colour, mask=colour.getchannel('A')); g.resize((g.width * 5 // 8, g.height * 5 // 8)).save(sys.argv[2])
