"""blender -b --factory-startup -P walkmaps.py -- <dir with .npy light maps> [names...]   Clean the noise, fill gaps between pieces, save 8-bit light maps.
Stored value v relates to light L by L = RANGE * v^4, which keeps dim rooms smooth, after a soft shoulder that keeps window edges from burning out."""
import sys, os, glob, bpy, numpy as np
a = sys.argv[sys.argv.index("--") + 1:]; D, want = a[0], a[1:]; RANGE = 4.; CACHE = {}
def fill(px, n=14):
    """Grow each piece outwards so filtering never pulls in the empty background."""
    m = px.max(2) > 0
    for _ in range(n):
        if m.all(): break
        s = np.zeros_like(px); c = np.zeros(m.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)): r = np.roll(px, (dy, dx), (0, 1)); k = np.roll(m, (dy, dx), (0, 1)); s += r * k[..., None]; c += k
        g = (~m) & (c > 0); px[g] = s[g] / c[g][:, None]; m |= g
    return px
def denoise(px):
    h, w, _ = px.shape; sc = bpy.context.scene; im = bpy.data.images.new("i", w, h, float_buffer=True); im.colorspace_settings.name = "Non-Color"; im.pixels.foreach_set(np.dstack([px, np.ones((h, w), np.float32)]).ravel()); im.update()
    exr = f"{D}/_in{os.getpid()}.exr"; im.filepath_raw = exr; im.file_format = "OPEN_EXR"; im.save(); bpy.data.images.remove(im); im = bpy.data.images.load(exr); im.colorspace_settings.name = "Non-Color"
    g = bpy.data.node_groups.new("c", "CompositorNodeTree"); g.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor"); n1 = g.nodes.new("CompositorNodeImage"); n1.image = im; dn = g.nodes.new("CompositorNodeDenoise"); o = g.nodes.new("NodeGroupOutput"); g.links.new(n1.outputs[0], dn.inputs[0]); g.links.new(dn.outputs[0], o.inputs[0])
    sc.compositing_node_group = g; sc.render.use_compositing = True; sc.render.engine = "BLENDER_WORKBENCH"; sc.render.resolution_x, sc.render.resolution_y = w, h; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = "Raw"; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "32"; sc.render.filepath = f"{D}/_out{os.getpid()}.exr"
    if not sc.camera: c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c
    bpy.ops.render.render(write_still=True); r = bpy.data.images.load(f"{D}/_out{os.getpid()}.exr"); r.colorspace_settings.name = "Non-Color"; out = np.empty(w * h * 4, np.float32); r.pixels.foreach_get(out); bpy.data.images.remove(r); bpy.data.images.remove(im); bpy.data.node_groups.remove(g); return out.reshape(h, w, 4)[..., :3]
def smooth(px, m, n=36, k=.16):
    """Even out leftover speckle inside each piece. Real shadow edges differ by more than k (log light) and stay."""
    v = np.log(np.maximum(px, 1e-4)).astype(np.float32); W = []
    for ax, d in ((0, 1), (0, -1), (1, 0), (1, -1)): W.append((ax, d, (m & np.roll(m, d, ax))[..., None]))
    for i in range(n):
        g = np.zeros_like(v); K = k * 3 if i < 6 else k      # the first few rounds also catch single stray dots
        for ax, d, w in W: t = np.roll(v, d, ax) - v; e = np.abs(t).mean(2, keepdims=True) / K; g += np.where(w, t * np.exp(-e * e), 0)
        v += .22 * g
    return np.exp(v)
def flood(px):
    """Colour the empty background from the nearest pieces, so there are no hard edges for the image format to smear."""
    m = (px.max(2) > 0).astype(np.float32); L = [(px * m[..., None], m)]
    while L[-1][1].shape[0] > 1 and L[-1][1].shape[0] % 2 == 0: c, w = L[-1]; f = lambda a: a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]; L.append((f(c), f(w)))
    up = L[-1][0] / np.maximum(L[-1][1], 1e-6)[..., None]; up = np.where(L[-1][1][..., None] > 0, up, up.mean((0, 1)))
    for c, w in L[-2::-1]: up = np.repeat(np.repeat(up, 2, 0), 2, 1); k = np.minimum(w, 1)[..., None]; up = np.where(w[..., None] > 0, c / np.maximum(w, 1e-6)[..., None], up)
    return up
