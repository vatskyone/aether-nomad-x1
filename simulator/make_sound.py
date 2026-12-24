"""Cuts, cleans and packs the recordings of the simulator into sounds.js.

    python3 make_sound.py FOLDER [sheet.json]

FOLDER holds the downloaded originals under the names in SOURCES. They are not in the repository; sounds.md lists where each one comes from, who
recorded it and its licence. Needs ffmpeg and numpy. Every sound is mono or stereo at 32,000 samples a second.

A loop is made to join end to start, and is stored a little longer than one round on both sides, because MP3 files begin with a short gap.
"""
import base64, json, os, subprocess, sys
import numpy as np

SR, PAD = 32000, .15
NPS, YELL = 'https://www.nps.gov/subjects/sound/gallery.htm', 'https://www.nps.gov/yell/learn/photosmultimedia/soundlibrary.htm'
PD, BY = 'public domain', 'CC BY 3.0'
AA = 'National Park Service and MSU Acoustic Atlas, Jennifer Jerrett'
SB = 'https://soundbible.com/'
# key: file, title, who, licence, page
SOURCES = {
    'trees': ('yell-040201LowerGeyserBasinWindInTreesBinaural01011.mp3', 'Strong wind in the trees, Lower Geyser Basin', 'National Park Service, Peter Comley', PD, YELL),
    'storm': ('2125-Wind-Blowing.mp3', 'Wind blowing', 'Mike Koenig', BY, SB + '2125-Wind-Blowing.html'),
    'howl': ('1810-Wind.mp3', 'Wind', 'Mark DiAngelo', BY, SB + '1810-Wind.html'),
    'cabin': ('yell-YELLCabinSoundsWind20160912T032.mp3', 'Wind around a cabin', AA, PD, YELL),
    'rain': ('2011-Rain-Background.mp3', 'Rain background', 'Mike Koenig', BY, SB + '2011-Rain-Background.html'),
    'drops': ('431-Pouring-Rain-On-Cement.mp3', 'Pouring rain on cement', 'Mike Koenig', BY, SB + '431-Pouring-Rain-On-Cement.html'),
    'hail': ('1718-Hailstorm.mp3', 'Hailstorm on roofs', 'Mike Koenig', BY, SB + '1718-Hailstorm.html'),
    'house': ('2065-Rain-Inside-House.mp3', 'Rain inside a house', 'Mark DiAngelo', BY, SB + '2065-Rain-Inside-House.html'),
    'brook': ('1776-Babbling-Brook.mp3', 'Babbling brook', 'stephan', PD, SB + '1776-Babbling-Brook.html'),
    'creek': ('nri-StreamMUWO.mp3', 'Stream, Muir Woods', 'National Park Service', PD, NPS),
    'fall': ('2201-Large-Waterfall.mp3', 'Large waterfall', 'Daniel Simion', BY, SB + '2201-Large-Waterfall.html'),
    'churn': ('1790-Water-Churning.mp3', 'Water churning', 'Mark DiAngelo', BY, SB + '1790-Water-Churning.html'),
    'waves': ('1936-Crisp-Ocean-Waves.mp3', 'Crisp ocean waves', 'Mike Koenig', BY, SB + '1936-Crisp-Ocean-Waves.html'),
    'splash': ('1460-Water-Splash.mp3', 'Water splash', 'Mike Koenig', BY, SB + '1460-Water-Splash.html'),
    'fish': ('546-Fish-Splashing.mp3', 'Fish splashing', 'BlastwaveFx.com', BY, SB + '546-Fish-Splashing.html'),
    'snow': ('660-Walking-In-Snow.mp3', 'Walking in snow', 'Mike Koenig', BY, SB + '660-Walking-In-Snow.html'),
    'snow2': ('685-Climbing-Mt-Everest.mp3', 'Climbing Mt Everest', 'Mike Koenig', BY, SB + '685-Climbing-Mt-Everest.html'),
    'gravel': ('1432-Walking-On-Gravel.mp3', 'Walking on gravel', 'Caroline Ford', BY, SB + '1432-Walking-On-Gravel.html'),
    'road': ('1397-Car-Driving.mp3', 'Car driving, from inside', 'stephan', PD, SB + '1397-Car-Driving.html'),
    'skate': ('2198-Ice-Skating.mp3', 'Ice skating', 'Daniel Simion', BY, SB + '2198-Ice-Skating.html'),
    'tyre': ('1178-Tires-Squealing.mp3', 'Tires squealing', 'Mike Koenig', BY, SB + '1178-Tires-Squealing.html'),
    'hull': ('1122-Wood-Hull-On-Boat-Creaking.mp3', 'Hull of a boat creaking', 'Mike Koenig', BY, SB + '1122-Wood-Hull-On-Boat-Creaking.html'),
    'door': ('873-Door-Squeak.mp3', 'Door squeak', 'Caroline Ford', BY, SB + '873-Door-Squeak.html'),
    'roof': ('775-Sun-Roof-Open.mp3', 'Sun roof open', 'Mike Koenig', BY, SB + '775-Sun-Roof-Open.html'),
    'slide': ('1289-Slide-Closed.mp3', 'Slide closed', 'Mike Koenig', BY, SB + '1289-Slide-Closed.html'),
    'plane': ('490-Cargo-Plane-Ambiance.mp3', 'Cargo plane cockpit', 'Mike Koenig', BY, SB + '490-Cargo-Plane-Ambiance.html'),
    'clap1': ('2015-Thunder-Strike-1.mp3', 'Thunder strike 1', 'Mike Koenig', BY, SB + '2015-Thunder-Strike-1.html'),
    'clap2': ('2016-Thunder-Strike-2.mp3', 'Thunder strike 2', 'Mike Koenig', BY, SB + '2016-Thunder-Strike-2.html'),
    'clap3': ('2012-Thunder-Strike-3.mp3', 'Thunder strike 3', 'Mike Koenig', BY, SB + '2012-Thunder-Strike-3.html'),
    'eagle': ('yell-YELLBAEA20160912T07ms.mp3', 'Bald eagle', AA, PD, YELL),
    'osprey': ('nri-OspreyGRTE.mp3', 'Osprey, Grand Teton', 'National Park Service', PD, NPS),
    'raven': ('yell-RavenBlackSandBasin.mp3', 'Common raven', 'National Park Service, David Restivo', PD, YELL),
    'loon': ('yell-YELLCOLO20160913T18ms.mp3', 'Common loons', AA, PD, YELL),
    'geese': ('yell-YELLCAGE20160914T04ms.mp3', 'Canada geese', AA, PD, YELL),
    'duck': ('1852-Mallard-Duck.mp3', 'Mallard duck', 'Mike Koenig', BY, SB + '1852-Mallard-Duck.html'),
    'jay': ('nri-StellerJay2.mp3', "Steller's jay", 'National Park Service', PD, NPS),
    'nutcracker': ('nri-ClarksNutcrackerYOSE.mp3', "Clark's nutcracker, Yosemite", 'National Park Service', PD, NPS),
    'thrush': ('nri-HermitThrushYOSE.mp3', 'Hermit thrush, Yosemite', 'National Park Service', PD, NPS),
    'flicker': ('nri-NorthernFlickerYOSE.mp3', 'Northern flicker, Yosemite', 'National Park Service', PD, NPS),
    'nuthatch': ('nri-RedbreastedNuthatchYOSE.mp3', 'Red-breasted nuthatch, Yosemite', 'National Park Service', PD, NPS),
    'sparrow': ('nri-SparrowGRTE.mp3', 'White-crowned sparrow, Grand Teton', 'National Park Service', PD, NPS),
    'warbler': ('nri-YellowRumpedWarblerGRTE.mp3', 'Yellow-rumped warbler, Grand Teton', 'National Park Service', PD, NPS),
    'robin': ('yell-YELLAMRO20160506SM3.mp3', 'American robin', AA, PD, YELL),
    'solitaire': ('yell-YELLTSOL20160506SM3.mp3', "Townsend's solitaire", AA, PD, YELL),
    'flycatcher': ('nri-Olivesidedflycatcher1.mp3', 'Olive-sided flycatcher', 'National Park Service, Bryce Canyon', PD, NPS),
    'dawn': ('yell-YELLDawnChorus.mp3', 'Dawn chorus', 'National Park Service, Jennifer Jerrett', PD, YELL),
    'grouse': ('yell-RuffedGrouse.mp3', 'Ruffed grouse', AA, PD, YELL),
    'snipe': ('yell-Snipe.mp3', "Wilson's snipe", 'National Park Service, Jennifer Jerrett', PD, YELL),
    'owl': ('nri-SpottedOwlYOSE.mp3', 'Spotted owl, Yosemite', 'National Park Service', PD, NPS),
    'ptarmigan': ('nri-PtarmaginDENA.mp3', 'Ptarmigan, Denali', 'National Park Service', PD, NPS),
    'squirrel': ('yell-YELLSGYredsquirrel2004320.mp3', 'Red squirrel', 'National Park Service, Shan Burson', PD, YELL),
    'elk': ('yell-ElkBugle1.mp3', 'Bull elk', AA, PD, YELL),
    'elk2': ('yell-ElkBugle2.mp3', 'Bull elk', AA, PD, YELL),
    'wolf': ('nri-WolfDENA.mp3', 'Wolf, Denali', 'National Park Service', PD, NPS),
    'wolves': ('yell-YELLWolves20160111T20ms2.mp3', 'Wolf pack', AA, PD, YELL),
    'coyote': ('yell-Coyotes.mp3', 'Coyotes', 'National Park Service, Neal Herbert', PD, YELL),
    'frogs': ('yell-ChorusFrogs.mp3', 'Boreal chorus frogs', 'National Park Service, Neal Herbert', PD, YELL),
    'cricket': ('nri-Cricket.mp3', 'Crickets', 'National Park Service', PD, NPS),
}


