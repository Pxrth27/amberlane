// node blender/phone.mjs in.glb out.glb   A lighter copy of a home for phones: points a curve does not need are left out, measured by position and by how the surface catches light.
import { NodeIO } from '@gltf-transform/core'
import { ALL_EXTENSIONS } from '@gltf-transform/extensions'
import { weld, prune, compactPrimitive } from '@gltf-transform/functions'
import { MeshoptSimplifier } from 'meshoptimizer'
const [src, dst] = process.argv.slice(2), io = new NodeIO().registerExtensions(ALL_EXTENSIONS), doc = await io.read(src), tris = {}
const HOW = { fabric: .0011, linen: .0014, throw: .0014, sage: .0014, headb: .0014, curtain: .0016, rug: .001, oak: .0007, walnut: .0007, leaf: .004, leaf2: .004, bark: .003, flower: .004, lamp: .0008, pot: .0005, granite: .0004, black: .0006, lacq: .0004, lacq2: .0004 } // how far a surface may move, in metres
// a curve may turn this far before it shows: shiny pieces 6 degrees, soft ones 17
const SOFT = new Set(['fabric', 'linen', 'throw', 'sage', 'headb', 'curtain', 'rug', 'leaf', 'leaf2', 'flower', 'bark'])
await MeshoptSimplifier.ready; await doc.transform(weld())
for (const m of doc.getRoot().listMeshes()) for (const p of m.listPrimitives()) {
  const n = p.getMaterial().getName().replace(/\.\d+$/, '').split('@')[0], I = p.getIndices(), a = I.getCount() / 3
  if (m.getName().startsWith('furn')) {
    const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), f = q => q.getArray() instanceof Float32Array ? q.getArray() : Float32Array.from({ length: q.getCount() * 3 }, (_, i) => q.getElement(i / 3 | 0, [])[i % 3]), pos = f(P), size = MeshoptSimplifier.getScale(pos, 3), e = (HOW[n] || .0005) / size, w = e / (SOFT.has(n) ? .30 : .11)
    const [ix] = MeshoptSimplifier.simplifyWithAttributes(new Uint32Array(I.getArray()), pos, 3, f(N), 3, [w, w, w], null, 3, e, []); I.setArray(ix); compactPrimitive(p)
  }
  const t = tris[n] ||= [0, 0]; t[0] += a; t[1] += p.getIndices().getCount() / 3
}
await doc.transform(prune({ keepAttributes: true })); await io.write(dst, doc); const T = Object.entries(tris).sort((a, b) => b[1][0] - a[1][0]); console.log(T.slice(0, 16).map(([n, [a, b]]) => `${n} ${a | 0}>${b | 0}`).join('  '), '| all', T.reduce((s, t) => s + t[1][0], 0), '>', T.reduce((s, t) => s + t[1][1], 0))