def glb(path, node, mat=None):
    """Positions, second UVs and triangles of one mesh in a GLB (mat: only this material)."""
    import json, struct
    b = open(path, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); bb = b[28 + n:]; P, U, T, k = [], [], [], 0; typ = {5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5126: np.float32}
    def acc(i): c = j["accessors"][i]; v = j["bufferViews"][c["bufferView"]]; w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[c["type"]]; return np.frombuffer(bb, typ[c["componentType"]], c["count"] * w, v.get("byteOffset", 0) + c.get("byteOffset", 0)).reshape(-1, w)
    for m in j["meshes"]:
        if not m["name"].startswith(node): continue
        for q in m["primitives"]:
            if mat and j["materials"][q["material"]]["name"].split("@")[0] != mat: continue
            p_ = acc(q["attributes"]["POSITION"]); P.append(p_); U.append(acc(q["attributes"]["TEXCOORD_1"])); T.append(acc(q["indices"]).reshape(-1, 3).astype(np.int64) + k); k += len(p_)
    return (np.concatenate(P), np.concatenate(U), np.concatenate(T)) if P else (np.zeros((0, 3)), np.zeros((0, 2)), np.zeros((0, 3), np.int64))
def soften(a, w, ax, sg):
    """Gaussian blur along one axis of the pixels that count."""
    n = max(1, int(sg * 2.5)); k = np.exp(-.5 * (np.arange(-n, n + 1) / sg) ** 2); pad = [(0, 0)] * a.ndim; pad[ax] = (n, n); A = np.pad(a * w[..., None], pad); W = np.pad(w, pad[:2]); L = a.shape[ax]; f = lambda x, i: x[i:i + L] if ax == 0 else x[:, i:i + L]
    s = sum(k[i] * f(A, i) for i in range(2 * n + 1)); c = sum(k[i] * f(W, i) for i in range(2 * n + 1)); return s / np.maximum(c, 1e-6)[..., None], c
def drapes(q, m, path):
    """Curtains: folds run straight down, so light is averaged along the drop, and thin cloth lets some of it through, which softens the folds."""
    P, U, T = glb(path, "furn", "curtain"); res = m.shape[0]
    if not len(T): return q
    _, at = np.unique(np.round(U * 65536).astype(np.int64), axis=0, return_inverse=True); at = at.reshape(-1); par = np.arange(at.max() + 1)
    def root(i):
        while par[i] != i: par[i] = par[par[i]]; i = par[i]
        return i
    for a, b, c in at[T]: ra = root(a); par[root(b)] = ra; par[root(c)] = root(ra)
    R = np.array([root(i) for i in at]); n = 0
    for c in np.unique(R[T[:, 0]]):
        k = R == c; u = U[k]; x0, y0 = np.floor(u.min(0) * res).astype(int); x1, y1 = np.ceil(u.max(0) * res).astype(int); h = P[k][:, 1]; drop = h.max() - h.min()
        if drop < 1: continue
        tall = abs(np.corrcoef(h, u[:, 1])[0, 1]) > abs(np.corrcoef(h, u[:, 0])[0, 1]); ax = 0 if tall else 1; px = ((y1 - y0) if tall else (x1 - x0)) / drop; box = np.s_[res - y1:res - y0, x0:x1]; a = np.log(np.maximum(q[box], 1e-4)); w = (m[box] & (q[box].max(2) > 3e-4)).astype(np.float32); e = np.ones(a.shape[1 - ax], np.float32); e[:2] = e[-2:] = .02; w = w * (e[None, :] if ax == 0 else e[:, None])
        a, c1 = soften(a, w, ax, max(1.5, .30 * px)); w = np.minimum(c1, 1); a, _ = soften(a, w, 1 - ax, 1.3); b, _ = soften(a, w, 1 - ax, 14); q[box] = np.exp(b + (a - b) * .62); n += 1
    print("drapes evened out", n); return q