def read(folder, key, at=0, long=None, lo=0, hi=0, ch=1):
    f = [('highpass=f=%d' % lo) if lo else '', ('highpass=f=%d' % lo) if lo else '', ('lowpass=f=%d' % hi) if hi else '']
    cmd = ['ffmpeg', '-v', 'error', '-i', os.path.join(folder, SOURCES[key][0]), '-af', ','.join([q for q in f if q] or ['anull']), '-ac', str(ch), '-ar', str(SR), '-f', 'f32le', '-']
    x = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, ch).astype(np.float64)
    return x[int(at * SR):int((at + long) * SR) if long else None].copy()


def quiet(x, strong=1.6, floor=.06, part=20):
    """Takes the steady hiss out: what is always there in a pitch is taken down, what stands out stays."""
    n, h = 1024, 256; w = np.hanning(n); out = np.zeros_like(x)
    for c in range(x.shape[1]):
        y = np.pad(x[:, c], (n, n)); F = np.array([np.fft.rfft(y[i:i + n] * w) for i in range(0, len(y) - n, h)]); A = np.abs(F)
        noise = np.percentile(A, part, axis=0) * 1.6; g = np.clip(1 - strong * noise / (A + 1e-12), floor, 1)
        k = np.ones(5) / 5; g = np.apply_along_axis(lambda q: np.convolve(q, k, 'same'), 0, g); g = np.apply_along_axis(lambda q: np.convolve(q, np.ones(3) / 3, 'same'), 1, g)
        z, s = np.zeros(len(y)), np.zeros(len(y))
        for i, f in enumerate(F * g): z[i * h:i * h + n] += np.fft.irfft(f) * w; s[i * h:i * h + n] += w * w
        out[:, c] = (z / np.maximum(s, 1e-3))[n:n + len(x)]
    return out


