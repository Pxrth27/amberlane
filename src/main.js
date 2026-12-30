import './style.css'
import Lenis from 'lenis'
import { World } from './world.js'
import { drawPlan } from './plan.js'
import { TYPES, ROOM_NOTES, AMENITIES, MAP, FACTS, homes } from './content.js'
import { homeAt, byId, saved, SHOPS, ALL, setShops, light, toast } from './homes.js'
import { STOPS, KEYS, HOUR, homeKey, front, tall, mix } from './ride.js'
import { shops } from './shops.js'
import { finder } from './finder.js'
import { interiors } from './interiors.js'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)], root = document.documentElement, body = document.body
const calm = matchMedia('(prefers-reduced-motion: reduce)').matches, clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v)), smooth = (v, a, b) => { const t = clamp((v - a) / (b - a)); return t * t * (3 - 2 * t) }
if ('scrollRestoration' in history) history.scrollRestoration = 'manual'
$('#am-list').innerHTML = AMENITIES; $('#map').innerHTML = MAP
if (innerWidth < 600) { const m = $('#map svg'), [x, y, w, h] = [440, 120, 560, 470]; m.setAttribute('viewBox', `${x} ${y} ${w} ${h}`); $$('.p', m).forEach(g => { const b = g.getBBox(); if (b.x < x + 8 || b.x + b.width * 1.3 > x + w - 8 || b.y < y + 8 || b.y + b.height > y + h - 8) g.remove() }) } // on a phone, closer in
$('#spec').innerHTML = Object.entries(FACTS).filter(([l]) => l < 9).map(([, [a, b]]) => `<div><dt>${a.replace('.', '')}</dt><dd>${b}</dd></div>`).join('')
const COUNT = [[4, 'duplex penthouses'], [ALL.filter(h => h.kind === '3 BHK').length, '3 BHK homes'], [ALL.filter(h => h.kind === '2 BHK').length, '2 BHK homes'], [36, 'shops on two floors']]; $('#count').innerHTML = COUNT.map(([n, t]) => `<li><p><b>${n}</b> ${t}</p><i aria-hidden="true">${'<u></u>'.repeat(n)}</i></li>`).join('')
for (const s of STOPS) $('#' + s.id).style.height = `calc(var(--vh)*${s.h})`
const upright = () => innerWidth < 900 && innerWidth / innerHeight < .9

// ---------- loading: windows light up, one by one
const loader = $('#load'); let shown = 0, goal = 0, world = null, started = false; $('div', loader).innerHTML = '<i></i>'.repeat(40); const panes = $$('i', loader), turn = panes.map((_, i) => (i * 17) % 40)
const tick = () => { shown = Math.min(goal, shown + Math.max(goal === 1 ? .02 : .004, (goal - shown) * .14)); panes.forEach((n, i) => n.classList.toggle('on', turn[i] < shown * 40)); loader.setAttribute('aria-valuenow', Math.round(shown * 100)); if (!started) requestAnimationFrame(tick) }
requestAnimationFrame(tick)
try { world = new World($('#gl'), (n, t) => { goal = Math.max(goal, .05 + .87 * n / Math.max(t, 60)) }); const sky = $('.sky'); world.onSky = (c, stars) => { c.forEach((v, i) => sky.style.setProperty('--s' + i, v)); sky.style.setProperty('--stars', stars.toFixed(2)) } /* on the sky alone, so the rest of the page is left in peace */; world.hour = 20.6; await Promise.all([world.load(), document.fonts?.ready]); goal = 1 } catch (e) { console.error(e); world = null; goal = 1; body.classList.add('no-gl') }
if (world) setShops(world.shops)

