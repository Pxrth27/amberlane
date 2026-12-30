// node blender/split.mjs in.glb outdir   one file per shop floor, so a phone fetches only the one it opens
import { NodeIO } from '@gltf-transform/core'; import { ALL_EXTENSIONS } from '@gltf-transform/extensions'; import { prune } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer'
await MeshoptDecoder.ready; await MeshoptEncoder.ready
const [f, out] = process.argv.slice(2), io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder })
for (const [n, to] of [['G_furn', 'shops0'], ['F1_furn', 'shops1']]) { const d = await io.read(f); for (const q of d.getRoot().listNodes()) if (q.getMesh() && q.getName() !== n) q.dispose(); await d.transform(prune({ keepAttributes: true })); await io.write(`${out}/${to}.glb`, d) }
