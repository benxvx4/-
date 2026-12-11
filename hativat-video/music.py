"""Synthesized future-house track (122 BPM) + SFX synced to timing.json."""
import json, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR = 44100; D = json.load(open('timing.json')); TOTAL = D['total']; N = int((TOTAL + 1) * SR)
B = 60 / 122; A = D['apple']; DROP = D['drop'] / B; OUT = D['outro'] / B; END = TOTAL / B
rng = np.random.default_rng(7)
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
lp = lambda x, f: sosfilt(butter(2, f, 'low', fs=SR, output='sos'), x)
hp = lambda x, f: sosfilt(butter(2, f, 'high', fs=SR, output='sos'), x)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'band', fs=SR, output='sos'), x)
at = lambda b: b * B
class Bus:
    def __init__(s): s.L = np.zeros(N); s.R = np.zeros(N)
    def add(s, sig, t, g=1., pan=0.):
        i = int(t * SR)
        if i >= N or i + len(sig) <= 0: return
        if i < 0: sig = sig[-i:]; i = 0
        sig = sig[:N - i]; s.L[i:i + len(sig)] += sig * g * np.sqrt(.5 * (1 - pan)); s.R[i:i + len(sig)] += sig * g * np.sqrt(.5 * (1 + pan))
drums, bass, chords, lead, fx, verb = Bus(), Bus(), Bus(), Bus(), Bus(), Bus()
def env(n, a=.003, d=.2, s=0., r=None):
    x = np.arange(n) / SR; e = np.minimum(1, x / a) * (s + (1 - s) * np.exp(-x / d))
    if r: e *= np.clip((n / SR - x) / r, 0, 1)
    return e
def saw(f, n, ph=0.): return 2 * ((np.arange(n) / SR * f + ph) % 1) - 1
def kick():
    n = int(.45 * SR); x = np.arange(n) / SR; f = 48 + 140 * np.exp(-x / .028)
    return np.tanh(1.6 * (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x / .26) + hp(rng.standard_normal(n), 3000) * np.exp(-x / .004) * .35))
def clap():
    n = int(.5 * SR); x = np.arange(n) / SR; e = sum((x >= o) * np.exp(-np.clip(x - o, 0, None) / (.006 if o < .018 else .12)) for o in (0, .009, .018))
    return bp(rng.standard_normal(n), 1000, 6000) * e * .7 + np.sin(2 * np.pi * 200 * x) * np.exp(-x / .04) * .5
def hat(op=False):
    n = int((.3 if op else .05) * SR); x = np.arange(n) / SR; return hp(rng.standard_normal(n), 8000) * np.exp(-x / (.09 if op else .014))
K, C, H, HO = kick(), clap(), hat(), hat(True)
kicks = []
for bt in range(int(END) + 1):
    if bt < A or bt >= END - 3: continue
    full = DROP <= bt < OUT + 12
    build = A <= bt < DROP
    if full or bt >= DROP - 6: drums.add(K, at(bt), .9); kicks.append(at(bt))
    if full:
        if bt % 2: drums.add(C, at(bt), .4, .05); verb.add(C, at(bt), .25)
        drums.add(HO, at(bt + .5), .12, -.25)
        for s in (.25, .75): drums.add(H, at(bt + s), .07, .3)
    elif build: drums.add(H, at(bt + .5), .06, .3)
for i in range(16): drums.add(C, at(DROP - 2) + i * B / 8, .05 + .25 * i / 16)
sc = np.ones(N)
for k in kicks:
    i = int(k * SR); n = int(B * SR); m = min(n, N - i); sc[i:i + m] = np.minimum(sc[i:i + m], (1 - .75 * np.exp(-np.arange(n) / SR / .09))[:m])
PROG = [(41, [65, 68, 72, 75]), (37, [61, 65, 68, 72]), (44, [63, 68, 72, 75]), (39, [63, 67, 70, 73])]
for bi in range(int(END / 4) + 2):
    b0 = bi * 4
    if b0 >= END: break
    root, voic = PROG[bi % 4]
    if DROP <= b0 < OUT + 8:
        for st in (.5, 1.5, 2, 2.75, 3.5):
            n = int(.32 * SR); sig = sum(saw(mtof(m + d), n, rng.random()) for m in voic for d in (-.12, -.05, 0, .05, .12))
            sig = lp(sig, 4200) * env(n, .004, .12, r=.03); chords.add(sig, at(b0 + st), .08); verb.add(sig, at(b0 + st), .03)
        for k8 in range(8):
            st = b0 + k8 * .5
            if st >= END - 2: break
            n = int(.24 * SR); x = np.arange(n) / SR; f = mtof(root - 12 + (12 if k8 % 2 else 0))
            bass.add(lp(np.sin(2 * np.pi * f * x) + .35 * np.tanh(3 * np.sin(4 * np.pi * f * x)), 700) * env(n, .003, .14, .4, r=.03), at(st), .3)
    else:
        n = int((4 * B + .4) * SR); sig = sum(saw(mtof(m + d), n, rng.random()) for m in voic for d in (-.1, -.04, .04, .1))
        cut = 600 if b0 < A else 900 + 2400 * min(1, max(0, (b0 - A) / max(DROP - A, 1))) if b0 < DROP else 1500
        sig = lp(sig, cut) * np.minimum(1, np.arange(n) / SR / .25) * np.clip((4 * B + .4 - np.arange(n) / SR) / .4, 0, 1)
        chords.add(sig, at(b0), .05); verb.add(sig, at(b0), .03)
