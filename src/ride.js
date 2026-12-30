// The scroll: where the camera stands and what time it is in every 3D scene of the page.
import { QA, QB, B } from './world.js'
export const L = [0, 3.35, 6.75, 9.85, 12.95, 16.05, 19.15, 22.25, 25.35, 28.45, 31.55, 34.65]
/** The 3D scenes in the order the page scrolls; ordinary page sections slide over the building between them. h: height in screens. */
export const STOPS = [
  { id: 'top', f: 0, h: 1.5 }, { id: 'homes', f: 2, h: 5.4 }, { id: 'shops', f: 0, h: 2.3 }, { id: 'shared', f: 0, h: 1.3 }, { id: 'terrace', f: 11, h: 1.5 }, { id: 'finder', f: 11, h: 1.8 }, { id: 'visit', f: 0, h: 1.2 },
]
/** Which side to stand on to see a home. East-side homes face the other tower, so the camera keeps to the gap. */
const AZ = { A: [43, -43, -76, 76], B: [118, 74, -74, -118] }
const at = (x, y, z, az, el, fov, size, ox = .1, oy = 0) => ({ x, y, z, az, el, fov, size, ox, oy })
export function homeKey(f, tower = 'A', unit = 0) {
  const q = (tower === 'A' ? QA : QB)[unit] || [1, 1, 0], b = tower === 'B', y = lerpL(f) + 1.3, high = Math.max(0, f - 8)
  return at((b ? B.x : 0) + q[0] * 5, y * .62 + 7.2 + high * .6, (b ? B.z : 0) + (b ? q[2] * .4 : q[1] * 2), AZ[tower][unit], 5 + f * .5 + high * 3, 34, 50, .15, .045)
}
const lerpL = f => { const i = Math.max(0, Math.min(10, Math.floor(f))); return L[i] + (L[i + 1] - L[i]) * (f - i) }
/** Shops 1 to 10 and 101 to 105 look west, the others south. */
export const faces = n => (!n || n <= 10 || n > 100 && n <= 105 ? 's' : 'e')
/** A point on the front of a home or shop, for its tag on the building. az: the side it can be seen from. */
export function front(h) {
  if (h.shop) { const [a, b, c, d] = h.rect, w = faces(h.n) === 's'; return { x: w ? (a + c) / 2 : 15.6, y: L[h.level] + 2.9, z: w ? 11 : (b + d) / 2, az: w ? 14 : 76 } }
  const b = h.tower === 'B', q = (b ? QB : QA)[h.unit]; return { x: (b ? B.x : 0) + q[0] * (b ? 12.4 : 10.6), y: L[h.level] + 1.7, z: (b ? B.z : 0) + q[2] + q[1] * (b ? 2.2 : 8.4), az: AZ[h.tower][h.unit] }
}
/** p: how far the visitor has scrolled through the scene, 0 to 1. */
export const KEYS = {
  top: p => at(6, 15 + p * 5, 0, 49 - p * 9, -13 + p * 9, 50, 56 - p * 4, .2, -.045 + p * .05),
  shared: p => at(-19, 2, -33, 285 - p * 14, 15 + p * 5, 34, 27, .16, .02),
  shops: (f, s) => { const up = Math.min(1, Math.max(0, f)), y = 2.6 + up * 3.3, el = 2 + up * 9, [a, b, c, d] = s?.rect || [-6, 0, -3, 10], size = Math.max(14 + up * 3, (c - a) * (faces(s?.n) === 's' ? .92 : 0)); return faces(s?.n) === 's' ? at((a + c) / 2, y, 10.8, 14, el, 40, size, .16, .1) : at(15, y, (b + d) / 2, 76, el, 40, size, .16, .1) },
  terrace: p => at(1, 33.5, -6, 35 + p * 16, 12 + p * 4, 36, 46 - p * 6, .25, .02),
  finder: (az, t) => at(t === 'B' ? 3 : 0, 17.6, t === 'B' ? -29.7 : t === 'A' ? -2 : -11, az, 7, 48, t === 'B' ? 62 : t ? 66 : 70, .15, .055),
  visit: p => at(4, 14, -4, 28 + p * 5, 3 + p * 2, 44, 64, .2, -.02),
}
/** The same view framed for a phone held upright: the building in the middle, words above, controls below. */
export const tall = (k, id) => ({ ...k, fov: id === 'finder' ? 60 : k.fov, ox: 0, oy: { top: .02, visit: .06, shared: .2, terrace: .2 }[id] ?? .1, size: k.size * ({ top: 1.42, visit: 1.6, homes: 1.42, finder: 1.62, terrace: 1.75, shops: 1.75, shared: 1.75 }[id] || 1.5) })
export const HOUR = { top: 20.6, homes: f => (f <= 8 ? 9.5 + (f - 1) * .75 : 14.75 + (f - 8) * .6), shops: f => 16.6 + f * .7, shared: 16.2, terrace: 18.55, finder: 20.6, visit: 20.6 }
export const mix = (a, b, t) => { const o = {}; for (const n in a) o[n] = a[n] + (b[n] - a[n]) * t; let d = b.az - a.az; d -= Math.round(d / 360) * 360; o.az = a.az + d * t; o.size = Math.exp(Math.log(a.size) + (Math.log(b.size) - Math.log(a.size)) * t); return o }