// ---------- scrolling
const lenis = calm ? null : new Lenis({ lerp: .1, wheelMultiplier: .9 }), menu = $('.menu')
const S = STOPS.map(s => ({ ...s, el: $('#' + s.id) })), stop = id => S.find(s => s.id === id), links = $$('#nav a'), parts = links.map(a => $(a.hash))
let vh = innerHeight, now = { id: '', f: 0 }, busy = 0
const measure = () => { vh = S[0].el.offsetHeight / S[0].h; for (const s of S) { s.y = s.el.offsetTop; s.H = s.el.offsetHeight; s.run = s.H - vh } }
const open = on => { body.classList.toggle('open', on); menu.setAttribute('aria-expanded', on); on ? lenis?.stop() : lenis?.start() }; menu.addEventListener('click', () => open(!body.classList.contains('open')))
const roll = (y, fast) => { const far = Math.abs(y - scrollY) / vh; busy = performance.now() + 400; lenis && !fast ? lenis.scrollTo(y, { duration: clamp(.9 + far * .16, 1, 3), easing: t => t < .5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2, force: true, lock: false }) : lenis ? lenis.scrollTo(y, { immediate: true, force: true }) : scrollTo(0, y) }
/** Page position of a scene, or of one floor inside it. */
const yOf = (id, f) => { const s = stop(id), p = id === 'homes' ? (f >= 10 ? 1 : (Math.max(1, f) - .84) / 9) : id === 'shops' ? (f ? .8 : .2) : id === 'top' ? 0 : .5; return s.y + s.run * clamp(p) }
function ride(id, f, fast) { open(false); shut(); measure(); roll(stop(id) ? yOf(id, f) : $('#' + id).offsetTop, fast) }
const toFloor = f => f >= 11 ? ride('terrace') : f < 1 ? ride('shops', 0) : ride('homes', f)
$$('a[href^="#"]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); const id = a.hash.slice(1); ride(id, id === 'homes' ? 2 : 0); if (a.classList.contains('skip')) setTimeout(() => $('#fl-name').focus({ preventScroll: true }), 900) }))

// ---------- one page position gives one view, one hour and one floor
/** want: the position the visitor chose. Floor 1 has only three homes, so passing it must not change that choice. */
let want = { tower: 'A', unit: 0 }, home = { tower: 'A', unit: 0, level: 2 }, finderAz = [36]
const fOf = (s, p) => s.id === 'homes' ? (() => { const u = p * 9, k = Math.min(8, Math.floor(u)); return 1 + k + smooth(u - k, .34, .94) })() : s.id === 'shops' ? smooth(p, .42, .6) : s.f
const keyOf = (s, p) => { const f = fOf(s, p), k = s.id === 'homes' ? homeKey(f, ...(home.level > 1 || want.low ? [home.tower, home.unit] : [want.tower, want.unit])) : s.id === 'finder' ? KEYS.finder(...finderAz) : s.id === 'shops' ? KEYS.shops(f, shopPane?.cur) : KEYS[s.id](p); return upright() ? tall(k, s.id) : innerHeight < 480 && ['homes', 'shops', 'finder'].includes(s.id) ? { ...k, ox: -.16, oy: .02 } : k }, hourOf = (s, p) => typeof HOUR[s.id] === 'function' ? HOUR[s.id](fOf(s, p)) : HOUR[s.id]
function onScroll() {
  const y = scrollY; let i = S.findIndex(s => y < s.y + s.run); if (i < 0) i = S.length - 1; const s = S[i], a = S[i - 1]; let f, key, hour
  if (y >= s.y || !i) { const p = clamp((y - s.y) / Math.max(1, s.run)); f = fOf(s, p); key = keyOf(s, p); hour = hourOf(s, p) }
  else { const from = a.y + a.run, gap = s.y - from, t = (y - from) / gap, wide = gap > 1.6 * vh, e = wide ? +(t > .5) : smooth(t, .06, .94); f = fOf(e > .5 ? s : a, e > .5 ? 0 : 1); key = mix(keyOf(a, 1), keyOf(s, 0), e); hour = hourOf(a, 1) + (hourOf(s, 0) - hourOf(a, 1)) * e; if (wide && world && jump !== i * 2 + e) { jump = i * 2 + e; world.snap = true; world.now = undefined } } // hidden behind the page, the camera can simply move
  const on = S.find(q => q.y - y < .5 * vh && q.y + q.H - y > .5 * vh), n = Math.round(on ? f : now.f), id = on?.id || ''
  if (world) { world.view = key; world.hour = hour; world.pickOn = id === 'finder' || id === 'top' && find?.asked; world.away = !S.some(q => q.y < y + innerHeight && q.y + q.H > y) }
  if (n !== now.f && cut && performance.now() > busy) shut()
  if (id !== now.id) { if (world) { world.dirty = 8; world.spin.v = 0; if (id === 'homes') world.near() } if (id) body.dataset.stop = id; else delete body.dataset.stop; if (cut) shut() }
  if (n !== now.f || id !== now.id) { now = { id, f: n }; if (id === 'homes') { if (home.level !== n || !painted) { home.level = n; paint() } } else if (id === 'shops' && shopPane && shopPane.cur.level !== n) { shopPane.floor(n); if (world) world.view = keyOf(s, clamp((y - s.y) / s.run)) } }
  body.classList.toggle('moved', y > 40); let h = -1; parts.forEach((q, k) => { if (q.getBoundingClientRect().top < vh * .5) h = k }); if (['top', 'terrace', 'visit'].includes(id)) h = -1; links.forEach((l, k) => { const y = k === h; l.classList.toggle('on', y); y ? l.setAttribute('aria-current', 'true') : l.removeAttribute('aria-current') })
}
let jump = 0

// ---------- floors: one tray that follows the scroll
const el = { lv: $('#lv'), un: $('#un-tabs'), pic: $('#pic'), name: $('#fl-name'), what: $('#fl-what'), spec: $('#fl-spec'), go: $('#fl-go'), plan: $('.plan'), svg: $('#plan'), pins: $('#pins'), card: $('#card') }
let painted = false, cut = null, pins = [], openRoom = null, shopPane = null, find = null
const P = world?.plans, small = () => innerWidth < 900
el.lv.innerHTML = Array.from({ length: 10 }, (_, i) => `<button data-l="${i + 1}" aria-label="Floor ${i + 1}">${i + 1}</button>`).join('')
el.lv.addEventListener('click', e => { const b = e.target.closest('button'); if (b) ride('homes', +b.dataset.l) }); el.lv.addEventListener('pointerover', e => { const b = e.target.closest('button'); if (world && !cut && e.pointerType === 'mouse') world.hover = b ? +b.dataset.l : -1 }); el.lv.addEventListener('pointerleave', () => { if (world) world.hover = -1 })
const about = l => l === 1 ? 'Three homes behind the first floor shops.' : l < 9 ? 'Eight homes. 3 BHK in Tower A, 2 BHK in Tower B.' : l === 9 ? 'Four penthouses in Tower A and two 2 BHK homes in Tower B.' : 'Upstairs in the penthouses: a lounge, a bedroom and a garden terrace.'
/** Bring the chosen button of a row into view without moving the page. */
const centre = (row, b) => { if (b && row.scrollWidth > row.clientWidth + 2) row.scrollTo({ left: b.offsetLeft - row.clientWidth / 2 + b.offsetWidth / 2, behavior: calm ? 'auto' : 'smooth' }) }
function paint() {
  painted = true; const l = home.level, hs = homes(l); if (!hs.length) return
  const h = hs.find(q => q.tower === want.tower && q.unit === want.unit) || hs.find(q => q.tower === want.tower) || hs[0]; if (l > 1) want.low = 0; home.tower = h.tower; home.unit = h.unit; const H = homeAt(l, h.tower, h.unit), r = P?.[h.type].rooms || [], dim = k => r.find(q => q.key === k)?.dim, sv = saved.has(H.id)
  $('#fl-n').textContent = l; $('#fl-sub').textContent = about(l); $$('button', el.lv).forEach(b => { const y = +b.dataset.l === l; b.classList.toggle('on', y); b.setAttribute('aria-pressed', y); if (y) centre(el.lv, b) })
  el.un.innerHTML = [...new Set(hs.map(q => q.tower))].map(t => `<div role="group" aria-label="Tower ${t}"><span>Tower ${t}</span>${hs.filter(q => q.tower === t).map(q => `<button data-t="${t}" data-u="${q.unit}" class="${q === h ? 'on' : ''}" aria-pressed="${q === h}">${q.name}</button>`).join('')}</div>`).join(''); centre(el.un, $('.on', el.un))
  const img = $('img', el.pic); img.src = `/images/rooms/${TYPES[h.type].img}-${l === 10 ? 'terrace' : 'living'}.webp`; img.alt = `${l === 10 ? 'Garden terrace' : 'Drawing room'}, ${TYPES[h.type].name}, artist's impression`; el.pic.dataset.w = H.id; el.pic.setAttribute('aria-label', `Walk inside ${H.name}`)
  el.name.textContent = H.name; el.what.textContent = `${TYPES[h.type].name}. ${H.corner}, ${light(H).toLowerCase()}${H.status ? `. ${H.status}` : ''}`
  const rows = l === 10 ? [['Lounge', 'lounge'], ['Bedroom', 'bedroom'], ['Terrace', 'terrace']] : [['Drawing room', 'living'], ['Master bedroom', 'bedroom'], ['Balcony', 'balcony']]; el.spec.innerHTML = rows.map(([a, k]) => [a, dim(k)]).filter(q => q[1]).map(([a, b]) => `<div><dt>${a}</dt><dd>${b}</dd></div>`).join('')
  el.go.innerHTML = `<button class="key-go" data-w="${H.id}">Walk inside</button><button class="btn alt" id="b-cut" aria-pressed="${!!cut}">${cut ? 'Close the floor' : 'Open the floor'}</button><button class="btn alt" id="b-plan">Plan</button><button class="btn alt save" data-sv="${H.id}" aria-pressed="${sv}">${sv ? 'Saved' : 'Save'}</button>`
  if (!el.plan.hidden) plan(true); if (cut) openCut(); if (now.id === 'homes' && world) { world.view = keyOf(stop('homes'), clamp((scrollY - stop('homes').y) / stop('homes').run)); world.dirty = 8 }
}
const choose = (tower, unit, level) => { want = { tower, unit, low: level === 1 }; home = { tower, unit, level }; painted = false }
const pick = (t, u) => { choose(t, u ?? homes(home.level).find(x => x.tower === t).unit, home.level); room(null); paint(); if (world) world.spin.v = 0 }
el.un.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { pick(b.dataset.t, +b.dataset.u); $('.on', el.un).focus({ preventScroll: true }) } })
el.go.addEventListener('click', e => { const b = e.target.closest('button'); if (b?.id === 'b-cut') { cut ? shut() : openCut(true); $('#b-cut').focus({ preventScroll: true }) } if (b?.id === 'b-plan') plan(el.plan.hidden) })
saved.on(() => { const b = $('.save', el.go); if (b) { const y = saved.has(b.dataset.sv); b.textContent = y ? 'Saved' : 'Save'; b.setAttribute('aria-pressed', y) } })

