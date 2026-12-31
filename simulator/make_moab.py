"""Makes moab.js: a real place of 20 x 20 miles around 38.6305 N, 109.5977 W, Moab in Utah, for the simulator.

python3 make_moab.py WORKFOLDER        needs numpy, scipy, Pillow, rasterio, pyarrow, shapely and access to the hosts below. Downloads about 1 GB the first time.

Sources, all free to use, some with credit:
- heights: USGS 3D Elevation Program, 1/3 arc-second (about 10 m), public domain. This is the ground itself, without trees and houses
- fine shapes: USGS 3D Elevation Program, laser surveys with a point every metre (projects in SURVEYS), used every 4 m, public domain. Moab Valley itself is not in them: there the 10 m heights are used
- colours, plants and water: Copernicus Sentinel-2 L2A, seven clear days in June and July 2024 to 2026; contains modified Copernicus Sentinel data 2024-2026
- trees and shrubs: ESA WorldCover 10 m 2021 v200, CC BY 4.0, (c) ESA WorldCover project, contains modified Copernicus Sentinel data (2021) processed by the ESA WorldCover consortium
- river, lakes, roads, bridges, power lines, buildings, airstrips: Overture Maps Foundation, release 2026-12-16.0, ODbL; (c) OpenStreetMap contributors, Microsoft, Esri, Google and others

What is worked out here and not measured: how deep the water is, how fast it runs, the height of buildings without one in the data, each single tree and shrub.
"""
import sys, os, io, re, json, zlib, base64, urllib.request, concurrent.futures as cf
from pathlib import Path
import numpy as np, rasterio, shapely
from rasterio.windows import from_bounds
from rasterio.features import rasterize
from rasterio.transform import Affine
from scipy import ndimage as nd
from shapely import wkb
from shapely.ops import transform as reshape
from PIL import Image
LAT, LON = 38.6305, -109.5977; FLOOR = 1150          # FLOOR: metres above the sea at y = 0
N, CELL, SIDE, FINE, COARSE = 2049, 16, 32768, 3072, 1025          # heights every 16 m; photo and water every 10.7 m; plants every 32 m
OUT = Path(__file__).resolve().parent / 'moab.js'; WORK = Path(sys.argv[1]); WORK.mkdir(parents=True, exist_ok=True)
BOX = (-109.80, 38.468, -109.395, 38.794); UTM = (605000, 4259000, 639600, 4294000)
DAYS = 'S2A_12SXH_20240617_0_L2A S2B_12SXH_20240702_0_L2A S2B_12SXH_20240612_0_L2A S2B_12SXH_20250617_0_L2A S2C_12SXH_20250612_0_L2A S2C_12SXH_20260617_0_L2A S2B_12SXH_20260622_0_L2A'.split()
OV = 'https://overturemaps-us-west-2.s3.amazonaws.com/'; RELEASE = '2026-12-16.0'

class tm:          # the map plane: metres north and east of the middle (transverse Mercator, the same sums as in make_bc.py)
    a=6378137.;f=1/298.257223563;n=f/(2-f);A=a/(1+n)*(1+n*n/4+n**4/64);e=(f*(2-f))**.5
    al=[n/2-2*n*n/3+5*n**3/16,13*n*n/48-3*n**3/5,61*n**3/240];be=[n/2-2*n*n/3+37*n**3/96,n*n/48+n**3/15,17*n**3/480];de=[2*n-2*n*n/3-2*n**3,7*n*n/3-8*n**3/5,56*n**3/15]
    @staticmethod
    def fwd(lat,lon,lon0,k=1.):
        e,A=tm.e,tm.A;p=np.radians(lat);l=np.radians(np.asarray(lon)-lon0);s=np.sin(p);t=np.sinh(np.arctanh(s)-e*np.arctanh(e*s));x=np.arctan2(t,np.cos(l));y=np.arcsinh(np.sin(l)/np.hypot(t,np.cos(l)));N_=x+0;E=y+0
        for j,c in enumerate(tm.al,1):N_=N_+c*np.sin(2*j*x)*np.cosh(2*j*y);E=E+c*np.cos(2*j*x)*np.sinh(2*j*y)
        return k*A*N_,k*A*E
    @staticmethod
    def inv(N_,E,lon0,k=1.):
        A=tm.A;x0=np.asarray(N_)/(k*A);y0=np.asarray(E)/(k*A);x=x0+0;y=y0+0
        for j,c in enumerate(tm.be,1):x=x-c*np.sin(2*j*x0)*np.cosh(2*j*y0);y=y-c*np.cos(2*j*x0)*np.sinh(2*j*y0)
        q=np.arcsin(np.sin(x)/np.cosh(y));lat=q+0
        for j,c in enumerate(tm.de,1):lat=lat+c*np.sin(2*j*q)
        return np.degrees(lat),lon0+np.degrees(np.arctan2(np.sinh(y),np.cos(x)))
