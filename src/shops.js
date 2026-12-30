// The 36 shops: pick one by number, see what it could be, walk to its gate or go straight in.
import { SHOPS, byId, saved, metric } from './homes.js'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)]
export const an = t => (/^[aeiou]/i.test(t) ? 'an ' : 'a ') + t.toLowerCase()
export function shops(on) {
  const box = $('#shops'), grid = $('.sh-l', box), out = $('.sh-r', box), act = $('.sh-a', box), seg = $$('.seg button', box); if (!SHOPS.length) { box.hidden = true; return null }
  const last = [byId('Shop-1'), byId('Shop-101')]; let cur = last[0], isCut = false
  grid.innerHTML = [0, 1].map(l => `<div role="group" aria-label="${l ? 'First floor shops' : 'Ground floor shops'}">${SHOPS.filter(s => s.level === l).map(s => `<button data-n="${s.id}" tabindex="-1">${s.n}</button>`).join('')}</div>`).join('')
  const cells = $$('button', grid)
  function paint(swap) {
    grid.dataset.l = cur.level; seg.forEach(b => { const y = +b.dataset.lv === cur.level; b.classList.toggle('on', y); b.setAttribute('aria-pressed', y) })
    for (const c of cells) { const s = byId(c.dataset.n), y = s === cur; c.classList.toggle('on', y); c.setAttribute('aria-pressed', y); c.tabIndex = y ? 0 : -1; c.classList.toggle('sv', saved.has(s.id)); c.setAttribute('aria-label', `${s.name}, shown as ${an(s.as)}, ${s.size}`) }
    const s = cur, y = saved.has(s.id); $('#h-shop').textContent = s.level ? 'Shops up the stairs' : 'Shops on the street'; $('#sh-sub').textContent = s.level ? '15 shops up their own stairs, along a covered passage. The interiors are ideas, not tenants.' : '21 shops with glass fronts on two roads. The interiors are ideas, not tenants.'
    out.innerHTML = `<button class="t-pic" data-w="${s.id}" aria-label="Go inside ${s.name}"><img src="/images/shops/S${s.n}.webp" alt="${s.name}, shown as ${an(s.as)}. Artist's impression" width="800" height="500"></button><div class="t-d"><h3>${s.name}</h3><p class="what">Shown as ${an(s.as)}. ${s.note}</p><dl><div><dt>Size</dt><dd>${s.size}</dd></div><div><dt>In metres</dt><dd>${metric(s.size)}</dd></div><div><dt>Glass front</dt><dd>${s.face}</dd></div></dl></div>`
    act.innerHTML = `<button class="key-go" data-w="To-${s.n}">Walk to its gate</button><button class="btn alt" data-w="${s.id}">Go straight in</button><button class="btn alt" id="s-cut" aria-pressed="${isCut}">${isCut ? 'Close the floor' : 'Open the floor'}</button><button class="btn alt" id="s-plan">Plan</button><button class="btn alt save" data-sv="${s.id}" aria-pressed="${y}">${y ? 'Saved' : 'Save'}</button>`
    if (swap) { out.classList.remove('fresh'); void out.offsetWidth; out.classList.add('fresh'); on.change() }
  }
  const set = (s, swap = true) => { cur = last[s.level] = s; paint(swap) }
  grid.addEventListener('click', e => { const b = e.target.closest('button'); if (b) set(byId(b.dataset.n)) })
  grid.addEventListener('keydown', e => { const m = { ArrowLeft: -1, ArrowRight: 1, ArrowUp: -7, ArrowDown: 7 }[e.key]; if (!m) return; e.preventDefault(); const L = SHOPS.filter(s => s.level === cur.level), s = L[Math.min(L.length - 1, Math.max(0, L.indexOf(cur) + m))]; set(s); cells.find(c => c.dataset.n === s.id).focus({ preventScroll: true }) })
  act.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; if (b.id === 's-cut') { on.open(); $('#s-cut').focus({ preventScroll: true }) } else if (b.id === 's-plan') on.plan(cur.level); })
  seg.forEach(b => b.addEventListener('click', () => on.ride(+b.dataset.lv))); saved.on(() => paint())
  return { get cur() { return cur }, floor(l) { if (cur.level !== l && l < 2) set(last[l], false) }, pick(n) { set(byId('Shop-' + n)) }, cut(y) { if (isCut !== y) { isCut = y; paint() } } }
}
