"""Seamless material textures for the building, drawn from scratch with numpy at true scale.
python textures.py <outdir> [webdir] [names...]
Colour: name.png / name.webp. Surface: name_n.png (normals, for Blender), and for the page name_n.avif/.webp with normal in red+green and roughness in blue (0.5 = the material's own roughness).
webdir/s holds half-size copies for phones."""
import sys, os, numpy as np
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageDraw, ImageFilter
N = 1024; OUT = sys.argv[1] if len(sys.argv) > 1 else "."; WEB = sys.argv[2] if len(sys.argv) > 2 else None
yy, xx = np.mgrid[0:N, 0:N].astype(np.float32); X = (xx + .5) / N; Y = (yy + .5) / N

def noise(seed, fx=1., fy=1., beta=2., lo=1, hi=1e9):
    """Periodic filtered noise, mean 0, deviation 1. fx, fy stretch it."""
    r = np.random.default_rng(seed); f = np.fft.fft2(r.standard_normal((N, N))); q = np.fft.fftfreq(N) * N; ky, kx = np.meshgrid(q, q, indexing="ij"); k = np.sqrt((kx * fx) ** 2 + (ky * fy) ** 2)
    v = np.real(np.fft.ifft2(f * np.where((k < lo) | (k > hi), 0, 1 / np.maximum(k, 1) ** (beta / 2 + .5)))); v -= v.mean(); return (v / (v.std() + 1e-9)).astype(np.float32)
def samp(a, x, y):
    """Read a tiling picture at any place; x, y in 0..1."""
    x = (x * N) % N; y = (y * N) % N; i, j = np.floor(x).astype(int), np.floor(y).astype(int); f, g = x - i, y - j; i %= N; j %= N; i2, j2 = (i + 1) % N, (j + 1) % N
    return (a[j, i] * (1 - f) + a[j, i2] * f) * (1 - g) + (a[j2, i] * (1 - f) + a[j2, i2] * f) * g
def cells(seed, n, jit=.9):
    """Distance to the nearest and second nearest point of a loose grid of n x n points, and that point's number."""
    r = np.random.default_rng(seed); P = r.random((n, n, 2)) * jit + (1 - jit) / 2; I = r.integers(0, 1 << 20, (n, n)); u, v = X * n, Y * n; cu, cv = u.astype(int), v.astype(int); d1 = np.full((N, N), 9.); d2 = d1.copy(); idn = np.zeros((N, N), int)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            a, b = cu + dx, cv + dy; p = P[b % n, a % n]; d = np.hypot(a + p[..., 0] - u, b + p[..., 1] - v); m = d < d1; d2 = np.where(m, d1, np.minimum(d2, d)); idn = np.where(m, I[b % n, a % n], idn); d1 = np.where(m, d, d1)
    return d1, d2, idn
hexc = lambda h: np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], float) / 255
def ramp(v, *cols):
    c = np.stack([hexc(x) for x in cols]); t = np.clip(v, 0, 1) * (len(cols) - 1); i = np.minimum(t.astype(int), len(cols) - 2); f = (t - i)[..., None]; return c[i] * (1 - f) + c[i + 1] * f
