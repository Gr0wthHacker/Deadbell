"""Synthesis toolkit for Deadbell. Everything is generated from numbers; no samples."""
import numpy as np
from numba import njit
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve

SR = 44100
RNG = np.random.default_rng(909)
TAU = 2 * np.pi


def seed(s):
    global RNG
    RNG = np.random.default_rng(s)


def N(sec):
    return max(1, int(round(sec * SR)))


def T(sec):
    return np.arange(N(sec)) / SR


def noise(sec):
    return RNG.standard_normal(N(sec)) * 0.35


def shaped(sec, slope):
    """Noise with a spectral slope (0 white, -0.5 pink, -1 brown), normalized."""
    n = N(sec)
    m = 1
    while m < n:
        m *= 2
    f = np.fft.rfftfreq(m, 1 / SR)
    f[0] = f[1]
    sp = (RNG.standard_normal(len(f)) + 1j * RNG.standard_normal(len(f))) * np.maximum(f, 20) ** slope
    x = np.fft.irfft(sp, m)[:n]
    return x / (np.std(x) + 1e-12) * 0.3


def loop_noise(sec, slope=-0.5, lo=20, hi=18000):
    """Noise that repeats perfectly every `sec` seconds (built in the frequency domain)."""
    n = N(sec)
    f = np.fft.rfftfreq(n, 1 / SR)
    g = np.maximum(f, 20) ** slope
    g *= 1 / np.sqrt(1 + (lo / np.maximum(f, 1)) ** 6) / np.sqrt(1 + (f / hi) ** 6)
    sp = (RNG.standard_normal(len(f)) + 1j * RNG.standard_normal(len(f))) * g
    sp[0] = 0
    x = np.fft.irfft(sp, n)
    return x / (np.std(x) + 1e-12) * 0.3


def loop_lfo(sec, cycles=(1, 2, 3, 5), lo=0.0, hi=1.0):
    """Slow random-looking curve that repeats every `sec`, between lo and hi."""
    t = T(sec)
    x = sum(np.sin(TAU * c * t / sec + RNG.uniform(0, TAU)) / (1 + 0.4 * i) for i, c in enumerate(cycles))
    x = (x - x.min()) / (x.max() - x.min())
    return lo + (hi - lo) * x


def exp(sec, tau, a=0.0):
    """Exponential decay with a short attack."""
    t = T(sec)
    e = np.exp(-t / tau)
    if a > 0:
        e *= np.minimum(1, t / a)
    return e


def adsr(sec, a, d, s, r):
    t = T(sec)
    e = np.where(t < a, t / max(a, 1e-5), s + (1 - s) * np.exp(-(t - a) / max(d, 1e-5)))
    rel = np.clip((sec - t) / max(r, 1e-5), 0, 1)
    return e * (rel * rel * (3 - 2 * rel))


def curve(sec, pts, power=1.0):
    """Piecewise curve through (time, value)."""
    t = T(sec)
    return np.interp(t, [p[0] for p in pts], [p[1] for p in pts]) ** power


def filt(x, kind, f, order=2):
    f = np.clip(np.array(f, float), 15, SR / 2 - 200)
    return sosfilt(butter(order, f, kind, fs=SR, output="sos"), x)


def lp(x, f, o=2): return filt(x, "low", f, o)
def hp(x, f, o=2): return filt(x, "high", f, o)
def bp(x, a, b, o=2): return filt(x, "band", (a, b), o)


@njit(cache=True)
def _svf(x, fc, q, mode):
    lo = 0.0; bd = 0.0
    y = np.empty_like(x)
    for i in range(len(x)):
        g = np.tan(np.pi * min(fc[i], 20000.0) / 44100.0)
        k = 1.0 / q[i]
        a1 = 1.0 / (1.0 + g * (g + k)); a2 = g * a1; a3 = g * a2
        v3 = x[i] - lo
        v1 = a1 * bd + a2 * v3
        v2 = lo + a2 * bd + a3 * v3
        bd = 2 * v1 - bd; lo = 2 * v2 - lo
        y[i] = v2 if mode == 0 else (v1 if mode == 1 else x[i] - k * v1 - v2)
    return y


def svf(x, fc, q=0.7, mode="lp"):
    """Filter whose cutoff can move every sample."""
    n = len(x)
    fc = np.broadcast_to(np.asarray(fc, float), (n,)).copy()
    q = np.broadcast_to(np.asarray(q, float), (n,)).copy()
    return _svf(np.asarray(x, float), fc, q, {"lp": 0, "bp": 1, "hp": 2}[mode])


