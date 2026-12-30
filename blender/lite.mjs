// node blender/lite.mjs   Prepares the phone version of the 3D building from public/models into public/models/s. Run it again after publish.sh or shops.sh.
// The same building, but merged into a few large pieces and without detail that is smaller than a dot on a phone.
import fs from 'node:fs'
import sharp from 'sharp'
import { NodeIO, Document } from '@gltf-transform/core'
import { ALL_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions'
import { quantize, reorder, prune } from '@gltf-transform/functions'
import { MeshoptDecoder, MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer'
import { SRC, SLOTS, GROUP, OWN } from '../src/layout.js'
import { T, DOUBLE } from '../src/surfaces.js'
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready, MeshoptSimplifier.ready])
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder }), M = 'public/models/', AO = 'public/textures/ao/'
fs.mkdirSync(M + 's', { recursive: true })

// ---- reading
const NAMES = { POSITION: ['p', 3], NORMAL: ['n', 3], TEXCOORD_0: ['uv', 2], TEXCOORD_1: ['uv1', 2], COLOR_0: ['c', 3] }
async function read(file) {
  const out = {}, d = await io.read(M + file)
  for (const top of d.getRoot().listScenes()[0].listChildren()) { const list = out[top.getName()] = []; top.traverse(o => { const W = o.getWorldMatrix(); for (const q of o.getMesh()?.listPrimitives() || []) {
    const g = { ix: new Uint32Array(q.getIndices().getArray()) }, e = []; for (const [s, [k, n]] of Object.entries(NAMES)) { const a = q.getAttribute(s); if (!a) continue; const f = g[k] = new Float32Array(a.getCount() * n); for (let i = 0; i < a.getCount(); i++) { a.getElement(i, e); for (let c = 0; c < n; c++) f[i * n + c] = e[c] } }
    g.uv ||= new Float32Array(g.p.length / 3 * 2); list.push({ mat: q.getMaterial().getName().replace(/\.\d+$/, ''), g: move(g, W) }) } }) }
  return out
}
function move(g, m) { // m: column-major 4 x 4
  const p = g.p.slice(), n = g.n.slice(), det = m[0] * (m[5] * m[10] - m[6] * m[9]) - m[4] * (m[1] * m[10] - m[2] * m[9]) + m[8] * (m[1] * m[6] - m[2] * m[5])
  for (let i = 0; i < p.length; i += 3) { const [x, y, z] = [g.p[i], g.p[i + 1], g.p[i + 2]], [a, b, c] = [g.n[i], g.n[i + 1], g.n[i + 2]]; for (let k = 0; k < 3; k++) { p[i + k] = m[k] * x + m[4 + k] * y + m[8 + k] * z + m[12 + k]; n[i + k] = m[k] * a + m[4 + k] * b + m[8 + k] * c } const l = Math.hypot(n[i], n[i + 1], n[i + 2]) || 1; for (let k = 0; k < 3; k++) n[i + k] /= l }
  const ix = g.ix.slice(); if (det < 0) for (let i = 0; i < ix.length; i += 3) [ix[i], ix[i + 2]] = [ix[i + 2], ix[i]]; return { ...g, p, n, ix }
}
const place = (x, y, z, a = 0, sx = 1, sy = 1, sz = 1) => [Math.cos(a) * sx, 0, -Math.sin(a) * sx, 0, 0, sy, 0, 0, Math.sin(a) * sz, 0, Math.cos(a) * sz, 0, x, y, z, 1]