def rnd(ids, k=1): return np.modf(np.sin(ids * 12.9898 * k + 4.1 * k) * 43758.5453)[0] % 1
def blur(a, r): return sum(np.roll(a, (i, j), (0, 1)) for i in range(-r, r + 1) for j in range(-r, r + 1)) / (2 * r + 1) ** 2
def save(name, col, h=None, mm=1., size=1., rough=1.):
    """h: height 0..1 worth mm millimetres; size: metres across; rough: 1 = as set on the material."""
    im = Image.fromarray((np.clip(col, 0, 1) * 255 + .5).astype(np.uint8)); im.save(f"{OUT}/{name}.png", compress_level=1)
    h = np.zeros((N, N)) if h is None else h; k = mm / 1000 / (size / N) / 2; dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k; n = np.dstack([-dx, dy, np.ones((N, N))]); n /= np.linalg.norm(n, axis=2, keepdims=True); n = n * .5 + .5
    Image.fromarray((n * 255 + .5).astype(np.uint8)).save(f"{OUT}/{name}_n.png", compress_level=1)
    if not WEB: return
    s = n.copy(); s[..., 2] = np.clip(np.broadcast_to(rough, (N, N)) * .5, 0, 1); s = Image.fromarray((s * 255 + .5).astype(np.uint8)); os.makedirs(f"{WEB}/s", exist_ok=True)
    for d, px in ((WEB, N), (WEB + "/s", N // 2)):
        a, b = (im, s) if px == N else (im.resize((px, px), Image.LANCZOS), s.resize((px, px), Image.LANCZOS)); a.save(f"{d}/{name}.webp", quality=82, method=6); b.save(f"{d}/{name}_n.avif", quality=68, subsampling="4:4:4", speed=4); b.save(f"{d}/{name}_n.webp", quality=80, method=6)

# ---------- wood: rings of a real log, cut by a flat saw, with open pores along the grain
_w = {}
def wn(k, *a, **q):
    if k not in _w: _w[k] = noise(*a, **q)
    return _w[k]
def cut(u, v, r, ring=.0062, flat=1.):
    """u along the grain, v across, metres. Returns ring tone, pores, slow tone."""
    A, B, C, D = wn("a", 901, 1, .22, 3.6, 1, 60), wn("b", 902, 1, .05, 1.6, 4), wn("c", 903, 1.5, .006, .4, 110), wn("d", 904, 1, .16, 3.2, 1, 40); o = r.random(6); w = r.uniform(.7, 1.1)
    vv = v - r.uniform(-.05, .05) + .0045 * samp(A, u * .55 + o[0], v * .9 + o[1]) + .0005 * samp(B, u * .8 + o[1], v * 2 + o[2]); depth = r.uniform(.045, .10) * flat + .016 * np.sin(2 * np.pi * (u * r.uniform(.3, .5) + o[3])) + .004 * samp(D, u * .5 + o[4], v * .2 + o[5])
    d = np.sqrt(vv ** 2 * w + depth ** 2); t = d / (ring * .72) + .10 * samp(D, u + o[2], v + o[3]); dt = np.abs(np.gradient(t, axis=0)) / max(1e-6, abs(float(v[1, 0] - v[0, 0]))); open_ = np.clip(dt / 55, 0, 1) ** .8      # where the saw runs level with a ring the line spreads out and fades instead of closing into a blot
    s = np.modf(t + 100)[0]; tone = s ** 2.0 * (1 - np.clip((s - .86) / .14, 0, 1)); year = rnd(np.floor(t + 100) + o[0] * 99)
    p = samp(C, u * 1.0 + o[4], v * 1.0 + o[0]); fib = samp(wn("g", 906, 1.5, .012, .7, 60), u * .9 + o[2], v * 1.1 + o[5]); return tone * (.45 + .5 * year) * (.18 + .82 * open_) + .07 * fib, np.clip((p - 1.25) * .8, 0, 1), samp(D, u * .7 + o[1], v + o[4])
def veneer(name, cols, seed, leaves, size, pore=.24, jitter=.05):
    r = np.random.default_rng(seed); col = np.zeros((N, N, 3)); H = np.zeros((N, N)); R = np.ones((N, N)); L = N / leaves
    for i in range(leaves):
        a, b = round(i * L), round((i + 1) * L); u = X[a:b] * size; v = (Y[a:b] - (a + b) / 2 / N) * size; t, p, s = cut(u, v, r); f = samp(wn("f", 905, 1.5, .03, .4, 90), X[a:b], Y[a:b])
        # fade the ends into each other so the picture repeats along the grain
        t2, p2, s2 = cut(u - size, v, np.random.default_rng(seed * 7 + i)); k = np.clip((X[a:b] - .82) / .18, 0, 1); k = k * k * (3 - 2 * k); t, p, s = t * (1 - k) + t2 * k, p * (1 - k) + p2 * k, s * (1 - k) + s2 * k; t1, p1, s1 = cut(u, v, np.random.default_rng(seed * 7 + i)); k = np.clip((.10 - X[a:b]) / .10, 0, 1); k = k * k * (3 - 2 * k); t, p, s = t * (1 - k) + t1 * k, p * (1 - k) + p1 * k, s * (1 - k) + s1 * k
        c = ramp(.62 - .42 * t + .07 * s + .03 * f, *cols) * (1 + r.uniform(-jitter, jitter)) * (1 - pore * p[..., None]); col[a:b] = c; H[a:b] = 1 - .7 * p - .15 * t; R[a:b] = 1 + .22 * p + .08 * t
    save(name, col, H, .12, size, R)
def planks(name, cols, rows, seed, size, gap=.0012, jitter=.10, split=(.35, .65), ring=.0055, groove=0, pore=.3, bevel=.0012):
    r = np.random.default_rng(seed); col = np.zeros((N, N, 3)); H = np.zeros((N, N)); R = np.ones((N, N)); L = N / rows; px = size / N
    for i in range(rows):
        a, b = round(i * L), round((i + 1) * L); off = r.random(); cutp = r.uniform(*split); e = (Y[a:b] * N - a) * px; ed = np.minimum(e, (b - a) * px - e)
        for j, (s0, s1) in enumerate(((0, cutp), (cutp, 1))):
            q = (X[a:b] - off) % 1; m = (q >= s0) & (q < s1); t, p, s = cut((q - s0) * size, (Y[a:b] - (a + b) / 2 / N) * size, r, ring, 1.1); f = samp(wn("f", 905, 1.5, .03, .4, 90), X[a:b] + r.random(), Y[a:b] + r.random())
            c = ramp(.62 - .40 * t + .08 * s + .03 * f, *cols) * (1 + r.uniform(-jitter, jitter)) * (1 - pore * p[..., None]) * (1 + r.uniform(-.02, .02, 3)); en = np.minimum((q - s0) * size, (s1 - q) * size); dd = np.minimum(ed, en); h = np.clip((dd - gap / 2) / bevel, 0, 1)
            if groove: g = np.abs(np.modf(e / groove)[0] - .5) * groove; h = np.minimum(h, np.clip(g / .0012, .45, 1))
            col[a:b][m] = (c * (.30 + .70 * np.clip(h * 1.5, 0, 1) ** .7)[..., None])[m]; H[a:b][m] = (h - .08 * p)[m]; R[a:b][m] = (1 + .2 * p + .1 * t + r.uniform(-.08, .08))[m]
    save(name, col, H, .9 if groove else .5, size, R)

# ---------- stone and tile
def veins(seed, scale=1.):
    w1, w2 = noise(seed, beta=3, lo=1, hi=8), noise(seed + 1, beta=3, lo=1, hi=8); a = noise(seed + 2, beta=2.6, lo=1, hi=40); b = noise(seed + 3, beta=2.2, lo=4, hi=120); va = samp(a, X + w1 * .035, Y + w2 * .035); vb = samp(b, X + w2 * .02, Y + w1 * .02); m = np.clip(noise(seed + 4, beta=3, lo=1, hi=6) * .5 + .5, 0, 1)
    return np.exp(-np.abs(va) * 26 / scale) * m, np.exp(-np.abs(vb) * 20) * (1 - m * .5) * .5, noise(seed + 5, beta=2.8, lo=1, hi=30)
def tiled(name, nx, ny, size, seed, cols, vein, joint, gap=.002, var=.018, polish=.12, bump=.4, vk=1.):
    r = np.random.default_rng(seed); A, B, C = veins(seed); f = noise(seed + 9, beta=.8, lo=60); col = np.zeros((N, N, 3)); H = np.ones((N, N)); R = np.ones((N, N)); px = size / N
    for i in range(ny):
        for j in range(nx):
            a, b, c, d = round(i * N / ny), round((i + 1) * N / ny), round(j * N / nx), round((j + 1) * N / nx); o = r.random(2); sx, sy = r.choice((-1, 1), 2); x, y = X[a:b, c:d] * sx + o[0], Y[a:b, c:d] * sy + o[1]; va, vb, cl = samp(A, x, y), samp(B, x, y), samp(C, x, y)
            t = ramp(.5 + .16 * cl + .03 * samp(f, x, y), *cols) * (1 + r.uniform(-var, var)); k = np.clip((va * .75 + vb * .4) * vk, 0, 1)[..., None]; t = t * (1 - k) + hexc(vein) * k; e = np.minimum(np.minimum(xx[a:b, c:d] - c, d - 1 - xx[a:b, c:d]), np.minimum(yy[a:b, c:d] - a, b - 1 - yy[a:b, c:d])) * px + px / 2; g = np.clip((e - gap / 2) / px + .5, 0, 1)
            col[a:b, c:d] = t * g[..., None] + hexc(joint) * (1 - g[..., None]); H[a:b, c:d] = np.clip((e - gap / 2) / .0012, 0, 1) + r.uniform(-.03, .03); R[a:b, c:d] = (1 + polish * cl * .6 + .15 * k[..., 0]) * g + 2.2 * (1 - g)
    save(name, col, H, bump, size, R)
def marble(): A, B, C = veins(311, 1.3); k = np.clip(A * .8 + B * .35, 0, 1)[..., None]; c = ramp(.55 + .15 * C, "#d9d5cd", "#e9e6df", "#f4f2ed"); save("marble", c * (1 - k) + hexc("#a39a8c") * k, None, 0, 1.6, 1 + .1 * C)
def granite():
    d, _, i = cells(91, 150); d3, _, i3 = cells(92, 64); f = noise(93, beta=.4, lo=60); q = rnd(i); c = ramp(.35 + .1 * f, "#141312", "#262422", "#3b3835"); m = (q > .80)[..., None] * np.clip(1.25 - d * 1.9, 0, 1)[..., None]; c = c * (1 - m) + ramp(rnd(i, 2), "#57524c", "#8d867b", "#b9b1a4") * m; m = (rnd(i3) > .93)[..., None] * np.clip(1.2 - d3 * 2.2, 0, 1)[..., None]; c = c * (1 - m) + hexc("#77695a") * m
    save("granite", c, noise(94, beta=.4, lo=80) * .1, .05, .6, 1 + .35 * (q > .8))
def flamed():
    d, d2, i = cells(191, 170); d3, _, i3 = cells(192, 80); f = noise(193, beta=1.0, lo=20); c = ramp(.5 + .16 * f + (rnd(i) - .5) * .26, "#857f77", "#9a938a", "#aaa399", "#b8b2a8"); m = (rnd(i3) > .82)[..., None] * np.clip(1.3 - d3 * 2, 0, 1)[..., None]; c = c * (1 - m * .5) + hexc("#4a453f") * m * .5
    save("flamed", c / c.mean() * .72, .5 + .22 * f + .25 * rnd(i), .8, .9, 1 + .08 * f)
def terrazzo():
    c = ramp(.5 + .1 * noise(201, beta=2.4), "#d8d2c6", "#e4dfd4", "#ece8df"); H = np.ones((N, N))
    for n, s, k in ((16, 211, .34), (34, 212, .42), (80, 213, .5)): d, d2, i = cells(s, n); m = np.clip((np.minimum(k * (.55 + .45 * rnd(i, 3)), .5) - d + .03 * noise(s + 40, beta=1.5, lo=20)) * n * .9, 0, 1) * (d2 - d > .06) * (rnd(i, 5) > .25); m = m[..., None]; c = c * (1 - m) + ramp(rnd(i), "#7d736a", "#b7a48c", "#c9bfae", "#f3efe6", "#9a8f83") * m
    save("terrazzo", c, None, 0, 1., 1 + .06 * noise(205, beta=2))

# ---------- render, concrete, paint
def stucco():
    g = noise(11, beta=-.2, lo=110); m = noise(12, beta=1.2, lo=24, hi=200); s = noise(13, beta=2.6, lo=1, hi=20); t = noise(14, 1, 3, 1.6, 8, 90); h = .5 + .14 * g + .12 * m + .05 * t; save("stucco", ramp(.5 + .10 * s + .06 * m + .07 * g, "#c9c3b9", "#ddd8cf", "#e9e5dd"), h, 1.5, 2., 1 + .05 * m)
def concrete():
    s = noise(21, beta=2.8, lo=1, hi=24); m = noise(22, beta=1.6, lo=10, hi=160); d, _, i = cells(23, 60); p = np.clip((.10 + .16 * rnd(i) - d) * 9, 0, 1) * (rnd(i, 3) > .72); c = ramp(.5 + .16 * s + .07 * m, "#a9a49b", "#bdb8ae", "#cfcac0") * (1 - .38 * p[..., None]); save("concrete", c, .6 + .08 * m - .6 * p, 1.1, 1.8, 1 + .08 * s + .1 * p)
def paint(): f = noise(31, beta=.6, lo=70, hi=330); s = noise(32, beta=2.8, lo=1, hi=8); save("paint", ramp(.6 + .1 * s, "#f2f2f2", "#f8f8f8", "#ffffff"), .5 + .18 * f, .16, 1., 1 + .04 * f)
def clay():
    """Fired clay cladding: a fine horizontal comb, small colour shifts from firing."""
    s = noise(41, beta=2.6, lo=1, hi=24); c = noise(42, .06, 1, .8, 90, 420); g = noise(43, beta=.2, lo=130); save("clay", ramp(.5 + .13 * s + .05 * c + .06 * g, "#cfcac6", "#e2dedb", "#f1eeec"), .5 + .16 * c + .08 * g, .5, 1.6, 1 + .05 * s)
def asphalt():
    d, d2, i = cells(51, 190); f = noise(52, beta=2.6, lo=1, hi=12); m = noise(53, beta=.6, lo=40); q = rnd(i); c = ramp(np.clip(.30 + .55 * (q - .5) * (d < .42) + .015 * f + .05 * m, 0, 1), "#2b2a29", "#454341", "#66635f", "#938e87"); save("asphalt", c, np.clip(.75 - d, 0, 1) * (.5 + .5 * q), 3.2, 1.6, 1 + .06 * f)
def pavers():
    """Concrete blocks in running bond, 200 x 100 mm, with sanded joints."""
    size = 1.6; nx, ny = 8, 16; r = np.random.default_rng(61); row = (Y * ny).astype(int); u = X * nx + (row % 2) * .5; cx = np.floor(u).astype(int) % nx; e = np.minimum(np.minimum(np.modf(u)[0], 1 - np.modf(u)[0]) * size / nx, np.minimum(np.modf(Y * ny)[0], 1 - np.modf(Y * ny)[0]) * size / ny); T = r.random((ny, nx)); K = r.random((ny, nx)); t = T[row, cx]; f = noise(62, beta=.4, lo=60); m = noise(63, beta=2, lo=4, hi=60); h = np.clip((e - .0018) / .005, 0, 1) ** .6
    c = ramp(.2 + .6 * t + .08 * m, "#8b847a", "#a29a8e", "#b8afa2", "#958b7e") * (1 + .07 * f)[..., None]; g = np.clip((e - .0012) / .0022, 0, 1)[..., None]; save("pavers", c * g + hexc("#6b6358") * .8 * (1 - g), h + .05 * f + .06 * K[row, cx], 3., size, 1 + .05 * m)
def grass():
    c = np.zeros((N, N, 3)); H = np.zeros((N, N)); r = np.random.default_rng(71); im = Image.new("RGB", (N * 2, N * 2), (38, 46, 20)); hm = Image.new("L", (N * 2, N * 2), 0); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hm); tone = noise(72, beta=2.4, lo=1, hi=12); n = 60000
    for k in range(n):
        x, y = r.random(2) * 2 * N; a = r.uniform(0, 6.28); L = r.uniform(14, 40); z = k / n; t = tone[int(y / 2) % N, int(x / 2) % N] * .10 + r.normal(0, .12); b = np.array((86, 112, 46)) * (.42 + .62 * z) * (1 + t) + np.array((26, 12, -6)) * max(0, r.normal(0, .5)); col = tuple(int(min(255, max(0, v))) for v in b); x2, y2 = x + math_cos(a) * L, y + math_sin(a) * L
        for ox in (-2 * N, 0, 2 * N):
            for oy in (-2 * N, 0, 2 * N):
                if -50 < x + ox < 2 * N + 50 and -50 < y + oy < 2 * N + 50: d.line((x + ox, y + oy, x2 + ox, y2 + oy), fill=col, width=3); dh.line((x + ox, y + oy, x2 + ox, y2 + oy), fill=int(40 + 215 * z), width=3)
    save("grass", np.asarray(im.resize((N, N), Image.LANCZOS)) / 255., np.asarray(hm.resize((N, N), Image.LANCZOS)) / 255., 6, 1.6, 1)
math_cos, math_sin = np.cos, np.sin

# ---------- cloth: over and under threads
def weave(name, n, size, seed, cols, fuzz=.3, slub=.25, mm=.7, twill=0):
    u, v = X * n, Y * n; cu, cv = np.floor(u).astype(int), np.floor(v).astype(int); fu, fv = u - cu - .5, v - cv - .5; over = ((cu + cv) % 2 == 0) if not twill else ((cu + cv) % 4 < 2); r = np.random.default_rng(seed); wu, wv = r.normal(0, 1, n), r.normal(0, 1, n); s1, s2 = noise(seed + 1, 1, .05, 1.2, 6), noise(seed + 2, .05, 1, 1.2, 6)
    a = np.sqrt(np.clip(1 - (2 * fv) ** 2, 0, 1)) * (.62 + .38 * np.cos(fu * np.pi)); b = np.sqrt(np.clip(1 - (2 * fu) ** 2, 0, 1)) * (.62 + .38 * np.cos(fv * np.pi)); h = np.where(over, a, b); tone = np.where(over, wv[cv % n] * .5 + s1 * .6, wu[cu % n] * .5 + s2 * .6); f = noise(seed + 3, beta=.3, lo=120); big = noise(seed + 4, beta=2.6, lo=1, hi=10)
    save(name, ramp(.16 + .52 * h + slub * .28 * tone + fuzz * .16 * f + .04 * big, *cols), h * .85 + .1 * f, mm, size, 1 + .03 * big)
def rug():
    n = 120; f = noise(83, beta=.5, lo=50); u, v = X * n, Y * n; cu, cv = np.floor(u), np.floor(v); dx, dy = u - cu - .5, v - cv - .5; k = cu * 7 + cv * 131; h = np.clip(1 - np.hypot(dx + (rnd(k) - .5) * .3, dy + (rnd(k, 2) - .5) * .3) * 1.7, 0, 1) ** .6; q = .5 + .5 * np.sign(np.sin((cu / n * 6) * np.pi * 2) * np.sin((cv / n * 6) * np.pi * 2)); c = ramp(.10 + .55 * h + .10 * (rnd(k, 3) - .5) + .07 * f + .05 * q, "#6f6454", "#a89a85", "#cbbfab", "#e2d8c7"); save("rug", c, h * (.85 + .15 * q), 3., .9, 1)

# ---------- leaves on a clear ground, for foliage cards
def sprig(name, seed, kind, cols):
    S = 4; r = np.random.default_rng(seed); W = N * 2; im = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    def leaf(cx, cy, ang, L, w, tone):
        P = []; t = np.linspace(0, 1, 13); prof = np.sin(np.pi * t ** .8) ** .9 * w; bend = r.uniform(-.25, .25) * L; ax = np.array((np.cos(ang), np.sin(ang))); ay = np.array((-ax[1], ax[0])); mid = [np.array((cx, cy)) + ax * L * q + ay * bend * q * q for q in t]; A = [m + ay * p for m, p in zip(mid, prof)]; B = [m - ay * p for m, p in zip(mid, prof)]; d = ImageDraw.Draw(im); c = hexc(cols[0]) * (1 - tone) + hexc(cols[1]) * tone; f = lambda k: tuple(int(min(255, max(0, v * 255 * k))) for v in c) + (255,)
        d.polygon([tuple(p) for p in A + mid[::-1]], fill=f(1.12)); d.polygon([tuple(p) for p in B + mid[::-1]], fill=f(.86)); d.line([tuple(p) for p in mid], fill=f(1.35), width=max(2, int(w * .10)))
        for q in range(2, 11, 2): d.line([tuple(mid[q]), tuple(mid[min(12, q + 2)] * .25 + A[min(12, q + 1)] * .75)], fill=f(1.22), width=2); d.line([tuple(mid[q]), tuple(mid[min(12, q + 2)] * .25 + B[min(12, q + 1)] * .75)], fill=f(.97), width=2)
    d = ImageDraw.Draw(im); br = tuple(int(v * 255) for v in hexc("#5a4a37")) + (255,)
    twigs = 7 if kind == "tree" else 9
    for k in range(twigs):
        a = -np.pi / 2 + (k - (twigs - 1) / 2) * (1.9 / twigs) + r.normal(0, .08); L = W * r.uniform(.34, .47); x0, y0 = W / 2 + r.normal(0, W * .02), W * .93; bend = r.uniform(-.25, .25); pts = [(x0 + np.cos(a + bend * q) * L * 1.75 * q, y0 + np.sin(a + bend * q) * L * 1.75 * q) for q in np.linspace(0, 1, 16)]; d.line(pts, fill=br, width=7)
        for q in range(3, 16):
            for sd in (-1, 1): p = pts[q]; an = a + bend * q / 15 + sd * r.uniform(.5, 1.05); ll = W * r.uniform(.075, .12) * (1.05 - .3 * q / 15); leaf(p[0], p[1], an, ll, ll * r.uniform(.20, .27), np.clip(r.normal(.5, .28), 0, 1))
    if kind == "bloom":
        for _ in range(34):
            x, y = r.uniform(.14, .86) * W, r.uniform(.08, .62) * W; R = W * r.uniform(.016, .026); c = [(236, 150, 180), (248, 214, 226), (222, 110, 150)][r.integers(3)]
            for p in range(5): q = p * 1.2566 + r.random(); d.ellipse((x + np.cos(q) * R - R * .8, y + np.sin(q) * R - R * .8, x + np.cos(q) * R + R * .8, y + np.sin(q) * R + R * .8), fill=c + (255,))
            d.ellipse((x - R * .4, y - R * .4, x + R * .4, y + R * .4), fill=(240, 200, 90, 255))
    a = np.asarray(im.resize((512, 512), Image.LANCZOS)).astype(float); al = a[..., 3:] / 255; rgb = a[..., :3]; m = al[..., 0] > .5; rgb = np.where(al > .02, rgb, rgb[m].mean(0)); q = Image.fromarray(np.dstack([rgb, al * 255]).clip(0, 255).astype(np.uint8)); q.save(f"{OUT}/{name}.png")
    if WEB: q.save(f"{WEB}/{name}.webp", quality=84, method=6, exact=True); q.resize((256, 256), Image.LANCZOS).save(f"{WEB}/s/{name}.webp", quality=84, method=6, exact=True)

def art(name, seed, ground, cols):
    """An abstract print: cut-paper shapes with a dry-brushed edge on cotton paper."""
    r = np.random.default_rng(seed); W = N * 2; im = Image.new("RGB", (W, W), tuple(int(v * 255) for v in hexc(ground))); d = ImageDraw.Draw(im); t = np.linspace(0, 2 * np.pi, 160, endpoint=False)
    for i, (c, x, y, a, b, k) in enumerate(cols):
        R = 1 + sum(q * np.cos(m * t + r.uniform(0, 6)) for m, q in ((2, k), (3, k * .6), (5, k * .25))); d.polygon([(W * (x + a * u * np.cos(v)), W * (y + b * u * np.sin(v))) for u, v in zip(R, t)], fill=tuple(int(v * 255) for v in hexc(c)))
    for i in range(3): q = r.uniform(.2, .8); d.line([(W * (q + .05 * np.sin(z * 3 + i)), W * z) for z in np.linspace(.12, .88, 60)], fill=(58, 48, 40), width=7)
    c = np.asarray(im.resize((N, N), Image.LANCZOS)) / 255.; f = noise(seed, beta=.6, lo=30); g = noise(seed + 1, .1, 1, .8, 20); save(name, c * (1 + .025 * f + .03 * g)[..., None], .5 + .2 * f, .15, .8, 1)
OAK = ("#6f4f30", "#9b7650", "#bb966c", "#d0ae85"); WAL = ("#2b1b11", "#4c3220", "#6b4a31", "#8a6545"); TEAK = ("#3f2616", "#6a432a", "#8d5f3e", "#a97b55")
JOBS = {"stucco": stucco, "concrete": concrete, "paint": paint, "clay": clay, "asphalt": asphalt, "pavers": pavers, "grass": grass, "granite": granite, "flamed": flamed, "terrazzo": terrazzo, "marble": marble, "rug": rug,
        "oak": (veneer, "oak", OAK, 141, 6, 1.2), "walnut": (veneer, "walnut", WAL, 151, 6, 1.2, .3), "teakpanel": (planks, "teakpanel", TEAK, 14, 161, 1.4, .004, .09, (.4, .6), .005, 0, .3, .002),
        "floorwood": (planks, "floorwood", ("#7a5a3b", "#a07c56", "#bb9870", "#cfb189"), 12, 101, 1.8, .0008, .055, (.38, .62), .0058, 0, .22, .0012), "deck": (planks, "deck", TEAK, 10, 111, 1.4, .006, .09, (.35, .65), .005, .018, .3, .002),
        "vitrified": (tiled, "vitrified", 2, 4, 2.4, 121, ("#d3c9b9", "#dfd7c9", "#e8e2d6"), "#b9a88e", "#b7ad9d"), "bathtile": (tiled, "bathtile", 2, 4, 1.2, 131, ("#bdb3a4", "#c9c0b2", "#d4ccbf"), "#a5998a", "#aaa092", .002, .014, .12, .5, .45),
        "bathfloor": (tiled, "bathfloor", 4, 4, 1.2, 135, ("#8f867a", "#9b9286", "#a79e92"), "#7b7267", "#7f766a", .003, .03, .12, .7, .35), "splash": (tiled, "splash", 5, 15, 1., 138, ("#e2ddd3", "#ebe7de", "#f2efe8"), "#d9d2c5", "#c6beb1", .002, .02, .1, .9, .1),
        "fabric": (weave, "fabric", 110, .30, 171, ("#8f8a82", "#cbc6bd", "#ece8e1", "#ffffff"), .5, .45, .8), "linen": (weave, "linen", 200, .34, 175, ("#b4afa7", "#dcd8d0", "#f3f0ea", "#ffffff"), .3, .55, .35),
        "art": (art, "art", 401, "#ece5d8", (("#b9704d", .36, .40, .24, .26, .10), ("#d9b48a", .62, .62, .26, .20, .14), ("#46505a", .66, .32, .10, .12, .08), ("#8a8f74", .30, .74, .15, .10, .12))),
        "art2": (art, "art2", 402, "#e6e0d3", (("#5c6a60", .44, .36, .27, .20, .12), ("#c7a27c", .56, .66, .24, .22, .10), ("#2f3634", .70, .40, .08, .15, .06), ("#a65f43", .32, .68, .10, .10, .10))),
        "sprig": (sprig, "sprig", 301, "tree", ("#33491f", "#6d8a3b")), "sprig2": (sprig, "sprig2", 302, "bloom", ("#3c5526", "#7d9a48"))}
def run(n): j = JOBS[n]; (j() if callable(j) else j[0](*j[1:])); return n
if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True); want = sys.argv[3:] or list(JOBS)
    with ProcessPoolExecutor(3) as ex:
        for n in ex.map(run, want): print(n, flush=True)
