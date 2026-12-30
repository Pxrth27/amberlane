import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { T, packed } from './materials.js'
import { QA, QB, B, face } from './world.js'
import { Nav } from './nav.js'
const { lerp, clamp, smoothstep, degToRad } = THREE.MathUtils, EYE = 1.56, wrap = a => Math.atan2(Math.sin(a), Math.cos(a))
const v3 = (x, y, z) => new THREE.Vector3(x, y, z), C = c => new THREE.Color(c)
// light shared by every surface: baked sky light and baked lamp light, mixed by the hour, plus reflections fitted to the current room
const L = { uEveOn: { value: 1 }, uDayC: { value: v3(1, 1, 1) }, uEveC: { value: v3(0, 0, 0) }, uBMin: { value: v3(-9, 0, -9) }, uBMax: { value: v3(9, 3, 9) }, uBPos: { value: v3() }, uSoft: { value: 0 }, uSunEnv: { value: null }, uSunK: { value: 0 }, uWB: { value: v3(1, 1, 1) } }
const HEAD = `#include <common>\nvarying vec3 vWk;`
const FRAG = `#include <common>
varying vec3 vWk; uniform sampler2D uEve; uniform vec3 uDayC, uEveC, uBMin, uBMax, uBPos; uniform vec3 uWB; uniform vec2 uCoat; uniform float uSoft, uSunK; uniform samplerCube uSunEnv;`
const ENV = `
vec3 walkIBL(vec3 v, vec3 n, float rough) {
#ifdef ENVMAP_TYPE_PMREM
  vec3 r = reflect(-v, n); r = normalize(mix(r, n, pow4(rough))); r = transformDirectionByInverseViewMatrix(r, viewMatrix);
  vec3 q = clamp(vWk, uBMin + .01, uBMax - .01), hi = (uBMax - q) / r, lo = (uBMin - q) / r, m = max(hi, lo); float d = min(min(m.x, m.y), m.z); r = q + r * d - uBPos;
  return textureLod(envMap, envMapRotation * r, roughnessToMip(rough)).rgb * envMapIntensity;
#else
  return vec3(0.);
#endif
}
// sunlight that has already hit something in this room, arriving from all around
vec3 sunBounce(vec3 n) {
#ifdef ENVMAP_TYPE_PMREM
  n = transformDirectionByInverseViewMatrix(n, viewMatrix); vec3 q = clamp(vWk, uBMin + .01, uBMax - .01), hi = (uBMax - q) / n, lo = (uBMin - q) / n, m = max(hi, lo); float d = min(min(m.x, m.y), m.z); vec3 r = normalize(mix(n, normalize(q + n * d - uBPos), .6));
  return textureLod(uSunEnv, r, roughnessToMip(1.)).rgb * uSunK * exp(-distance(q, vWk) * 1.1);
#else
  return vec3(0.);
#endif
}`
const LIGHT = `
#ifdef USE_LIGHTMAP
  vec3 wd = texture2D(lightMap, vLightMapUv).rgb, we = texture2D(uEve, vLightMapUv).rgb; wd *= wd; we *= we; wd *= wd; wd = mix(vec3(dot(wd, vec3(.3, .59, .11))), wd, .62); // the eye adapts to warm bounced daylight, so white walls stay white 
  vec3 wl = wd * uDayC + we * we * uEveC; wl /= 1. + uSoft * dot(wl, vec3(.3, .59, .11));
  float occ = clamp(.25 + dot(wl, vec3(1.1)), 0., 1.); wl += sunBounce(geometryNormal) * mix(.45, 1., occ); irradiance += wl;
#else
  float occ = 1.;
#endif
  float nv = saturate(dot(geometryNormal, geometryViewDir));
#ifdef CLOTH
  irradiance *= .94 + .62 * pow(1. - nv, 2.6); // loose fibres catch the light along the edge of a fold
#endif
  vec3 mirror_ = walkIBL(geometryViewDir, geometryNormal, material.roughness) * occ;
#ifdef PANE
  mirror_ *= .38; // the view behind a pane is far brighter than the room in it
#endif
  radiance += mirror_;
#ifdef COAT
  { float cv = saturate(dot(nonPerturbedNormal, geometryViewDir)); reflectedLight.indirectSpecular += walkIBL(geometryViewDir, nonPerturbedNormal, uCoat.y) * uCoat.x * (.04 + .96 * pow(1. - cv, 5.) * (1. - uCoat.y)) * occ; }
#endif`
// the camera's white balance, only for what reaches the screen
const WB = `#ifdef TONE_MAPPING\n  gl_FragColor.rgb *= uWB;\n#endif\n#include <tonemapping_fragment>`
// a thin clear layer over the colour: [strength, roughness], given to one shared program. Varnish, lacquer, polish, glaze
const COAT = { oak: [.55, .30], walnut: [.75, .22], lacq: [.7, .20], lacq2: [.7, .20], plate: [.8, .16], ceramic: [1, .05], granite: [.8, .08], counter: [.8, .10], marble: [.8, .10], floorwood: [.45, .30], vitrified: [.5, .14], bathtile: [.5, .16], splash: [.8, .08], black: [.5, .28], pot: [.12, .5], fruit: [.4, .35], leaf: [.5, .38], leaf2: [.45, .4] }
const CLOTH = new Set(['fabric', 'linen', 'throw', 'sage', 'headb', 'curtain', 'rug'])
const DOUBLE = new Set(['foliage', 'bloom', 'linen', 'throw', 'sage', 'leaf', 'leaf2', 'flower', 'curtain', 'lamp', 'screen', 'art', 'art2'])
const INNER = /bath|toilet|store/i, OPEN = /balcony|terrace|wash|passage|street/i
const SUNK = Math.PI * 1.55 // one bounce seen by the probe, and what the following bounces add
export const FINISH = {
  floor: [['Ivory tile', 'vitrified', '#ffffff', .3], ['Grey stone', 'vitrified', '#a9a7a2', .36], ['Oak planks', 'floorwood', '#ffffff', .48]],
  walls: [['Warm white', '#efebe3'], ['Sage', '#b9c0a8'], ['Clay', '#d3a58c'], ['Slate blue', '#a9b6bd']],
  fabric: [['Sand', '#d9cfbf'], ['Olive', '#8b8f6f'], ['Rust', '#b0704f'], ['Charcoal', '#5c5a57']],
}
const SKYF = `varying vec3 vD; uniform samplerCube uCube; uniform vec3 uZen, uHor, uSunD, uSunC, uGrade, uWB; uniform float uPaper, uStar, uView;
float h31(vec3 p){ return fract(sin(dot(p, vec3(12.9, 78.2, 37.7))) * 43758.5); }
float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h31(vec3(i, 1.)), h31(vec3(i + vec2(1., 0.), 1.)), f.x), mix(h31(vec3(i + vec2(0., 1.), 1.)), h31(vec3(i + 1., 1.)), f.x), f.y); }
float fbm(vec2 p){ float a = 0., w = .5; for (int i = 0; i < 5; i++) { a += w * n2(p); p = p * 2.03 + 17.; w *= .5; } return a; }
void main(){ vec3 d = normalize(vD); float h = max(d.y, 0.); vec3 c = mix(uHor, uZen, pow(smoothstep(0., .75, h), .6)); float s = max(dot(d, uSunD), 0.); c += uSunC * (pow(s, 900.) * 6. + pow(s, 24.) * .18 + pow(s, 5.) * .07);
  c += uStar * step(.9975, h31(floor(d * 190.))) * smoothstep(.1, .5, h) * .6;
  if (d.y > .015) { vec2 cp = d.xz / (d.y + .16); float cl = smoothstep(.50, .80, fbm(cp * 1.1 + fbm(cp * .6) * 1.2)) * smoothstep(.015, .22, d.y); float lit = .62 + .5 * smoothstep(.45, .75, fbm(cp * 1.1 + .22 * uSunD.xz)); c = mix(c, (uHor * .72 + uSunC * .30) * lit, cl * .62 * (1. - uStar * .7)); }
  vec4 t = textureCube(uCube, d); c = mix(c, t.rgb * uGrade, min(t.a, 1.)); // the lamps' light pools add to the alpha\n#ifdef TONE_MAPPING\n  c *= uView; // a photographer holds the view back so it does not burn out\n#endif\n  gl_FragColor = vec4(c, 1.);\n${WB.replace('uWB', 'mix(vec3(1.), uWB, .35)')}\n#include <colorspace_fragment>\ngl_FragColor.rgb = mix(gl_FragColor.rgb, vec3(.882, .910, .922), uPaper); }`

