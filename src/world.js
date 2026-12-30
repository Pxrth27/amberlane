import * as THREE from 'three'
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js'
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js'
import { mergeGeometries } from 'three/addons/utils/BufferGeometryUtils.js'
import { Materials, U, depthFaded, depthLeaf, depthLite } from './materials.js'
import { QA, QB, B, SRC, SLOTS, LIT, GROUP } from './layout.js'
export { QA, QB, B }
const { lerp, clamp, smoothstep, degToRad } = THREE.MathUtils
const ease = t => t * t * (3 - 2 * t)

/** Render one side of a cube map. */
export function face(r, scene, cam, target, at, f) {
  if (cam.coordinateSystem !== r.coordinateSystem) { cam.coordinateSystem = r.coordinateSystem; cam.updateCoordinateSystem() }
  cam.position.copy(at); cam.updateMatrixWorld(true); const was = r.getRenderTarget(), t = target.texture, m = t.generateMipmaps; t.generateMipmaps = m && f === 5; r.setRenderTarget(target, f); r.clear(); r.render(scene, cam.children[f]); t.generateMipmaps = m; r.setRenderTarget(was)
}
export class World {
  constructor(canvas, onProgress) {
    this.canvas = canvas; this.U = U; this.small = innerWidth < 900; this.lite = this.small || matchMedia('(pointer: coarse)').matches /* phones and tablets get the light model */; this.sunSteps = this.small ? 2 : 5 /* shadow positions an hour */
    const r = this.r = new THREE.WebGLRenderer({ canvas, antialias: true, alpha: true, powerPreference: 'high-performance' })
    r.setClearColor(0, 0); r.toneMapping = THREE.CustomToneMapping; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.shadowMap.autoUpdate = false
    this.dpr = Math.min(devicePixelRatio, this.lite ? 1.5 : 1.6); this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(30, 1, 1, 4000)
    this.sun = new THREE.DirectionalLight('#fff', 3); this.sun.castShadow = true; this.sun.shadow.mapSize.setScalar(this.small ? 1536 : 3072); this.sun.shadow.bias = -.0006; this.sun.shadow.normalBias = .06; this.scene.add(this.sun, this.sun.target)
    this.hemi = new THREE.HemisphereLight('#dfe8f2', '#b9a58f', 1); this.fill = new THREE.DirectionalLight('#ffd9b8', .5); this.fill.position.set(-60, 30, 50); this.scene.add(this.hemi, this.fill)
    this.manager = new THREE.LoadingManager(undefined, (u, n, t) => onProgress?.(n, t)); this.mats = new Materials(this.manager, Math.min(this.small ? 4 : 8, r.capabilities.getMaxAnisotropy()), this.small || this.lite, this.lite)
    this.slots = {}; this.view = { x: 6, y: 15, z: 0, az: 40, el: -12, fov: 50, size: 52, ox: .13, oy: 0 }; this.hour = 9.5; this.sel = { on: 0, target: 0, level: 7, tower: 'A', unit: 0 }; this.hover = -1; this.hi = Array(12).fill(0); this.ptr = { x: 0, y: 0, sx: 0, sy: 0 }; this.spin = { v: 0, cur: 0 }; this.dirty = 8; this.cur = null
    this.env()
  }
  env() {
    // soft studio sky used only for ambient reflections
    const s = new THREE.Scene(); const g = new THREE.SphereGeometry(50, 32, 16); const m = new THREE.ShaderMaterial({ side: THREE.BackSide, vertexShader: 'varying vec3 p; void main(){ p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec3 p; void main(){ vec3 d = normalize(p); float h = d.y; vec3 c = mix(vec3(1.0,.95,.88), vec3(.62,.74,.92), smoothstep(0., .8, h)); c = mix(c, vec3(.52,.46,.40), smoothstep(.05, -.3, h)); c += vec3(3.2,2.7,2.1) * pow(max(dot(d, normalize(vec3(.6,.6,.55))), 0.), 40.); gl_FragColor = vec4(c, 1.); }' }); s.add(new THREE.Mesh(g, m))
    const p = new THREE.PMREMGenerator(this.r); this.scene.environment = p.fromScene(s, .02).texture; p.dispose()
  }
  async load() {
    const gl = new GLTFLoader(this.manager).setMeshoptDecoder(MeshoptDecoder)
    const j = n => fetch(`/data/${n}.json`).then(r => r.json()), data = [j('homes'), j('shell'), j('site'), j('shops').catch(() => ({}))]; this.parts = {}; this.src = SRC
    if (this.lite) return this.loadLite(gl, data)
    const [h, s, t, dh, ds, dt, dp] = await Promise.all([gl.loadAsync('/models/homes.glb'), gl.loadAsync('/models/shell.glb'), gl.loadAsync('/models/site.glb'), ...data])
    this.plans = { ...dh, ...ds, ...dp }; this.shops = dp; this.info = dt; this.L = dt.levels
    for (const g of [h, s, t]) this.unpack(g)
    const textures = new Promise(ok => { this.manager.onLoad = ok; setTimeout(ok, 9000) })
    { // Shop 105 has a solid side towards the passage: seen from the street as well as from inside
      const w = new THREE.BoxGeometry(.14, 3.2, 5.48).translate(12.09, 1.55, 4.91); (this.parts.F1_leaf ||= []).push({ mat: 'beige', geo: w })
    }
    this.building(); this.grounds(); this.surroundings(); this.resize(); this.interiors = {}
    await textures; await this.warm()
  }
  /** Phones: the building comes ready merged from blender/lite.mjs, so there is little to download, prepare and draw. */
  async loadLite(gl, data) {
    const [g, dh, ds, dt, dp] = await Promise.all([gl.loadAsync('/models/s/building.glb'), ...data]); this.plans = { ...dh, ...ds, ...dp }; this.shops = dp; this.info = dt; this.L = dt.levels
    const textures = new Promise(ok => { this.manager.onLoad = ok; setTimeout(ok, 9000) }), leaf = {}, solid = depthLite(), LEAF = { foliage: 'sprig', bloom: 'sprig2' }; this.site = new THREE.Group(); this.city = new THREE.Group(); this.interiors = {}; g.scene.updateMatrixWorld(true)
    for (const top of g.scene.children) top.traverse(o => {
      if (!o.isMesh) return; const n = o.material.name, k = top.name, own = k === 'typ' || k === 'one', a = o.geometry.attributes, shut = n === 'glass' || n === 'railglass' || n === 'glow'
      const mat = this.mats.get(n, own ? { lv: true, faded: true, lit: n === 'glow', ao: a.uv1 ? 'lite' : null, vc: !!a.color } : { ground: k === 'site' ? 'site' : 'city', vc: !!a.color }); let m
      if (own) { const q = new THREE.InstancedBufferGeometry().copy(o.geometry), at = k === 'typ' ? [2, 3, 4, 5, 6, 7, 8] : [0]; q.instanceCount = at.length; q.setAttribute('aI', new THREE.InstancedBufferAttribute(new Float32Array(at), 1)); m = new THREE.Mesh(q, mat); m.castShadow = m.receiveShadow = !shut; m.customDepthMaterial = LEAF[n] ? leaf[n] ||= depthLite(this.mats.map(LEAF[n])) : solid; if (n === 'glass' || n === 'railglass') m.renderOrder = 5; this.scene.add(m) }
      else if (k === 'tree') { const t = dt.place.citytree, d = new THREE.Object3D(); m = new THREE.InstancedMesh(o.geometry, mat, t.length); t.forEach(([x, y, z, r, s], i) => { d.position.set(x, z, -y); d.rotation.y = r; d.scale.setScalar(s); d.updateMatrix(); m.setMatrixAt(i, d.matrix.multiply(o.matrixWorld)) }); m.receiveShadow = true; m.frustumCulled = false; this.city.add(m); return }
      else { m = new THREE.Mesh(o.geometry, mat); m.receiveShadow = true; m.castShadow = k === 'site' ? !['asphalt', 'pavers', 'lawn'].includes(n) : n === 'city'; this[k].add(m) }
      m.matrixAutoUpdate = false; m.matrix.copy(o.matrixWorld); m.frustumCulled = false
    })
    this.scene.add(this.city); this.lamps(this.site); this.resize(); await textures; await this.warm()
  }
  /** Phones fetch the furnished floors when one is opened. This only brings the file closer, without unpacking it. */
  near() { if (this.lite && !this.close) { this.close = true; fetch('/models/s/rooms.glb', { priority: 'low' }).then(r => r.blob()).catch(() => {}) } }
  /** The furnished floors follow once the page is showing, or the moment a floor is opened. */
  furnish() {
    if (this.lite) return this.rooms ||= new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/models/s/rooms.glb').then(async g => { this.unpack(g); const { level, tower } = this.sel; for (const o of Object.values(this.interior(level, tower))) await this.r.compileAsync(o, this.cam, this.scene); this.furnished = true; this.dirty = 8 }).catch(e => { this.rooms = null; console.warn('rooms', e) })
    return this.rooms ||= new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync('/models/rooms.glb').then(async g => { this.unpack(g); this.slot('A10x', this.src.A10, [10], ['furn', 'int']); this.slot('A9x', this.src.A9, [9], ['int']); const it = this.interior(7); for (const o of [...this.slots.A10x.meshes, ...this.slots.A9x.meshes, ...Object.values(it)]) await this.r.compileAsync(o, this.cam, this.scene); this.dirty = 8; this.prepare() }).catch(e => console.warn('rooms', e))
  }
  unpack(g) { g.scene.updateMatrixWorld(true); g.scene.children.forEach(o => { const list = []; o.traverse(m => m.isMesh && list.push({ mat: m.material.name.replace(/\.\d+$/, ''), geo: bake(m) })); this.parts[o.name] = list }) }
  /** The furniture of the two shop floors: fetched the first time one of them is opened. */
  shopFloors(l) {
    const n = `G${l}x`; return (this.fitted ||= [])[l] ||= new GLTFLoader().setMeshoptDecoder(MeshoptDecoder).loadAsync(`/models/${this.lite ? 's/' : ''}shops${l}.glb`).then(async g => { this.unpack(g); this.slot(n, this.src['G' + l], [l], ['furn']); for (const m of this.slots[n].meshes) await this.r.compileAsync(m, this.cam, this.scene); this.dirty = 8 }).catch(e => { this.fitted[l] = null; console.warn('shops', e) })
  }
  /** Draw everything once behind the loading screen, so nothing has to be prepared mid-scroll. */
  async warm() {
    const was = []; this.scene.traverse(o => { was.push([o, o.visible, o.frustumCulled]); o.visible = true; o.frustumCulled = false })
    await this.r.compileAsync(this.scene, this.cam); /* prepared in the background, so the loader keeps moving */ this.r.shadowMap.needsUpdate = true; this.r.render(this.scene, this.cam); for (const [o, v, f] of was) { o.visible = v; o.frustumCulled = f } this.dirty = 8
  }
  /** Merge copies of modules into one geometry per material. src: [[module, sx, sz, x, z]] */
  merge(src, part) {
    const by = {}
    for (const [i, [mod, sx, sz, x, z]] of src.entries()) for (const p of this.parts[`${mod}_${part}`] || []) {
      const k = p.mat + '|' + (part === 'ext' || part === 'int' ? this.lite ? 'rooms' : `${mod}_${part}` : ''); const g = p.geo.clone(); g.applyMatrix4(new THREE.Matrix4().makeScale(sx, 1, sz).setPosition(x, 0, z)); if (sx * sz < 0) flip(g); if (part === 'glow') g.setAttribute('_u', new THREE.BufferAttribute(new Float32Array(g.attributes.position.count).fill(i), 1)); (by[k] ||= []).push(g)
    }
    return Object.entries(by).map(([k, g]) => { const [mat, ao] = k.split('|'); return { mat, ao: ao || null, geo: g.length > 1 ? mergeGeometries(g) : g[0] } })
  }
  /** A slot is a set of instanced meshes that share one matrix buffer and one fade/highlight buffer. */
  slot(name, src, levels, parts = ['ext', 'furn', 'leaf', 'glass', 'glow']) {
    const n = levels.length, M = new THREE.InstancedBufferAttribute(new Float32Array(n * 16), 16), S = new THREE.InstancedBufferAttribute(new Float32Array(n * 2).fill(1), 2), W = new THREE.InstancedBufferAttribute(new Float32Array(n * 2).fill(1), 2), lit = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); M.setUsage(THREE.DynamicDrawUsage)
    const s = this.slots[name] = { levels, M, S, W, lit, meshes: [], tower: name[0] === 'A' ? 'A' : name[0] === 'B' ? 'B' : '' }
    for (const part of parts) for (const { mat, ao, geo } of this.merge(src, part)) {
      const m = new THREE.InstancedMesh(geo, this.mats.get(mat, { ao, vc: part === 'furn', faded: true, lit: part === 'glow' }), n); m.instanceMatrix = M; geo.setAttribute('aState', part === 'glow' ? W : S); if (part === 'glow') geo.setAttribute('aLit', lit); m.frustumCulled = false
      m.castShadow = part !== 'glass' && part !== 'glow'; m.receiveShadow = m.castShadow; m.customDepthMaterial = mat === 'foliage' || mat === 'bloom' ? (this.dl ||= {})[mat] ||= depthLeaf(this.mats.map(mat === 'foliage' ? 'sprig' : 'sprig2')) : depthFaded; if (part === 'glass') m.renderOrder = 5
      this.scene.add(m); s.meshes.push(m)
    }
    levels.forEach((l, i) => this.place(s, i, this.L[l]))
  }
  place(s, i, y, k = 1) { const a = s.M.array, o = i * 16; a.fill(0, o, o + 16); a[o] = a[o + 5] = a[o + 10] = k; a[o + 15] = 1; a[o + 13] = y; s.M.needsUpdate = true }
  building() {
    for (const s of SLOTS) this.slot(...s)
  }
  /** Decide home by home which windows are lit. how(tower, unit, level) gives 0 dark, 1 lit, 2 chosen; shops ask with tower 'S'. */
  lights(how) {
    if (this.lite) { for (const [n, , levels] of SLOTS) if (LIT[n]) { const [tw, ...units] = LIT[n]; for (const l of levels) units.forEach((u, k) => { U.lits.value[(GROUP[n[0]] + l) * 4 + k] = how(tw, u, l) }) } this.dirty = 8; return }
    for (const [n, [tw, ...units]] of Object.entries(LIT)) { const sl = this.slots[n]; sl.levels.forEach((l, i) => units.forEach((u, k) => { sl.lit.array[i * 4 + k] = how(tw, u, l) })); sl.lit.needsUpdate = true }
    this.dirty = 8
  }
  scatter(name, list, opt = {}, k = 1) {
    if (!list?.length) return []
    const d = new THREE.Object3D()
    return this.parts[name].map(({ mat, geo }) => {
      const m = new THREE.InstancedMesh(geo, this.mats.get(opt.mat || mat, opt), list.length); m.castShadow = m.receiveShadow = true; m.frustumCulled = false
      list.forEach(([x, y, z, a, s], i) => { d.position.set(x, z, -y); d.rotation.y = a; d.scale.setScalar(s * k); d.updateMatrix(); m.setMatrixAt(i, d.matrix) }); return m
    })
  }
  grounds() {
    const g = this.site = new THREE.Group(), P = this.info.place, o = { ground: 'site' }
    for (const { mat, geo } of this.parts.SITE) { const m = new THREE.Mesh(geo, this.mats.get(mat, o)); m.receiveShadow = true; m.castShadow = mat !== 'asphalt' && mat !== 'pavers' && mat !== 'lawn'; g.add(m) }
    for (const n of ['tierA', 'tierB', 'round', 'shrub', 'bloom', 'carwhite', 'carsilver', 'cardark', 'suv']) this.scatter(n, P[n], o).forEach(m => g.add(m))
    this.lamps(g)
  }
  lamps(g) {
    const P = this.info.place // light the lamps throw on the ground after dark
    if (P.pool?.length) {
      const pm = this.poolM = new THREE.ShaderMaterial({ transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { k: U.dusk, site: U.site }, vertexShader: 'varying vec2 q; varying float w; attribute float aW; void main(){ q = uv * 2. - 1.; w = aW; gl_Position = projectionMatrix * modelViewMatrix * instanceMatrix * vec4(position, 1.); }', fragmentShader: 'varying vec2 q; varying float w; uniform float k, site; void main(){ float d = dot(q, q); float a = max(0., 1. - d); gl_FragColor = vec4(vec3(1., .62, .32) * a * a * w * k * max(0., 1. - site) * .55, 1.); }' })
      const geo = new THREE.PlaneGeometry(2, 2).rotateX(-Math.PI / 2), m = new THREE.InstancedMesh(geo, pm, P.pool.length), d = new THREE.Object3D(); geo.setAttribute('aW', new THREE.InstancedBufferAttribute(new Float32Array(P.pool.map(p => p[4])), 1)); P.pool.forEach(([x, y, z, rad], i) => { d.position.set(x, z + .04 + (i % 5) * .002, -y); d.scale.set(rad, 1, rad); d.updateMatrix(); m.setMatrixAt(i, d.matrix) }); m.frustumCulled = false; m.renderOrder = 2; g.add(m)
    }
    this.scene.add(g)
    const sh = this.contact = new THREE.Mesh(new THREE.PlaneGeometry(260, 260).rotateX(-Math.PI / 2), new THREE.ShadowMaterial({ opacity: .16, transparent: true })); sh.position.y = -.42; sh.receiveShadow = true; sh.visible = false; this.scene.add(sh)
  }
  surroundings() {
    const g = this.city = new THREE.Group(), o = { ground: 'city' }
    for (const n of ['CITYG', 'CITY']) for (const { mat, geo } of this.parts[n]) { const m = new THREE.Mesh(geo, this.mats.get(mat, o)); m.receiveShadow = true; m.castShadow = n === 'CITY' && mat === 'city'; g.add(m) }
    this.scatter('round', this.info.place.citytree, o).forEach(m => { m.castShadow = !this.small; g.add(m) }); this.scene.add(g)
  }
  /** Furnished version of one level; built the first time it is opened. */
  interior(level, only) {
    const key = level === 0 ? '0' : level === 1 ? '1' : level < 9 ? 't' : String(level), have = this.interiors[key]; if (have && (!this.lite || have[only] || !have.B && !have.more)) return have
    const S = { 0: { A: [...this.src.G0, ...this.src.A0, ...this.src.B0] }, 1: { A: [...this.src.G1, ...this.src.A1, ...this.src.B1] }, t: { A: this.src.Atyp, B: this.src.Btyp }, 9: { A: this.src.A9, B: this.src.B9 }, 10: { A: this.src.A10 } }[key]
    const out = have || {}
    for (const [tw, src] of Object.entries(S)) {
      if (out[tw]) continue; if (this.lite && S.B && tw !== only) { Object.defineProperty(out, 'more', { value: true, configurable: true }); continue } // a phone shows one tower at a time
      const g = new THREE.Group()
      for (const part of ['int', 'furn']) for (const { mat, ao, geo } of this.merge(src, part)) { const m = new THREE.Mesh(geo, this.mats.get(mat, { ao, vc: part === 'furn' || !!geo.attributes.color })); m.castShadow = m.receiveShadow = true; g.add(m) }
      g.visible = false; this.scene.add(g); out[tw] = g
    }
    return (this.interiors[key] = out)
  }
  resize() {
    const w = innerWidth, h = this.canvas.clientHeight || innerHeight; this.small = w < 900; this.w = w; this.h = h; this.r.setPixelRatio(this.dpr); this.r.setSize(w, h, false); this.cam.aspect = w / h; this.dirty = 8
  }
  // ---- camera. size = metres visible top to bottom at the target; ox, oy = where the target sits on screen (0 = centre)
  selKey() {
    const { level, tower, unit, plan } = this.sel, p = this.w < 900 && this.w / this.h < .8, y = this.L[level] + 1, low = level < 2
    const q = (tower === 'A' ? QA : QB)[unit] || [1, 1, 0]; const near = p && !low, half = tower === 'A' ? [7.65, 4.2] : [6.15, 3.8], uz = q[2] + q[1] * half[1], cx = low ? -3.5 : (tower === 'A' ? 0 : B.x) + (near ? q[0] * half[0] : 0), cz = low ? -14 : (tower === 'A' ? 0 : B.z) + (near ? uz : 0)
    const w = low ? 52 : near ? 17 : tower === 'A' ? 32 : 26, d = low ? 54 : near ? 11 : 24, el = 50, az = low ? 30 : (uz > 0 ? (q[0] > 0 ? 20 : -20) : (q[0] > 0 ? 160 : 200))
    const frac = p ? .94 : .8, hpx = p ? .46 : low ? .56 : .68, a = this.w / this.h, r = degToRad(az), W = Math.abs(w * Math.cos(r)) + Math.abs(d * Math.sin(r)), D = (Math.abs(w * Math.sin(r)) + Math.abs(d * Math.cos(r))) * Math.sin(degToRad(el)) + 3
    return { x: cx, y, z: cz, az, el, fov: 16, size: Math.max(W * .9 / (a * frac), D / hpx), ox: 0, oy: p ? .17 : low ? .12 : .085 }
  }
  update(dt, t) {
    const s = this.state, S = this.sel; let moving = false
    const damp = (a, b, k) => { const v = lerp(a, b, 1 - Math.exp(-k * dt)); if (Math.abs(v - b) > 1e-4) moving = true; return Math.abs(v - b) < 1e-4 ? b : v }
    S.on = damp(S.on, S.target, 3.4); this.ptr.sx = damp(this.ptr.sx, this.ptr.x, 3); this.ptr.sy = damp(this.ptr.sy, this.ptr.y, 3); this.spin.cur = damp(this.spin.cur, this.spin.v, 7)
    const was = this.cur ||= { ...this.view }, v = this.view; for (const n in v) was[n] = damp(was[n], v[n], this.snap ? 1e4 : 7); this.snap = false; let k = { ...was }
    if (S.on > 0) { const q = this.selKey(); if (!this.sk) this.sk = { ...q }; for (const n in q) this.sk[n] = damp(this.sk[n], n === 'az' ? q.az + Math.round((this.sk.az - q.az) / 360) * 360 : q[n], 4.2); k = mixKey(k, this.sk, ease(S.on)) } else this.sk = null
    const az = degToRad(k.az + this.ptr.sx * -1.6 + this.spin.cur), el = degToRad(clamp(k.el + this.ptr.sy * .8, -20, 89.5)), dist = k.size / 2 / Math.tan(degToRad(k.fov / 2)), c = this.cam
    c.fov = k.fov; c.near = Math.max(1, dist - 420); c.far = dist + 900; c.position.set(k.x + Math.sin(az) * Math.cos(el) * dist, Math.max(1.4, k.y + Math.sin(el) * dist), k.z + Math.cos(az) * Math.cos(el) * dist); c.up.set(0, 1, 0); c.lookAt(k.x, k.y, k.z); c.setViewOffset(this.w, this.h, -k.ox * this.w, k.oy * this.h, this.w, this.h); c.updateMatrixWorld()
    // the hour: sun, sky light, haze and the lamps behind the windows
    const sel = S.on, h = this.now = damp(this.now ?? this.hour, this.hour, 5)
    if (this.plain !== undefined) this.studio(this.plain); else this.daylight(h)
    U.city.value = 1; U.site.value = 0; U.real.value = 1.6; U.reach.value = 4000; U.centre.value.set(0, -12); U.pick.value = damp(U.pick.value, this.pickOn ? 1 : 0, 5)
    this.city.visible = this.site.visible = true; this.contact.visible = false
    const sc = this.sun.shadow.camera, R = sel > .5 ? 40 : 72; if (this.R !== R) { this.R = R; sc.left = sc.bottom = -R; sc.right = sc.top = R; sc.near = 10; sc.far = 320; sc.updateProjectionMatrix(); moving = true }
    // floors
    const hot = this.hover >= 0 && !S.target; U.dim.value = damp(U.dim.value, hot ? 1 : 0, 9); for (let i = 0; i < 12; i++) this.hi[i] = damp(this.hi[i], i === this.hover ? 1 : 0, 12)
    const e = ease(sel), low = S.level < 2
    for (const sl of Object.values(this.slots)) sl.levels.forEach((l, i) => {
      const lv = l, own = lv === S.level, above = lv > S.level
      const gap = above ? 1 + (lv - S.level) * .16 : 0, y = this.L[l] + (above ? (6 + gap * 9) * e : 0)
      const f = above ? 1 - smoothstep(sel, .02, .55) : 1; this.place(sl, i, y, f <= 0 ? 0 : 1); sl.S.array[i * 2] = f; sl.S.array[i * 2 + 1] = this.hi[Math.min(10, Math.floor(l))]; sl.W.array[i * 2] = own ? 1 - smoothstep(sel, .05, .4) : f; sl.W.array[i * 2 + 1] = sl.S.array[i * 2 + 1]; sl.S.needsUpdate = sl.W.needsUpdate = true
    })
    if (this.lite) { const V = U.lv.value; for (let l = 0; l < 12; l++) { const above = l > S.level, own = l === S.level, y = this.L[l] + (above ? (6 + (1 + (l - S.level) * .16) * 9) * e : 0), f = above ? 1 - smoothstep(sel, .02, .55) : 1; for (let g = 0; g < 48; g += 12) { const o = (g + l) * 4; V[o] = y; V[o + 1] = g === GROUP.X && own && S.on > .02 && this.furnished ? 0 : f; V[o + 2] = this.hi[Math.min(10, l)]; V[o + 3] = own ? 1 - smoothstep(sel, .05, .4) : f } } }
    for (const x of ['G0x', 'G1x']) { const sl = this.slots[x]; if (sl) for (const m of sl.meshes) m.visible = S.on > .02 && S.level === sl.levels[0] } // indoors, so only drawn when the floor is open
    for (const x of ['A10x', 'A9x']) { const sl = this.slots[x]; if (sl && S.on > .02 && sl.levels[0] === S.level) this.place(sl, 0, 0, 0) }
    for (const set of Object.values(this.interiors)) for (const g of Object.values(set)) g.visible = false
    if (sel > .02 && (this.furnished || this.slots.A9x)) { for (const [t, g] of Object.entries(this.interior(S.level, S.tower))) { if (this.lite && t !== S.tower && S.level > 1) continue; g.position.y = this.L[S.level]; g.visible = true } }
    if (moving) this.dirty = 6
  }
  /** Light for one moment of the day, mixed from the hours in DAY. */
  daylight(h) {
    let i = 0; while (i < DAY.length - 2 && DAY[i + 1].h < h) i++; const a = DAY[i], b = DAY[i + 1], t = smoothstep(h, a.h, b.h), t2 = smoothstep(Math.round(h * this.sunSteps) / this.sunSteps, a.h, b.h), n = k => lerp(a[k], b[k], t), c = (o, k) => o.set(a[k]).lerp(tmp.set(b[k]), t)
    this.aim(lerp(a.az, b.az, t2), lerp(a.el, b.el, t2)); c(this.sun.color, 'sun'); this.sun.intensity = n('power'); c(this.hemi.color, 'up'); c(this.hemi.groundColor, 'down'); this.hemi.intensity = n('amb'); this.fill.intensity = n('fill'); c(this.fill.color, 'fillc'); this.scene.environmentIntensity = n('env'); this.r.toneMappingExposure = n('exp'); U.dusk.value = n('dusk'); c(U.haze.value, 'haze')
    if (this.onSky && Math.abs((this.skyAt ?? 99) - h) > .008) { this.skyAt = h; this.onSky(['s0', 's1', 's2'].map(k => '#' + c(tmp2, k).getHexString()), n('stars'), h) }
  }
  aim(az, el) { const A = degToRad(az), E = degToRad(el); this.sun.target.position.set(0, 14, -12); this.sun.position.set(Math.sin(A) * Math.cos(E) * 120, 14 + Math.sin(E) * 120, -12 + Math.cos(A) * Math.cos(E) * 120) }
  /** The two fixed lights the views through the windows were balanced for: 0 noon, 1 dusk. */
  studio(dusk) {
    U.dusk.value = dusk; this.aim(lerp(48, 102, dusk), lerp(48, 24, dusk))
    this.sun.color.set('#fff1dc').lerp(tmp.set('#ff9a5c'), dusk); this.sun.intensity = lerp(5.0, 1.9, dusk); this.hemi.color.set('#e8eff7').lerp(tmp.set('#8291b8'), dusk); this.hemi.groundColor.set('#c9b69f').lerp(tmp.set('#a8664a'), dusk); this.hemi.intensity = lerp(.62, .72, dusk); this.fill.intensity = lerp(.28, .42, dusk); this.fill.color.set('#ffe6cc').lerp(tmp.set('#ffb084'), dusk); this.scene.environmentIntensity = lerp(.48, .22, dusk); this.r.toneMappingExposure = lerp(1.62, 1.75, dusk)
  }
  /** Shadows are only drawn again when the sun, the floors or what stands around them change, not when the camera moves. */
  shadowKey() { const p = this.sun.position, S = this.sel, h = this.interiors; return [p.x.toFixed(1), p.y.toFixed(1), this.R, S.on.toFixed(3), S.level, S.tower, this.city.visible, this.site.visible, !!this.slots.A9x, this.furnished, !this.lite && this.dirty > 6].join() }
  render() {
    if (this.dirty <= 0) return false; this.dirty--; const sk = this.shadowKey(); if (sk !== this.sKey) { this.sKey = sk; this.r.shadowMap.needsUpdate = true } this.r.render(this.scene, this.cam); this.pace(); return true
  }
  /** If this device cannot keep up, draw a little less sharp rather than less smoothly. */
  pace() {
    const t = performance.now(), d = t - (this.drawn || 0); this.drawn = t; if (d > 250 || t < (this.since ||= t + 4000)) { this.beat = null; return } // not while the page is still settling
    const b = this.beat ||= { n: 0, slow: 0 }; if (d > (this.dpr > 1.2 ? 24 : 37)) b.slow++; if (++b.n < 40) return; const late = b.slow / b.n; this.beat = null; if (late > .5 && this.dpr > .9) { this.dpr = Math.max(.85, this.dpr - .25); this.resize() }
  }
  /** Photograph the surroundings from inside one home, for the view through its windows. One cube face per step, so it can be spread over frames. */
  /** While the visitor reads: get the shaders ready that later parts of the page and the view outside a window need, one at a time, so neither stalls. */
  async prepare() {
    const idle = () => new Promise(q => (window.requestIdleCallback || (f => setTimeout(f, 60)))(q, { timeout: 200 })), one = new Map(), t = new THREE.WebGLCubeRenderTarget(4, { type: THREE.HalfFloatType }); await new Promise(q => setTimeout(q, 300))
    this.scene.traverse(o => { for (const m of [o.material].flat()) if (m && !one.has(m)) one.set(m, o) })
    const all = [...new Set(one.values())], fresh = all.filter(o => [o.material].flat().some(m => !this.r.properties.get(m).currentProgram))
    for (const [set, to] of [[fresh, null], [all, t]]) for (const o of set) {
      await idle(); const was = this.r.getRenderTarget(); if (to) this.r.setRenderTarget(to, 0); const p = this.r.compileAsync(o, this.cam, this.scene); if (to) this.r.setRenderTarget(was); await p
      await idle(); for (const m of [o.material].flat()) this.r.properties.get(m).currentProgram?.getUniforms() // the slow part of a first use
    }
    t.dispose(); import('./tour.js')
  }
  *capture({ level, tower, at, shop }, cube, dusk) {
    const hid = []; for (const [n, sl] of Object.entries(this.slots)) if (shop || n[0] === tower && n !== 'G' || level === 1 && (n === 'G1' || n === 'G1x' || n === 'G2')) hid.push(...sl.meshes)
    this.cube ||= new THREE.CubeCamera(.4, 1500, cube)
    for (let f = 0; f < 6; f++) {
      const S = this.sel, was = [S.on, S.target, this.hover, U.pick.value]; S.on = S.target = 0; this.hover = -1; this.plain = dusk ? 1 : 0; this.update(0, 0); U.pick.value = 0
      U.dusk.value = dusk ? 1 : 0; U.city.value = 1; U.site.value = 0; U.real.value = 1; U.reach.value = 4000; U.dim.value = 0; U.haze.value.set(dusk ? '#4a3a3c' : '#cfdbe2'); this.city.visible = this.site.visible = true; this.contact.visible = false
      if (this.lite) { const off = g => { for (let l = 0; l < 12; l++) U.lv.value[(g + l) * 4 + 1] = U.lv.value[(g + l) * 4 + 3] = 0 }; if (shop) Object.values(GROUP).forEach(off); else { off(GROUP[tower]); if (tower === 'A') off(GROUP.X); if (level === 1) for (const l of [1, 2]) U.lv.value[(GROUP.G + l) * 4 + 1] = U.lv.value[(GROUP.G + l) * 4 + 3] = 0 } }
      const seen = hid.map(m => m.visible); for (const m of hid) m.visible = false
      const sc = this.sun.shadow.camera; sc.left = sc.bottom = -70; sc.right = sc.top = 70; sc.near = 10; sc.far = 320; sc.updateProjectionMatrix(); this.R = 0
      const env = this.scene.environmentIntensity; if (dusk) this.scene.environmentIntensity = .12; if (!f) this.r.shadowMap.needsUpdate = true; face(this.r, this.scene, this.cube, cube, at, f); this.scene.environmentIntensity = env
      hid.forEach((m, i) => { m.visible = seen[i] }); this.plain = undefined; this.skyAt = undefined; [S.on, S.target, this.hover, U.pick.value] = was; this.dirty = 8; yield
    }
  }
  project(v) { const p = v.clone().project(this.cam); return { x: (p.x * .5 + .5) * this.w, y: (-p.y * .5 + .5) * this.h } }
  point(x, y, level) { return new THREE.Vector3(x, this.L[level] + .9, y) }
  roomPoint(unit, room, level = this.sel.level, tower = this.sel.tower) { const [sx, sz, z] = (tower === 'A' ? QA : QB)[unit]; return new THREE.Vector3((tower === 'A' ? 0 : B.x) + room.x * sx, this.L[level] + .9, (tower === 'A' ? 0 : B.z) + z + room.y * sz) }
  /** Which floor is under the pointer? Tests simple boxes, not the mesh. */
  pick(x, y) {
    const r = new THREE.Raycaster(); r.setFromCamera(new THREE.Vector2(x / this.w * 2 - 1, 1 - y / this.h * 2), this.cam); let best = null; const b = new THREE.Box3(), v = new THREE.Vector3()
    for (let l = 0; l < 11; l++) for (const box of l < 2 ? [[-22.8, -39.5, 15.8, 11.2]] : [[-15.9, -11.2, 15.9, 11.2], ...(l < 10 ? [[-9.3, -40, l === 9 ? 3 : 15.3, -19.4]] : [])]) { b.min.set(box[0], this.L[l], box[1]); b.max.set(box[2], this.L[l + 1], box[3]); if (r.ray.intersectBox(b, v)) { const d = v.distanceTo(r.ray.origin); if (!best || d < best.d) { const tower = box[1] === -40 ? 'B' : 'A', q = tower === 'A' ? QA : QB, x = v.x - (tower === 'B' ? B.x : 0), z = v.z - (tower === 'B' ? B.z : 0); best = { d, l, tower, unit: q.findIndex(([sx, sz, oz]) => sx * x > 0 && (oz + 4 * sz) * z > 0) } } } }
    return best
  }
}
const tmp = new THREE.Color(), tmp2 = new THREE.Color()
// One day at the building. az, el: where the sun stands; s0 to s2: the sky from the top down.
const DAY = [
  { h: 9.5, az: 108, el: 30, sun: '#ffe9cc', power: 4.2, up: '#dfeaf6', down: '#c9b69f', amb: .82, fill: .42, fillc: '#ffe6cc', env: .5, exp: 1.62, dusk: 0, haze: '#d6e0e4', s0: '#74a5cf', s1: '#b4d0df', s2: '#efe9da', stars: 0 },
  { h: 12.5, az: 74, el: 46, sun: '#fff3e2', power: 5, up: '#e8eff7', down: '#c9b69f', amb: .64, fill: .28, fillc: '#ffe6cc', env: .48, exp: 1.62, dusk: 0, haze: '#cfdbe2', s0: '#5e98cb', s1: '#9fc5de', s2: '#dfe9ea', stars: 0 },
  { h: 16, az: 46, el: 32, sun: '#ffe3ba', power: 4.8, up: '#dde4ef', down: '#c9a987', amb: .62, fill: .3, fillc: '#ffdcb4', env: .44, exp: 1.62, dusk: .04, haze: '#dcd9cb', s0: '#6f9cc4', s1: '#b9cbd0', s2: '#f2dfbf', stars: 0 },
  { h: 17.9, az: 30, el: 15, sun: '#ffb474', power: 3.9, up: '#b3bdd8', down: '#bb8a66', amb: .68, fill: .4, fillc: '#ffb084', env: .32, exp: 1.66, dusk: .42, haze: '#e3b28c', s0: '#54749f', s1: '#d3a595', s2: '#f7b56f', stars: 0 },
  { h: 18.8, az: 22, el: 10, sun: '#ff8d56', power: 1.7, up: '#7f8fbd', down: '#8f5a4c', amb: .66, fill: .34, fillc: '#ff9c78', env: .2, exp: 1.7, dusk: .92, haze: '#8f6470', s0: '#1f2a57', s1: '#71507a', s2: '#e08a62', stars: .35 },
  { h: 20.6, az: 62, el: 48, sun: '#93a9e6', power: .95, up: '#4d5f9c', down: '#4d3d52', amb: .56, fill: .12, fillc: '#ffb084', env: .13, exp: 1.7, dusk: 1, haze: '#2f2d4e', s0: '#0a1230', s1: '#18214c', s2: '#463a62', stars: 1 }]