/** The floor plan, large. Works for homes and for the two shop floors. */
let planShop = null
function plan(on, lv) { el.plan.hidden = !on; body.classList.toggle('planning', !!on); if (!on || !P) return; planShop = lv !== undefined ? { level: lv, tower: 'A', unit: -1, shop: shopPane.cur.n } : now.id === 'shops' ? planShop : null; const sel = planShop || home; drawPlan(el.svg, P, sel, upright() && !planShop, (t, u) => { if (t === 'S') { shopPane.pick(u); plan(true, sel.level) } else if (planShop) { plan(false); choose(t, u, 1); ride('homes', 1) } else pick(t, u) }); el.svg.setAttribute('aria-label', `Floor plan, ${sel.level ? 'floor ' + sel.level : 'ground floor'}`) }
$('.x', el.plan).addEventListener('click', () => { plan(false); (now.id === 'shops' ? $('#s-plan') : $('#b-plan'))?.focus({ preventScroll: true }) })

/** Take the floors above away and look in. */
function openCut(first) {
  const shop = now.id === 'shops', l = shop ? shopPane.cur.level : home.level; if (!world) return; world.furnish(); if (l < 2) world.shopFloors(l)
  const s = world.sel; if (s.on < .05) { s.level = l; world.sk = null } Object.assign(s, { level: l, tower: shop ? 'A' : home.tower, unit: shop ? 0 : home.unit, target: 1 }); if (shop || l < 2) s.unit = 0; if (first) world.spin.v = 0
  const was = cut; cut = { level: l, shop }; world.hover = -1; body.classList.add('cut'); el.pins.innerHTML = ''; pins = []; room(null)
  if (shop) for (const q of SHOPS.filter(q => q.level === l)) { const b = document.createElement('button'), [a, c, d, e] = q.rect; b.className = 'pinb num' + (q === shopPane.cur ? ' on' : ''); b.setAttribute('aria-label', q.name); b.innerHTML = `<i>${q.n}</i><span>${q.as}</span>`; b.addEventListener('click', () => shopPane.pick(q.n)); el.pins.append(b); pins.push({ b, p: world.point((a + d) / 2, (c + e) / 2, l) }) }
  else { const h = homes(l).find(q => q.tower === home.tower && q.unit === home.unit); P[h.type].rooms.filter(r => r.key).forEach(r => { const b = document.createElement('button'); b.className = 'pinb'; b.setAttribute('aria-label', `${r.name}, ${r.dim}`); b.innerHTML = `<i></i><span>${r.name}</span>`; b.addEventListener('click', () => room(b, r, h)); el.pins.append(b); pins.push({ b, p: world.roomPoint(h.unit, { x: (r.r[0] + r.r[2]) / 2, y: (r.r[1] + r.r[3]) / 2 }, l, h.tower) }) }) }
  if (!was) { if (!shop) paint(); shopPane?.cut(shop) } requestAnimationFrame(() => place(true))
}
function shut() { if (!el.plan.hidden) plan(false); if (!cut) return; cut = null; if (world) { world.sel.target = 0; world.spin.v = 0 } room(null); body.classList.remove('cut'); el.pins.innerHTML = ''; pins = []; if (painted) paint(); shopPane?.cut(false) }
function room(b, r, h) {
  $$('.pinb.on:not(.num)').forEach(n => n.classList.remove('on')); const same = openRoom?.b === b; if (!b || same) { const o = openRoom; openRoom = null; el.card.hidden = true; if (same) o.b.focus({ preventScroll: true }); return }
  openRoom = { b, r, h }; b.classList.add('on'); const i = $('img', el.card); i.src = `/images/rooms/${TYPES[h.type].img}-${r.key}.webp`; i.alt = `${r.name}, artist's impression`; $('h3', el.card).textContent = `${r.name}, ${r.dim}`; $('p', el.card).textContent = ROOM_NOTES[r.key]; el.card.hidden = false; place(true); $('.x', el.card).focus({ preventScroll: true })
}
$('.x', el.card).addEventListener('click', () => openRoom && room(openRoom.b)); $('#card-w').addEventListener('click', () => { const { r, h } = openRoom; room(null); walkIn(homeAt(home.level, h.tower, h.unit), h.type[0] === 'P' ? `${h.type === 'PU' ? 1 : 0}-${r.key}` : r.key) })
const flag = document.body.insertBefore(Object.assign(document.createElement('p'), { className: 'flag', hidden: true }), $('main')); flag.setAttribute('aria-hidden', 'true')
/** The chosen home or shop wears its name on the building. */
function tagHome() {
  const h = cut || !world ? null : now.id === 'homes' ? homeAt(home.level, home.tower, home.unit) : now.id === 'shops' ? shopPane?.cur : now.id === 'finder' ? find?.cur : null; if (!h) { flag.hidden = true; return }
  const f = front(now.id === 'homes' ? { ...h, level: home.level } : h), s = world.project(world.sun.position.clone().set(f.x, f.y, f.z)), d = Math.abs(((world.cur.az + world.spin.cur - f.az) % 360 + 540) % 360 - 180); flag.hidden = d > 84 || s.x < 0 || s.y < 60; if (flag.textContent !== h.name) flag.textContent = h.name; flag.style.transform = `translate(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px)`
}
function place(force) {
  if (world && (world.dirty || force)) tagHome(); if (!cut || !world || (!world.dirty && !force)) return; const ok = world.sel.on > .8
  for (const q of pins) { const s = world.project(q.p); q.x = s.x; q.y = s.y; q.b.style.transform = `translate3d(${s.x.toFixed(1)}px,${s.y.toFixed(1)}px,0)`; q.b.style.opacity = ok ? 1 : 0; q.b.style.visibility = ok ? 'visible' : 'hidden' }
  if (openRoom && !small()) { const q = pins.find(p => p.b === openRoom.b), w = el.card.offsetWidth, hh = el.card.offsetHeight, up = q.y - hh - 26 > 86; el.card.style.left = clamp(q.x - w / 2, 16, innerWidth - w - 16) + 'px'; el.card.style.top = (up ? q.y - hh - 26 : clamp(q.y + 26, 86, innerHeight - hh - 16)) + 'px' }
}
addEventListener('keydown', e => { if ($('dialog[open]') || tour?.active) return; if (e.key === 'Escape') { if (body.classList.contains('open')) { open(false); menu.focus() } else if (openRoom) room(openRoom.b); else if (!el.plan.hidden) $('.x', el.plan).click(); else shut() } if (world && !openRoom && (e.key === 'ArrowLeft' || e.key === 'ArrowRight') && now.id && !e.target.closest?.('.fi-towers,.sh-l,select,input')) { world.spin.v += e.key === 'ArrowLeft' ? -12 : 12; world.dirty = 8 } })

