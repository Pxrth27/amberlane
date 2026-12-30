import * as THREE from 'three'
// name: [texture, tint, roughness, metalness, normal strength]. Same list as MATS in blender/kit.py
export const T = {
  terracotta: ['clay', '#8f7261', .86, 0, .8], beige: ['stucco', '#f1ebe0', .94, 0, .9], bronze: ['flamed', '#77706a', .82, 0, .8], frame: [0, '#2a2725', .42, .5], groove: [0, '#3b2a22', .95, 0],
  teakpanel: ['teakpanel', '#ffffff', .62, 0, .9], steel: [0, '#c3c1bc', .28, 1], chrome: [0, '#d8dadb', .09, 1], louver: [0, '#8b7f72', .5, .3], sill: ['flamed', '#d8d2c8', .7, 0, .4],
  white: ['paint', '#efebe3', .88, 0, .6], accent: ['paint', '#b5a693', .88, 0, .6], cap: [0, '#e3dccf', .9, 0], slab: ['concrete', '#e4dfd6', .9, 0, .6], lacq: ['paint', '#e2dbcf', .42, 0, .08], lacq2: ['paint', '#8b8c7d', .42, 0, .08],
  skirt: ['paint', '#f3efe7', .6, 0, .2], ceil: ['paint', '#f6f3ed', .95, 0, .5], cove: [0, '#ffe2b8', .8, 0],
  vitrified: ['vitrified', '#ffffff', .30, 0, 1], floorwood: ['floorwood', '#ffffff', .5, 0, 1], bathtile: ['bathtile', '#ffffff', .38, 0, 1], bathfloor: ['bathfloor', '#ffffff', .55, 0, 1], splash: ['splash', '#ffffff', .2, 0, 1], marble: ['marble', '#ffffff', .2, 0, 0],
  deck: ['deck', '#ffffff', .68, 0, 1], oak: ['oak', '#ffffff', .5, 0, 1], walnut: ['walnut', '#ffffff', .46, 0, 1], granite: ['granite', '#ffffff', .2, 0, .5], counter: ['marble', '#f4f1eb', .25, 0, 0], ceramic: [0, '#f8f7f3', .1, 0],
  fabric: ['fabric', '#d9cfbf', .97, 0, 1], linen: ['linen', '#f6f2ea', .96, 0, 1], throw: ['fabric', '#a3654a', .97, 0, 1], sage: ['linen', '#8a917a', .97, 0, 1], headb: ['fabric', '#b6a893', .97, 0, 1],
  rug: ['rug', '#ffffff', 1, 0, 1], black: [0, '#1b1a19', .4, .2], screen: [0, '#08090a', .08, 0], brass: [0, '#d3b078', .27, 1], plate: [0, '#f3f1ec', .35, 0], mirror: [0, '#eef0f0', .03, 1], lamp: ['linen', '#fff0d6', .85, 0, .6],
  art: ['art', '#ffffff', .9, 0, 1], art2: ['art2', '#ffffff', .9, 0, 1], curtain: ['linen', '#e6ddcd', .97, 0, 1], paper: [0, '#f1ece0', .95, 0], fruit: [0, '#c8742c', .5, 0],
  navy: [0, '#33485a', 0.5, 0], mustard: [0, '#cf9c45', 0.5, 0], blush: [0, '#d7a08e', 0.5, 0], teal: [0, '#5c857d', 0.5, 0], brick: [0, '#a9503c', 0.5, 0], cream: [0, '#efe5d2', 0.5, 0], crust: [0, '#c08a4e', 0.75, 0], leather: [0, '#7a4b30', 0.42, 0],
  leaf: [0, '#4d6b34', .55, 0], leaf2: [0, '#6c8a48', .55, 0], flower: [0, '#d98fb0', .7, 0], foliage: ['sprig', '#ffffff', .8, 0], bloom: ['sprig2', '#ffffff', .8, 0], shade: [0, '#3f3a36', 1, 0], soil: [0, '#4a3a2c', 1, 0], bark: [0, '#6a5a4a', .95, 0],
  pot: ['concrete', '#d6c8b4', .8, 0, .8], terrazzo: ['terrazzo', '#ffffff', .42, 0, 0], lawn: ['grass', '#ffffff', 1, 0, 1],
  asphalt: ['asphalt', '#ffffff', .95, 0, .8], pavers: ['pavers', '#ffffff', .9, 0, .9], kerb: ['concrete', '#d5d0c6', .9, 0, .8], paintline: [0, '#d9d5c8', .85, 0], tactile: [0, '#b08d3e', .85, 0],
  carwhite: [0, '#dcdcd9', .28, .1], carsilver: [0, '#9a9c9d', .3, .5], cardark: [0, '#33373c', .28, .4], carglass: [0, '#14181b', .06, .1], tyre: [0, '#1a1918', .9, 0], tail: [0, '#7d1512', .3, 0],
  city: [0, '#efede8', 1, 0], cityleaf: [0, '#d9d6cd', 1, 0], citydark: [0, '#dedbd4', 1, 0], cityroad: [0, '#dfdcd5', 1, 0], cityground: [0, '#eceae4', 1, 0], cityline: [0, '#f8f6f1', 1, 0], yellow: [0, '#c99a3a', .7, 0], water: [0, '#8fb3bd', .1, 0], lit: [0, '#ffdca8', .8, 0],
}
/** One picture holds the surface: red and green are the normal, blue is roughness (0.5 = as listed above). */
export function packed(s) {
  s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness;\n#ifdef USE_NORMALMAP_TANGENTSPACE\nvec3 surf = texture2D(normalMap, vNormalMapUv).xyz; roughnessFactor = clamp(roughnessFactor * surf.b * 2., .03, 1.);\n#endif`)
    .replace('#include <normal_fragment_maps>', `#ifdef USE_NORMALMAP_TANGENTSPACE\nvec3 mapN = vec3(surf.xy * 2. - 1., 0.); mapN.z = sqrt(max(0., 1. - dot(mapN.xy, mapN.xy))); mapN.xy *= normalScale; normal = normalize(tbn * mapN);\n#endif`)
}
// Photographic response: AgX with a little more contrast, so bright windows roll off instead of clipping
THREE.ShaderChunk.tonemapping_pars_fragment = THREE.ShaderChunk.tonemapping_pars_fragment.replace(/vec3 CustomToneMapping\( vec3 color \) \{ return color; \}/, () => {
  const src = THREE.ShaderChunk.tonemapping_pars_fragment, a = src.indexOf('vec3 AgXToneMapping'), b = src.indexOf('vec3 NeutralToneMapping') < 0 ? src.length : src.lastIndexOf('}', src.indexOf('vec3 NeutralToneMapping')) + 1
  return src.slice(a, b).replace('AgXToneMapping', 'CustomToneMapping').replace('color = AgXOutsetMatrix * color;', 'color = pow(max(color, 0.), vec3(1.27)); { float g = dot(color, vec3(.2126, .7152, .0722)); color = max(g + (color - g) * 1.19, 0.); } color = AgXOutsetMatrix * color;')
})
const LEAFY = new Set(['foliage', 'bloom']), MACRO = { beige: [.10, 1], terracotta: [.10, .6], bronze: [.10, .4], slab: [.12, .5], asphalt: [.16, 0], pavers: [.12, 0], lawn: [.22, 0], kerb: [.1, 0], teakpanel: [.10, 0] }
const DOUBLE = new Set(['foliage', 'bloom', 'cityleaf', 'leaf', 'leaf2', 'flower', 'curtain', 'lamp', 'bark', 'screen', 'shade'])
// shared animated uniforms
export const U = { dusk: { value: 1 }, site: { value: 0 }, city: { value: 0 }, reach: { value: 60 }, centre: { value: new THREE.Vector2() }, dim: { value: 0 }, pick: { value: 0 }, time: { value: 0 }, real: { value: 0 }, haze: { value: new THREE.Color('#d8dfe0') } }
// colours of the neighbourhood when it is seen through a window
const REAL = { city: '#d6cdbd', citydark: '#9c948a', cityleaf: '#5f7d3f', cityground: '#8f8a63', cityroad: '#6b6965', cityline: '#cfc8ba' }
const PAPER = new THREE.Color('#f0efea') // compared after output conversion, so kept as display values
const paper = `vec3(${[240, 239, 234].map(v => (v / 255).toFixed(4)).join(',')})`