const mixKey = (a, b, t) => { const o = {}; for (const n in a) o[n] = lerp(a[n], b[n], t); o.size = Math.exp(lerp(Math.log(a.size), Math.log(b.size), t)); o.fov = Math.exp(lerp(Math.log(a.fov), Math.log(b.fov), t)); return o }
/** Expand quantised attributes to floats in world space so copies can be transformed and merged. */
function bake(m) {
  const g = new THREE.BufferGeometry(), src = m.geometry
  for (const n of ['position', 'normal', 'uv', 'uv1', 'color', '_rm']) { const a = src.getAttribute(n); if (!a) continue; const k = n === 'color' ? 3 : a.itemSize, f = new Float32Array(a.count * k), d = a.isInterleavedBufferAttribute ? a.data.array : a.array, st = a.isInterleavedBufferAttribute ? a.data.stride : a.itemSize, o = a.offset || 0, u = a.normalized ? 1 / ({ Int8Array: 127, Uint8Array: 255, Int16Array: 32767, Uint16Array: 65535 }[d.constructor.name] || 1) : 1; for (let i = 0; i < a.count; i++) for (let c = 0; c < k; c++) f[i * k + c] = Math.max(-1e9, d[i * st + o + c] * u); g.setAttribute(n, new THREE.BufferAttribute(f, k)) }
  if (src.index) g.setIndex(Array.from(src.index.array)); else g.setIndex([...Array(src.attributes.position.count).keys()]); g.applyMatrix4(m.matrixWorld); return g
}
function flip(g) { const i = g.index.array; for (let k = 0; k < i.length; k += 3) { const t = i[k]; i[k] = i[k + 2]; i[k + 2] = t } }