// ---------- the building itself: point to read a home, press to go there, drag to turn
let drag = null; const free = t => t.closest?.('.scene') && !t.closest('.tray,.search,.fi-pop,.plan,.room,button,a,h1,h2,p'), tip = document.body.appendChild(Object.assign(document.createElement('p'), { className: 'tip', hidden: true })); tip.setAttribute('aria-hidden', 'true')
const under = e => { const h = world?.pick(e.clientX, e.clientY); if (!h) return null; if (h.l < 2 && !(h.l === 1 && h.tower === 'B')) return { l: h.l, text: h.l ? 'First floor shops' : 'Ground floor shops' }; const H = h.unit >= 0 && homes(h.l).find(q => q.tower === h.tower && q.unit === h.unit); return H ? { l: h.l, home: H, text: `${H.name}, floor ${h.l}` } : null }
addEventListener('pointerdown', e => { if (e.button || !free(e.target) || tour?.active) return; drag = { x: e.clientX, y: e.clientY, v: world?.spin.v || 0, moved: false } })
addEventListener('pointermove', e => {
  if (tour?.active) return; if (e.pointerType === 'mouse' && world && !calm) { world.ptr.x = e.clientX / innerWidth * 2 - 1; world.ptr.y = e.clientY / innerHeight * 2 - 1 }
  if (drag && world) { const d = e.clientX - drag.x; if (Math.abs(d) > 5) drag.moved = true; if (drag.moved) { world.spin.v = drag.v - d * .3; body.classList.add('turning'); tip.hidden = true; if (openRoom) room(null) } return }
  if (e.pointerType !== 'mouse' || !world) return; const h = !cut && free(e.target) && ['top', 'homes', 'terrace', 'finder', 'visit'].includes(now.id) ? under(e) : null; tip.hidden = !h; if (h) { tip.textContent = h.text; tip.style.transform = `translate(${e.clientX}px,${e.clientY}px)` } root.style.cursor = h ? 'pointer' : ''
})
const drop = e => { if (!drag) return; const d = drag; drag = null; body.classList.remove('turning'); if (e.type !== 'pointerup' || d.moved || !free(e.target) || Math.abs(e.clientY - d.y) > 6) return; if (cut) return room(null); const h = under(e); if (!h) return; if (now.id === 'finder') return h.home ? find.pick(homeAt(h.l, h.home.tower, h.home.unit)) : find.shops(); if (h.home) { choose(h.home.tower, h.home.unit, h.l); now.id === 'homes' && now.f === h.l ? paint() : ride('homes', h.l) } else ride('shops', h.l) }
addEventListener('pointerup', drop); addEventListener('pointercancel', drop)