def seams(path, node, res):
    """Pairs of pixels that touch on the model but lie apart in the light map."""
    P, U, T = glb(path, node); N = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12; C = U[T].mean(1); W = np.unique(np.round(P * 5000).astype(np.int64), axis=0, return_inverse=True)[1].reshape(-1); E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); F = np.tile(np.arange(len(T)), 3); w = W[E]; sw = w[:, 0] > w[:, 1]; E[sw] = E[sw][:, ::-1]; w = np.sort(w, 1); key = w[:, 0] * (W.max() + 1) + w[:, 1]; o = np.argsort(key, kind="stable"); ks = key[o]; same = (ks[1:] == ks[:-1]) & (w[o[1:], 0] != w[o[1:], 1]); A, B = o[:-1][same], o[1:][same]
    ua, ub = U[E[A]] * res, U[E[B]] * res; smooth_ = (N[F[A]] * N[F[B]]).sum(1) > (.5 if node == "furn" else .985); apart = np.abs(ua - ub).max((1, 2)) > .6; k = smooth_ & apart; A, B, ua, ub = A[k], B[k], ua[k], ub[k]; ca, cb = C[F[A]] * res, C[F[B]] * res
    n = np.clip(np.ceil(np.maximum(np.linalg.norm(ua[:, 1] - ua[:, 0], axis=1), np.linalg.norm(ub[:, 1] - ub[:, 0], axis=1))), 1, 400).astype(int); r = np.repeat(np.arange(len(n)), n); t = (np.concatenate([np.arange(q) for q in n]) + .5) / n[r] if len(n) else np.zeros(0)
    def px(u, c): p = u[r, 0] * (1 - t[:, None]) + u[r, 1] * t[:, None]; d = c[r] - p; L = np.linalg.norm(d, axis=1, keepdims=True); p = p + d / np.maximum(L, 1e-6) * np.minimum(.8, L); return np.clip(p[:, 0].astype(int), 0, res - 1), np.clip(res - 1 - p[:, 1].astype(int), 0, res - 1)
    return px(ua, ca), px(ub, cb)
def heal(q, m, S, edge=1, rounds=3, reach=22):
    """Bring both sides of every seam to the same light and let the change fade inwards."""
    v = np.log(np.maximum(q, 1e-5)).astype(np.float32); nb = [(ax, d) for ax in (0, 1) for d in (1, -1)]
    inner = m.copy()                                                          # pixels near a cut hold some of the darkness beyond it: take their light from further inside
    for _ in range(edge):
        k = inner.copy()
        for ax, d in nb: k &= np.roll(inner, d, ax)
        inner = k
    known = inner
    for _ in range(edge + 1):
        s = np.zeros_like(v); c = np.zeros(m.shape, np.float32)
        for ax, d in nb: k = np.roll(known, d, ax); s += np.roll(v, d, ax) * k[..., None]; c += k
        new = m & ~known & (c > 0); v[new] = s[new] / c[new][:, None]; known = known | new
    (ax_, ay_), (bx_, by_) = S; ok = m[ay_, ax_] & m[by_, bx_]; A, B = (ay_ * m.shape[1] + ax_)[ok], (by_ * m.shape[1] + bx_)[ok]; V = v.reshape(-1, 3)
    near = np.abs(V[A] - V[B]).max(1) < 1.1; A, B = A[near], B[near]             # a big step is a real shadow edge, leave it
    fix = np.zeros(m.size, bool); fix[A] = fix[B] = True; act = fix.reshape(m.shape).copy()
    for i in range(reach):                                                     # only pixels a change can reach
        for ax, d in nb: act |= np.roll(act, d, ax)
        if i % 4 == 3 or i == reach - 1: act &= m
    P = np.flatnonzero(act); at = np.full(m.size, len(P), np.int32); at[P] = np.arange(len(P)); G = np.arange(m.size, dtype=np.int32).reshape(m.shape); N = [at[np.roll(G, d, ax).reshape(-1)[P]] for ax, d in nb]; del G      # row len(P) stays zero: no neighbour
    cnt = np.maximum(sum((n < len(P)).astype(np.float32) for n in N), 1)[:, None]; fx = fix[P]; idx = np.concatenate([at[A], at[B]]); num = np.maximum(np.bincount(idx, minlength=len(P)), 1).astype(np.float32)[:, None]; u = V[P]
    for _ in range(rounds):
        ua, ub = u[at[A]], u[at[B]]; mid = (ua + ub) / 2; df = np.concatenate([mid - ua, mid - ub]); cor = np.zeros((len(P) + 1, 3), np.float32); cor[:-1] = np.stack([np.bincount(idx, df[:, k], len(P)) for k in range(3)], 1) / num; x = cor.copy()
        for _ in range(reach): g = x[N[0]]; g += x[N[1]]; g += x[N[2]]; g += x[N[3]]; g *= .97 / cnt; g[fx] = cor[:-1][fx]; x[:-1] = g
        u += x[:-1]
    V[P] = u; return np.exp(v)