N0 = float(tm.fwd(LAT, LON, LON)[0])
def plane(x, y): n, e = tm.fwd(np.asarray(y), np.asarray(x), LON); return n - N0, e
def flat(g): return reshape(plane, g)          # a shape in degrees becomes metres north and east of the middle

# ---- fetching, only the square that is needed
def get(u, h={}):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=h), timeout=60)
        except Exception as e: err = e
    raise err
def cut(name, url, box, one=True):
    p = WORK / f'{name}.npz'
    if not p.exists():
        with rasterio.open('/vsicurl/' + url) as f: w = from_bounds(*box, f.transform).round_offsets().round_lengths(); a = f.read(1, window=w); np.savez(p, a=a, t=np.array(f.window_transform(w))[:6]); print(name, a.shape, float(a.mean()))
    z = np.load(p); return z['a'], z['t']
class Part(io.RawIOBase):          # a file on the web, read piece by piece
    def __init__(s, k, n): s.k, s.n, s.p = k, n, 0; s.t = get(OV + k, {'Range': f'bytes={max(0, n - 400000)}-{n - 1}'}).read(); s.t0 = n - len(s.t)
    def readable(s): return True
    def seekable(s): return True
    def seek(s, o, w=0): s.p = o if w == 0 else s.p + o if w == 1 else s.n + o; return s.p
    def tell(s): return s.p
    def read(s, n=-1):
        n = s.n - s.p if n < 0 else min(n, s.n - s.p); a = s.p; s.p += n
        return b'' if n <= 0 else s.t[a - s.t0:a - s.t0 + n] if a >= s.t0 else get(OV + s.k, {'Range': f'bytes={a}-{a + n - 1}'}).read()
    def readinto(s, b): d = s.read(len(b)); b[:len(d)] = d; return len(d)
def overture(kind):          # everything of one kind that touches the square, as a list of dictionaries with the shape in metres
    import pyarrow as pa, pyarrow.parquet as pq, pyarrow.compute as pc
    p = WORK / f"{kind.split('=')[-1]}.parquet"
    if not p.exists():
        x = get(OV + f'?list-type=2&prefix=release/{RELEASE}/{kind}/&max-keys=1000').read().decode(); keys = [(k, int(n)) for k, n in re.findall(r'<Key>([^<]*)</Key>.*?<Size>(\d+)</Size>', x)]
        def one(kn):
            f = pq.ParquetFile(Part(*kn)); m = f.metadata; col = {m.schema.column(i).path: i for i in range(len(m.schema))}; out = []
            for g in range(m.num_row_groups):
                a = [m.row_group(g).column(col['bbox.' + c]).statistics for c in ('xmin', 'xmax', 'ymin', 'ymax')]
                if any(v is None for v in a) or a[0].min <= BOX[2] and a[1].max >= BOX[0] and a[2].min <= BOX[3] and a[3].max >= BOX[1]: out.append(g)
            if not out: return None
            T = f.read_row_groups(out); b = T['bbox'].combine_chunks(); q = lambda c: pc.struct_field(b, c); return T.filter(pc.and_(pc.and_(pc.less_equal(q('xmin'), BOX[2]), pc.greater_equal(q('xmax'), BOX[0])), pc.and_(pc.less_equal(q('ymin'), BOX[3]), pc.greater_equal(q('ymax'), BOX[1]))))
        with cf.ThreadPoolExecutor(24) as ex: R = [r for r in ex.map(one, keys) if r is not None]
        T = pa.concat_tables(R, promote_options='permissive'); pq.write_table(T, p); print(kind, T.num_rows)
    L = pq.read_table(p).to_pylist()
    for r in L: r['shape'] = flat(wkb.loads(r['geometry'])); r['name'] = (r.get('names') or {}).get('primary'); r['tags'] = dict(r.get('source_tags') or {})
    return L