export class Walk {
  constructor(world, on = {}) {
    this.w = world; this.r = world.r; this.on = on; this.homes = {}; this.scene = new THREE.Scene(); this.small = innerWidth < 900; this.cam = new THREE.PerspectiveCamera(60, 1, .06, 900); this.active = false; this.dirty = 0
    this.sun = new THREE.DirectionalLight('#fff', 0); this.sun.castShadow = true; this.sun.shadow.mapSize.setScalar(this.small ? 1536 : 2048); this.sun.shadow.bias = -.0004; this.sun.shadow.normalBias = .025; const c = this.sun.shadow.camera; c.left = c.bottom = -11; c.right = c.top = 11; c.near = 1; c.far = 80; this.scene.add(this.sun, this.sun.target)
    this.out = new THREE.WebGLCubeRenderTarget(this.small ? 512 : 1024, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter })
    this.su = { uCube: { value: this.out.texture }, uZen: { value: C('#5b8fd0') }, uHor: { value: C('#cfe0ea') }, uSunD: { value: v3(0, 1, 0) }, uSunC: { value: C('#fff') }, uGrade: { value: v3(1, 1, 1) }, uPaper: { value: 0 }, uStar: { value: 0 }, uWB: L.uWB, uView: { value: 1 } }
    this.sky = new THREE.Mesh(new THREE.SphereGeometry(400, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: this.su, vertexShader: 'varying vec3 vD; void main(){ vD = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: SKYF })); this.sky.renderOrder = -1; this.sky.frustumCulled = false; this.scene.add(this.sky)
    this.probe = new THREE.WebGLCubeRenderTarget(this.small ? 64 : 128, { type: THREE.HalfFloatType }); this.sprobe = new THREE.WebGLCubeRenderTarget(this.small ? 64 : 128, { type: THREE.HalfFloatType }); L.uSunEnv.value = this.sprobe.texture; this.pcam = new THREE.CubeCamera(.05, 900, this.probe); this.pm = new THREE.PMREMGenerator(this.r)
    const ring = this.ring = new THREE.Mesh(new THREE.RingGeometry(.15, .185, 48).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#fffdf6', transparent: true, opacity: .9, depthWrite: false, toneMapped: false })); ring.visible = false; const dot = new THREE.Mesh(new THREE.CircleGeometry(.15, 40).rotateX(-Math.PI / 2), new THREE.MeshBasicMaterial({ color: '#fffdf6', transparent: true, opacity: .16, depthWrite: false, toneMapped: false })); ring.add(dot); this.scene.add(ring)
    this.tape = new THREE.Group(); this.scene.add(this.tape); this.marks = []
    this.p = { x: 2, y: 2, lv: 0 }; this.h = 0; this.cp = v3(); this.yaw = this.ty = 0; this.pitch = this.tp = -.03; this.v = { x: 0, y: 0 }; this.keys = new Set(); this.joy = { x: 0, y: 0 }; this.route = null; this.mode = 'walk'; this.b = 0; this.orb = { az: 30, el: 52, z: 1 }; this.hour = 10; this.lamps = 'auto'; this.fin = { floor: 0, walls: 0, fabric: 0 }; this.exp = 1; this.zoom = 1
    this.ray = new THREE.Raycaster(); this.pick = null; this.calm = matchMedia('(prefers-reduced-motion: reduce)').matches; this.slow = 0; this.envs = new Map()
  }
  // ---- loading
  async type(t, tick) {
    if (this.homes[t]) return this.homes[t]
    const m = new THREE.LoadingManager(undefined, (u, n, k) => tick?.(n / Math.max(k, 6))), gl = new GLTFLoader(m).setMeshoptDecoder(MeshoptDecoder), tl = new THREE.TextureLoader(m), tex = async n => { const u = `/walk/${this.small ? 's/' : ''}${t}_${n}`, x = await tl.loadAsync(u + '.avif').catch(() => tl.loadAsync(`/walk/${t}_${n}.webp`)); x.flipY = false; x.channel = 1; x.anisotropy = 4; return x }
    const [g, meta, sd, se, fd, fe] = await Promise.all([(this.small ? gl.loadAsync(`/walk/s/${t}.glb`).catch(() => gl.loadAsync(`/walk/${t}.glb`)) : gl.loadAsync(`/walk/${t}.glb`)), fetch(`/walk/${t}.json`).then(r => r.json()), tex('shell_day'), tex('shell_eve'), tex('furn_day'), tex('furn_eve')])
    const maps = { shell: [sd, se], furn: [fd, fe] }, H = { t, nav: new Nav(meta), meta, group: g.scene, meshes: [], solid: [], mats: new Set() }
    g.scene.traverse(o => { if (!o.isMesh) return; let k = o; while (k.parent && !['shell', 'furn', 'glass'].includes(k.name)) k = k.parent; const [n, up] = o.material.name.replace(/\.\d+$/, '').split('@'); o.userData = { part: k.name, mat: n, lv: up ? 1 : 0 }; o.material = this.mat(t, k.name, n, maps[k.name]); if (!o.material.userData.pic) H.mats.add(o.material); H.meshes.push(o)
      if (k.name === 'glass') o.renderOrder = 4; else { o.castShadow = !(n === 'lit' || k.name === 'furn' && n === 'skirt'); o.receiveShadow = true; H.solid.push(o) } })
    H.caps = new THREE.Group(); for (const [x0, y0, x1, y1, a, b] of meta.caps || []) { const q = new THREE.Mesh(new THREE.BoxGeometry(x1 - x0, b - a, y1 - y0), this.capM ||= new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, shadowSide: THREE.DoubleSide })); q.position.set((x0 + x1) / 2, (a + b) / 2, (y0 + y1) / 2); q.castShadow = true; H.caps.add(q) } g.scene.add(H.caps) // closes the gap above the ceiling, so no sun slips in
    H.fans = meta.fans.map(([x, y, z]) => { const f = this.fan(); f.position.set(x, z, y); f.userData.lv = z > 3.2 ? 1 : 0; g.scene.add(f); return f }); this.scene.add(g.scene); g.scene.visible = false; return (this.homes[t] = H)
  }
  mat(t, part, n, maps) {
    if (n.startsWith('pic')) { const x = new THREE.TextureLoader().load(`/images/shops/S${n.slice(3)}.webp`, () => { this.dirty = 8 }), m = new THREE.MeshBasicMaterial({ map: x, side: THREE.DoubleSide }); x.flipY = false; x.colorSpace = THREE.SRGBColorSpace; x.anisotropy = 4; m.name = n; m.userData.pic = true; (this.pics ||= []).push(m); return m } // what you see through a shop's glass
    if (n === 'glass' || n === 'railglass') { const m = new THREE.MeshStandardMaterial({ color: '#000', roughness: .03, transparent: true, blending: THREE.AdditiveBlending, depthWrite: false, side: THREE.DoubleSide, envMap: this.w.scene.environment }); m.name = n; m.defines = { ...m.defines, PANE: '' }; return this.hook(m, null) }
    const [tx, col, r, me, ns = 0] = T[n] || T.white, m = new THREE.MeshStandardMaterial({ color: col, roughness: r, metalness: me, side: DOUBLE.has(n) ? THREE.DoubleSide : THREE.FrontSide, envMap: this.w.scene.environment, lightMap: maps[0] }); m.name = n; m.userData.part = part
    if (CLOTH.has(n)) m.defines = { ...m.defines, CLOTH: '' }; if (COAT[n]) m.defines = { ...m.defines, COAT: '' }
    if (n === 'foliage' || n === 'bloom') { m.map = this.w.mats.map(tx); m.alphaTest = .4 } else if (tx) { m.map = this.w.mats.map(tx); m.normalMap = this.w.mats.map(tx, true); m.normalScale.setScalar(ns) }
    if (part === 'shell') m.shadowSide = THREE.DoubleSide // both faces of a wall block the sun, so none slips in at the corners
    if (t === 'M' && n === 'slab') m.color.multiplyScalar(.55) // weathered concrete on the canopies, or the sun burns it white
    if (n === 'steel') { m.roughness = .24; m.color.set('#cfcfcc') }
    if (n === 'lamp') m.emissive.set('#ffb469'); if (n === 'lit' || n === 'cove') m.emissive.set('#ffdcae'); return this.hook(m, maps[1])
  }
  hook(m, eve) {
    const leafy = m.name === 'foliage' || m.name === 'bloom'
    m.onBeforeCompile = s => {
      packed(s); if (leafy) s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'normal = normalize(mix(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz, .62));'); if (m.name === 'lamp') s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', 'totalEmissiveRadiance *= diffuseColor.g * (.42 + .58 * pow(saturate(abs(dot(normal, normalize(vViewPosition)))), .8));'); Object.assign(s.uniforms, L, { uEve: { value: eve }, uCoat: { value: new THREE.Vector2(...(COAT[m.name] || [0, 0])) } }); s.vertexShader = s.vertexShader.replace('#include <common>', HEAD).replace('#include <project_vertex>', '#include <project_vertex>\nvWk = (modelMatrix * vec4(transformed, 1.)).xyz;')
      s.fragmentShader = s.fragmentShader.replace('#include <common>', FRAG).replace('#include <lights_physical_pars_fragment>', `#include <lights_physical_pars_fragment>\n${ENV}`).replace('#include <lights_fragment_maps>', LIGHT).replace('#include <tonemapping_fragment>', WB)
    }
    m.customProgramCacheKey = () => leafy ? 'walkleaf' : m.name === 'lamp' ? 'walklamp' : 'walk'; return m
  }
  fan() {
    const g = new THREE.Group(), m = this.fanM ||= this.hook(new THREE.MeshStandardMaterial({ color: '#e9e4d9', roughness: .5, envMap: this.w.scene.environment }), null); m.emissive.set('#e9e4d9'); const add = (geo, y) => { const q = new THREE.Mesh(geo, m); q.position.y = y; g.add(q); return q }
    add(new THREE.CylinderGeometry(.012, .012, .24, 8), -.12); add(new THREE.CylinderGeometry(.045, .06, .05, 20), -.02); add(new THREE.CylinderGeometry(.1, .085, .075, 28), -.27); const s = new THREE.Shape(); s.moveTo(.08, -.035); s.lineTo(.58, -.062); s.quadraticCurveTo(.62, 0, .58, .062); s.lineTo(.08, .035); const bl = new THREE.ExtrudeGeometry(s, { depth: .008, bevelEnabled: false, curveSegments: 6 }).rotateX(-Math.PI / 2 + .12); const spin = g.userData.spin = new THREE.Group(); spin.position.y = -.27; for (let i = 0; i < 3; i++) { const q = new THREE.Mesh(bl, m); q.rotation.y = i * Math.PI * 2 / 3; spin.add(q) } g.add(spin); return g
  }
  /** home: { level, tower, unit, type }; type U3, U2 or PL (penthouse, both levels) */
  async open(home, plans, tick) {
    const t = home.type === 'PL' || home.type === 'PU' ? 'PH' : home.type, H = await this.type(t, tick); if (this.H) this.H.group.visible = false; this.H = H; this.home = home; H.group.visible = true; this.gates = null; this.gate = null; if (home.mall) return this.openMall(home, H); if (home.shop) return this.openShop(home, H, plans)
    const [sx, sz, oz] = (home.tower === 'A' ? QA : QB)[home.unit]; this.sx = sx; this.sz = sz; H.group.scale.set(sx, 1, sz); H.group.updateMatrixWorld(true); this.nav = H.nav; const lv = t === 'PH' ? 9 : home.level
    this.at = v3((home.tower === 'A' ? 0 : B.x) + 5 * sx, this.w.L[lv] + 1.6, (home.tower === 'A' ? 0 : B.z) + oz + 4 * sz); this.base = { level: lv, tower: home.tower }
    this.rooms = (t === 'PH' ? [['PL', 0], ['PU', 1]] : [[t, 0]]).flatMap(([p, l]) => plans[p].rooms.filter(r => r.name !== 'Open to below').map(r => ({ ...r, lv: l, id: `${l}-${r.key || r.name}` }))).map(r => ({ ...r, ...this.view(r, t) }))
    const [x0, z0, x1, z1] = t === 'U2' ? [0, 0, 12.3, 7.5] : [0, 0, 15.3, 8.4]; this.box = { x0, z0, x1, z1, cx: (x0 + x1) / 2 * sx, cz: (z0 + z1) / 2 * sz, w: x1 - x0, d: z1 - z0 }; this.sun.target.position.set(this.box.cx, 1, this.box.cz)
    this.room = null; for (const e of this.envs.values()) { e.rt.dispose(); e.sun?.dispose() } this.envs.clear(); this.job = null; this.marks = []; this.tape.clear(); this.dusk = null; this.route = null; this.keys.clear(); this.zoom = 1; this.finish(); this.level(0); this.resize()
  }
  /** The way to the shops: street, staircase and passage. The sun's shadows and the view outside follow the visitor along it. */
  openMall(home, H) {
    if (!this.fanM) this.fan()
    const M = H.meta, o = this.org = [24, 41.5]; this.sx = this.sz = 1; H.group.scale.set(1, 1, 1); H.group.updateMatrixWorld(true); this.nav = H.nav; this.base = { level: 0, tower: '', shop: true }; this.gates = M.gates; this.gate = null
    this.rooms = M.rooms.map(r => { const [a, b, c, d] = r.v, p = this.nav.near(a, b, r.lv) || { x: a, y: b }; return { ...r, id: `${r.lv}-${r.name}`, px: p.x, py: p.y, lx: c, ly: d, down: -.05, at: v3(p.x - o[0], this.w.L[r.lv] + 1.6, p.y - o[1]) } })
    this.box = { x0: 1, z0: 2, x1: 41.6, z1: 54.4, cx: 21.3, cz: 28.2, w: 40.6, d: 52.4 }; this.sun.target.position.set(this.rooms[1].px, 1, this.rooms[1].py)
    this.room = null; for (const e of this.envs.values()) { e.rt.dispose(); e.sun?.dispose() } this.envs.clear(); this.job = null; this.marks = []; this.tape.clear(); this.dusk = null; this.route = null; this.keys.clear(); this.zoom = 1; for (const g of this.gates) g.s ||= this.stand(g); this.finish(); this.level(0); this.resize()
  }
  /** Where a visit begins: on the walkway, facing the staircase. */
  start() { const s = this.rooms[0], p = this.nav.near(s.px + 3, s.py - .1, 0) || { x: s.px, y: s.py }; return { ...this.rooms[1], px: p.x, py: p.y, lx: s.lx, ly: s.ly } }
  /** The walk to one gate. */
  stand(g) { const k = .34, x = g.x + (g.x - g.lx) * k, y = g.y + (g.y - g.ly) * k; return this.nav.near(x, y, g.lv, .22, .5) || { x: g.x, y: g.y } }
  toGate(n, speed) { const g = this.gates?.find(q => q.n === n); if (!g) return false; const p = this.stand(g), ok = this.walkTo({ x: p.x, y: p.y, lv: g.lv }, this.yawTo(p.x, p.y, g.lx, g.ly), speed); if (ok) this.tp = .1; return ok }
  atGate(n) { const o = this.gates.find(q => q.n === n), g = { ...o, ...this.stand(o) }, y = this.yawTo(g.x, g.y, g.lx, g.ly) + Math.PI; return { ...(this.rooms.find(r => r.lv === g.lv && g.x > r.r[0] && g.x < r.r[2] && g.y > r.r[1] && g.y < r.r[3]) || this.rooms[0]), px: g.x, py: g.y, ...this.along(g, y) } }
  /** Which way to face on coming out: along the passage towards the stairs, or towards the street. */
  along(g, y) { const t = this.rooms[g.lv ? 8 : 1], q = this.nav.path({ x: g.x, y: g.y, lv: g.lv }, { x: t.px, y: t.py, lv: g.lv }), n = q?.find(p => Math.hypot(p.x - g.x, p.y - g.y) > 3); return n ? { lx: n.x, ly: n.y } : { lx: g.x - Math.sin(y), ly: g.y - Math.cos(y) } }
  /** A shop has no mirrored copies: its own plan, one level, and the street or passage in front. */
  openShop(home, H, plans) {
    if (!this.fanM) this.fan() // shops have no ceiling fan, but its material is part of the light set-up
    const P = plans[home.type], [x0, z0, x1, z1] = P.box, g = P.rooms.at(-1); this.sx = this.sz = 1; H.group.scale.set(1, 1, 1); H.group.updateMatrixWorld(true); this.nav = H.nav; this.at = v3(home.site[0] + g.x, this.w.L[home.level] + 1.6, home.site[1] + g.y); this.base = { level: home.level, tower: '', shop: true }
    this.rooms = P.rooms.map(r => { const [a, b, c, d] = r.v, p = this.nav.near(a, b, 0) || { x: a, y: b }; return { ...r, lv: 0, id: `0-${r.name}`, px: p.x, py: p.y, lx: c, ly: d, down: -.07 } })
    this.box = { x0, z0, x1, z1, cx: (x0 + x1) / 2, cz: (z0 + z1) / 2, w: x1 - x0, d: z1 - z0 }; this.sun.target.position.set(this.box.cx, 1, this.box.cz)
    this.room = null; for (const e of this.envs.values()) { e.rt.dispose(); e.sun?.dispose() } this.envs.clear(); this.job = null; this.marks = []; this.tape.clear(); this.dusk = null; this.route = null; this.keys.clear(); this.zoom = 1; this.finish(); this.level(0); this.resize()
  }
  /** A good place to stand in a room, and what to look at from there. */
  view(r, t) {
    const V = { 'U3-living': [3.2, .75, 1.5, 5.7], 'PH-living': [3.2, .75, 1.5, 5.7], 'U3-kitchen': [7.2, 4.95, 5.0, 7.3], 'PH-kitchen': [7.25, 5.2, 4.9, 7.0], 'U3-bedroom3': [4.4, 2.6, 6.8, .8], 'U3-bedroom': [11.2, 4.5, 14.2, 2.0], 'PH-bedroom': [11.2, 4.5, 14.2, 2.0], 'U3-bedroom2': [13.3, 7.3, 10.9, 5.6], 'PH-bedroom2': [13.3, 7.3, 10.9, 5.6], 'U3-balcony': [3.9, 6.6, .3, 7.4], 'PH-balcony': [3.9, 6.6, .3, 7.4], 'U2-living': [2.9, 4.7, 1.2, .3], 'U2-dining': [3.2, 4.4, 5.2, 1.6], 'U2-kitchen': [5.0, 4.9, 3.0, 7.2], 'U2-bedroom': [9.5, 3.7, 11.6, .4], 'U2-Store': [2.5, 6.2, 2.0, 7.5], 'PH1-bedroom': [9.29, 3.8, 10.06, 8.0], 'PH-lounge': [7.2, 4.2, 4.8, 8.0], 'PH-terrace': [11.4, 6.9, 14.8, 2.2], 'U3-Wash yard': [8.15, 8.0, 9.2, 7.0, -.42], 'PH-Wash yard': [8.15, 8.0, 9.2, 7.0, -.42], 'U2-Wash yard': [5.95, 6.05, 6.85, 7.2, -.42] }
    // or as shares of the room: stand here, look there
    const F = { 'U2-bedroom2': [.1, .9, .8, .2], 'U2-bath': [.1, .1, .8, .8], 'U3-bath': [.45, .1, .3, .9], 'PH-bath': [.45, .1, .3, .9], 'U2-balcony': [.1, .9, .6, .1, -.24] }, f = F[`${t}-${r.key}`], X = u => r.r[0] + (r.r[2] - r.r[0]) * u, Y = u => r.r[1] + (r.r[3] - r.r[1]) * u
    const k = (r.lv && V[`${t}1-${r.key}`]) || (f && !r.lv ? [X(f[0]), Y(f[1]), X(f[2]), Y(f[3])] : V[`${t}-${r.key || r.name}`]); if (k) { const p = this.nav.near(k[0], k[1], r.lv) || { x: k[0], y: k[1] }; return { px: p.x, py: p.y, lx: k[2], ly: k[3], down: f && !r.lv ? f[4] : k[4] } }
    // small rooms: stand in the doorway and look across, a little down
    const mid = this.nav.near((r.r[0] + r.r[2]) / 2, (r.r[1] + r.r[3]) / 2, r.lv), hall = this.nav.near(...(r.lv ? [7.2, 4.2] : t === 'U2' ? [3.2, 4.4] : [7.2, 4.6]), r.lv), q = mid && hall && this.nav.path({ ...hall, lv: r.lv }, { ...mid, lv: r.lv })
    if (q) { const inside = p => p.x > r.r[0] && p.x < r.r[2] && p.y > r.r[1] && p.y < r.r[3]; let i = q.length - 1; while (i > 0 && inside(q[i - 1])) i--; if (i > 0) { let a = q[i - 1], b = q[i]; for (let k = 0; k < 12; k++) { const m = { x: (a.x + b.x) / 2, y: (a.y + b.y) / 2 }; if (inside(m)) b = m; else a = m } const c = [[r.r[0], r.r[1]], [r.r[2], r.r[1]], [r.r[0], r.r[3]], [r.r[2], r.r[3]]].sort((u, v) => Math.hypot(v[0] - b.x, v[1] - b.y) - Math.hypot(u[0] - b.x, u[1] - b.y)).slice(0, 2); const w = [.62, .38]; const go = this.nav.near(b.x + (mid.x - b.x) * .4, b.y + (mid.y - b.y) * .4, r.lv, .22, .5) || b; return { px: go.x, py: go.y, lx: c[0][0] * w[0] + c[1][0] * w[1], ly: c[0][1] * w[0] + c[1][1] * w[1], down: -.36 } } }
    let b = null; const [x0, y0, x1, y1] = r.r, far = (x, y) => Math.max(...[[x0, y0], [x1, y0], [x0, y1], [x1, y1]].map(([u, v]) => Math.hypot(u - x, v - y))); for (let y = y0 + .15; y < y1; y += .1) for (let x = x0 + .15; x < x1; x += .1) { const d = this.nav.dist(x, y, r.lv); if (d >= .22) { const s = far(x, y) + Math.min(d, .4); if (!b || s > b.s) b = { x, y, s } } }
    b ||= { x: r.x, y: r.y }; const c = [[x0, y0], [x1, y0], [x0, y1], [x1, y1]].sort((p, q) => Math.hypot(q[0] - b.x, q[1] - b.y) - Math.hypot(p[0] - b.x, p[1] - b.y))[0]; return { px: b.x, py: b.y, lx: c[0], ly: c[1] }
  }
  /** An upright phone sees far more ceiling than a wide screen, so there the eye rests lower. */
  get level0() { return innerWidth < innerHeight * .8 ? -.19 : -.05 }
  yawTo(x, y, X, Y) { return Math.atan2(-(X - x) * this.sx, -(Y - y) * this.sz) }
  place(r) { this.p = { x: r.px, y: r.py, lv: r.lv }; this.h = this.nav.height(r.px, r.py, r.lv); this.yaw = this.ty = this.yawTo(r.px, r.py, r.lx, r.ly); this.pitch = this.tp = r.down || this.level0; this.cp.set(this.p.x * this.sx, this.h + EYE, this.p.y * this.sz); this.v.x = this.v.y = 0; this.route = null; this.where(true); this.dirty = 8 }
  // ---- moving
  go(r, quick) { if (this.mode !== 'walk') { this.place(r); this.setMode('walk'); return } if (this.calm || quick) return this.place(r); this.walkTo({ x: r.px, y: r.py, lv: r.lv }, this.yawTo(r.px, r.py, r.lx, r.ly)) }
  walkTo(to, yaw, speed) {
    const q = this.nav.path(this.p, to); if (!q || q.length < 2) { if (yaw !== undefined) this.ty = this.yaw + wrap(yaw - this.yaw); return false } let len = 0; for (let i = 1; i < q.length; i++) len += Math.hypot(q[i].x - q[i - 1].x, q[i].y - q[i - 1].y)
    this.route = { q, k: 1, len, left: len, yaw, sp: speed || clamp(len / 2.6, 1.5, 3.4), v: 0 }; this.tp = this.level0; return true
  }
  stop() { if (this.route) { this.route = null; this.v.x = this.v.y = 0; this.on.arrive?.(false) } }
  setMode(m) { this.mode = m; this.stop(); this.keys.clear(); this.ring.visible = false; if (m === 'doll') { this.orb = { az: (this.sz > 0 ? 18 : 162) + (this.W / this.Hh < .8 ? 84 : 0), el: 60, z: 1, sp: 0 } } this.on.mode?.(m); this.dirty = 8 }
  level(l) { this.lvl = l; if (this.H) this.dirty = 8 }
  finish() {
    const F = this.fin, [, ft, fc, fr] = FINISH.floor[F.floor], wc = FINISH.walls[F.walls][1], uc = FINISH.fabric[F.fabric][1]
    for (const m of this.H.mats) { const p = m.userData.part; if (p === 'shell' && m.name === 'vitrified') { m.map = this.w.mats.map(ft); m.normalMap = this.w.mats.map(ft, true); m.color.set(fc); m.roughness = fr } if (p === 'shell' && m.name === 'white') m.color.set(wc); if (p === 'shell' && m.name === 'accent') F.walls ? m.color.set(wc).multiplyScalar(.72) : m.color.set(T.accent[1]); if (p === 'furn' && m.name === 'fabric') m.color.set(uc); if (p === 'furn' && m.name === 'curtain') F.fabric ? m.color.set(uc).lerp(tmp.set('#ffffff'), .38) : m.color.set(T.curtain[1]) } this.stale = .05; this.dirty = 8
  }
  // ---- light
  /** Sun for today's date at a sample place (22 N, 75 E). World: +X south, +Z west. */
  sunAt(hour) {
    const d = new Date(), n = Math.floor((d - new Date(d.getFullYear(), 0, 0)) / 864e5), g = 2 * Math.PI * (n - 81) / 365, eot = 9.87 * Math.sin(2 * g) - 7.53 * Math.cos(g) - 1.5 * Math.sin(g), dec = degToRad(23.44) * Math.sin(g), H = degToRad(15 * (hour + (4 * (75 - 82.5) + eot) / 60 - 12)), la = degToRad(22)
    const alt = Math.asin(Math.sin(la) * Math.sin(dec) + Math.cos(la) * Math.cos(dec) * Math.cos(H)), az = Math.atan2(Math.sin(H), Math.cos(H) * Math.sin(la) - Math.tan(dec) * Math.cos(la)) + Math.PI // from north, clockwise
    return { alt: alt * 180 / Math.PI, az: az * 180 / Math.PI, dir: v3(-Math.cos(az) * Math.cos(alt), Math.sin(alt), -Math.sin(az) * Math.cos(alt)) }
  }
  setHour(h) { this.hour = h; this.light(); this.stale = .22; this.dirty = 8 }
  light() {
    const s = this.s = this.sunAt(this.hour), a = s.alt, day = smoothstep(a, -8, 16), warm = 1 - smoothstep(a, 2, 24), blue = 1 - smoothstep(a, -5, 3), on = this.lampsOn = this.lamps === 'auto' ? a < 7 : this.lamps === 'on', lamps = on || this.lamps === 'auto' && (this.home?.shop || INNER.test(this.room?.key || this.room?.name || '')), E = 4 * Math.PI // rooms with little or no window have their light on, as anyone would
    this.lm = lamps ? 1 : 0; const low = smoothstep(a, 0, 13), k = (.02 + .98 * day) * (1 + .3 * low), dc = C('#ffffff').lerp(tmp.set('#ffd2a6'), warm * (1 - blue)).lerp(tmp.set('#7f97d8'), blue); L.uDayC.value.set(dc.r, dc.g, dc.b).multiplyScalar(E * k * .8)
    this.eveT = this.lm * E * lerp(.62, .22, day); if (this.eve === undefined) this.eve = this.eveT
    this.sun.position.copy(this.sun.target.position).addScaledVector(s.dir, 40); this.sunT = 11 * low; this.sun.color.set('#ff9b52').lerp(tmp.set('#fff0db'), smoothstep(a, 3, 28)); this.sun.visible = low > .001; this.shadow = true
    const u = this.su, dk = smoothstep(a, -9, 4), dy = smoothstep(a, 3, 20); u.uZen.value.set('#04070f').lerp(tmp.set('#26406f'), dk).lerp(tmp.set('#4f88cf'), dy); u.uHor.value.set('#0b1020').lerp(tmp.set('#e08a56'), dk).lerp(tmp.set('#cfe0ea'), dy); u.uSunD.value.copy(s.dir); u.uSunC.value.set('#ff8a3c').lerp(tmp.set('#fff3dc'), dy).multiplyScalar(smoothstep(a, -4, 2)); u.uStar.value = 1 - smoothstep(a, -15, -7); const q = lerp(.2, 1, smoothstep(a, -8, 6)); u.uGrade.value.set(q * lerp(1.05, 1, dy), q, q * lerp(.95, 1, dy)).multiplyScalar(dy > .5 ? 1.15 : 1)
  }
  /** Redo the view outside, then the reflections and exposure of the current room. A generator: one small piece of work per step. */
  *work() {
    const dusk = this.s.alt < 3, spot = this.gates ? this.room || this.rooms[0] : null
    if (this.dusk !== dusk || spot && this.spotId !== spot.id) {
      const cube = spot && this.dusk !== null ? this.out2 ||= new THREE.WebGLCubeRenderTarget(this.out.width, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }) : this.out; yield* this.w.capture({ ...this.base, level: spot ? spot.lv : this.base.level, at: spot ? spot.at : this.at }, cube, dusk); if (cube !== this.out) { this.out2 = this.out; this.out = cube; this.su.uCube.value = cube.texture } // drawn aside, then swapped, so the view never flickers
      if (this.dusk !== dusk) this.envs.clear(); this.dusk = dusk; this.spotId = spot?.id; this.dirty = 8
    }
    const r = this.room || this.rooms[0], key = [r.id, this.hour, this.lm, Object.values(this.fin)].join(), m = .02, [x0, y0, x1, y1] = r.box || r.r, xs = [x0 * this.sx, x1 * this.sx].sort((a, b) => a - b), zs = [y0 * this.sz, y1 * this.sz].sort((a, b) => a - b), f = r.lv * 3.1, tall = this.H.t === 'PH' && r.key === 'living'
    let e = this.envs.get(key)
    if (!e) {
      const pos = this.nav.near(r.box ? r.px : (x0 + x1) / 2, r.box ? r.py : (y0 + y1) / 2, r.lv) || { x: r.px, y: r.py }; e = { min: v3(xs[0] - m, f, zs[0] - m), max: v3(xs[1] + m, f + (tall ? 6 : 2.95), zs[1] + m), pos: v3(pos.x * this.sx, f + 1.45, pos.y * this.sz) }; if (r.key === 'terrace' || r.name === 'Street front') { e.min.set(-200, f, -200); e.max.set(200, 200, 200) }
      const mats = [...this.H.mats, this.fanM]
      // the same room lit by the sun alone: its glow on walls and ceiling is worked out from this
      if (this.sun.visible) {
        for (let k = 0; k < 6; k++) {
          const d = L.uDayC.value.clone(), ev = L.uEveC.value.clone(), vis = [this.ring, this.tape, this.sky, ...this.H.meshes.filter(o => o.userData.part === 'glass')].map(o => [o, o.visible]), em = mats.map(q => q.emissiveIntensity), si = this.sun.intensity, sk = L.uSunK.value; this.show(1, true); vis.forEach(([o]) => { o.visible = false }); L.uDayC.value.set(0, 0, 0); L.uEveC.value.set(0, 0, 0); L.uSunK.value = 0; this.sun.intensity = this.sunT; mats.forEach(q => { q.envMapIntensity = 0; q.emissiveIntensity = 0 })
          face(this.r, this.scene, this.pcam, this.sprobe, e.pos, k); mats.forEach((q, i) => { q.envMapIntensity = 1; q.emissiveIntensity = em[i] }); vis.forEach(([o, v]) => { o.visible = v }); L.uDayC.value.copy(d); L.uEveC.value.copy(ev); L.uSunK.value = sk; this.sun.intensity = si; yield
        }
        e.sun = this.pm.fromCubemap(this.sprobe.texture)
      }
      for (let k = 0; k < 6; k++) {
        const vis = [this.ring, this.tape].map(o => [o, o.visible]), paper = this.su.uPaper.value, sky = this.sky.position.clone(); this.ring.visible = this.tape.visible = false; this.su.uPaper.value = 0; this.sky.position.copy(e.pos); this.show(1, true); mats.forEach(q => { q.envMapIntensity = 0 }); if (this.shadow) this.r.shadowMap.needsUpdate = true; this.shadow = false
        const se = L.uSunEnv.value, sk = L.uSunK.value; if (e.sun) { L.uSunEnv.value = e.sun.texture; L.uSunK.value = SUNK } else L.uSunK.value = 0; const ev = L.uEveC.value.clone(); L.uEveC.value.set(this.eveT, this.eveT * .97, this.eveT * .92) // lamps may still be fading: measure where they will end up
        face(this.r, this.scene, this.pcam, this.probe, e.pos, k); L.uEveC.value.copy(ev); L.uSunEnv.value = se; L.uSunK.value = sk; mats.forEach(q => { q.envMapIntensity = 1 }); vis.forEach(([o, v]) => { o.visible = v }); this.su.uPaper.value = paper; this.sky.position.copy(sky); yield
      }
      const lum = [], sum = [0, 0, 0], n = this.probe.width, s = Math.min(64, n)
      for (const k of [0, 1, 4, 5]) { const px = new Uint16Array(s * s * 4), a = (n - s) / 2; if (this.sync) this.r.readRenderTargetPixels(this.probe, a, a, s, s, px, k); else { let ok = false; this.r.readRenderTargetPixelsAsync(this.probe, a, a, s, s, px, k).then(() => { ok = true }, () => { ok = true }); while (!ok) yield } for (let i = 0; i < px.length; i += 28) { const c = [half(px[i]), half(px[i + 1]), half(px[i + 2])], l = .3 * c[0] + .59 * c[1] + .11 * c[2]; lum.push(l); if (l > .001) c.forEach((v, q) => { sum[q] += v / (l + .15) }) } }
      lum.sort((a, b) => a - b); const at = q => lum[lum.length * q | 0] + .004, night = this.s.alt < 0, open = OPEN.test(r.key || r.name), want = night ? .46 : open ? .56 : .95 // the middle tone of the room, without letting its bright half burn out
      e.exp = clamp(Math.min(Math.pow(want / at(.5), .85), (night ? 1.05 : open ? 1.05 : 1.72) / at(.75)), .4, 8); const g = (sum[0] + sum[1] + sum[2]) / 3 || 1, hold = night ? .4 : .5; e.wb = v3(...sum.map(v => lerp(1, clamp(g / (v || g), .7, 1.5), hold))); e.wb.multiplyScalar(1 / (.3 * e.wb.x + .59 * e.wb.y + .11 * e.wb.z)); e.rt = this.pm.fromCubemap(this.probe.texture)
      this.envs.set(key, e); if (this.envs.size > 16) { const [k0, old] = this.envs.entries().next().value; if (old !== this.env) { this.envs.delete(k0); old.rt.dispose(); old.sun?.dispose() } }
    }
    this.env = e; L.uBMin.value.copy(e.min); L.uBMax.value.copy(e.max); L.uBPos.value.copy(e.pos); for (const q of [...this.H.mats, this.fanM]) q.envMap = e.rt.texture; L.uSunEnv.value = e.sun ? e.sun.texture : e.rt.texture; L.uSunK.value = e.sun ? SUNK : 0; this.expT = e.exp * (this.gates ? lerp(1, this.room === this.rooms[0] ? .85 : .6, smoothstep(this.s.alt, -2, 8)) : 1); this.wbT = e.wb; if (this.fresh) { this.exp = this.expT; L.uWB.value.copy(e.wb); this.fresh = false } this.dirty = 8
  }
  follow(p) {
    const t = this.sun.target.position, y = p.lv * 3.1 + 1; if (Math.hypot(p.x - t.x, p.y - t.z) > 5 || Math.abs(t.y - y) > .5) { t.set(p.x, y, p.y); this.light(); this.dirty = Math.max(this.dirty, 3) }
    let b = null, bd = 2.3; for (const g of this.gates) if (g.lv === p.lv) { const d = Math.min(Math.hypot(g.x - p.x, g.y - p.y), Math.hypot(g.s.x - p.x, g.s.y - p.y) - .05); if (d < bd) { bd = d; b = g } } if (b?.n !== this.gate) { this.gate = b?.n; this.on.gate?.(b?.n) }
  }
  /** Draw the shadows with everything in place, also while the ceiling is hidden for the view from above. */
  shade(c) {
    this.shadow = false; const vis = [...this.H.meshes, ...this.H.fans, this.H.caps].map(o => [o, o.visible]); this.show(1, true); this.r.shadowMap.needsUpdate = true; this.r.setRenderTarget(this.tiny ||= new THREE.WebGLRenderTarget(1, 1)); this.r.render(this.scene, c); this.r.setRenderTarget(null); for (const [o, v] of vis) o.visible = v
  }
  settle() { this.sync = true; for (const _ of this.work()); this.sync = false; this.job = null }
  show(b, all) { for (const o of this.H.meshes) { const u = o.userData, open = b < .5; o.visible = all || (!(open && u.lv > this.lvl) && !(open && (u.mat === 'lit' || u.mat === 'ceil' || u.mat === 'cove' || u.part === 'furn' && u.mat === 'skirt')) && !(open && this.H.t === 'PH' && this.lvl === 1 && u.lv === 0 && u.part === 'glass')) } for (const f of this.H.fans) f.visible = all || b > .5; this.H.caps.visible = all || b > .5 }
  where(force) {
    const { x, y, lv } = this.p, st = this.nav.onStair(x, y, lv), r = this.rooms.find(q => q.lv === lv && Math.hypot(x - q.px, y - q.py) < .22) || this.rooms.find(q => q.lv === lv && x > q.r[0] - .06 && x < q.r[2] + .06 && y > q.r[1] - .06 && y < q.r[3] + .06) || null, id = st ? 'stair' : r?.id || 'hall'
    if (id !== this.rid || force) { this.rid = id; if (r && r !== this.room || force) { this.room = r || this.room; const k = INNER.test(this.room?.key || this.room?.name || ''); if (k !== this.inner) { this.inner = k; this.light(); this.dirty = 8 } this.stale = force ? .001 : .12 } this.on.room?.(r, st) }
  }
  // ---- pointing
  hit(cx, cy) {
    this.ray.setFromCamera(new THREE.Vector2(cx / this.W * 2 - 1, 1 - cy / this.Hh * 2), this.cam); const h = this.ray.intersectObjects((this.measuring ? this.H.meshes : this.H.solid).filter(o => o.visible && o.userData.mat !== 'curtain' && !/^(leaf|foliage|bloom)/.test(o.userData.mat)), false).find(q => q.distance > .1); if (!h) return null
    const n = h.face.normal.clone().transformDirection(h.object.matrixWorld); if (this.ray.ray.direction.dot(n) > 0) n.negate(); return { p: h.point, n, x: h.point.x * this.sx, y: h.point.z * this.sz, z: h.point.y, d: h.distance }
  }
  /** Where a click would take you: the floor under the pointer, or the nearest free spot to whatever was clicked. */
  spot(h) {
    if (!h) return null; const s = this.nav.st; let lv = h.z > 2.7 && this.H.nav.D.length > 1 ? 1 : 0; if (lv === 0 && s && this.nav.onStair(h.x, h.y, 0)) { const q = this.nav.near(h.x, h.y, 0, .22, .8); return q && { ...q, floor: true } }
    const flat = h.n.y > .8 && Math.abs(h.z - lv * 3.1) < .1, x = h.x + (flat ? 0 : h.n.x * this.sx * .35), y = h.y + (flat ? 0 : h.n.z * this.sz * .35), q = this.nav.near(x, y, lv, .22, 1.6); return q && { ...q, floor: flat }
  }
  hover(cx, cy) { if (this.mode !== 'walk') return; const s = this.spot(this.hit(cx, cy)); this.ring.visible = !!s && !this.measuring; if (s) { const z = this.nav.height(s.x, s.y, s.lv); this.ring.position.set(s.x * this.sx, z + .035, s.y * this.sz); this.ring.material.opacity = s.floor ? .9 : .4 } this.dirty = Math.max(this.dirty, 2) }
  click(cx, cy) {
    const h = this.hit(cx, cy); if (!h) return
    if (this.mode === 'doll') { const lv = this.lvl, r = this.rooms.filter(q => q.lv === lv).map(q => [q, Math.max(q.r[0] - h.x, h.x - q.r[2], q.r[1] - h.y, h.y - q.r[3])]).sort((a, b) => a[1] - b[1])[0]; if (r && r[1] < .4) this.go(r[0]); return }
    if (this.measuring) return this.mark(h)
    if (this.gates && h.n.y < .5) { const lv = h.z > 3 ? 1 : 0, g = this.gates.filter(q => q.lv === lv).map(q => [q, Math.hypot((q.x * .42 + q.lx * .58) - h.x, (q.y * .42 + q.ly * .58) - h.y)]).sort((a, b) => a[1] - b[1])[0]; if (g[1] < 1.5) return g[0].n === this.gate && Math.hypot(g[0].x - this.p.x, g[0].y - this.p.y) < 1 ? this.on.enter?.(g[0].n) : void this.toGate(g[0].n) }
    const s = this.spot(h); if (s) { this.on.input?.(); this.walkTo(s) }
  }
  mark(h) {
    if (this.marks.length === 2) { this.marks = []; this.tape.clear() } const p = h.p.clone().addScaledVector(h.n, .008), ball = new THREE.Mesh(new THREE.SphereGeometry(.022, 16, 12), new THREE.MeshBasicMaterial({ color: '#d2744a', depthTest: false, transparent: true, toneMapped: false })); ball.position.copy(p); ball.renderOrder = 9; this.tape.add(ball); this.marks.push(p)
    if (this.marks.length === 2) { const [a, b] = this.marks, d = a.distanceTo(b), bar = new THREE.Mesh(new THREE.CylinderGeometry(.006, .006, d, 8), new THREE.MeshBasicMaterial({ color: '#d2744a', depthTest: false, transparent: true, toneMapped: false })); bar.position.lerpVectors(a, b, .5); bar.quaternion.setFromUnitVectors(v3(0, 1, 0), b.clone().sub(a).normalize()); bar.renderOrder = 8; this.tape.add(bar); this.tapeLen = d } this.dirty = 8; this.on.mark?.(this.marks.length, this.tapeLen)
  }
  measure(on) { this.measuring = on; this.marks = []; this.tape.clear(); this.ring.visible = false; this.dirty = 8 }
  project(v) { const p = v.clone().project(this.cam); return { x: (p.x * .5 + .5) * this.W, y: (-p.y * .5 + .5) * this.Hh, on: p.z < 1 && Math.abs(p.x) < 1.05 && Math.abs(p.y) < 1.05 } }
  resize() { this.W = innerWidth; this.Hh = innerHeight; this.small = this.W < 900; this.dpr ||= Math.min(devicePixelRatio, this.small ? 1.75 : 1.5); this.r.setPixelRatio(this.dpr); this.r.setSize(this.W, this.Hh, false); this.cam.aspect = this.W / this.Hh; this.dirty = 8 }
  look(dx, dy) { const k = this.cam.fov / this.Hh * Math.PI / 180 * 1.25; if (this.mode === 'doll') { this.orb.az -= dx * .28; this.orb.el = clamp(this.orb.el + dy * .2, 18, 89) } else { this.ty += dx * k; this.tp = clamp(this.tp + dy * k, -1.2, 1.2) } this.dirty = 8 }
  zoomBy(f) { if (this.mode === 'doll') this.orb.z = clamp(this.orb.z * f, .55, 1.5); else this.zoom = clamp(this.zoom * f, .5, 1.2); this.dirty = 8 }
  /** Get every shader ready without freezing the page. */
  async ready() {
    this.light(); this.show(1, true); const r = this.r, off = (sc, c, t) => { r.setRenderTarget(t, 0); const p = r.compileAsync(sc, c); r.setRenderTarget(null); return p }
    await Promise.all([r.compileAsync(this.scene, this.cam), off(this.scene, this.cam, this.probe), off(this.w.scene, this.w.cam, this.out)])
  }
  /** The opening shot: from above, down through the ceiling into the room. */
  enter(r) { this.place(r); this.fresh = true; this.light(); this.eve = this.eveT; this.b = this.calm ? 1 : 0; this.mode = 'walk'; this.orb = { az: (this.sz > 0 ? 24 : 156) - 50, el: 62, z: 1.05 }; this.level(r.lv); this.rid = null; this.where(true); this.settle(); this.stale = 0; this.on.mode?.('walk') }
  frame(dt, t) {
    if (!this.active || !this.H) return false; dt = clamp(dt, 0, .05); let move = false; const damp = (a, b, k) => { const v = lerp(a, b, 1 - Math.exp(-k * dt)); if (Math.abs(v - b) < 1e-4) return b; move = true; return v }
    // route, keys, joystick
    const p = this.p, R = this.route
    if (this.mode === 'walk') {
      if (R) {
        let g = R.q[R.k], dx = g.x - p.x, dy = g.y - p.y, d = Math.hypot(dx, dy); R.v = Math.min(R.sp, R.v + dt * 3.2, .35 + Math.max(0, R.left) * 2.1); let s = R.v * dt, guard = 0
        while (s > 0 && guard++ < 12) { g = R.q[R.k]; if (g.lv !== p.lv) { this.nav.st?.swap ? this.nav.step(p, Math.sign(g.x - p.x) * Math.min(s, .05), 0) : this.nav.step(p, 0, Math.sign(g.y - p.y) * Math.min(s, .05)); s -= .05; R.left -= .05; if (p.lv === g.lv) R.k++; if (R.k >= R.q.length) break; continue } dx = g.x - p.x; dy = g.y - p.y; d = Math.hypot(dx, dy); if (d < .02) { if (++R.k >= R.q.length) break; continue } const e = Math.min(s, d); this.nav.step(p, dx / d * e, dy / d * e); s -= e; R.left -= e; if (Math.hypot(g.x - p.x, g.y - p.y) > d - e * .2 && ++R.stuck > 25) { R.k = R.q.length; break } else if (e === d) R.k++; if (R.k >= R.q.length) break }
        if (R.k < R.q.length) { let a = 1.3, i = R.k, c = p; while (i < R.q.length - 1 && Math.hypot(R.q[i].x - c.x, R.q[i].y - c.y) < a) { a -= Math.hypot(R.q[i].x - c.x, R.q[i].y - c.y); c = R.q[i++] } const L2 = Math.hypot(R.q[i].x - c.x, R.q[i].y - c.y) || 1, q = { x: c.x + (R.q[i].x - c.x) / L2 * Math.min(a, L2), y: c.y + (R.q[i].y - c.y) / L2 * Math.min(a, L2) }; if (R.yaw !== undefined && R.left < 1.1) this.ty = this.yaw + wrap(R.yaw - this.yaw); else if (R.left > .5 && R.len > .9 && !R.free) this.ty = this.yaw + wrap(this.yawTo(p.x, p.y, q.x, q.y) - this.yaw) }
        else { if (R.yaw !== undefined) this.ty = this.yaw + wrap(R.yaw - this.yaw); this.route = null; this.on.arrive?.(true) } move = true
      }
      if (this.gates) this.follow(p)
      const K = this.keys, has = (...a) => a.some(k => K.has(k)); let f = (has('KeyW', 'ArrowUp') ? 1 : 0) - (has('KeyS', 'ArrowDown') ? 1 : 0) - this.joy.y, s = (has('KeyD') ? 1 : 0) - (has('KeyA') ? 1 : 0) + this.joy.x, turn = (has('ArrowLeft', 'KeyQ') ? 1 : 0) - (has('ArrowRight', 'KeyE') ? 1 : 0); if (turn) { this.ty += turn * dt * 1.7; move = true } const n = Math.max(1, Math.hypot(f, s)), sp = (has('ShiftLeft', 'ShiftRight') ? 3.2 : 1.9) / n; if ((f || s) && this.route) this.stop()
      const sn = Math.sin(this.yaw), cs = Math.cos(this.yaw), wx = (-sn * f + cs * s) * sp, wz = (-cs * f - sn * s) * sp; this.v.x = damp(this.v.x, wx * this.sx, 9); this.v.y = damp(this.v.y, wz * this.sz, 9); if (Math.abs(this.v.x) + Math.abs(this.v.y) > .004) this.nav.step(p, this.v.x * dt, this.v.y * dt)
    }
    this.h = damp(this.h, this.nav.height(p.x, p.y, p.lv), 11); this.yaw = damp(this.yaw, this.ty, R ? 3.6 : 16); this.pitch = damp(this.pitch, this.tp, R ? 3 : 16); const sp = Math.hypot(this.v.x, this.v.y) + (R ? R.v : 0); if (sp > .3 && !this.calm) this.bob = (this.bob || 0) + dt * sp * 5.2
    this.cp.set(damp(this.cp.x, p.x * this.sx, 13), this.h + EYE + (sp > .3 && !this.calm ? Math.sin(this.bob || 0) * .008 : 0), damp(this.cp.z, p.y * this.sz, 13)); this.where()
    // camera: walk, dollhouse, and the move between them
    this.b = this.calm ? (this.mode === 'walk' ? 1 : 0) : clamp(this.b + (this.mode === 'walk' ? dt / 1.9 : -dt / 1.5), 0, 1); const tall = this.W / this.Hh < .8, e = this.b < .5 ? 4 * this.b ** 3 : 1 - (-2 * this.b + 2) ** 3 / 2; if (e > 0 && e < 1) move = true
    const inset = this.inset || [0, 0, 0, 0], fx = 1 - (inset[1] + inset[3]) / this.W, fy = 1 - (inset[0] + inset[2]) / this.Hh, fw = (tall ? 80 : 60) * this.zoom, c = this.cam; this.oz = damp(this.oz ?? 1, this.orb.z, 8); this.oa = damp(this.oa ?? this.orb.az, this.orb.az, 7); this.oe = damp(this.oe ?? this.orb.el, this.orb.el, 7); this.ox = damp(this.ox ?? 0, (this.lvl || 0) * 3.1, 5)
    const el = degToRad(this.oe), az = degToRad(this.oa), fd = 28, need = Math.max(((this.box.d * Math.abs(Math.cos(az)) + this.box.w * Math.abs(Math.sin(az))) * Math.sin(el) + 3.2) / 2 / (fy * (this.Hh < 500 ? 1.04 : .86)), (this.box.w * Math.abs(Math.cos(az)) + this.box.d * Math.abs(Math.sin(az))) / 2 / (c.aspect * fx * .92)), dist = need / Math.tan(degToRad(fd / 2)) * this.oz, tx = this.box.cx, ty = this.ox + .9, tz = this.box.cz
    eye.set(tx + Math.sin(az) * Math.cos(el) * dist, ty + Math.sin(el) * dist, tz + Math.cos(az) * Math.cos(el) * dist); m4.lookAt(eye, tgt.set(tx, ty, tz), up); q1.setFromRotationMatrix(m4); eu.set(this.pitch, this.yaw, 0, 'YXZ'); q2.setFromEuler(eu); c.position.lerpVectors(eye, this.cp, e); c.quaternion.slerpQuaternions(q1, q2, smoothstep(e, .15, 1)); c.fov = damp(c.fov, lerp(fd, fw, e), 14); c.near = lerp(1, .06, smoothstep(e, .5, .9)); c.far = 900; c.updateProjectionMatrix(); if (e < 1) { const P = c.projectionMatrix.elements; P[8] -= (inset[3] - inset[1]) / this.W * (1 - e); P[9] -= (inset[2] - inset[0]) / this.Hh * (1 - e); c.projectionMatrixInverse.copy(c.projectionMatrix).invert() } c.updateMatrixWorld(); L.uSoft.value = .22 * (1 - e); this.sun.intensity = this.sunT * lerp(.3, 1, e); this.sky.position.copy(c.position); this.e = e
    this.su.uPaper.value = 1 - smoothstep(e, .55, .95); this.show(e)
    // light easing, reflections, fans
    this.eve = damp(this.eve ?? 0, this.eveT, 5); L.uEveC.value.set(this.eve, this.eve * .97, this.eve * .92); this.su.uView.value = damp(this.su.uView.value, this.mode === 'walk' && this.s.alt > 0 && !this.gates && !OPEN.test(this.room?.key || this.room?.name || '') ? .6 : 1, 2.6); if (this.wbT) L.uWB.value.lerp(this.wbT, 1 - Math.exp(-2.6 * dt)); this.exp = damp(this.exp, (this.expT || 1) * lerp(.95, 1, e), 2.6); this.r.toneMappingExposure = this.exp; if (this.gates) for (const q of this.pics) q.color.setScalar((this.eve > 1.5 ? .62 : .82) / this.exp); for (const m of this.H.mats) { if (m.name === 'lamp') m.emissiveIntensity = .12 + this.eve / 7.8 * 1.5; else if (m.name === 'lit' || m.name === 'cove') m.emissiveIntensity = this.eve / 7.8 * 4 + (this.lm ? .8 : .05) } const am = .09 * (L.uDayC.value.x * .12 + this.eve * .28); this.fanM.emissiveIntensity = clamp(am * 1.6, .02, .6); this.fanM.emissive.set('#e9e4d9').lerp(tmp.set('#ffce94'), clamp(this.eve / 6, 0, 1))
    if (this.stale > 0 && !this.dragging) { this.stale -= dt; if (this.stale <= 0) { this.stale = 0; this.job = this.work() } } else if (this.job && this.job.next().done) this.job = null
    if (!this.calm && !this.small && e > .9 && this.fanOn !== false) { for (const f of this.H.fans) f.userData.spin.rotation.y += dt * 5.5; move = true }
    if (move) this.dirty = Math.max(this.dirty, 2); if (this.dirty <= 0) return false; this.dirty--; if (this.shadow) this.shade(c); this.r.render(this.scene, c)
    if (dt > .046) { if (++this.slow > 40 && this.dpr > .9) { this.slow = 0; this.dpr = Math.max(.9, this.dpr - .2); this.resize() } } else this.slow = Math.max(0, this.slow - 1); return true
  }
  /** Direction you face: 0 north, 90 east. */
  bearing() { const s = -Math.sin(this.yaw), z = -Math.cos(this.yaw); return (Math.atan2(-z, -s) * 180 / Math.PI + 360) % 360 }
}
const tmp = new THREE.Color(), eye = v3(), tgt = v3(), up = v3(0, 1, 0), m4 = new THREE.Matrix4(), q1 = new THREE.Quaternion(), q2 = new THREE.Quaternion(), eu = new THREE.Euler()
const half = h => { const e = h >> 10 & 31, f = h & 1023; return (h >> 15 ? -1 : 1) * (e ? 2 ** (e - 15) * (1 + f / 1024) : 2 ** -14 * f / 1024) }
