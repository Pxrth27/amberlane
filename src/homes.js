// Every home in the building, what we know about it, and the visitor's saved list.
import { homes, TYPES, STATUS } from './content.js'
import { QA, QB } from './world.js'
import { BG } from './plan.js'
export const side = (tower, unit) => { const [sx, sz, oz] = (tower === 'A' ? QA : QB)[unit]; return { ew: oz + 4 * sz > 0 ? 'West' : 'East', ns: sx > 0 ? 'south' : 'north' } } // site plan: right is south, down is west
export const KIND = { U3: '3 BHK', U2: '2 BHK', PL: 'Penthouse', PU: 'Penthouse' }
export const ALL = [1, 2, 3, 4, 5, 6, 7, 8, 9].flatMap(l => homes(l).map(h => { const s = side(h.tower, h.unit); return { ...h, id: h.name, level: l, kind: KIND[h.type], ew: s.ew, ns: s.ns, corner: `${s.ns[0].toUpperCase() + s.ns.slice(1)}-${s.ew.toLowerCase()} corner`, floor: h.type === 'PL' ? 'Floors 9 and 10' : 'Floor ' + l, status: STATUS[h.name] || '' } }))
/** The 36 shops, filled from public/data/shops.json once it has loaded. */
export const SHOPS = []
export function setShops(data = {}) {
  SHOPS.length = 0; for (const [type, d] of Object.entries(data)) { const face = d.corner ? (d.face === 'West' ? 'West and south' : 'South and west') : d.face, [a, b, c, e] = d.box, [w, h] = d.ext; SHOPS.push({ shop: true, type, n: d.n, id: `Shop-${d.n}`, name: `Shop ${d.n}`, kind: 'Shop', as: d.as, note: d.note, level: d.level, size: d.size, site: d.site, rect: d.rect, box: d.box, ext: d.ext, corner: `${face.toLowerCase()} side`, face, ew: 'West', ns: 'south', floor: d.level ? 'First floor' : 'Ground floor', way: d.level ? 'Up the shops’ stairs, along the passage' : 'From the street walkway', status: STATUS[`Shop ${d.n}`] || '' }); BG[type] = `M${a} ${b}H${c}V${e}H${a}Z` }
  SHOPS.sort((p, q) => p.n - q.n)
}
/** The street, the shops' staircase and the passage: one place, entered in general, on the way to a gate, or coming back out of a shop. */
const MALL = { mall: true, shop: true, type: 'M', kind: 'Shop', level: 0, name: 'The shops', as: '', note: '', size: '', ew: 'West', ns: 'south', floor: 'Street and first floor', corner: '', ext: [42.6, 55.4] }
export const byId = id => {
  const k = String(id).toLowerCase(), m = k.match(/^(to|out)-(\d+)$/); if (k === 'shops') return { ...MALL, id: 'Shops' }
  if (m && SHOPS.some(s => s.n === +m[2])) return { ...MALL, id: (m[1] === 'to' ? 'To-' : 'Out-') + m[2], [m[1]]: +m[2] }
  return [...ALL, ...SHOPS].find(h => h.id.toLowerCase() === k)
}
export const homeAt = (l, tower, unit) => ALL.find(h => h.level === Math.min(l, 9) && h.tower === tower && h.unit === unit)
export const plansOf = h => h.type === 'PL' ? ['PL', 'PU'] : h.mall ? ['M0', 'M1'] : [h.type]
export const light = h => h.ew === 'East' ? 'Morning sun' : 'Evening sun'
/** 12'0" × 18'0" to 3.66 × 5.49 m */
export const metric = dim => { const n = [...dim.matchAll(/(\d+)'([\d.]+)"/g)].map(m => (m[1] * .3048 + m[2] * .0254).toFixed(2)); return n.length === 2 ? `${n[0]} × ${n[1]} m` : '' }
const KEY = 'amberlane-saved'; let list = []; try { list = JSON.parse(localStorage.getItem(KEY) || '[]').filter(id => /^Shop-\d+$/.test(id) || byId(id)) } catch {}
const subs = []
export const saved = { get list() { return list }, has: id => list.includes(id), toggle(id) { list = list.includes(id) ? list.filter(x => x !== id) : [...list, id]; try { localStorage.setItem(KEY, JSON.stringify(list)) } catch {} subs.forEach(f => f()) }, on: f => (subs.push(f), f()) }
export async function share(url, title, say) { try { if (navigator.share && matchMedia('(pointer:coarse)').matches) return await navigator.share({ title, url }); await navigator.clipboard.writeText(url); say('Link copied') } catch (e) { if (e.name !== 'AbortError') say(url) } }
let tt; export function toast(m) { let t = document.querySelector('.toast'); if (!t) { t = document.createElement('p'); t.className = 'toast'; t.setAttribute('role', 'status'); document.body.append(t) } t.textContent = m; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 2600) }