def sine(sec, f, ph=0.0):
    f = np.broadcast_to(np.asarray(f, float), (N(sec),))
    return np.sin(TAU * np.cumsum(f) / SR + ph)


@njit(cache=True)
def _saw(f, ph):
    y = np.empty_like(f)
    for i in range(len(f)):
        dt = f[i] / 44100.0
        ph += dt
        if ph >= 1: ph -= 1
        v = 2 * ph - 1
        if ph < dt:
            u = ph / dt; v -= u + u - u * u - 1
        elif ph > 1 - dt:
            u = (ph - 1) / dt; v -= u * u + u + u + 1
        y[i] = v
    return y


def saw(sec, f, ph=0.0):
    return _saw(np.broadcast_to(np.asarray(f, float), (N(sec),)).copy(), ph)


def drive(x, g):
    return np.tanh(x * g) / np.tanh(g)


def modes(sec, parts, hit=0.0008):
    """Struck object: parts = [(freq, amp, decay seconds)]."""
    t = T(sec)
    y = np.zeros(len(t))
    for f, a, d in parts:
        if f < SR / 2 - 500:
            y += a * np.exp(-t / d) * np.sin(TAU * f * t + RNG.uniform(0, 0.6))
    return y * np.minimum(1, t / hit)


BELL = [  # ratio to the strike note, level, decay weight
    (0.5, 0.55, 1.0), (1.0, 0.9, 0.62), (1.183, 0.62, 0.5), (1.506, 0.32, 0.36), (2.0, 1.0, 0.33),
    (2.514, 0.34, 0.2), (2.662, 0.26, 0.18), (3.011, 0.42, 0.16), (4.166, 0.32, 0.1), (5.433, 0.22, 0.07),
    (6.796, 0.15, 0.05), (8.215, 0.1, 0.035),
]


def bell(sec, f, decay, bright=1.0, clap=0.35, beat=0.0012, hum=1.0, table=BELL):
    """Cast bronze: inharmonic partials, each a slowly beating pair, with a clapper strike on top."""
    t = T(sec)
    y = np.zeros(len(t))
    for i, (r, a, d) in enumerate(table):
        fr = f * r
        if fr > SR / 2 - 1000:
            continue
        a = a * (hum if r < 0.9 else 1) * (bright ** max(0, i - 3))
        tau = decay * d
        det = beat * (1 + 0.3 * i)
        p1, p2 = RNG.uniform(0, TAU, 2)
        y += a * np.exp(-t / tau) * (0.62 * np.sin(TAU * fr * t + p1) + 0.38 * np.sin(TAU * fr * (1 + det) * t + p2))
    y *= np.minimum(1, t / 0.0012)
    c = bp(noise(min(sec, 0.06)), 1500 * bright, min(9000 * bright, 15000)) * exp(min(sec, 0.06), 0.009)
    y[: len(c)] += c * clap * 3
    k = np.clip((sec - t) / (sec * 0.35), 0, 1)  # let the end die away instead of stopping
    return y * k * k * (3 - 2 * k)


@njit(cache=True)
def _pluck(n, period, damp, ex):
    d = int(period)
    fr = period - d
    buf = np.zeros(d + 2)
    y = np.zeros(n)
    last = 0.0
    p = 0
    L = d + 1
    for i in range(n):
        e = ex[i] if i < len(ex) else 0.0
        a = buf[p]; b = buf[(p + 1) % L]
        v = a * fr + b * (1 - fr)
        last = damp[0] * v + damp[1] * last
        buf[p] = e + last * damp[2]
        y[i] = v
        p = (p + 1) % L
    return y


def felt_piano(sec, f, vel=0.7):
    """Soft hammered string: stretched partials with a two-stage decay and a felt thump."""
    t = T(sec)
    y = np.zeros(len(t))
    B = 0.00032 * (f / 220) ** 1.2
    n = int(min(18, 9000 / f))
    for k in range(1, n + 1):
        fk = f * k * np.sqrt(1 + B * k * k)
        a = np.exp(-0.42 * k * (1.45 - vel)) * (1 if k > 1 else 0.85) / (1 + 0.12 * k) * abs(np.sin(np.pi * k * 0.13)) ** 0.5
        d1 = 1.5 * (220 / f) ** 0.45 / (1 + 0.22 * k)
        det = 0.0006 * (1 + 0.2 * k)
        ph = RNG.uniform(0, TAU)
        y += a * (0.72 * np.exp(-t / d1) + 0.28 * np.exp(-t / (d1 * 3.4))) * (np.sin(TAU * fk * t + ph) + 0.6 * np.sin(TAU * fk * (1 + det) * t + ph)) / 1.6
    y *= np.minimum(1, t / 0.004)
    th = lp(noise(min(0.12, sec)), 380) * exp(min(0.12, sec), 0.022) * 1.3
    y[: len(th)] += th * vel * 0.5
    rel = np.clip((sec - t) / 0.12, 0, 1)
    return y * rel * vel


