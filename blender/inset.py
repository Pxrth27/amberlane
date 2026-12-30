"""python inset.py in.glb out.glb <shell px> <furniture px>   Pull the edge of every light-map piece a little inwards, so no surface picks up light from the piece next to it."""
import sys, json, struct, numpy as np
src, dst, rs, rf = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); b = bytearray(open(src, "rb").read()); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(bytes(b[20:20 + n])); base = 28 + n; typ = {5125: np.uint32, 5123: np.uint16, 5121: np.uint8, 5126: np.float32}; done = set()
def acc(i):
    c = j["accessors"][i]; v = j["bufferViews"][c["bufferView"]]; w = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[c["type"]]; o = base + v.get("byteOffset", 0) + c.get("byteOffset", 0); return np.frombuffer(b, typ[c["componentType"]], c["count"] * w, o).reshape(-1, w)
for m in j["meshes"]:
    if m["name"].startswith("glass"): continue
    px = 1.35 / (rf if m["name"].startswith("furn") else rs)
    for q in m["primitives"]:
        i = q["attributes"].get("TEXCOORD_1")
        if i is None or i in done: continue
        done.add(i); U = acc(i); T = acc(q["indices"]).reshape(-1, 3).astype(np.int64); E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1); k, c = np.unique(E[:, 0] * len(U) + E[:, 1], return_counts=True); k = k[c == 1]; rim = np.zeros(len(U), bool); rim[k // len(U)] = rim[k % len(U)] = True
        a, d, e = U[T[:, 0]], U[T[:, 1]], U[T[:, 2]]; ar = np.abs((d[:, 0] - a[:, 0]) * (e[:, 1] - a[:, 1]) - (d[:, 1] - a[:, 1]) * (e[:, 0] - a[:, 0])) + 1e-14; C = (a + d + e) / 3; s = np.zeros((len(U), 2)); w = np.zeros(len(U))
        for r in range(3): np.add.at(s, T[:, r], C * ar[:, None]); np.add.at(w, T[:, r], ar)
        t = s / np.maximum(w, 1e-20)[:, None] - U; L = np.linalg.norm(t, axis=1); mv = rim & (L > 1e-9) & (w > 1e-12); U[mv] += (t[mv] / L[mv][:, None] * np.minimum(px * 1.3, L[mv] * .45)[:, None]).astype(np.float32)
open(dst, "wb").write(b)