def clean(f, m, **kw):
    """Denoised copy of one bake, kept on disk so a second run is quick. m: pixels that belong to a surface."""
    qf = f[:-4] + ".clean"
    if os.path.exists(qf) and os.path.getmtime(qf) > os.path.getmtime(f): return np.load(open(qf, "rb"))
    q = np.maximum(denoise(np.load(f)), 0).astype(np.float32); q = np.where(m[..., None], smooth(q, m, **kw), 0); np.save(open(qf, "wb"), q); return q
def grow(a, n):
    """Resize by straight interpolation between pixel centres."""
    h = a.shape[0]; t = np.clip((np.arange(n) + .5) * h / n - .5, 0, h - 1); i = np.minimum(t.astype(int), h - 2); f = (t - i).astype(np.float32); b = a[i] * (1 - f)[:, None, None] + a[i + 1] * f[:, None, None]; return b[:, i] * (1 - f)[None, :, None] + b[:, i + 1] * f[None, :, None]
for f in sorted(glob.glob(f"{D}/*_dir.npy")):
    n = os.path.basename(f)[:-8]
    if want and n.split("_")[0] not in want and n not in want: continue
    m = np.load(f"{D}/{n.rsplit('_', 1)[0]}_mask.npy"); d = clean(f, m, n=10, k=.12); ind = np.load(f"{D}/{n}_ind.npy"); mi = ind.max(2) > 0; q = clean(f"{D}/{n}_ind.npy", mi, n=30, k=.16); q = d + grow(flood(np.where(mi[..., None], np.maximum(q, 1e-5), 0)), m.shape[0]).astype(np.float32)
    part = n.split("_")[1]; S = CACHE.setdefault((n.split("_")[0], part), None) or seams(f"{D}/{n.split('_')[0]}.glb", part, m.shape[0]); CACHE[(n.split("_")[0], part)] = S
    dead = m & (np.load(f).max(2) == 0) & (grow(mi[..., None].astype(np.float32), m.shape[0])[..., 0] < .5); live = m & ~dead & (q.max(2) > 2e-4); q = np.where(live[..., None], heal(np.maximum(q, 1e-5), live, S, 4 if part == "furn" else 1), q)      # hidden faces have no light to share
    q = drapes(q, m, f"{D}/{n.split('_')[0]}.glb") if part == "furn" else q; q = fill(np.where((m & ~dead)[..., None], np.maximum(q, 1e-5), 0)); q = flood(q); r = q.max(2, keepdims=True); k = np.where(r > 1.2, 1.2 + (RANGE - 1.2) * (1 - np.exp(-(r - 1.2) / (RANGE - 1.2))), r) / np.maximum(r, 1e-6)
    np.save(f"{D}/{n}_8.npy", (np.clip(q * k / RANGE, 0, 1)[::-1] ** .25 * 255 + .5).astype(np.uint8)); print(n, "mean", q[m].mean().round(3), "p50", np.percentile(q[m], 50).round(3), "p99", np.percentile(q[m], 99).round(3), flush=True)