/** What the other floors fade towards while one is pointed at: morning haze, or night. */
const MIST = d => `mix(vec3(.80, .86, .89), vec3(.10, .12, .22), ${d})`
const HEAD_V = `#ifdef FADED\nattribute vec2 aState; varying vec2 vState;\n#endif\nvarying vec3 vW;`
const BODY_V = `#ifdef FADED\nvState = aState;\n#endif\nvec4 wq = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nwq = instanceMatrix * wq;\n#endif\nvW = (modelMatrix * wq).xyz;`
const DITHER = `#ifdef FADED\nfloat ign = fract(52.9829189 * fract(dot(gl_FragCoord.xy, vec2(.06711056, .00583715))));\nif (vState.x < .999 && vState.x <= ign) discard;\n#endif`

/** Slow changes over metres so no surface repeats: tone drift, and faint rain marks on walls. */
function macro(n) {
  const k = MACRO[n]; if (!k) return ''
  return `\n{ vec3 wn = normalize(cross(dFdx(vW), dFdy(vW))); bool up = abs(wn.y) > .6; vec2 q = up ? vW.xz : vec2(vW.x + vW.z, vW.y); float a = vn(q * .37) * .6 + vn(q * 1.3 + 7.) * .4; float d = ${k[0].toFixed(2)} * (a - .5) * 2.; ${k[1] ? `if (!up) d -= ${(k[1] * .10).toFixed(3)} * smoothstep(.45, .95, vn(vec2(q.x * 4.6, q.y * .32)));` : ''} diffuseColor.rgb *= 1. + d; }`
}
function patch(m, { faded, ground }, name = '') {
  const tone = new THREE.Color(REAL[name] || '#ffffff')
  m.defines = { ...m.defines, ...(faded ? { FADED: '' } : {}) }
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, { uDim: U.dim, uSite: U.site, uCity: U.city, uReach: U.reach, uCentre: U.centre, uReal: U.real, uHaze: U.haze, uTone: { value: tone }, uDusk2: U.dusk })
    packed(s); s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${HEAD_V}`).replace('#include <project_vertex>', `#include <project_vertex>\n${BODY_V}`)
    s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\n#ifdef FADED\nvarying vec2 vState;\n#endif\nvarying vec3 vW; uniform float uDim, uSite, uCity, uReach, uReal, uDusk2; uniform vec2 uCentre; uniform vec3 uHaze, uTone; float hash2(vec2 p){ return fract(sin(dot(p, vec2(12.98, 78.23))) * 43758.54); } float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash2(i), hash2(i + vec2(1., 0.)), f.x), mix(hash2(i + vec2(0., 1.)), hash2(i + 1.), f.x), f.y); }`)
      .replace('#include <map_fragment>', `${DITHER}\n#include <map_fragment>${macro(name)}`)
    if (LEAFY.has(name)) s.fragmentShader = s.fragmentShader.replace('#include <alphatest_fragment>', 'diffuseColor.a = clamp((diffuseColor.a - .42) / max(fwidth(diffuseColor.a), .02) + .5, 0., 1.); if (diffuseColor.a < .5) discard; diffuseColor.a = 1.; diffuseColor.rgb *= .50 + .34 * hash2(floor(vW.xz * 1.3)) + .10 * vn(vW.xz * 2. + vW.y);').replace('#include <emissivemap_fragment>', 'normal = normalize(mix(normal, (viewMatrix * vec4(0., 1., 0., 0.)).xyz, .62)); totalEmissiveRadiance += diffuseColor.rgb * mix(.05, .01, uDusk2);')
    if (name === 'lit' || name === 'lamp' || name === 'tail') s.fragmentShader = s.fragmentShader.replace('#include <emissivemap_fragment>', `totalEmissiveRadiance += ${name === 'tail' ? 'vec3(1., .05, .03) * uDusk2 * .8' : 'vec3(1., .66, .34) * (.12 + 4.2 * uDusk2)'};`)
    let end = ''
    if (faded) end = `gl_FragColor.rgb = mix(gl_FragColor.rgb, ${MIST('uDusk2')}, uDim * (1. - vState.y) * .5);`
    if (ground === 'site') end = `float lum = dot(gl_FragColor.rgb, vec3(.3, .59, .11)); vec3 pale = ${paper} * (.80 + .22 * smoothstep(.05, .75, lum)); gl_FragColor.rgb = mix(gl_FragColor.rgb, pale, uSite); gl_FragColor.rgb = mix(gl_FragColor.rgb, ${paper}, smoothstep(1., 2., uSite)); gl_FragColor.rgb = mix(gl_FragColor.rgb, ${paper}, step(.5, uSite) * smoothstep(uReach * .75, uReach * 1.6, distance(vW.xz, uCentre)));`
    if (ground === 'city' && LEAFY.has(name)) end = `gl_FragColor.rgb = vec3(.62 + .5 * dot(gl_FragColor.rgb, vec3(.3, .59, .11)));`; if (ground === 'city') end += `float hz = smoothstep(uReach * .55, uReach * 1.55, distance(vW.xz, uCentre)); float low = 1. - .10 * (1. - smoothstep(0., 7., vW.y)); gl_FragColor.rgb = mix(${paper}, (1. - pow(1. - clamp(gl_FragColor.rgb, 0., 1.), vec3(1.55))) * low, uCity * (1. - hz));`
    // the same city in natural colour, with rows of windows, for the view from inside a home (written in linear light)
    const real = `if (uReal > .5) { if (uReal > 1.5) gl_FragColor.rgb = pow(max(gl_FragColor.rgb, 0.), vec3(2.2)); ${ground === 'city' ? `vec3 fn = normalize(cross(dFdx(vW), dFdy(vW))); float side = 1. - step(.5, abs(fn.y)); vec3 base = ${LEAFY.has(name) ? 'gl_FragColor.rgb' : 'pow(max(gl_FragColor.rgb, 0.), vec3(1.)) * uTone'}; vec2 blk = floor(vW.xz / 40.); ${name === 'city' ? `float al = abs(fn.x) > abs(fn.z) ? vW.z : vW.x; float hb = hash2(blk); base *= mix(vec3(1.02, .97, .90), vec3(.92, .95, .98), hb) * (.80 + .36 * hash2(blk + 3.)); base *= .93 + .14 * vn(vec2(al * .5, vW.y * .35));
      vec2 f = fract(vec2(al / 3.4, vW.y / 3.2)), cell = vec2(floor(al / 3.4), floor(vW.y / 3.2)); float fw = max(fwidth(al) / 3.4, fwidth(vW.y) / 3.2) + .004; float wx = smoothstep(.20 - fw, .20 + fw, f.x) * (1. - smoothstep(.80 - fw, .80 + fw, f.x)), wy = smoothstep(.30 - fw, .30 + fw, f.y) * (1. - smoothstep(.80 - fw, .80 + fw, f.y)); float win = side * wx * wy, mul = 1. - smoothstep(.0, .015 + fw, abs(f.x - .5) - .01); float slab = side * (1. - smoothstep(.0, .05 + fw, f.y)); float gl = hash2(cell + blk);
      vec3 glass = mix(vec3(.10, .12, .14), vec3(.42, .52, .62), .35 + .5 * gl * smoothstep(0., 40., vW.y)) * mix(1., .18, uDusk2); glass = mix(glass, vec3(.62, .58, .50) * mix(1., .2, uDusk2), step(.74, gl) * step(f.x, .42)); base *= 1. - .16 * slab; base = mix(base, glass, win * .92 * (1. - mul * .7)); base += win * step(.60, gl) * uDusk2 * vec3(1., .58, .24) * .85;` : name === 'cityground' ? 'float g1 = vn(vW.xz * .035), g2 = vn(vW.xz * .22 + 5.), g3 = vn(vW.xz * 1.7); base *= mix(vec3(1.18, 1.04, .86), vec3(.66, .84, .50), smoothstep(.38, .62, g1 * .7 + g2 * .3)) * (.74 + .30 * g3 + .18 * vn(vW.xz * 7.)); base *= 1.25;' : name === 'cityroad' ? 'base *= .86 + .22 * vn(vW.xz * .3) + .06 * vn(vW.xz * 3.);' : ''} gl_FragColor.rgb = base;` : ''} gl_FragColor.rgb = mix(gl_FragColor.rgb, uHaze, smoothstep(70., 380., distance(vW.xz, uCentre)) * .90); if (uReal > 1.5) gl_FragColor.rgb = pow(max(gl_FragColor.rgb, 0.), vec3(1. / 2.2)); } else { `
    if (ground) end = real + end + ' }'
    s.fragmentShader = s.fragmentShader.replace('#include <colorspace_fragment>', `#include <colorspace_fragment>\n${end}`)
  }
  m.customProgramCacheKey = () => `${faded}|${ground}|${['city', 'cityground', 'cityroad', 'lit', 'lamp', 'tail'].includes(name) || LEAFY.has(name) || MACRO[name] ? name : ''}`
  return m
}
export class Materials {
  constructor(manager, aniso, small) { this.tl = new THREE.TextureLoader(manager); this.tex = {}; this.cache = {}; this.aniso = aniso; this.dir = small ? '/textures/s/' : '/textures/' }
  map(n, normal) {
    const k = n + (normal ? '_n' : '')
    if (!this.tex[k]) { const u = this.dir + k, t = normal ? this.tl.load(u + '.avif', undefined, undefined, () => this.tl.load(u + '.webp', q => { t.image = q.image; t.needsUpdate = true })) : this.tl.load(u + '.webp'); if (n.startsWith('sprig')) { t.wrapS = t.wrapT = THREE.ClampToEdgeWrapping; t.anisotropy = 2; t.colorSpace = THREE.SRGBColorSpace; return (this.tex[k] = t) } t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = this.aniso; if (!normal) t.colorSpace = THREE.SRGBColorSpace; this.tex[k] = t }
    return this.tex[k]
  }
  ao(n) { const k = 'ao_' + n; if (!this.tex[k]) { const t = this.tl.load(`/textures/ao/${n}.webp`); t.flipY = false; t.channel = 1; t.anisotropy = 4; this.tex[k] = t } return this.tex[k] }
  get(name, { ao = null, vc = false, faded = false, ground = null, lit = false } = {}) {
    const key = [name, ao, vc, faded, ground, lit].join('|'); if (this.cache[key]) return this.cache[key]
    let m
    if (name === 'glow') m = glowMaterial(faded, lit)
    else if (name === 'glass' || name === 'railglass') m = glassMaterial(name === 'railglass', faded)
    else {
      const [tx, col, r, me, ns = 0] = T[name] || T.white
      m = new THREE.MeshStandardMaterial({ color: col, roughness: r, metalness: me, side: DOUBLE.has(name) ? THREE.DoubleSide : THREE.FrontSide, vertexColors: vc })
      if (tx) { m.map = this.map(tx); if (LEAFY.has(name)) m.alphaTest = .4; else { m.normalMap = this.map(tx, true); m.normalScale.setScalar(ns) } }
      if (ao) { m.aoMap = this.ao(ao); m.aoMapIntensity = 1.15 }
      if (name.startsWith('leaf')) { m.emissive.set(col); m.emissiveIntensity = .07 }
      patch(m, { faded, ground }, name)
    }
    m.name = name; return (this.cache[key] = m)
  }
}
const SKY = `vec3 skyc(vec3 d, float k) {
  float h = clamp(d.y, -1., 1.); float w = .5 + .5 * d.x;
  vec3 dusk = mix(mix(vec3(.80,.47,.28), vec3(.42,.33,.36), smoothstep(-.02,.28,h)), vec3(.07,.11,.21), smoothstep(.2,.85,h)); dusk = mix(dusk * .8, dusk * 1.15, w); dusk = mix(dusk, vec3(.10,.075,.07), smoothstep(.02,-.2,h));
  vec3 day = mix(vec3(.80,.86,.90), vec3(.40,.55,.70), smoothstep(0.,.8,h)); day = mix(day, vec3(.36,.35,.33), smoothstep(.02,-.25,h));
  return mix(day, dusk, k); }`