def ear(x):
    """How loud the ear finds it (A-weighting), as a signal."""
    f = np.fft.rfftfreq(len(x), 1 / SR) ** 2; a = 12194 ** 2 * f * f / ((f + 20.6 ** 2) * np.sqrt((f + 107.7 ** 2) * (f + 737.9 ** 2)) * (f + 12194 ** 2)) * 1.2589
    return np.fft.irfft(np.fft.rfft(x, axis=0) * a[:, None], len(x), axis=0)


def level(x, want, shot):
    e = ear(x); p = (e ** 2).mean(1)
    if shot: k = SR // 10; p = np.convolve(p, np.ones(k) / k, 'same').max()
    else: p = p.mean()
    x = x * 10 ** (want / 20) / np.sqrt(p + 1e-20); top = np.abs(x).max()
    if shot and top > 1.15: x, top = x * 1.15 / top, 1.15
    return x * .95 / top if top > .95 and not shot else np.tanh(x * .9) / .9 if top > .95 else x


def loop(x, long, join=1.0):
    """The end melts into the start."""
    n, k = int(long * SR), int(join * SR); assert len(x) >= n + k, (len(x) / SR, long + join)
    y, t = x[:n].copy(), np.linspace(0, np.pi / 2, k)[:, None]; y[:k] = y[:k] * np.sin(t) + x[n:n + k] * np.cos(t); return y