// ---- making lighter
const LEAFY = new Set(['foliage', 'bloom']), count = {}
/** Leave out what moves the surface less than err metres, and loose pieces smaller than that. */
function thin(g, err, name) {
  const t0 = g.ix.length / 3; let ix = g.ix
  if (err && !LEAFY.has(name) && t0 > 12) {
    const n = g.p.length / 3, W = g.uv1 ? 5 : 3, at = new Float32Array(n * W); for (let i = 0; i < n; i++) { at.set(g.n.subarray(i * 3, i * 3 + 3), i * W); if (W > 3) at.set(g.uv1.subarray(i * 2, i * 2 + 2), i * W + 3) }
    const w = err / .9; [ix] = MeshoptSimplifier.simplifyWithAttributes(ix, g.p, 3, at, W, W > 3 ? [w, w, w, w, w] : [w, w, w], null, 0, err, ['ErrorAbsolute', 'Prune', 'Permissive'])
  }
  const c = count[name] ||= [0, 0]; c[0] += t0; c[1] += ix.length / 3; return pack({ ...g, ix })
}
/** Drop points no triangle uses. */
function pack(g) { const map = new Map(), ix = new Uint32Array(g.ix.length); g.ix.forEach((v, i) => { let k = map.get(v); if (k === undefined) map.set(v, k = map.size); ix[i] = k }); const o = { ix }; for (const k of ['p', 'n', 'uv', 'uv1', 'c']) if (g[k]) { const s = k === 'uv' || k === 'uv1' ? 2 : 3, f = o[k] = new Float32Array(map.size * s); for (const [v, j] of map) for (let q = 0; q < s; q++) f[j * s + q] = g[k][v * s + q] } return o }
/** Trees far away: keep one leaf card in `keep`, larger. */
function fewer(g, keep, grow) { const ix = [], p = g.p.slice(); for (let q = 0, k = 0; q < g.ix.length; q += 6, k++) { if (k % keep) continue; const v = [...new Set(g.ix.subarray(q, q + 6))]; ix.push(...g.ix.subarray(q, q + 6)); for (let c = 0; c < 3; c++) { const m = v.reduce((s, i) => s + g.p[i * 3 + c], 0) / v.length; for (const i of v) p[i * 3 + c] = m + (g.p[i * 3 + c] - m) * grow } } return pack({ ...g, p, ix: new Uint32Array(ix) }) }
/** Only the outline of a far trunk. */
const rough = (g, points) => pack({ ...g, ix: MeshoptSimplifier.simplifySloppy(g.ix, g.p, 3, null, points, 1)[0] })
/** The city: nobody can look at it from below, or see the narrow ends of its ledges. */
const noUnder = g => { const ix = [], q = (i, k) => g.p[g.ix[i] * 3 + k]; for (let i = 0; i < g.ix.length; i += 3) { const y = g.n[g.ix[i] * 3 + 1], a = [0, 1, 2].map(k => q(i + 1, k) - q(i, k)), b = [0, 1, 2].map(k => q(i + 2, k) - q(i, k)), area = Math.hypot(a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]) / 2; if (y > -.9 && (Math.abs(y) > .5 || area > .6)) ix.push(g.ix[i], g.ix[i + 1], g.ix[i + 2]) } return pack({ ...g, ix: new Uint32Array(ix) }) }

// ---- one picture for the soft shadows of all modules
async function atlas(out, size, h, cells) { // cells: { name: [x, y, w] }
  const pad = 3; await sharp({ create: { width: size, height: h, channels: 3, background: '#fff' } }).composite(await Promise.all(Object.entries(cells).map(async ([n, [x, y, w]]) => ({ left: x, top: y, input: await sharp(AO + n + '.webp').resize(w - pad * 2, w - pad * 2).extend({ top: pad, bottom: pad, left: pad, right: pad, extendWith: 'copy' }).png().toBuffer() })))).webp({ quality: 80 }).toFile(out)
  return (n, uv) => { const [x, y, w] = cells[n], f = new Float32Array(uv.length); for (let i = 0; i < uv.length; i += 2) { f[i] = (x + pad + Math.min(1, Math.max(0, uv[i])) * (w - pad * 2)) / size; f[i + 1] = (y + pad + Math.min(1, Math.max(0, uv[i + 1])) * (w - pad * 2)) / h } return f }
}