const V = `${HEAD_V}\n#ifdef LIT\nattribute vec4 aLit; attribute float aU; varying float vLit;\n#endif\nvarying vec2 vUvq; varying vec3 vN;\nvoid main(){\n#ifdef LIT\nvLit = dot(aLit, step(abs(vec4(0., 1., 2., 3.) - aU), vec4(.5)));\n#endif\n vUvq = uv; vec3 transformed = position; vec3 n = normal;\n#ifdef USE_INSTANCING\nn = mat3(instanceMatrix) * n;\n#endif\nvN = normalize(mat3(modelMatrix) * n);\n${BODY_V}\n gl_Position = projectionMatrix * viewMatrix * vec4(vW, 1.); }`
const F = `#ifdef FADED\nvarying vec2 vState;\n#endif\nvarying vec3 vW; varying vec2 vUvq; varying vec3 vN; uniform float uDusk, uDim;`
const HASH = `float h1(vec3 p){ return fract(sin(dot(floor(p), vec3(12.7, 78.2, 37.7))) * 43758.5453); } float n1(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(h1(vec3(i, 0.)), h1(vec3(i + vec2(1., 0.), 0.)), f.x), mix(h1(vec3(i + vec2(0., 1.), 0.)), h1(vec3(i + 1., 0.)), f.x), f.y); }`
/** Panes that are never perfectly flat, reflecting the sky and the skyline opposite. */
function glassMaterial(rail, faded) {
  return new THREE.ShaderMaterial({ transparent: true, depthWrite: false, side: THREE.DoubleSide, defines: faded ? { FADED: '' } : {}, uniforms: { uDusk: U.dusk, uDim: U.dim }, vertexShader: V,
    fragmentShader: `${F}\n${HASH}\n${SKY}\nvoid main(){\n${DITHER}\nvec3 v = normalize(vW - cameraPosition); vec3 n = normalize(vN); if (dot(n, v) > 0.) n = -n; vec3 t = normalize(cross(vec3(0., 1., 0.), n + vec3(1e-4))); float hx = dot(vW, t); float id = h1(vec3(hx / .62, vW.y / 3.1, dot(vW, n)) + 40.); vec2 w = vec2(n1(vec2(hx, vW.y) * 1.4 + id * 9.) - .5, n1(vec2(hx, vW.y) * 1.4 + 31. + id * 9.) - .5) * .035 + (id - .5) * .014; n = normalize(n + t * w.x + vec3(0., w.y, 0.));
      vec3 r = reflect(v, n); float f = .04 + .96 * pow(1. - clamp(abs(dot(n, v)), 0., 1.), 5.); vec3 c = skyc(r, uDusk); float a0 = atan(r.z, r.x) * 9.; float sk = .05 + .16 * h1(vec3(a0, 1., 2.)) * step(.25, h1(vec3(a0 * .5, 3., 1.))); float bl = 1. - smoothstep(sk - .012, sk + .012, r.y); c = mix(c, mix(vec3(.47, .45, .42), vec3(.10, .08, .085), uDusk) * (.75 + .5 * h1(vec3(a0, 5., 1.))), bl * step(0., r.y + .3) * .85);
      float a = ${rail ? 'clamp(.10 + f * 1.1, 0., .85)' : 'clamp(.16 + f * 1.25, 0., .95)'}; c = mix(${rail ? 'vec3(.55, .63, .62)' : 'vec3(.10, .12, .13)'} * mix(1., .25, uDusk), c, clamp(f * 2.6 + ${rail ? '.25' : '.42'}, 0., 1.)); gl_FragColor = vec4(c, a);\n#ifdef FADED\ngl_FragColor.a *= 1. - uDim * (1. - vState.y) * .5;\n#endif\n#include <colorspace_fragment>\n }` })
}
/** What you see through the windows from outside: a furnished room in true depth behind each pane, worked out per pixel. */
function glowMaterial(faded, lit) {
  return new THREE.ShaderMaterial({ side: THREE.DoubleSide, defines: { ...(faded ? { FADED: '' } : {}), ...(lit ? { LIT: '' } : {}) }, uniforms: { uDusk: U.dusk, uDim: U.dim, uPick: U.pick }, vertexShader: V,
    fragmentShader: `${F}\n${HASH}
    uniform float uPick;\n#ifdef LIT\nvarying float vLit;\n#endif\nvoid main(){\n${DITHER}\nvec3 v = normalize(vW - cameraPosition), n = normalize(vN); n = abs(n.x) > abs(n.z) ? vec3(sign(n.x), 0., 0.) : vec3(0., 0., sign(n.z)); if (dot(n, v) > 0.) n = -n; vec3 t = vec3(-n.z, 0., n.x);
      bool shop = vW.y < 6.72; float H = 2.9, W = shop ? 3.75 : 3.5, D = shop ? 6. : 4.; float fy = shop ? mod(vW.y, 3.35) : mod(vW.y - 6.75 + .02, 3.1); float hx = dot(vW, t) + 300.; vec3 id = vec3(hx / W, (vW.y + (shop ? 0. : -.55)) / (shop ? 3.35 : 3.1), dot(vW, n) / 4. + 50.); float r = h1(id), q = h1(id + 7.3), k = h1(id + 13.1);
      vec3 rd = vec3(dot(v, t), v.y, -dot(v, n)); rd.z = max(rd.z, 1e-3); vec3 o = vec3(mod(hx, W), min(fy, H - .01), 0.); vec3 far = vec3(rd.x > 0. ? W : 0., rd.y > 0. ? H : 0., D); vec3 tt = (far - o) / rd; float th = min(min(tt.x, tt.y), tt.z); vec3 p = o + rd * th;
      vec3 wall = mix(vec3(.78,.72,.63), vec3(.64,.62,.55), q); vec3 c; vec3 nn;
      if (th == tt.y) { c = rd.y > 0. ? vec3(.86,.83,.78) : mix(vec3(.46,.32,.20), vec3(.62,.56,.48), step(.5, k)); nn = vec3(0., rd.y > 0. ? -1. : 1., 0.); }
      else if (th == tt.z) { c = wall; nn = vec3(0., 0., -1.); if (shop) { float sh = step(.12, fract(p.y / .42)) ; c = mix(vec3(.20,.16,.12), vec3(.72,.62,.50) * (.55 + .7 * h1(vec3(p.x / .16, p.y / .42, r * 50.))), sh); } else { float ar = step(abs(p.x - W * (.35 + .3 * k)), .42) * step(abs(p.y - 1.65), .32); c = mix(c, mix(vec3(.45,.27,.18), vec3(.30,.34,.29), q), ar); float fu = step(p.y, .78 + .3 * step(.5, r)) * step(abs(p.x - W * .5), W * .36); c = mix(c, mix(vec3(.52,.46,.38), vec3(.34,.22,.14), step(.55, k)), fu); } }
      else { c = wall * .92; nn = vec3(rd.x > 0. ? -1. : 1., 0., 0.); float wd = step(p.z, 2.6) * step(1.0, p.z) * step(p.y, 2.2) * step(.6, q); c = mix(c, vec3(.42,.28,.17), wd); }
      vec3 lp = vec3(W * .5, H - .25, D * .45); vec3 ld = lp - p; float d2 = dot(ld, ld); float lamp = (.30 + .70 * max(dot(normalize(ld), nn), 0.)) * 5.2 / (1.4 + d2); float on = shop ? 1. : smoothstep(.30, .34, r); float boost = 1., vPick = 0.;\n#ifdef LIT\nvPick = vLit; on = mix(on, min(vLit, 1.), uPick); boost = mix(1., vLit > 1.5 ? 9. : vLit > .5 ? 3.4 : .35, uPick);\n#endif\n vec3 warm = mix(vec3(1.,.60,.30), vec3(1.,.74,.48), q); if (th == tt.y && rd.y > 0.) c += vec3(1.5) * exp(-dot(p.xz - lp.xz, p.xz - lp.xz) * 22.) * uDusk * on;
      float dl = .62 * exp(-p.z * .42) * (.5 + .5 * smoothstep(-.2, .6, dot(nn, vec3(0., .35, -1.)) + .4)) + .05; vec3 day = c * dl * vec3(.92, .97, 1.05); vec3 night = c * warm * lamp * mix(.035, shop ? 1.25 : .95, on);
      float x = abs(vUvq.x - .5) * 2.; float open = shop ? 1.2 : .52 + .42 * q; float drape = smoothstep(open - .02, open + .02, x); float pl = .72 + .28 * sin(vUvq.x * 95. + sin(vUvq.y * 3.) * .6); vec3 cloth = mix(vec3(.80,.75,.67), vec3(.66,.60,.52), k) * pl; day = mix(day, cloth * .52, drape); night = mix(night, cloth * warm * mix(.03, .62, on), drape);
      vec3 lamplit = night * boost; lamplit += vec3(1., .66, .30) * (uPick * (vPick > 1.5 ? .85 : vPick > .5 ? .30 : 0.)); lamplit = lamplit / (1. + max(0., boost - 1.) * .10 * lamplit); if (vPick > 1.5) lamplit = mix(lamplit, vec3(1.25, .40, .045), .78 * uPick); gl_FragColor = vec4(mix(day, lamplit, shop ? max(uDusk, .5) : uDusk), 1.);\n#include <colorspace_fragment>\n#ifdef FADED\ngl_FragColor.rgb = mix(gl_FragColor.rgb, ${MIST('uDusk')}, uDim * (1. - vState.y) * .5);\n#endif\n }` })
}
export const depthFaded = new THREE.MeshDepthMaterial({ depthPacking: THREE.RGBADepthPacking, side: THREE.DoubleSide })
depthFaded.defines = { FADED: '' }
depthFaded.onBeforeCompile = s => {
  s.vertexShader = s.vertexShader.replace('#include <common>', `#include <common>\n${HEAD_V}`).replace('#include <project_vertex>', `#include <project_vertex>\n${BODY_V}`)
  s.fragmentShader = s.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vState;').replace('#include <map_fragment>', '#include <map_fragment>\nif (vState.x < .5) discard;')
}
/** The same for foliage, which needs its cut-out shape in the shadow. */
export function depthLeaf(map) { const m = depthFaded.clone(); m.defines = { FADED: '' }; m.onBeforeCompile = depthFaded.onBeforeCompile; m.customProgramCacheKey = () => 'leafdepth'; m.map = map; m.alphaTest = .4; return m }