HOOK = [(0, 84), (.75, 87), (1.5, 84), (2.5, 80), (3, 82), (4, 84), (4.75, 87), (5.5, 89), (6.5, 87), (7, 84)]
HOOK2 = [(0, 80), (.75, 84), (1.5, 87), (2.5, 84), (3, 82), (4, 82), (4.75, 84), (5.5, 82), (6.5, 80), (7, 77)]
def pluck(f, n):
    x = np.arange(n) / SR; s = saw(f, n) * .6 + np.sign(np.sin(2 * np.pi * f * x)) * .25 + np.sin(4 * np.pi * f * x) * .3
    return (lp(s, 5200) * np.exp(-x / .12) + lp(s, 1500) * np.exp(-x / .35) * .4) * np.minimum(1, x / .003)
for b0 in np.arange(DROP, OUT + 16, 8):
    ph = int((b0 - DROP) // 8) % 4
    if ph == 3 and b0 < OUT: continue
    for off, m in (HOOK if ph % 2 == 0 else HOOK2):
        st = at(b0 + off)
        if st > TOTAL - 2.5: break
        n = int(.6 * SR); sig = pluck(mtof(m), n) + .35 * pluck(mtof(m - 12), n); lead.add(sig, st, .11); verb.add(sig, st, .05)
d = int(.75 * B * SR)
for r in range(1, 4):
    sh = d * r; src = lead.R if r % 2 else lead.L
    lead.L[sh:] += lp(src[:-sh], 3500) * .3 ** r; lead.R[sh:] += lp(src[:-sh], 3500) * .3 ** r
def bell(f, n):
    x = np.arange(n) / SR; return (np.sin(2 * np.pi * f * x) + .4 * np.sin(4 * np.pi * f * x) * np.exp(-x / .3)) * np.exp(-x / .9) * np.minimum(1, x / .004)
for b0, m in ((0, 72), (1.5, 75), (3, 77), (5, 75), (7, 80), (9.5, 84)):
    s = bell(mtof(m), int(2.2 * SR)); lead.add(s, at(b0), .09); verb.add(s, at(b0), .2)
def riser(dur):
    n = int(dur * SR); x = np.arange(n) / SR; k = x / dur; nz = rng.standard_normal(n)
    return (sum(bp(nz, lo, lo * 1.6) * np.clip(1 - abs(k - p) * 3, 0, 1) for lo, p in ((300, .1), (800, .35), (2000, .6), (5000, .85))) + np.sin(2 * np.pi * np.cumsum(200 + 1400 * k ** 2) / SR) * .2) * k ** 2
fx.add(riser(at(6)), at(DROP - 6), .35)
xi = np.arange(int(2 * SR)) / SR; impact = (lp(rng.standard_normal(len(xi)), 200) * 1.5 + np.sin(2 * np.pi * 45 * xi)) * np.exp(-xi / .45)
fx.add(impact, at(DROP), .5); fx.add(impact, D['outro'], .35)
def whoosh():
    n = int(.6 * SR); k = np.arange(n) / n; nz = rng.standard_normal(n); return (bp(nz, 400, 1200) * (1 - k) + bp(nz, 1500, 6000) * k) * np.sin(np.pi * k) ** 1.5
def tick():
    n = int(.04 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * 1800 * x) * np.exp(-x / .006)
def pop():
    n = int(.12 * SR); x = np.arange(n) / SR; return np.sin(2 * np.pi * np.cumsum(600 + 900 * (1 - np.exp(-x / .02))) / SR) * env(n, .002, .035)
def sparkle():
    n = int(1.4 * SR); s = np.zeros(n)
    for _ in range(18):
        st = int(rng.random() * .9 * SR); m = int(.15 * SR); x = np.arange(m) / SR; s[st:st + m] += (np.sin(2 * np.pi * (2500 + rng.random() * 4000) * x) * np.exp(-x / .05))[:n - st] * rng.random()
    return s
FX = {'rise': (lambda: riser(1.3), .2), 'whoosh': (whoosh, .16), 'swish': (whoosh, .06), 'tick': (tick, .05), 'pop': (pop, .07), 'confetti': (sparkle, .1)}
for e in D['sfx']:
    fn, g = FX[e['k']]; fx.add(fn(), e['t'], g, (rng.random() - .5) * .4)
xi = np.arange(int(2.2 * SR)) / SR
vL = fftconvolve(hp(verb.L, 300), lp(rng.standard_normal(len(xi)) * np.exp(-xi / .55), 6000))[:N] * .018
vR = fftconvolve(hp(verb.R, 300), lp(rng.standard_normal(len(xi)) * np.exp(-xi / .55), 6000))[:N] * .018
L = drums.L + (bass.L + chords.L + vL) * sc + lead.L * (.6 + .4 * sc) + fx.L
R = drums.R + (bass.R + chords.R + vR) * sc + lead.R * (.6 + .4 * sc) + fx.R
mix = np.stack([L, R], 1)[:int(TOTAL * SR)]; tt = np.arange(len(mix)) / SR
mix *= (np.clip(tt / .05, 0, 1) * np.clip((TOTAL - tt) / 2.5, 0, 1))[:, None]
for h0, hd in D.get('hush', []):   # a breath of near-silence before a key line
    mix *= (1 - .85 * np.clip(np.minimum((tt - h0) / .12, (h0 + hd - tt) / .25), 0, 1))[:, None]
mix = hp(mix.T, 30).T; mix /= np.abs(mix).max(); mix = np.tanh(mix * 1.8) / np.tanh(1.8); mix *= .9 / np.abs(mix).max()
wavfile.write('music.wav', SR, (mix * 32767).astype(np.int16)); print('ok', len(mix) / SR)