// ---- gathering pieces by material and writing
const lin = h => [1, 3, 5].map(i => { const v = parseInt(h.slice(i, i + 2), 16) / 255; return v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 })
/** The mean colour of each surface picture, for things too far away to show the picture. */
const mean = {}; for (const [n, [tx, tint]] of Object.entries(T)) if (tx && !LEAFY.has(n)) { const { data } = await sharp(`public/textures/s/${tx}.webp`).removeAlpha().raw().toBuffer({ resolveWithObject: true }), c = [0, 0, 0]; for (let i = 0; i < data.length; i++) { const v = data[i] / 255; c[i % 3] += v <= .04045 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4 } const k = lin(tint); mean[n] = c.map((v, i) => v / (data.length / 3) * k[i]) }
class Bag {
  by = {}
  /** x: { lv, u } numbers written on every point. White: the spot on the atlas without shadow. */
  add(group, mat, g, x = {}, white, far) {
    const plain = !OWN.has(mat) && (!(T[mat] || T.white)[0] || far && !!mean[mat]), n = g.p.length / 3, name = plain ? (DOUBLE.has(mat) ? 'plain2' : 'plain') : mat, o = { ...g, u1: g.uv1 }; delete o.uv1
    if (white) { if (!o.u1) { o.u1 = new Float32Array(n * 2); for (let i = 0; i < n; i++) o.u1.set(white, i * 2) } } else delete o.u1
    if (plain) { const [, col, r, me] = T[mat] || T.white, c = far && mean[mat] || lin(col), f = o.c = o.c ? o.c.slice() : new Float32Array(n * 3).fill(1); for (let i = 0; i < f.length; i++) f[i] *= c[i % 3]; o.rm = new Float32Array(n * 2); for (let i = 0; i < n; i++) o.rm.set([r, me], i * 2); delete o.uv }
    else if (OWN.has(mat)) { delete o.c; if (mat !== 'glass' && mat !== 'railglass' && mat !== 'glow') delete o.uv } 
    if (mat === 'glow' || mat === 'glass' || mat === 'railglass') { delete o.u1; delete o.c }
    for (const k of ['lv', 'u']) if (x[k] !== undefined) o[k] = new Float32Array(n).fill(x[k]); if (o.uv) o.uv = o.uv.map(v => Math.round(v * 1024) / 1024); const b = (this.by[group] ||= {})[name] ||= []; b.push(o)
  }
  async write(file) {
    const d = new Document(), buf = d.createBuffer(), s = d.createScene(); let tri = 0, prims = 0
    for (const [group, mats] of Object.entries(this.by)) { const top = d.createNode(group); s.addChild(top); for (const [name, list] of Object.entries(mats)) {
      const keys = Object.keys(list[0]).filter(k => list[0][k]), n = list.reduce((t, g) => t + g.p.length / 3, 0), q = d.createPrimitive().setMaterial(d.createMaterial(name)), S = { p: ['POSITION', 3], n: ['NORMAL', 3], uv: ['TEXCOORD_0', 2], u1: ['TEXCOORD_1', 2], c: ['COLOR_0', 3], rm: ['_RM', 2], lv: ['_LV', 1], u: ['_U', 1] }
      if (list.some(g => g.c)) { for (const g of list) g.c ||= new Float32Array(g.p.length).fill(1); if (!keys.includes('c')) keys.push('c') }
      for (const g of list) for (const k of keys) if (!g[k]) throw new Error(`${group} ${name}: a piece has no ${k}`)
      for (const k of keys.filter(k => k !== 'ix')) { const [sem, w] = S[k], f = new Float32Array(n * w); let o = 0; for (const g of list) { f.set(g[k], o); o += g[k].length }
        const small = k === 'c' || k === 'rm' ? Uint16Array : k === 'lv' || k === 'u' ? Uint8Array : null; q.setAttribute(sem, d.createAccessor().setBuffer(buf).setType(['SCALAR', 'VEC2', 'VEC3'][w - 1]).setNormalized(k === 'c' || k === 'rm').setArray(small === Uint16Array ? Uint16Array.from(f, v => Math.round(Math.min(1, v) * 65535)) : small ? Uint8Array.from(f) : f)) }
      const ix = new Uint32Array(list.reduce((t, g) => t + g.ix.length, 0)); let o = 0, b = 0; for (const g of list) { for (const v of g.ix) ix[o++] = v + b; b += g.p.length / 3 } q.setIndices(d.createAccessor().setBuffer(buf).setType('SCALAR').setArray(ix)); tri += ix.length / 3; prims++
      top.addChild(d.createNode(`${group}_${name}`).setMesh(d.createMesh(name).addPrimitive(q)))
    } }
    await d.transform(reorder({ encoder: MeshoptEncoder, target: 'size' }), quantize({ pattern: /^(POSITION|NORMAL|TEXCOORD_1)$/, quantizationVolume: 'mesh', quantizePosition: 16, quantizeNormal: 8, quantizeTexcoord: 14 }))
    d.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE }); await io.write(M + 's/' + file, d); console.log(file, (fs.statSync(M + 's/' + file).size / 1024 | 0) + ' KB', prims, 'pieces', tri, 'triangles')
  }
}

const [homes, shell, site, rooms, s0, s1] = await Promise.all(['homes', 'shell', 'site', 'rooms', 'shops0', 'shops1'].map(f => read(f + '.glb'))), parts = { ...homes, ...shell, ...rooms }, info = JSON.parse(fs.readFileSync('public/data/site.json')).place
const only = process.argv[2]