// ---------- dialogs and form
/** On a phone, sheets rise from the bottom; pull one down to close it. */
function swipe(d) {
  let y0 = null, x0 = 0, dy = 0, t0 = 0
  d.addEventListener('touchstart', e => { y0 = innerWidth < 900 && d.scrollTop <= 0 && !e.target.closest('input,select,.cmp') ? e.touches[0].clientY : null; x0 = e.touches[0].clientX; dy = 0; t0 = e.timeStamp }, { passive: true })
  d.addEventListener('touchmove', e => { if (y0 === null) return; const y = e.touches[0].clientY - y0, x = Math.abs(e.touches[0].clientX - x0); if (!dy && (y < 6 || x > y)) { if (y < -6 || x > 12) y0 = null; return } if (e.cancelable) e.preventDefault(); dy = Math.max(1, y); d.style.transition = 'none'; d.style.transform = `translateY(${dy}px)` }, { passive: false })
  const end = e => { if (y0 === null || !dy) return; const fast = dy / (e.timeStamp - t0) > .55; y0 = null; d.style.transition = 'transform .28s cubic-bezier(.2,.7,.15,1)'; if (dy > 120 || fast && dy > 30) { d.style.transform = 'translateY(100%)'; setTimeout(() => { d.close(); d.style.transform = d.style.transition = '' }, 240) } else { d.style.transform = ''; setTimeout(() => { d.style.transition = '' }, 300) } dy = 0 }
  d.addEventListener('touchend', end); d.addEventListener('touchcancel', end)
}
const show = d => { open(false); d.showModal(); lenis?.stop() }; let asked = []; const ask = (...h) => { asked = h; const n = $('.v-h'); n.hidden = !h.length; $('span', n).textContent = h.length ? `About ${h.map(q => q.name).join(', ')}` : ''; if (h.length) form.elements.home.value = h[0].kind; if (!$('#visit-d').open) show($('#visit-d')) }
$('.v-h button').addEventListener('click', () => ask()); $$('[data-visit]').forEach(b => b.addEventListener('click', () => ask(...asked))); $$('[data-saved]').forEach(b => b.addEventListener('click', () => show($('#cmp-d')))); $('[data-legal]').addEventListener('click', () => show($('#legal-d')))
$$('dialog').forEach(d => { d.addEventListener('close', () => { if (!tour?.active) lenis?.start() }); d.addEventListener('click', e => { if (e.target === d) d.close() }); $('[data-close]', d).addEventListener('click', () => d.close()); d.setAttribute('data-lenis-prevent', ''); swipe(d) })
const form = $('#v-f'), day = form.elements.day; day.min = new Date(Date.now() - new Date().getTimezoneOffset() * 6e4).toISOString().slice(0, 10)
form.addEventListener('submit', e => {
  e.preventDefault(); const f = new FormData(form), name = f.get('name').trim(), phone = f.get('phone').trim(), okP = phone.replace(/\D/g, '').length >= 10, bad = !name ? 'name' : !okP ? 'phone' : ''
  for (const k of ['name', 'phone']) form.elements[k].setAttribute('aria-invalid', k === 'name' ? !name : !okP); $('.err', form).textContent = bad === 'name' ? 'Please add your name.' : bad ? 'Please add a phone number with at least 10 digits.' : ''
  if (bad) return form.elements[bad].focus(); const when = f.get('day') ? new Date(f.get('day') + 'T00:00').toLocaleDateString('en-IN', { weekday: 'long', day: 'numeric', month: 'long' }) : 'any day that suits you'
  location.href = `mailto:hello@amberlane.example?subject=${encodeURIComponent('Site visit, Amberlane')}&body=${encodeURIComponent(`Hello,\n\nI would like to visit Amberlane.\n\nName: ${name}\nPhone: ${phone}\nInterested in: ${f.get('home')}${asked.length ? ` (${asked.map(h => h.name).join(', ')})` : ''}\nPreferred day: ${when}\n\nThank you.`)}`
})