CELLO_BODY = [(98, 1.0, 14), (178, 1.3, 16), (238, 1.0, 14), (410, 0.9, 12), (690, 0.7, 10), (1150, 0.55, 8), (2300, 0.5, 6), (3300, 0.3, 6)]


def bowed(sec, f, vel=0.7, a=0.12, r=0.25, vib=0.0045, bright=1.0, swell=None):
    """Bowed string through a cello-like body: band-limited saw, bow noise, delayed vibrato."""
    t = T(sec)
    rate = 5.1 + RNG.uniform(-0.3, 0.3)
    depth = vib * np.clip((t - 0.25) / 0.6, 0, 1)
    drift = np.interp(t, np.linspace(0, sec, 9), RNG.normal(0, 0.0009, 9))
    fr = f * (1 + depth * np.sin(TAU * rate * t + RNG.uniform(0, 6)) + drift - 0.012 * np.exp(-t / 0.03))
    s = 0.62 * saw(sec, fr, RNG.uniform()) + 0.38 * saw(sec, fr * 1.0013, RNG.uniform())
    env = np.clip(t / a, 0, 1) ** 0.8 * np.clip((sec - t) / r, 0, 1) ** 1.2
    if swell is not None:
        env *= np.interp(t, np.linspace(0, sec, len(swell)), swell)
    s = svf(s, (500 + 2600 * vel * bright * (0.35 + 0.65 * env)) + 1.2 * f, 0.7)
    bow = bp(noise(sec), 900, 5200) * 0.12 * (0.6 + 0.4 * np.abs(s))
    s = s + bow * vel
    y = s * 0.35
    for bf, g, q in CELLO_BODY:
        y = y + g * 0.42 * svf(s, bf, q, "bp") / q ** 0.5
    return hp(y, 45) * env * vel * 0.6


@njit(cache=True)
def _comp(det, th, ratio, a, r):
    g = np.empty_like(det); e = 0.0
    for i in range(len(det)):
        c = a if det[i] > e else r
        e = c * e + (1 - c) * det[i]
        g[i] = 1.0 if e < th else (th / e) ** (1 - 1 / ratio)
    return g


def comp(x, th=0.25, ratio=3.0, a=0.006, r=0.12):
    det = np.abs(x) if x.ndim == 1 else np.abs(x).max(0)
    g = _comp(det, th, ratio, np.exp(-1 / (a * SR)), np.exp(-1 / (r * SR)))
    return x * g


_IR = {}


def ir(sec, dark=4500, pre=0.012, sd=1):
    """Stereo room response: sparse early echoes then noise that loses its top as it fades."""
    k = (sec, dark, pre, sd)
    if k in _IR:
        return _IR[k]
    r = np.random.default_rng(sd)
    n = N(sec * 1.25)
    t = np.arange(n) / SR
    out = np.zeros((2, n + N(pre)))
    for c in range(2):
        w = r.standard_normal(n)
        lo = lp(w, 700) * 1.6 * np.exp(-6.9 * t / sec)
        mid = bp(w, 700, 2600) * np.exp(-6.9 * t / (sec * 0.75))
        hi = bp(w, 2600, max(2700, dark * 1.6)) * np.exp(-6.9 * t / (sec * 0.42)) * 0.8
        y = (lo + mid + hi) * np.minimum(1, t / 0.018)
        for _ in range(9):
            y[int(r.uniform(0.002, 0.05) * SR)] += r.choice([-1, 1]) * r.uniform(1, 3)
        out[c, N(pre):] = y
    out /= np.sqrt((out ** 2).sum() / 2)
    _IR[k] = out
    return out


def st(x):
    return np.vstack([x, x]) if x.ndim == 1 else x


def pan(x, p):
    """Constant power pan, p from -1 to 1."""
    a = (p + 1) * np.pi / 4
    return np.vstack([x * np.cos(a), x * np.sin(a)]) * 1.2