if (!only || only === 'building') { // ---- the building from outside, and what stands around it
  const box = (n, w = 6, h = 3.2, d = 5.48) => { const g = { p: [], n: [], uv: [], ix: [] }; for (const [ax, s] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]]) { const b = g.p.length / 3, u = (ax + 1) % 3, v = (ax + 2) % 3, half = [w / 2, h / 2, d / 2]; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const q = [0, 0, 0], m = [0, 0, 0]; q[ax] = s * half[ax]; q[u] = i * half[u]; q[v] = j * half[v]; m[ax] = s; g.p.push(q[0] + 12.09, q[1] + 1.55, q[2] + 4.91); g.n.push(...m); g.uv.push((i + 1) / 2, (j + 1) / 2) } g.ix.push(...(s > 0 ? [b, b + 1, b + 2, b, b + 2, b + 3] : [b, b + 2, b + 1, b, b + 3, b + 2])) } return { p: Float32Array.from(g.p), n: Float32Array.from(g.n), uv: Float32Array.from(g.uv), ix: Uint32Array.from(g.ix) } }
  ;(parts.F1_leaf ||= []).push({ mat: 'beige', g: box('', .14) }) // Shop 105 has a solid side towards the passage, as in src/world.js
  const H = 512, Q = 256, cells = { G_ext: [0, 0, 1024], F1_ext: [1024, 0, 1024], U3_ext: [0, 1024, H], U2_ext: [H, 1024, H], PL_ext: [1024, 1024, H], PU_ext: [1536, 1024, H], RA_ext: [0, 1536, H], CA_ext: [H, 1536, Q], CB_ext: [768, 1536, Q], RB1_ext: [H, 1792, Q], RB2_ext: [768, 1792, Q], T2_ext: [1024, 1536, Q], PU_int: [1280, 1536, Q], PL_int: [1024, 1792, Q] }
  const to = await atlas('public/textures/s/ao.webp', 2048, 2048, cells), white = [1900 / 2048, 1900 / 2048], bag = new Bag(), light = {}
  const ERR = { G: .006, F1: .006, furn: .02 }, get = (mod, part) => light[mod + part] ||= (parts[`${mod}_${part}`] || []).map(({ mat, g }) => ({ mat, g: thin(g.uv1 && (part === 'ext' || part === 'int') ? { ...g, uv1: to(`${mod}_${part}`, g.uv1) } : { ...g, uv1: undefined }, part === 'glow' || part === 'glass' ? 0 : part === 'furn' ? ERR.furn : ERR[mod] || .01, mat) }))
  for (const [slot, src, levels, ps] of [...SLOTS, ['Xu', SRC.A10, [10], ['furn', 'int']], ['Xl', SRC.A9, [9], ['int']]]) for (const part of ps) src.forEach(([mod, sx, sz, x, z], u) => { if (slot[0] === 'X' && mod === 'CA' && part === 'int') return; for (const { mat, g } of get(mod, part)) { const typ = levels.length > 1; bag.add(typ ? 'typ' : 'one', mat, move(g, place(x, 0, z, 0, sx, 1, sz)), { lv: GROUP[slot[0]] + (typ ? 0 : levels[0]), ...(mat === 'glow' ? { u } : {}) }, white, part === 'furn' || slot[0] === 'X') } })
  const S = new Map(), put = (group, name, list, how) => { for (const { mat, g } of site[name]) for (const [x, y, z, a, s] of list || []) bag.add(group, mat, move(how(mat, g, name), place(x, z, -y, a, s, s, s))) }, once = f => (mat, g, n) => { const k = n + mat; if (!S.has(k)) S.set(k, f(mat, g)); return S.get(k) }
  for (const { mat, g } of site.SITE) bag.add('site', mat, thin(g, .008, mat)); for (const n of ['tierA', 'tierB', 'round', 'shrub', 'bloom']) put('site', n, info[n], once((mat, g) => thin(g, .015, mat))); for (const n of ['carwhite', 'carsilver', 'cardark', 'suv']) put('site', n, info[n], once((mat, g) => thin(g, .008, mat)))
  for (const n of ['CITYG', 'CITY']) for (const { mat, g } of site[n]) bag.add('city', mat, thin(n === 'CITY' ? noUnder(g) : g, n === 'CITY' ? .05 : 0, mat)); for (const { mat, g } of site.round) bag.add('tree', mat, LEAFY.has(mat) ? fewer(g, 3, 1.75) : rough(g, 90)) // one far tree, planted by the page
  await bag.write('building.glb')
}
if (!only || only === 'rooms') { // ---- furnished floors, fetched when a floor is opened
  const names = ['U3', 'U2', 'PL', 'PU', 'CA', 'CB', 'G', 'F1'], to = await atlas('public/textures/s/ao-rooms.webp', 2048, 1024, Object.fromEntries(names.map((n, i) => [n + '_int', [i % 4 * 512, (i >> 2) * 512, 512]])))
  for (const [file, src, list] of [['rooms.glb', parts, Object.keys(parts).filter(k => /_(int|furn)$/.test(k))], ['shops0.glb', s0, Object.keys(s0)], ['shops1.glb', s1, Object.keys(s1)]]) { const bag = new Bag(); for (const k of list) for (const { mat, g } of src[k]) { const int = k.endsWith('_int'); bag.add(k, mat, thin(int ? { ...g, uv1: to(k, g.uv1) } : { ...g, uv1: undefined }, int ? .004 : .007, mat), {}, int ? [0, 0] : undefined) } await bag.write(file) }
}
console.log(Object.entries(count).sort((a, b) => b[1][0] - a[1][0]).slice(0, 14).map(([n, [a, b]]) => `${n} ${a | 0}>${b | 0}`).join('  '))