def even(x, slow=.5, much=.7):
    """Takes out part of the ups and downs, so that nobody hears the loop come round."""
    k = int(slow * SR); e = np.sqrt(np.convolve(np.pad((x ** 2).mean(1), k, 'wrap'), np.hanning(k) / np.hanning(k).sum(), 'same')[k:-k] + 1e-12); return x * ((e.mean() / e) ** much)[:, None]


def grains(parts, long, many, size=(.05, .16), seed=3, strength=.55):
    """A steady rolling sound from single steps: many short pieces of the loud moments, laid over each other around the loop."""
    r = np.random.default_rng(seed); n = int(long * SR); out = np.zeros((n, 1)); x = np.concatenate(parts)[:, 0]; k = SR // 50
    e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, 'same')); good = np.flatnonzero(e > np.quantile(e, strength))
    for _ in range(int(many * long)):
        m = int(r.uniform(*size) * SR); i = min(max(0, int(r.choice(good)) - m // 3), len(x) - m); g = x[i:i + m] / (e[i:i + m].max() + 1e-9) * r.uniform(.25, 1) ** 1.5
        at = (int(r.integers(n)) + np.arange(m)) % n; np.add.at(out[:, 0], at, g * np.hanning(m) ** .6)
    return out


def shot(x, up=.01, down=.08):
    a, b = int(up * SR), int(down * SR); x = x.copy(); x[:a] *= np.linspace(0, 1, a)[:, None]; x[-b:] *= (np.linspace(1, 0, b) ** 2)[:, None]; return x


def make(F):
    R = lambda *a, **k: read(F, *a, **k)
    L, O = {}, {}          # loops, single sounds
    # wind. trees: gusts come over the forest by themselves; storm: open ground; howl: around struts and corners; cabin: heard from inside
    L['trees'] = loop(R('trees', 96, 21, lo=70, ch=2), 18, 3); L['open'] = even(loop(R('storm', 96, 15, lo=45, ch=2), 12, 3), 1.2, .55)
    L['howl'] = loop(R('howl', 3, 14, lo=90), 11, 3); L['cabin'] = loop(R('cabin', 3, 14, lo=50), 11, 3); L['plane'] = even(loop(R('plane', 3, 9, lo=35), 7, 2), .6, .8)
    # rain. rain: on the ground; drops: single heavy drops; hull: on the skin, from hail on roofs, softer; screen: from indoors
    L['rain'] = even(loop(R('rain', 6, 11, lo=200, ch=2), 9, 2)); L['drops'] = loop(R('drops', 2, 10, lo=300), 8, 2)
    L['hull'] = even(loop(R('hail', 3, 11, lo=110, hi=5200), 9, 2)); L['screen'] = even(loop(R('house', 4, 9, lo=250), 7.5, 1.5))
    # water
    L['brook'] = loop(R('brook', .3, 10.4, lo=150), 8.6, 1.8); L['creek'] = loop(R('creek', .3, 4.4, lo=120), 3.6, .8); L['rapids'] = even(loop(R('fall', 8, 10, lo=90), 8, 2))
    L['lap'] = even(loop(R('churn', .2, 8.8, lo=140), 7.4, 1.4), .8, .75); L['shore'] = loop(R('waves', 18, 19, lo=110), 15, 4)
    # wheels
    snow = [R('snow', 0, 8.4, lo=140), R('snow2', 0, 8.1, lo=140)]; stones = [R('gravel', 0, 12, lo=220)]
    L['snow'] = even(grains(snow, 6, 110, (.06, .20)), .3, .8); L['gravel'] = even(grains(stones, 6, 75, (.03, .11), 5), .3, .8); L['road'] = even(loop(R('road', 14, 8, lo=50), 6.5, 1.5), .4, .8)
    L['rub'] = even(grains([R('skate', 20, 10, lo=1300, hi=9000)], 4, 60, (.05, .15), 7, .5), .2, .9)
    # animals that never stop
    L['frogs'] = loop(R('frogs', 6, 11, lo=700), 9, 2); L['crickets'] = loop(R('cricket', 8, 9, lo=2500), 7.5, 1.5); L['dawn'] = loop(quiet(R('dawn', 6, 22, lo=1100), 1.2, .15), 18, 4)
    # single sounds
    for i, (k, at, long) in enumerate((('clap1', 1.0, 11), ('clap2', .4, 11), ('clap3', 4.8, 9.5))): O['thunder%d' % (i + 1)] = shot(quiet(R(k, at, long, lo=30, hi=9000), 1.3, .05), .004, 3)
    O['splash1'] = shot(R('splash', 0, 1.05, lo=90), .004, .3); O['splash2'] = shot(R('fish', 0, 1.42, lo=90), .004, .4); O['plop'] = shot(R('fish', .28, .55, lo=150), .02, .3)
    O['crunch1'] = shot(R('snow', 1.6, .95, lo=120), .02, .3); O['crunch2'] = shot(R('snow2', 1.95, .8, lo=120), .02, .3)
    O['chirp'] = shot(R('tyre', .05, .62, lo=350), .008, .35)
    O['creak1'] = shot(R('hull', .15, .55, lo=140), .01, .12); O['creak2'] = shot(R('hull', .95, .5, lo=140), .01, .12); O['creak3'] = shot(R('hull', 1.6, .55, lo=140), .01, .15)
    O['latch'] = shot(R('door', 3.98, .55, lo=90), .004, .2); O['clack'] = shot(R('roof', .12, .42, lo=110), .004, .15); O['slide'] = shot(R('slide', 0, .7, lo=180), .01, .1)
    # animals. The hiss of the recorder goes; the voice stays
    A = lambda k, at, long, lo, hi=0, q=1.6, up=.03, down=.25: shot(quiet(R(k, max(0, at), long, lo=lo, hi=hi), q), up, down)
    O['eagle1'] = A('eagle', 24.7, 3.2, 1100, 9000); O['eagle2'] = A('eagle', 47.8, 2.9, 1100, 9000); O['osprey'] = A('osprey', 0, 3.56, 1500)
    O['raven1'] = A('raven', 3.7, 2.8, 350); O['raven2'] = A('raven', 6.4, 2.9, 350); O['jay'] = A('jay', .2, 3.4, 900); O['nutcracker'] = A('nutcracker', .05, 2.7, 700)
    O['loon1'] = A('loon', 49.2, 4.6, 380, 6000); O['loon2'] = A('loon', 74.6, 6.2, 380, 6000); O['loon3'] = A('loon', 57.4, 4.6, 380, 6000)
    O['geese1'] = A('geese', 6.5, 5.5, 300, 9000, down=1); O['geese2'] = A('geese', 13, 5.5, 300, 9000, down=1); O['duck'] = A('duck', 0, 2.6, 400, q=1.0)
    O['thrush1'] = A('thrush', .9, 2.2, 1500); O['thrush2'] = A('thrush', 4.75, 2.2, 1500); O['flicker'] = A('flicker', 0, 4.1, 1400); O['nuthatch'] = A('nuthatch', .4, 3.1, 900)
    O['sparrow'] = A('sparrow', 0, 3.2, 2200); O['warbler'] = A('warbler', 0, 1.85, 2200); O['robin1'] = A('robin', 7.8, 6.0, 1500); O['robin2'] = A('robin', 20.3, 3.6, 1500)
    O['solitaire'] = A('solitaire', 2.1, 3.6, 1500); O['flycatcher'] = A('flycatcher', 2.2, 1.7, 1800); O['grouse'] = shot(R('grouse', 3.6, 7.6, lo=35, hi=900), .3, 1)
    O['snipe'] = A('snipe', 63.3, 3.9, 400, 6000, down=.6); O['owl'] = A('owl', .2, 4.3, 250, 2500, down=.6); O['ptarmigan'] = A('ptarmigan', 1.9, 4.9, 400)
    O['squirrel'] = A('squirrel', 2.2, 4.6, 900, down=.5); O['elk1'] = A('elk', 2.0, 7, 350); O['elk2'] = A('elk2', 12.5, 4.4, 350)
    O['wolf'] = A('wolf', 0, 7.6, 220, 4500, up=.3, down=1.5); O['pack'] = A('wolves', 64.2, 8.4, 220, 4500, up=.4, down=1.8); O['coyotes'] = A('coyote', 16, 8, 500, 8000, up=.3, down=1.5)
    return L, O


def pack(x, rate):
    ch = x.shape[1]; return subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', str(ch), '-i', '-', '-c:a', 'libmp3lame', '-b:a', '%dk' % rate, '-write_xing', '0', '-id3v2_version', '0', '-f', 'mp3', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True).stdout


if __name__ == '__main__':
    F, here = sys.argv[1], os.path.dirname(os.path.abspath(__file__)); L, O = make(F); out, secs, wav = {}, 0, {}
    for k, x in {**L, **O}.items():
        lp = k in L; x = level(x, -23 if lp else -17, not lp); assert np.isfinite(x).all(), k; n = len(x) / SR; wav[k] = x
        y = np.concatenate([x[-int(PAD * SR):], x, x[:int(PAD * SR)]]) if lp else x
        out[k] = [1 if lp else 0, round(n, 4), base64.b64encode(pack(y, 80 if x.shape[1] == 2 else 64 if lp else 56)).decode()]; secs += n * x.shape[1]
    open(os.path.join(here, 'sounds.js'), 'w').write('/* Recordings, made by make_sound.py. Who recorded what: sounds.md. name: [loop, seconds, MP3] */\nwindow.X1SOUNDS = {pad: %s, all: %s};\n' % (PAD, json.dumps(out, separators=(',', ':'))))
    rows = ['| Recording | By | Licence |', '|---|---|---|'] + ['| [%s](%s) | %s | %s |' % (t, u, who, lic if lic == PD else '[%s](https://creativecommons.org/licenses/by/3.0/)' % lic) for k, (f, t, who, lic, u) in SOURCES.items()]
    open(os.path.join(here, 'sounds.md'), 'w').write('# Where the sounds come from\n\nThe simulator uses these recordings. Thank you to the people who made them. All of them were changed: cut, cleaned, filtered, joined into loops and mixed. The engine, the propeller, the stall horn and the squeal of the brakes are calculated, not recorded.\n\nThe animals were recorded in national parks of the United States. The same kinds live in British Columbia.\n\n' + '\n'.join(rows) + '\n')
    print('%d sounds, %.0f seconds, file %.2f MB, in memory %.0f MB' % (len(out), secs, os.path.getsize(os.path.join(here, 'sounds.js')) / 1e6, secs * SR * 4 / 1e6))
    if len(sys.argv) > 2: np.savez(sys.argv[2], **wav)
