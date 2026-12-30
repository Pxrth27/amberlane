import { QA, QB, B } from './world.js'
import { homes } from './content.js'
const box = ([a, b, c, d], cls) => `<rect class="${cls}" x="${a}" y="${b}" width="${(c - a).toFixed(3)}" height="${(d - b).toFixed(3)}"/>`
export const ink = p => p.deck.map(r => box(r, 'd')).join('') + p.green.map(r => box(r, 'g')).join('') + p.walls.map(r => box(r, 'w')).join('') + p.win.map(([a, b, c, d]) => c - a > d - b ? `<path class="win" d="M${a} ${b}H${c}V${d}H${a}ZM${a} ${(b + d) / 2}H${c}"/>` : `<path class="win" d="M${a} ${b}H${c}V${d}H${a}ZM${(a + c) / 2} ${b}V${d}"/>`).join('') + `<path class="l" d="${p.lines.join('') + p.doors.join('')}"/>`
export const BG = { U3: 'M0 0H7.75V1.53H15.3V8.35H4.6V7.5H0Z', PL: 'M0 0H7.75V1.53H15.3V8.35H4.6V7.5H0Z', PU: 'M0 0H7.75V1.53H15.3V8.35H4.6V7.5H0Z', U2: 'M0 0H12.3V4.49H9.850V5.830H7.270V7.550H1.300V6.500H0Z' }
/** Draw one level as an SVG plan. sel = { level, tower, unit }; zoom = phone view, framed on the chosen home. */
export function drawPlan(svg, plans, sel, zoom, onPick) {
  const low = sel.level < 2, all = homes(sel.level), show = low ? all : all.filter(h => h.tower === sel.tower); let s = '', labels = '', f = zoom ? 1.12 : low ? 1.25 : 1.14
  const at = h => { const [sx, sy, y] = (h.tower === 'A' ? QA : QB)[h.unit]; const ox = low && h.tower === 'B' ? B.x : 0, oy = low && h.tower === 'B' ? B.z : 0; return { sx, sy, ox, oy: oy + y } }
  const text = (x, y, name, dim, k = f) => { const w = name.split(' and '); labels += `<text class="halo" x="${x}" y="${y}" style="font-size:${.42 * k}px">${w.length > 1 ? `<tspan x="${x}" dy="-${.44 * k}">${w[0]} and</tspan><tspan x="${x}" dy="${.44 * k}">${w[1]}</tspan>` : name}</text>${dim ? `<text class="s halo" x="${x}" y="${y + .46 * k}" style="font-size:${.34 * k}px">${dim}</text>` : ''}` }
  if (low) { const p = plans[sel.level ? 'F1' : 'G']; s += p.rooms.map(r => { const n = +r.name.replace('Shop ', ''), [a, b, c, d] = r.r; return `<rect class="sh${n === sel.shop ? ' on' : ''}" data-n="${n}" x="${a}" y="${b}" width="${(c - a).toFixed(2)}" height="${(d - b).toFixed(2)}"/>` }).join('') + ink(p); p.rooms.forEach(r => text(r.x, r.y, r.name.replace('Shop ', ''), '', 2.3)); s += ink(plans.CA) + `<g transform="translate(${B.x} ${B.z})">${ink(plans.CB)}</g>` } else s += ink(plans[sel.tower === 'A' ? 'CA' : 'CB'])
  for (const h of show) {
    const { sx, sy, ox, oy } = at(h), on = h.tower === sel.tower && h.unit === sel.unit
    s += `<g class="u${on ? ' on' : ''}" data-u="${h.tower}${h.unit}" transform="translate(${ox} ${oy}) scale(${sx} ${sy})"><path class="bg" d="${BG[h.type]}"/>${ink(plans[h.type])}</g>`
    if (on && !low) for (const r of plans[h.type].rooms) { const small = r.r[2] - r.r[0] < 2; if (small && !zoom && r.key !== 'bath') continue; text(ox + (r.r[0] + r.r[2]) / 2 * sx, oy + (r.r[1] + r.r[3]) / 2 * sy, small ? ({ Bathroom: 'Bath', 'Common toilet': 'WC', 'Wash yard': 'Wash' }[r.name] || r.name) : r.name, small ? '' : r.dim, small ? f * .8 : f) }
    else text(ox + 7 * sx, oy + (low ? 5 : 4.2) * sy, h.name, '', low ? 2.6 : 2)
  }
  let v = low ? [-24, -41, 41, 53] : sel.tower === 'A' ? [-16.4, -11.6, 32.8, 23.2] : [-12.9, -10.8, 25.8, 21.6]
  if (zoom && !low) { const h = show.find(q => q.unit === sel.unit), { sx, oy, sy } = at(h), W = h.type === 'U2' ? 12.8 : 16.2, Hh = h.type === 'U2' ? 8.2 : 9.4; v = [sx > 0 ? -.2 : -W + .2, sy > 0 ? oy - .3 : oy - Hh + .3, W, Hh] }
  svg.setAttribute('viewBox', v.join(' ')); svg.innerHTML = s + `<g style="pointer-events:none">${labels}</g>`; svg.querySelectorAll('.u').forEach(g => g.addEventListener('click', () => onPick(g.dataset.u[0], +g.dataset.u[1]))); svg.querySelectorAll('.sh').forEach(g => g.addEventListener('click', () => onPick('S', +g.dataset.n)))
}
