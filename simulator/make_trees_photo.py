"""Makes trees.js from the project owner's own pictures of conifers and dead trees on a white background, each sheet with a second one that shows the direction of the surface.

Use: python3 make_trees_photo.py FOLDER, with live.jpg, live_n.jpg, dead.jpg, dead_n.jpg in it. (make_trees.py does the same from a free 3D scan of a fir.)
The photos show the trees from the side. From higher up the same photo is seen foreshortened; for steep views the tree is put together from many half photos around its trunk.
"""
import base64, io, json, sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import numpy as np
from PIL import Image
import make_trees as M
from make_trees import W, H, TALL, UP, picture, group

F = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('.')
# left and right edge of each tree on its sheet, where its trunk stands at the foot and at the top
LIVE = [(0, 318, 152, 138), (314, 596, 490, 425), (930, 1256, 1125, 1106), (1250, 1548, 1406, 1386), (1548, 1730, 1632, 1643), (1732, 1992, 1865, 1864)]
DEAD = [(0, 236, 128, 121), (778, 1056, 908, 907), (1062, 1250, 1138, 1143), (1256, 1456, 1366, 1358)]


def cut_out(sheet, box):
    im = np.asarray(Image.open(F / f'{sheet}.jpg').convert('RGB')).astype(np.float32) / 255; nm = np.asarray(Image.open(F / f'{sheet}_n.jpg').convert('RGB')).astype(np.float32) / 255; x0, x1, foot, top = box; lo = im.min(-1)
    a = 1 - np.clip((lo - .60) / .33, 0, 1); a = a * a * (3 - 2 * a); a[:, :x0] = 0; a[:, x1:] = 0; a[:3] = 0          # snow on the branches is as white as the paper: it goes too
    ys = np.nonzero(a.max(1) > .5)[0]; y0, y1 = ys[0], ys[-1] + 1; n = (nm - .5) * 2; n = n - np.median(n.reshape(-1, 3), 0)
    c = np.clip((im - (1 - a[..., None])) / np.maximum(a[..., None], .35), 0, 1) ** 2.2; return a[y0:y1], c[y0:y1], n[y0:y1, :, :2], foot, top


def grade(c, a, dead, trunk=0):
    """Winter photos against the light are nearly black: give needles and bark the brightness they have by day, and keep their light and dark."""
    y = c @ np.array([.3, .6, .1], np.float32); m = (y * a).sum() / a.sum(); r = np.clip(y / m, .12, 3.2) ** .72; bark = np.clip((c[..., 0] / np.maximum(c[..., 1], 1e-3) - 1.12) / .35, 0, 1) * (y > .004)
    bark = np.maximum(bark, trunk)
    if dead: base = np.array([.112, .100, .087]); own = c / np.maximum(y[..., None], 1e-3); return np.clip(base * r[..., None] * (.75 + .25 * np.clip(own, .5, 1.6)), 0, 1)
    needle = np.array([.098, .119, .042]); wood = np.array([.120, .088, .060]); return np.clip((needle * (1 - bark[..., None] * .8) + wood * bark[..., None] * .8) * r[..., None], 0, 1)