def verb(x, sec, wet, dark=4500, tail=None, pre=0.012, sd=1):
    """Stereo reverb; output is longer by `tail`."""
    x = st(x)
    h = ir(sec, dark, pre, sd)
    n = x.shape[1] + N(sec if tail is None else tail)
    out = np.zeros((2, n))
    out[:, : x.shape[1]] += x
    for c in range(2):
        w = fftconvolve(x[c], h[c])[:n]
        out[c, : len(w)] += w * wet
    return out


def verb_loop(x, sec, wet, dark=4500, sd=1, pre=0.012):
    """Reverb whose tail wraps, so a loop stays a loop."""
    x = st(x)
    h = ir(sec, dark, pre, sd)
    n = x.shape[1]
    out = x.copy()
    for c in range(2):
        hh = np.zeros(n)
        for i in range(0, h.shape[1], n):
            seg = h[c, i:i + n]
            hh[: len(seg)] += seg
        out[c] += np.fft.irfft(np.fft.rfft(x[c]) * np.fft.rfft(hh), n) * wet
    return out


def place(buf, x, t, g=1.0, wrap=False):
    """Mix x into buf at time t; with wrap the overflow lands at the start."""
    x = np.asarray(x)
    i = int(round(t * SR))
    n = buf.shape[-1]
    if buf.ndim == 2 and x.ndim == 1:
        x = st(x)
    m = x.shape[-1]
    if wrap:
        i %= n
        pos = 0
        while pos < m:
            k = min(m - pos, n - i)
            buf[..., i:i + k] += x[..., pos:pos + k] * g
            pos += k; i = 0
    else:
        if i >= n:
            return buf
        k = min(m, n - i)
        buf[..., i:i + k] += x[..., :k] * g
    return buf


def mix(sec, *items):
    """items: (signal, time, gain)."""
    y = np.zeros(N(sec))
    for x, t, g in items:
        place(y, x, t, g)
    return y


def fade(x, a=0.002, b=0.02):
    x = x.copy()
    n = x.shape[-1]
    i, o = min(N(a), n), min(N(b), n)
    x[..., :i] *= np.linspace(0, 1, i)
    x[..., n - o:] *= np.linspace(1, 0, o) ** 1.5
    return x


def trim(x, db=-56):
    """Cut the silent end."""
    p = np.abs(x) if x.ndim == 1 else np.abs(x).max(0)
    th = p.max() * 10 ** (db / 20)
    w = np.nonzero(p > th)[0]
    return x[..., : min(x.shape[-1], (w[-1] if len(w) else 0) + N(0.02))]


def kweight(x):
    x = np.atleast_2d(x)
    b = np.vstack([hp(c, 60) for c in x])
    return b + 0.58 * np.vstack([hp(c, 1500) for c in x])


def loud(x, win=0.1):
    """Loudest short window, in dB, roughly ear weighted."""
    k = (kweight(x) ** 2).mean(0)
    n = min(N(win), len(k))
    c = np.cumsum(np.concatenate([[0], k]))
    return 10 * np.log10(((c[n:] - c[:-n]) / n).max() + 1e-12)


def lufs(x):
    """Average loudness, close to LUFS."""
    k = (kweight(x) ** 2).mean(0)
    n = N(0.4)
    m = len(k) // n
    b = k[: m * n].reshape(m, n).mean(1) if m else np.array([k.mean()])
    b = b[b > b.max() * 0.01]
    return 10 * np.log10(b.mean() + 1e-12)


def presence(x):
    """Phone speakers play almost nothing under 400 Hz. Where a sound lives down there, add
    upper harmonics and lift the mids until it can be heard on one."""
    for _ in range(3):
        gap = loud(x) - loud(hp(x, 420))
        if gap < 8:
            break
        pk = np.abs(x).max() + 1e-9
        h = hp(np.tanh(x / pk * 5) * pk, 380)
        h = lp(h, 5000)
        want = 10 ** ((loud(x) - 7 - loud(h)) / 20)
        x = x * 0.92 + h * min(want, 1.0) * 0.8 + hp(x, 420) * (10 ** (min(gap - 7, 7) / 20) - 1)
    return x


def limit(x, ceil=0.89):
    """Look-ahead limiter: smooth gain so peaks never pass the ceiling."""
    from scipy.ndimage import minimum_filter1d, uniform_filter1d
    p = np.abs(x) if x.ndim == 1 else np.abs(x).max(0)
    g = np.minimum(1, ceil / np.maximum(p, 1e-9))
    w = N(0.004)
    g = uniform_filter1d(minimum_filter1d(g, 2 * w + 1, mode="wrap"), w, mode="wrap")
    return np.clip(x * g, -ceil, ceil)