// ---------- walk inside a home
let tour = null; const onWalk = h => location.hash.match(/^#walk=([\w-]+)/)?.[1]
async function walkIn(h, room, fromUrl) {
  if (!h) return; if (!world) return toast('The 3D view needs WebGL, which this browser has turned off.'); shut(); lenis?.stop(); if (!fromUrl) history.pushState({ walk: 1 }, '', '#walk=' + h.id)
  const { Tour } = await import('./tour.js'); tour ||= new Tour(world, { leave: () => history.state?.walk ? history.back() : (history.replaceState(null, '', location.pathname + location.search), leave()), visit: q => ask(...(q.mall ? [] : [q])), enter: q => { history.replaceState(history.state, '', '#walk=' + q.id); tour.open({ ...q, fromGate: true }) } }); if (import.meta.env.DEV) window.__t3.tour = tour; tour.open(h, room)
}
function leave() { if (!tour?.active) return; tour.close(); lenis?.start(); world.skyAt = undefined; onScroll(); world.dirty = 8 }
document.addEventListener('pointerover', e => { if (e.target.closest?.('[data-w]')) import('./tour.js') }, { passive: true })
addEventListener('popstate', () => { const id = onWalk(); $$('dialog[open]').forEach(d => d.close()); if (!id) leave(); else if (tour?.home?.id !== id || !tour.active) walkIn(byId(id), undefined, true) })

if (world) {
  shopPane = shops({ ride: l => ride('shops', l), open: () => cut ? shut() : openCut(true), plan: l => plan(el.plan.hidden, l), change: () => { if (cut) openCut(); else if (now.id === 'shops') { world.spin.v = 0; onScroll(); world.dirty = 8 } } })
  find = finder(P, { walk: h => walkIn(h), visit: ask, sheet: () => show($('#home-d')), lights: how => world.lights(how), found: n => { $('#s-n').textContent = n }, turn: (az, t) => { finderAz = [az, t]; if (now.id === 'finder') { world.spin.v = 0; onScroll() } }, view: h => { shut(); if (h.shop) { shopPane.pick(h.n); ride('shops', h.level) } else { choose(h.tower, h.unit, h.level); ride('homes', h.level) } } })
  interiors(P, { walk: (h, r) => walkIn(byId(h), r) })
  // the search under the headline lights the matching windows straight away
  const q = $('#search'), v = () => Object.fromEntries(new FormData(q)); q.addEventListener('change', () => { q.elements.floor.disabled = q.elements.sun.disabled = q.elements.type.value === 'Shop'; find.set(v()); onScroll() }); q.addEventListener('submit', e => { e.preventDefault(); find.set(v()); ride('finder', 0) })
} else for (const s of ['#finder', '#shops', '#interiors', '#search']) $(s).hidden = true

// ---------- start
let rz, pageW = innerWidth; addEventListener('resize', () => { clearTimeout(rz); rz = setTimeout(() => { if (tour?.active) { tour.resize(); return measure() } const keep = now; measure(); if (world && (innerWidth !== pageW || Math.abs(world.h - innerHeight) > 90)) { pageW = innerWidth; world.resize() } if (!el.plan.hidden) plan(true, planShop?.level); now = { id: keep.id, f: keep.f }; onScroll(); place(true) }, 120) })
measure(); new ResizeObserver(() => { measure(); onScroll() }).observe($('main')); scrollTo(0, 0); paint(); onScroll(); if (lenis) lenis.on('scroll', onScroll); else addEventListener('scroll', onScroll, { passive: true })
const seen = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { e.target.classList.add('in'); seen.unobserve(e.target) } }), { threshold: .3 }); seen.observe($('#count'))
let last = performance.now(); const frame = t => { const dt = Math.min(.05, (t - last) / 1000); last = t; lenis?.raf(t); if (tour?.active) tour.frame(dt, t / 1000); else if (world) { world.update(calm ? 1 : dt, t / 1000); if (!world.away) { place(); world.render() } } requestAnimationFrame(frame) }; requestAnimationFrame(frame)
const begin = () => { if (shown < .995) return setTimeout(begin, 40); started = true; setTimeout(() => { const id = onWalk(), list = location.hash.match(/^#homes=(.+)/)?.[1].split(',').map(byId).filter(Boolean); body.classList.remove('is-loading'); loader.classList.add('off'); setTimeout(() => { loader.hidden = true; body.classList.add('live'); setTimeout(() => world?.lite || world?.furnish(), 700) }, calm ? 0 : 700); if (id) walkIn(byId(id), undefined, true); else if (list?.length) { list.forEach(h => saved.has(h.id) || saved.toggle(h.id)); show($('#cmp-d')) } else { const m = location.hash.match(/^#(floor-(\d+)|[a-z]+)$/); if (m?.[2]) toFloor(+m[2]); else if (m && $('main #' + m[1])) ride(m[1], 0, true) } }, 250) }; begin()
if (import.meta.env.DEV) window.__t3 = { world, lenis, ride, toFloor, openCut: () => openCut(true), shut, get now() { return now }, get find() { return find } }