def tree(job):
    sheet, box, seed = job; a, c, n, foot, top = cut_out(sheet, box); dead = sheet == 'dead'; h, w = a.shape; rnd = np.random.default_rng(seed); yy, xx = np.mgrid[0:h, 0:w]; up = 1 - (yy + .5) / h; axis = foot + (top - foot) * up; r = (xx + .5 - axis) / h; c = grade(c, a, dead, np.clip(1.6 - np.abs(r) / .013, 0, 1) * np.clip((.17 - up) / .05, 0, 1))
    # half width of the crown at each height, then how round the tree is there
    half = np.array([np.abs(r[y][a[y] > .4]).max() if (a[y] > .4).any() else .01 for y in range(h)]); half = np.convolve(np.pad(half, 14, 'edge'), np.ones(29) / 29, 'valid') + .01; q = np.clip(r / half[:, None], -1, 1); lum = c @ np.array([.3, .6, .1]); soft = np.asarray(Image.fromarray((lum * a).astype(np.float32)).resize((w // 12, h // 12), Image.BOX).resize((w, h), Image.BICUBIC)) / np.maximum(np.asarray(Image.fromarray(a.astype(np.float32)).resize((w // 12, h // 12), Image.BOX).resize((w, h), Image.BICUBIC)), .05); part = np.clip(lum / np.maximum(soft, .01), .3, 2)
    N = np.stack([q * .80 + n[..., 0] * 1.6, .34 + n[..., 1] * -1.6 + .25 * (part - 1), np.sqrt(np.maximum(0, 1 - q * q)) * .75 + .12], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True); open_ = np.clip((.30 + .45 * np.abs(q) ** 1.5 + .25 * up) * part ** .8, .08, 1) if not dead else np.clip(.62 + .3 * up, 0, 1) * np.ones_like(a); cells = []
    # from the side and from 30 degrees up: the photo itself
    for u in UP[:2]:
        k = H / TALL; tw, th = int(round(w / h * k)), int(round(k * np.cos(np.radians(u)))); lay = np.dstack([c * a[..., None], a, N * a[..., None], open_ * a]).astype(np.float32); s = np.dstack([np.asarray(Image.fromarray(lay[..., j]).resize((tw, th), Image.LANCZOS if j > 9 else Image.BOX if h > th else Image.BICUBIC)) for j in range(8)]); full = np.zeros((H, W, 8), np.float32); x0 = int(round(W / 2 - (foot + top) / 2 / h * k)); y0 = (H - th) // 2
        X0, X1 = max(0, x0), min(W, x0 + tw); full[y0:y0 + th, X0:X1] = s[:, X0 - x0:X1 - x0]; A = np.clip(full[..., 3:4], 0, 1); m = np.where(A > .03, full / np.maximum(full[..., 3:4], 1e-3), 0); known = A[..., 0] > .03; keep = m.copy(); v = known.astype(np.float32); t = m * v[..., None]
        for _ in range(5):
            for ax in (0, 1): t = t + np.roll(t, 1, ax) + np.roll(t, -1, ax); v = v + np.roll(v, 1, ax) + np.roll(v, -1, ax)
            e = v > 0; g = np.zeros_like(t); g[e] = t[e] / v[e][..., None]; new = e & ~known; keep[new] = g[new]; known |= e; t = keep * known[..., None]; v = known.astype(np.float32)
        keep[~known] = full.sum((0, 1)) / A.sum(); keep[..., 3] = A[..., 0]
        if u: f = np.radians(u); y_, z_ = keep[..., 5].copy(), keep[..., 6].copy(); keep[..., 5] = y_ * np.cos(f) - z_ * np.sin(f) * .4 + .1; keep[..., 7] = np.clip(keep[..., 7] * 1.1, 0, 1)
        cells.append(keep)
    # from high up: half photos around the trunk. Every branch stands in a direction of its own
    P, NN, C, O = [], [], [], []; turns = 14 if dead else 30
    for t in range(turns):
        ang = 2 * np.pi * (t + rnd.uniform(-.3, .3)) / turns; side = 1 if t % 2 else -1; m = (a > .5) & (r * side > -.004); y, x = np.nonzero(m); rep = 5; y, x = np.repeat(y, rep), np.repeat(x, rep); rr = np.abs(r[y, x]) + rnd.uniform(0, 1 / h, len(y)); hh = up[y, x] + rnd.uniform(0, 1 / h, len(y)); tier = 17 if dead else 13; own = rnd.uniform(-1, 1, h // tier + 3) * (.9 if dead else 1.6) * np.pi / turns * 2; row = ((y + np.abs(r[y, x]) * h * -.25 + rnd.uniform(0, tier)) / tier).astype(int).clip(0, len(own) - 1); bunch = rnd.normal(0, 1, (h // 4 + 1, w // 4 + 1)); an = ang + own[row] + bunch[y // 4, x // 4] * (.0015 if dead else .0085) / np.maximum(rr, .02); d = np.stack([np.cos(an), np.zeros(len(y)), np.sin(an)], 1)
        P.append((d * rr[:, None] + np.stack([np.zeros(len(y)), hh, np.zeros(len(y))], 1)).astype(np.float32)); v = d * .6 + [0, .75, 0] + rnd.normal(0, .18, (len(y), 3)); NN.append((v / np.linalg.norm(v, axis=1, keepdims=True)).astype(np.float32)); C.append(c[y, x]); O.append(np.clip(.25 + .75 * np.clip(rr / half[y], 0, 1), 0, 1) * np.clip(part[y, x], .5, 1.3) if not dead else np.full(len(y), .8))
    P, NN, C, O = map(np.concatenate, (P, NN, C, O)); cells += [picture(P, NN, C.astype(np.float32), np.clip(O, 0, 1), 40 * seed, u) for u in UP[2:]]; print(sheet, box[0], h, 'points high,', len(P) // 1000, 'thousand points', flush=True); return cells


if __name__ == '__main__':
    jobs = [('live', b, i) for i, b in enumerate(LIVE)] + [('dead', b, i + 9) for i, b in enumerate(DEAD)]
    with ProcessPoolExecutor(4) as pool: got = list(pool.map(tree, jobs))
    n, live = len(got), got[:len(LIVE)]; cells = [got[i][u] for u in range(4) for i in range(n)]; g = [group(live[:4] + [got[len(LIVE) + 3]] + live[4:] if k == 2 else live, k) for k in range(6)]; cells += [g[k][u] for u in range(4) for k in range(6)]
    for q in cells: q[:, :2, 3] = q[:, -2:, 3] = 0
    across = 8; rows = -(-len(cells) // across); all_ = np.zeros((rows * H, across * W, 8), np.float32)
    for i, q in enumerate(cells): all_[i // across * H:(i // across + 1) * H, i % across * W:(i % across + 1) * W] = q
    byte = lambda v: (np.clip(v, 0, 1) * 255 + .5).astype(np.uint8); colour = Image.fromarray(np.dstack([byte(np.clip(all_[..., :3], 0, 1) ** (1 / 2.2)), byte(all_[..., 3])]), 'RGBA'); shape = Image.fromarray(np.dstack([byte(all_[..., 4:6] * .5 + .5), byte(all_[..., 7])]), 'RGB')
    fits = [M.hull(q[..., 3]) for q in cells]; parts = {}
    for name, im, q in (('colour', colour, 80), ('shape', shape, 74)): b = io.BytesIO(); im.save(b, 'WEBP', quality=q, method=5, alpha_quality=85); parts[name] = base64.b64encode(b.getvalue()).decode(); print(name, im.size, len(b.getvalue()) // 1024, 'KB')
    Path(__file__).with_name('trees.js').write_text('/* Pictures of trees made by make_trees_photo.py from pictures by the owner of the project. */\n(typeof window !== \'undefined\' ? window : globalThis).X1TREES = ' + json.dumps({'w': W, 'h': H, 'sides': n, 'living': len(LIVE), 'groups': 6, 'across': across, 'count': len(cells), 'wide': 1, 'tall': TALL, 'fit': fits, **parts}) + ';\n'); f = np.array(fits); print('frame, mean area', ((f[:, 0] + f[:, 1]) * (f[:, 2] - f[:, 4]) + f[:, 1] * (f[:, 3] - f[:, 2])).mean().round(3))
    if len(sys.argv) > 2: q = np.asarray(colour).astype(np.float32); q[..., :3] *= (.35 + .9 * np.asarray(shape)[..., 2:] / 255) ** .6; colour = Image.fromarray(np.clip(q, 0, 255).astype(np.uint8), 'RGBA'); o = Image.new('RGB', colour.size, (150, 175, 200)); o.paste(colour, mask=colour.getchannel('A')); o.resize((o.width * 2 // 5, o.height * 2 // 5)).save(sys.argv[2])
