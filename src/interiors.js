// Interiors: one large photo, the plan beside it, and a list of rooms. All three point at the same room.
import { ink, BG } from './plan.js'
import { ROOM_NOTES, WALK_NOTES } from './content.js'
const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)]
const SET = [
  { t: '3 BHK', sub: 'Tower A', walk: 'A-501', levels: [['U3', 'u3', '']], big: { living: 'walk-3bhk' } }, { t: '2 BHK', sub: 'Tower B', walk: 'B-503', levels: [['U2', 'u2', '']], big: { living: 'walk-2bhk' } },
  { t: 'Penthouse', sub: 'Two levels', walk: 'A-801', levels: [['PL', 'u3', 'Lower level'], ['PU', 'pu', 'Upper level']], big: { living: 'walk-penthouse' } },
]
export function interiors(plans, on) {
  const box = $('#interiors'), type = $('#in-type'), list = $('#in-rooms'), svg = $('#in-plan'), img = $('.in-pic img', box), go = $('#in-w'), cap = $('figcaption', box); let set = SET[0], lv = 0, key = 'living'
  type.innerHTML = SET.map((s, i) => `<button data-i="${i}">${s.t}<small>${s.sub}</small></button>`).join('')
  const rooms = () => set.levels.flatMap(([p, im, name], l) => plans[p].rooms.filter(r => r.key).map(r => ({ ...r, l, im, name2: name, src: !l && set.big[r.key] ? `/images/${set.big[r.key]}.webp` : `/images/rooms/l/${im}-${r.key}.webp` })))
  function paint(fade) {
    const R = rooms(), r = R.find(q => q.l === lv && q.key === key) || R[0], p = set.levels[r.l][0]; lv = r.l; key = r.key
    $$('button', type).forEach((b, i) => { const y = SET[i] === set; b.classList.toggle('on', y); b.setAttribute('aria-pressed', y) })
    list.innerHTML = R.map((q, i) => `${set.levels.length > 1 && (!i || R[i - 1].l !== q.l) ? `<li class="lev">${q.name2}</li>` : ''}<li><button data-l="${q.l}" data-k="${q.key}" class="${q === r ? 'on' : ''}" aria-pressed="${q === r}"><span>${q.name}</span><small>${q.dim}</small></button></li>`).join('')
    svg.setAttribute('viewBox', p === 'U2' ? '-.15 -.15 12.6 7.9' : '-.15 -.15 15.6 8.7'); svg.setAttribute('aria-label', `Plan of the ${set.t}${r.name2 ? ', ' + r.name2.toLowerCase() : ''}`); svg.innerHTML = `<path class="bg" d="${BG[p]}"/>${plans[p].rooms.filter(q => q.key).map(q => `<rect class="rm${q.key === key ? ' here' : ''}" data-k="${q.key}" x="${q.r[0]}" y="${q.r[1]}" width="${q.r[2] - q.r[0]}" height="${q.r[3] - q.r[1]}"/>`).join('')}${ink(plans[p])}`
    img.src = r.src; img.alt = `${r.name}, ${set.t}. Artist's impression`; if (fade) { img.classList.remove('fresh'); void img.offsetWidth; img.classList.add('fresh') }
    $('b', cap).textContent = r.name; $('span', cap).textContent = WALK_NOTES[`${p}-${r.key}`] || ROOM_NOTES[r.key]; $('span', go).textContent = 'Walk into this room'; go.setAttribute('aria-label', `Walk into the ${r.name.toLowerCase()} of ${set.walk}`)
  }
  const to = (l, k) => { lv = l; key = k; paint(true) }
  type.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; set = SET[+b.dataset.i]; to(0, 'living') })
  list.addEventListener('click', e => { const b = e.target.closest('button'); if (!b) return; to(+b.dataset.l, b.dataset.k); $('.on', list).focus({ preventScroll: true }) })
  svg.addEventListener('click', e => { const k = e.target.dataset?.k; if (k) to(lv, k) }); go.addEventListener('click', () => on.walk(set.walk, set.levels.length > 1 ? `${lv}-${key}` : key)); paint()
}