# ---- everything on one square grid, x north, z east
def grid(n, cell): c = (np.arange(n) - (n - 1) / 2) * cell; X, Z = np.meshgrid(c, c, indexing='ij'); return tm.inv(N0 + X, Z, LON)
def at(a, t, x, y, order): return nd.map_coordinates(a, [(y - t[5]) / t[4] - .5, (x - t[2]) / t[0] - .5], order=order, mode='nearest', output='f4')
def resample():
    a, t = cut('dem', 'https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/13/TIFF/current/n39w110/USGS_13_n39w110.tif', BOX); la, lo = grid(N, CELL); H = at(a.astype('f8'), t, lo, la, 3); np.save(WORK / 'H.npy', H); print('heights', H.min(), H.max(), 'middle', H[N // 2, N // 2])
    la, lo = grid(FINE, SIDE / FINE); u = tm.fwd(la, lo, -111., .9996); Y, X = u[0], u[1] + 5e5; base = lambda k, b: f"https://sentinel-cogs.s3.us-west-2.amazonaws.com/sentinel-s2-l2a-cogs/12/S/XH/{k[10:14]}/{int(k[14:16])}/{k}/{b}.tif"; o = {}
    with cf.ThreadPoolExecutor(8) as ex: got = dict(ex.map(lambda q: (q, cut(f's2_{q[0][10:18]}_{q[1]}', base(*q), UTM)), [(k, b) for k in DAYS for b in ('B02', 'B03', 'B04', 'B08')] + [(DAYS[0], 'B11')]))
    for b in ('B04', 'B03', 'B02', 'B08'): o[b] = np.median(np.stack([at(got[k, b][0].astype('f4'), got[k, b][1], X, Y, 1) for k in DAYS]), 0) / 1e4          # the middle of seven days: no cloud, no car, no passing shadow
    o['B11'] = at(got[DAYS[0], 'B11'][0].astype('f4'), got[DAYS[0], 'B11'][1], X, Y, 1) / 1e4; w, t = cut('wc', 'https://esa-worldcover.s3.eu-central-1.amazonaws.com/v200/2021/map/ESA_WorldCover_10m_2021_v200_N36W111_Map.tif', BOX); np.savez(WORK / 'img.npz', rgb=np.stack([o['B04'], o['B03'], o['B02']], 2).astype('f4'), nir=o['B08'], swir=o['B11'], wc=at(w, t, lo, la, 0).astype('u1'))

# ---- water
FT = Affine(0, SIDE / FINE, -SIDE / 2, SIDE / FINE, 0, -SIDE / 2)          # the fine grid: row goes north, column goes east; shapes come as (north, east)
def draw(shapes, touch=False): return rasterize([(reshape(lambda n, e: (n, e), g), 1) for g in shapes], (FINE, FINE), transform=Affine(0, 1, 0, 1, 0, 0) * Affine(SIDE / FINE, 0, -SIDE / 2, 0, SIDE / FINE, -SIDE / 2), all_touched=touch, dtype='u1') > 0 if shapes else np.zeros((FINE, FINE), bool)
def lines(shapes, step=5):          # points and directions along lines, downstream
    P, T = [], []
    for g in shapes:
        for l in getattr(g, 'geoms', [g]):
            if l.geom_type != 'LineString' or l.length < 1: continue
            d = np.arange(0, l.length, step); p = shapely.get_coordinates(shapely.line_interpolate_point(l, d)); q = shapely.get_coordinates(shapely.line_interpolate_point(l, np.minimum(d + 12, l.length))); o = shapely.get_coordinates(shapely.line_interpolate_point(l, np.maximum(d - 12, 0))); t = q - o; P.append(p); T.append(t / np.maximum(np.hypot(*t.T), 1e-6)[:, None])
    return np.concatenate(P), np.concatenate(T)
def fine(H): p = np.clip((np.arange(FINE) + .5) * SIDE / FINE / CELL, 0, N - 1.001); return nd.map_coordinates(H, np.meshgrid(p, p, indexing='ij'), order=1, output='f4')
def water():
    c = SIDE / FINE; H = np.load(WORK / 'H.npy').astype('f8'); G = fine(H); L = overture('theme=base/type=water'); area = lambda r: r['shape'].geom_type.endswith('Polygon'); river = [r['shape'] for r in L if r['class'] == 'river' and area(r)]
    big = [(r, g.buffer(-4)) for r in L if area(r) and r['class'] in ('reservoir', 'pond', 'water', 'basin', 'lake') and not r['is_intermittent'] for g in getattr(r['shape'], 'geoms', [r['shape']]) if g.area > 1500]
    R = draw(river); W = np.full((N, N), -9999.); lake = np.zeros((FINE, FINE), bool); V = np.full((FINE, FINE), 9., 'f4'); names = []
    out = nd.distance_transform_edt(~R) * c; ins = nd.distance_transform_edt(R) * c; k = np.clip(ins / 42, 0, 1); V = np.where(R, -(.25 + 3.1 * k * k * (3 - 2 * k)), (out - c * .5) * .12).astype('f4')          # the river: a shallow edge, about 3 m in the middle. Nobody measured it
    for r, g in big:
        m = draw([g]); 
        if m.sum() < 9 or (m & R).any(): continue
        y = float(np.median(G[m])); salt = 'Potash' in (r['name'] or ''); d = nd.distance_transform_edt(m) * c; V = np.minimum(V, np.where(m, -np.minimum(.35 + .1 * d * 0, 9) if salt else -np.minimum(.4 + .09 * d, 9), 99)); lake |= m; n = draw([g.buffer(12)]); names.append((r['name'], int(m.sum() * c * c), round(y, 1), [round(v) for v in g.centroid.coords[0]]))
        ii = np.nonzero(n); a, b = (np.unique(np.round((np.stack(ii, 1) + .5) * c / CELL).astype(int).clip(0, N - 1), axis=0)).T; W[a, b] = y
    # the ground of the river comes to the height of its water, falling only downstream; the height model has its banks up to 10 m beside the mapped ones
    from scipy.spatial import cKDTree
    main = [r['shape'] for r in L if r['class'] == 'river' and r['name'] == 'Colorado River' and not area(r)]; one = max(main, key=lambda g: g.length); p0, _ = lines([one], 20); p0 = p0[(np.abs(p0) < SIDE / 2).all(1)]; I = np.argwhere(R); d, a = cKDTree(p0).query((I + .5) * c - SIDE / 2); g = G[R]; y = np.array([np.percentile(g[a == k], 30) if (a == k).sum() > 5 else np.nan for k in range(len(p0))]); k = np.arange(len(y)); y = np.interp(k, k[~np.isnan(y)], y[~np.isnan(y)]); y = np.minimum.accumulate(nd.gaussian_filter1d(nd.median_filter(y, 41), 12)); print('river falls from', y[0], 'to', y[-1], 'm in', round(len(p0) * .02, 1), 'km')
    X, Z = np.meshgrid(*[np.arange(N) * CELL - SIDE / 2] * 2, indexing='ij'); near = nd.map_coordinates((out < 26).astype('f4'), [(X + SIDE / 2) / c - .5, (Z + SIDE / 2) / c - .5], order=1, mode='nearest') > .5; dist = nd.map_coordinates(np.where(R, -ins, out).astype('f4'), [(X + SIDE / 2) / c - .5, (Z + SIDE / 2) / c - .5], order=1, mode='nearest'); _, a = cKDTree(p0).query(np.stack([X[near], Z[near]], 1)); lv, dn = y[a], dist[near]; h = H[near]; H[near] = np.where(dn < 12, lv, np.maximum(h, lv + .3)); G = fine(H); np.save(WORK / 'H2.npy', H.astype('f4'))
    o = nd.distance_transform_edt(~lake) * c; V = np.minimum(V, np.where(lake, V, (o - c * .5) * .12))
    # the creeks that run all year, drawn along their mapped line. The many dry washes stay dry
    creek = [r['shape'] for r in L if r['class'] == 'stream' and not r['is_intermittent'] and r['name'] or r['name'] in ('Kane Springs Creek',) and not area(r)]; P, _ = lines(creek, 3); ij = np.round((P + SIDE / 2) / c - .5).astype(int); ok = ((ij >= 0) & (ij < FINE)).all(1); from_ = np.full((FINE, FINE), 1e9)
    for (i, j), p in zip(ij[ok], P[ok]):
        for a in range(-3, 4):
            for b in range(-3, 4):
                if 0 <= i + a < FINE and 0 <= j + b < FINE: from_[i + a, j + b] = min(from_[i + a, j + b], np.hypot((i + a + .5) * c - SIDE / 2 - p[0], (j + b + .5) * c - SIDE / 2 - p[1]))
    V = np.minimum(V, np.where(from_ < 40, from_ * .12 - .78, 99)).astype('f4')
    # which way the water runs, how fast and how steeply
    (p1, t1), (p2, t2) = lines(main), lines(creek); hf = lambda p: nd.map_coordinates(H, [(p[:, 0] + SIDE / 2) / CELL, (p[:, 1] + SIDE / 2) / CELL], order=1, mode='nearest'); s1 = np.full(len(p1), .0006); s2 = np.clip(nd.uniform_filter1d(np.abs(hf(p2 + 20 * t2) - hf(p2 - 20 * t2)) / 40, 9), .004, .09); y = (np.arange(FINE // 2) + .5) * 2 * c - SIDE / 2; near = nd.binary_dilation(V[::2, ::2] < .3, iterations=3); I = np.argwhere(near); q = np.stack([y[I[:, 0]], y[I[:, 1]]], 1); F = np.zeros((FINE // 2, FINE // 2, 3)); F[..., :2] = 128
    inR = nd.binary_dilation(R[::2, ::2], iterations=3)[near]; d1, a = cKDTree(p1).query(q); d2, b = cKDTree(p2).query(q); t = np.where(inR[:, None], t1[a], t2[b]); s = np.where(inR, s1[a], s2[b]); still = nd.binary_dilation(lake[::2, ::2], iterations=3)[near]; run = np.where(still, 0, np.clip(.30 + 4.2 * np.sqrt(s), 0, .95)); F[near] = np.stack([128 + 127 * t[:, 0] * run, 128 + 127 * t[:, 1] * run, 255 * np.sqrt(np.where(still, 0, s))], 1)
    print('water', (V < 0).mean(), 'lakes', names, 'river level', G[R].min(), G[R].max()); np.savez_compressed(WORK / 'water.npz', V=V, W=W, F=np.clip(np.round(F), 0, 255).astype('u1'), R=R)

# ---- plants: how many trees, how strongly plants grow, how much water is in them
def plants():
    z = np.load(WORK / 'img.npz'); w = np.load(WORK / 'water.npz'); rgb, nir, sw, wc = z['rgb'], z['nir'], z['swir'], z['wc']; ndvi = (nir - rgb[..., 0]) / (nir + rgb[..., 0] + 1e-4); moist = (nir - sw) / (nir + sw + 1e-4); dry = w['V'] > .8
    for k in (10, 20, 30, 40, 50, 60): print(k, round((wc == k).mean() * 100, 2), '% of the land, green', np.percentile(ndvi[wc == k], [10, 50, 90]).round(2))
    # valley trees stand close together, junipers and pines of the mesas far apart
    tall = np.clip((ndvi - .26) / .3, 0, 1); dens = np.where(wc == 10, .13 + .42 * tall, np.where(np.isin(wc, (50, 30, 40, 90)), .30 * np.clip((ndvi - .30) / .3, 0, 1) * (wc != 40), np.where(wc == 20, .16 * np.clip((ndvi - .13) / .12, 0, 1), 0))) * dry
    box = lambda a: nd.zoom(nd.uniform_filter(np.pad(a.astype('f4'), 1, mode='edge'), 3), 1, order=0)[1:-1, 1:-1]; p = np.clip((np.arange(COARSE) * 32) / (SIDE / FINE) - .5, 0, FINE - 1); P = np.meshgrid(p, p, indexing='ij'); down = lambda a: nd.map_coordinates(box(a), P, order=1)
    np.savez_compressed(WORK / 'plants.npz', wood=np.clip(down(dens), 0, 1), lush=np.clip(down((ndvi - .06) / .60), 0, 1), damp=np.clip(down((moist + .25) / .60), 0, 1)); print('trees on', (down(dens) > .04).mean())

# ---- what people have built
def things():
    photo = np.load(WORK / 'img.npz')['rgb']; c = SIDE / FINE; inside = lambda x, z, m=300: abs(x) < SIDE / 2 - m and abs(z) < SIDE / 2 - m; H = np.load(WORK / 'H.npy'); out = {}
    colour = lambda x, z: [int(v) for v in np.clip(255 * (photo[int((x + SIDE / 2) / c), int((z + SIDE / 2) / c)] / .356 * .8) ** (1 / 2.2), 60, 235)]
    houses, blocks, seen = [], [], 0
    for r in overture('theme=buildings/type=building'):
        g = r['shape']; g = max(g.geoms, key=lambda q: q.area) if g.geom_type == 'MultiPolygon' else g; x, z = g.centroid.coords[0]
        if g.area < 9 or not inside(x, z) or r.get('is_underground'): continue
        box = shapely.get_coordinates(g.minimum_rotated_rectangle)[:4]; e1, e2 = box[1] - box[0], box[2] - box[1]; l, w = np.hypot(*e1), np.hypot(*e2); e = e1 if l >= w else e2; l, w = max(l, w), min(l, w); full = g.area / max(l * w, 1); turn = np.degrees(np.arctan2(e[1], e[0])) % 180; mx, mz = box.mean(0); kind = r['class'] or ''; big = g.area > 330 or kind in ('commercial', 'hotel', 'industrial', 'retail', 'apartments', 'school', 'warehouse', 'hospital', 'church', 'supermarket', 'office') and g.area > 140
        h = r['height'] or (3 * r['num_floors'] if r.get('num_floors') else None); seen += h is not None
        if h is None: h = 6.5 if kind in ('hotel', 'apartments') else 5.5 if big else 2.6 if g.area < 40 else 3.9
        if big or full < .74 and g.area > 90:
            s = g.simplify(.6).buffer(0); s = max(s.geoms, key=lambda q: q.area) if s.geom_type == 'MultiPolygon' else s; s = shapely.Polygon(s.exterior); ring = shapely.get_coordinates(shapely.orient_polygons(s))[:-1]; T = shapely.constrained_delaunay_triangles(s); key = {tuple(np.round(p, 3)): i for i, p in enumerate(ring)}; tri = [key.get(tuple(np.round(p, 3)), 0) for t in T.geoms for p in shapely.get_coordinates(t)[:3]]
            blocks.append([round(mx, 1), round(mz, 1), round(turn), round(l, 1), round(w, 1), round(min(max(h, 3), 18), 1), colour(x, z) if g.area > 250 else 0, [int(round(v * 10)) for p in ring for v in (p[0] - mx, p[1] - mz)], tri])
        else: k = np.sqrt(min(1, full / .95)); houses.append([round(mx, 1), round(mz, 1), round(turn), round(l * k, 1), round(w * k, 1), round(min(max(h * .72, 2.1), 9), 1), colour(x, z) if g.area > 170 else 0])
    print(len(houses), 'houses', len(blocks), 'larger buildings', seen, 'with a height in the data'); out['houses'] = houses; out['blocks'] = blocks
    # roads: half width, kind (0 dirt, 1 paved, 2 railway, 3 paved with a yellow line)
    HALF = {'trunk': 7.0, 'secondary': 3.9, 'tertiary': 3.8, 'unclassified': 3.1, 'residential': 3.6, 'living_street': 2.8, 'service': 2.2, 'unknown': 1.8, 'track': 1.5, 'cycleway': 1.4}; roads, bridges = [], []; square = shapely.box(-SIDE / 2, -SIDE / 2, SIDE / 2, SIDE / 2)
    for r in overture('theme=transportation/type=segment'):
        k = r['class']; rail = r['subtype'] == 'rail'
        if not rail and k not in HALF: continue
        top = [q['value'] for q in r['road_surface'] or [] if q.get('value')]; paved = not rail and (top[0] in ('paved', 'asphalt', 'concrete') if top else k in ('trunk', 'secondary', 'tertiary', 'residential', 'living_street', 'cycleway')); half = 1.6 if rail else HALF[k]
        if k == 'trunk' and r['shape'].length > 0 and any('is_link' in (q.get('values') or []) for q in r['road_flags'] or []): half = 3.6
        flags = [q for q in r['road_flags'] or [] if 'is_bridge' in (q.get('values') or [])] + [q for q in r.get('rail_flags') or [] if 'is_bridge' in (q.get('values') or [])]
        if any('is_tunnel' in (q.get('values') or []) for q in (r['road_flags'] or []) + (r.get('rail_flags') or [])) and not flags: continue
        line = r['shape']; 
        for q in flags:
            a, b = q.get('between') or (0, 1); s = shapely.ops.substring(line, a, b, normalized=True)
            if s.length < 45 or not inside(*s.centroid.coords[0]): continue
            p = shapely.get_coordinates(s.simplify(1)); y = lambda q: float(H[int(round((q[0] + SIDE / 2) / CELL)), int(round((q[1] + SIDE / 2) / CELL))]); mid = [y(shapely.get_coordinates(s.interpolate(t, normalized=True))[0]) for t in np.linspace(.1, .9, 9)]
            if max(y(p[0]), y(p[-1])) - min(mid) > 2.5: bridges.append([round(half + .8, 1), int(rail), round(y(p[0]), 1), round(y(p[-1]), 1), [round(float(v), 1) for v in p.ravel()], r['name']])
        g = line.intersection(square).simplify(1.2)
        for l in getattr(g, 'geoms', [g]):
            if l.geom_type == 'LineString' and l.length > 8: roads.append((int(half * 10), 2 if rail else 3 if k in ('trunk', 'secondary') or k == 'tertiary' and paved else int(paved), shapely.get_coordinates(l)))
    for r in overture('theme=base/type=infrastructure'):          # taxiways of the airports
        g = r['shape']
        if r['class'] == 'taxiway' and g.geom_type == 'LineString' and inside(*g.centroid.coords[0]) and g.length > 20: roads.append((75 if (r['tags'].get('ref') or '').startswith('A') else 45, 1, shapely.get_coordinates(g)))
    print(len(roads), 'pieces of road,', sum(len(r[2]) for r in roads), 'points,', round(sum(np.hypot(*np.diff(r[2], axis=0).T).sum() for r in roads) / 1000), 'km; bridges', [(b[5], b[0], b[2], b[3], b[4][:2]) for b in bridges])
    out['bridges'] = [b[:5] for b in bridges]; head = np.array([[len(p), w + 256 * k] for w, k, p in roads], '<u2'); pts = np.concatenate([np.round(p * 2) for *_, p in roads]).clip(-32767, 32767).astype('<i2')
    P = overture('theme=base/type=infrastructure'); U = overture('theme=base/type=land_use'); fields = []
    for r in P + U:
        g = r['shape']; k = {'parking': 1, 'apron': 1, 'pitch': 5}.get(r['class'])
        if k and g.geom_type == 'Polygon' and g.area > 60 and inside(*g.centroid.coords[0]): fields.append([k, [int(round(v)) for v in shapely.get_coordinates(g.simplify(1))[:-1].ravel()]])
    out['fields'] = fields; power = []
    for r in P:
        if r['class'] != 'power_line': continue
        g = r['shape'].intersection(square.buffer(-250))
        for l in getattr(g, 'geoms', [g]):
            if l.geom_type == 'LineString' and l.length > 100: volt = int(re.sub(r'\D.*', '', r['tags'].get('voltage', '69000')) or 69000) // 1000; power.append([volt, [round(float(v)) for v in shapely.get_coordinates(l).ravel()]])
    out['power'] = power; print(len(fields), 'parking places and sports grounds,', [(v, len(p) // 2) for v, p in power], 'power lines'); (WORK / 'things.json').write_text(json.dumps(out, separators=(',', ':'))); np.savez(WORK / 'roads.npz', head=head, pts=pts)

def coded(V):          # one byte: see coded() in make_bc.py
    d = np.maximum(-V - 2, 0); a = .00355; s = np.where(d > 0, (-.0625 + np.sqrt(.0625 ** 2 + 4 * a * d)) / (2 * a), 0); return np.clip(np.round(np.where(V > -2, 128 + 16 * V, 96 - s)), 0, 255).astype('u1')
def pack():
    H = np.load(WORK / 'H2.npy').astype('f8'); w = np.load(WORK / 'water.npz'); p = np.load(WORK / 'plants.npz'); z = np.load(WORK / 'img.npz'); W = w['W']; H = np.where(W > -999, W - .6, H)
    r = z['rgb'] / .356; r = np.where(r > .8, .8 + .2 * np.tanh((r - .8) / .2), r)          # white rock and salt keep their shades
    b = io.BytesIO(); Image.fromarray((np.sqrt(np.clip(r, 0, 1)) * 255 + .5).astype('u1')).save(b, 'JPEG', quality=86, subsampling=1, optimize=True)
    def delta(a): a = a.astype('i4'); d = a.copy(); d[1:] -= a[:-1]; d[:, 1:] -= a[:, :-1]; d[1:, 1:] += a[:-1, :-1]; return d.astype('<i2')
    pack_ = lambda a: base64.b64encode(zlib.compress(a, 9)).decode(); planes = lambda d: (lambda b: b[:, 0].tobytes() + b[:, 1].tobytes())(np.ascontiguousarray(d).view('u1').reshape(-1, 2)); byte = lambda a, s=4: (np.round(a * 255 / s) * s).clip(0, 255).astype('u1').tobytes(); road = np.load(WORK / 'roads.npz'); F = w['F'].copy(); F[..., :2] = F[..., :2] // 4 * 4; F[..., 2] = F[..., 2] // 6 * 6
    P = dict(h=pack_(planes(delta(np.round((H - FLOOR) * 4)))), w=pack_(planes(delta(np.where(W > -999, np.round((W - FLOOR) * 4), -9999)))), v=pack_(coded(w['V']).tobytes()), wood=pack_(byte(p['wood'])), lush=pack_(byte(p['lush'], 8)), damp=pack_(byte(p['damp'], 8)), flow=pack_(F.transpose(2, 0, 1).tobytes()), roads=pack_(np.uint32(len(road['head'])).tobytes() + road['head'].tobytes() + road['pts'].tobytes()), photo='data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode())
    print({k: round(len(s) / 1e6, 2) for k, s in P.items()}, 'things', (WORK / 'things.json').stat().st_size / 1e6)
    OUT.write_text("/* A real place: 20 x 20 miles around 38.6305 N, 109.5977 W, Moab in Utah. Made by make_moab.py. See there for the sources and their licences. */\nwindow.X1MOAB = {" + ',\n'.join(f"{k}: '{s}'" for k, s in P.items()) + ',\nthings: ' + (WORK / 'things.json').read_text() + "};\nif (typeof module !== 'undefined') module.exports = window.X1MOAB;\n"); print(OUT.stat().st_size / 1e6, 'MB')

# ---- the fine shape of the ground: what the laser surveys show between the points of the 16 m grid. Writes moab-fine.js; needs node, to read the strips from terrain.js
SURVEYS = ['UT_FEMA_FS_FlamingGorge_2020_B20', 'UT_WestEast_B22', 'UT_COUTAML_D24']; TILE1 = '/vsicurl/https://prd-tnm.s3.amazonaws.com/StagedProducts/Elevation/1m/Projects/%s/TIFF/USGS_1M_12_x%dy%d_%s.tif'
def survey(q):
    x, y, p = q; f = WORK / f'lidar_{x}_{y}_{SURVEYS.index(p)}.npz'
    if not f.exists():
        try:
            with rasterio.open(TILE1 % (p, x, y, p)) as d: np.savez(f, a=d.read(1, out_shape=(d.height // 4, d.width // 4)), b=list(d.bounds))
        except rasterio.errors.RasterioIOError: return None          # not every survey has every square
    return f
def fine():
    import subprocess
    K = 8192; m = (np.arange(K) + .5) * 4 - 16384; x0, y1 = 599994, 4300006; S = np.full((10030, 10030), np.nan, 'f4')
    with cf.ThreadPoolExecutor(12) as t: files = list(t.map(survey, [(x, y, p) for p in SURVEYS[::-1] for x in range(60, 64) for y in range(427, 431)]))
    for f in filter(None, files): z = np.load(f); a, b = z['a'], z['b']; r, c = round((y1 - b[3]) / 4), round((b[0] - x0) / 4); part = S[r:r + a.shape[0], c:c + a.shape[1]]; a = a[:part.shape[0], :part.shape[1]]; part[a > -1e5] = a[a > -1e5]
    H = np.load(WORK / 'H2.npy').astype('f8'); W = np.load(WORK / 'water.npz')['W']; wet = W > -999; G = np.round((np.where(wet, W, H) - FLOOR) * 4) / 4 + FLOOR; far = nd.distance_transform_edt(~wet).astype('f4') * 16; dem = np.load(WORK / 'dem.npz'); T = dem['t']; low = dem['a'].astype('f4')
    g = np.linspace(-16500, 16500, 34); A, B = np.meshgrid(g, g, indexing='ij'); la, lo = tm.inv(A + N0, B, LON); n, e = tm.fwd(la, lo, -111, .9996); R = np.empty((K, K), 'f4'); shore = np.empty((K, K), 'f4')
    for i in range(0, K, 512):
        x = m[i:i + 512]; at = lambda v, order=3: nd.map_coordinates(v, np.meshgrid((x + 16500) / 1000, (m + 16500) / 1000, indexing='ij'), order=order); L = nd.map_coordinates(S, [(y1 - at(n)) / 4 - .5, (at(e) + 500000 - x0) / 4 - .5], order=1); gap = nd.map_coordinates(low, [(at(la) - T[5]) / T[4] - .5, (at(lo) - T[2]) / T[0] - .5], order=1); L = np.where(np.isnan(L), gap, L)
        X, Y = x[:, None] - 6118, m[None] - 5652; r = np.clip(1.6 - np.sqrt(((X * -.89 + Y * .45) / 13) ** 2 + ((X * .45 + Y * .89) / 17) ** 2) * 1.0, 0, .6) / .6; L = np.minimum(L, L * (1 - r) + 1608 * r)          # the survey saw the North Window from above and closed its hole
        p, q = (x + 16384) / 16, (m + 16384) / 16; a, b = np.floor(p).astype(int), np.floor(q).astype(int); u, v = (p - a)[:, None], (q - b)[None]; h = lambda x, y: G[np.ix_(a + x, b + y)]; R[i:i + 512] = L - np.where(u + v < 1, h(0, 0) * (1 - u - v) + h(1, 0) * u + h(0, 1) * v, h(1, 1) * (u + v - 1) + h(0, 1) * (1 - u) + h(1, 0) * (1 - v)); shore[i:i + 512] = nd.map_coordinates(far, np.meshgrid(p, q, indexing='ij'), order=1)
    e = np.minimum(m + 16384, 16384 - m); e = np.minimum(e[:, None], e[None]); R -= np.clip((2600 - e) / 900, 0, 1) * nd.zoom(nd.gaussian_filter(R[::4, ::4], 2.5), 4, order=1); R *= np.clip(e / 60, 0, 1) * np.clip((shore - 14) / 26, 0, 1)          # at the border the map bends towards its mirror image, so only the small shapes stay. Water stays level
    strips = json.loads(subprocess.run(['node', '-e', "const L = require('./terrain.js'); L.use('moab'); console.log(JSON.stringify(L.STRIPS.map(s => [s.x - L.OX, s.z - L.OZ, s.c, s.s, s.len, s.wide])))"], cwd=OUT.parent, capture_output=True, check=True).stdout)
    for x, z, c, s, l, w in strips:          # the strips stay as they are laid out
        r = l / 2 + 240; i0, i1 = np.searchsorted(m, [x - r, x + r]); j0, j1 = np.searchsorted(m, [z - r, z + r]); X, Y = np.meshgrid(m[i0:i1] - x, m[j0:j1] - z, indexing='ij'); k = np.clip((np.hypot(np.maximum(0, np.abs(X * c + Y * s) - l / 2 - 25), np.maximum(0, np.abs(Y * c - X * s) - w / 2 - 12)) - 16) / 70, 0, 1); R[i0:i1, j0:j1] *= k * k * (3 - 2 * k)
    R = np.clip(R, -60, 60); v = (128 + np.sign(R) * (np.abs(R) / 60) ** .62 * 127).round().clip(0, 255).astype('u1'); part = 2048
    def picture(i): b = io.BytesIO(); r, c = i // 4 * part, i % 4 * part; Image.fromarray(v[r:r + part, c:c + part]).convert('RGB').save(b, 'WEBP', quality=91, method=5); return base64.b64encode(b.getvalue()).decode()
    with cf.ThreadPoolExecutor(4) as t: tiles = list(t.map(picture, range(16)))
    out = OUT.with_name('moab-fine.js'); out.write_text('/* The fine shape of the ground around Moab: what laser surveys found between the points of moab.js, every 4 m. Made by make_moab.py from the 3D Elevation Program of the US Geological Survey, public domain. */\nwindow.X1MOABFINE = ' + json.dumps({'n': K, 'part': part, 'most': 60, 'bend': .62, 'tiles': tiles}) + ';\n'); print('fine: half of the points differ by more than', np.median(np.abs(R)).round(2), 'm, one in a hundred by', np.percentile(np.abs(R), 99).round(1), 'm;', out.stat().st_size / 1e6, 'MB')

if __name__ == '__main__':
    for step in sys.argv[2:] or ['resample', 'water', 'plants', 'things', 'pack', 'fine']: print('----', step); globals()[step]()
