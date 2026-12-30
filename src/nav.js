// Where you can stand, how to get there, and how high the floor is. Plan metres, one 5 cm grid per level.
const R = .2, R2 = Math.SQRT2
export class Nav {
  constructor(meta) {
    Object.assign(this, meta); const { nx, ny } = meta, n = nx * ny
    this.D = meta.grids.map(b => {
      const s = atob(b), d = new Float32Array(n); for (let i = 0; i < n; i++) d[i] = s.charCodeAt(i >> 3) >> (7 - (i & 7)) & 1 ? 0 : 99
      const at = (x, y) => x < 0 || y < 0 || x >= nx || y >= ny ? 0 : d[y * nx + x]
      for (let y = 0; y < ny; y++) for (let x = 0; x < nx; x++) { const i = y * nx + x; if (d[i]) d[i] = Math.min(d[i], at(x - 1, y) + 1, at(x, y - 1) + 1, at(x - 1, y - 1) + R2, at(x + 1, y - 1) + R2) }
      for (let y = ny; y--;) for (let x = nx; x--;) { const i = y * nx + x; if (d[i]) d[i] = Math.min(d[i], at(x + 1, y) + 1, at(x, y + 1) + 1, at(x + 1, y + 1) + R2, at(x - 1, y + 1) + R2) }
      for (let i = 0; i < n; i++) d[i] *= meta.cell; return d
    })
    if (this.stair?.swap) this.st = this.stair // the shops' staircase runs along x instead of y
    else if (this.stair) { const [x0, y0, x1, y1] = this.stair; this.st = { x0, y0, x1, y1, land: y0 + 1.1, inL: x0 + 1.15, inR: x1 - 1.15, run: y1 - y0 - 1.1, H: 3.1, line: y1 + .06 } }
  }
  /** Distance to the nearest thing you would bump into. */
  dist(x, y, lv = 0) {
    const { nx, ny, cell } = this, u = (x - this.ox) / cell - .5, v = (y - this.oy) / cell - .5, i = Math.floor(u), j = Math.floor(v); if (i < 0 || j < 0 || i >= nx - 1 || j >= ny - 1) return 0
    const d = this.D[lv], a = u - i, b = v - j, k = j * nx + i; return (d[k] * (1 - a) + d[k + 1] * a) * (1 - b) + (d[k + nx] * (1 - a) + d[k + nx + 1] * a) * b
  }
  onStair(x, y, lv) { const s = this.st; if (s?.swap) [x, y] = [y, x]; return !!s && lv === 0 && x > s.x0 && x < s.x1 && y > s.y0 && y < s.line }
  /** Floor height. Up on the right, a landing at the back, on up the left side. */
  height(x, y, lv = 0) {
    const s = this.st; if (!this.onStair(x, y, lv)) return lv * 3.1
    if (s.swap) [x, y] = [y, x]
    const h = s.H / 2; if (y <= s.land) return h; const t = Math.min(1, (y - s.land) / s.run); return x > (s.x0 + s.x1) / 2 ? h * (1 - t) : h * (1 + t)
  }
  /** One small step with sliding along walls. Changes p. */
  step(p, dx, dy) {
    const L = Math.hypot(dx, dy), n = Math.max(1, Math.ceil(L / .06)); dx /= n; dy /= n
    for (let q = 0; q < n; q++) {
      let x = p.x + dx, y = p.y + dy
      for (let k = 0; k < 4; k++) { const d = this.dist(x, y, p.lv); if (d >= R) break; const e = .05, gx = this.dist(x + e, y, p.lv) - this.dist(x - e, y, p.lv), gy = this.dist(x, y + e, p.lv) - this.dist(x, y - e, p.lv), g = Math.hypot(gx, gy) || 1; x += gx / g * (R - d + .002); y += gy / g * (R - d + .002) }
      if (this.dist(x, y, p.lv) < R - .03 || !this.cross(p, x, y)) return false
    }
    return true
  }
  /** Moves p to x, y and changes level at the top of the stair. The space under the top flight is closed. */
  cross(p, x, y) {
    const s = this.st, [a, b, pb] = s?.swap ? [y, x, p.x] : [x, y, p.y]; if (s && a < (s.x0 + s.x1) / 2 && a > s.x0 - .1 && (pb - s.line) * (b - s.line) <= 0 && pb !== b) {
      if (p.lv === 0 && b > pb) p.lv = 1; else if (p.lv === 1 && b < pb) p.lv = 0; else if (p.lv === 0) return false
    }
    p.x = x; p.y = y; return true
  }
  /** Would this straight line slip under the top flight? */
  under(a, b) { const s = this.st, [ax, ay, bx, by] = s.swap ? [a.y, a.x, b.y, b.x] : [a.x, a.y, b.x, b.y]; if (Math.max(ax, bx) < s.inR) return true; if ((ay - s.line) * (by - s.line) > 0 || ay === by) return false; const x = ax + (bx - ax) * (s.line - ay) / (by - ay); return x < s.inR + (s.swap ? R : 0) }
  /** Nearest place to stand. */
  near(x, y, lv = 0, r = R + .02, max = 2.5) {
    if (this.dist(x, y, lv) >= r) return { x, y, lv }
    for (let q = .05; q < max; q += .05) { let best = null; for (let a = 0; a < 32; a++) { const u = x + Math.cos(a / 16 * Math.PI) * q, v = y + Math.sin(a / 16 * Math.PI) * q, d = this.dist(u, v, lv); if (d >= r && (!best || d > best.d)) best = { x: u, y: v, lv, d } } if (best) return best }
    return null
  }
  line(a, b) { if (a.lv !== b.lv) return false; const L = Math.hypot(b.x - a.x, b.y - a.y), n = Math.ceil(L / .05), s = this.st; if (s && a.lv === 0 && (this.onStair(a.x, a.y, 0) !== this.onStair(b.x, b.y, 0)) && this.under(a, b)) return false; for (let i = 1; i < n; i++) if (this.dist(a.x + (b.x - a.x) * i / n, a.y + (b.y - a.y) * i / n, a.lv) < R - .015) return false; return true }
  /** Shortest comfortable route: A* on a 10 cm grid, then straightened. */
  path(from, to) {
    const c = this.cell * 2, W = this.nx >> 1, H = this.ny >> 1, N = W * H, s = this.st, id = p => { const i = Math.min(W - 1, Math.max(0, Math.round((p.x - this.ox) / c - .5))), j = Math.min(H - 1, Math.max(0, Math.round((p.y - this.oy) / c - .5))); return p.lv * N + j * W + i }
    const P = k => { const l = k >= N ? 1 : 0, q = k - l * N; return { x: this.ox + (q % W + .5) * c, y: this.oy + (Math.floor(q / W) + .5) * c, lv: l } }
    const ok = k => { const p = P(k); return this.dist(p.x, p.y, p.lv) }
    const snap = p => { let k = id(p); if (ok(k) >= R - .01) return k; let b = -1, bd = 9; for (let j = -4; j <= 4; j++) for (let i = -4; i <= 4; i++) { const q = k + j * W + i; if (q < 0 || q >= N * this.D.length) continue; const u = P(q), d = Math.hypot(u.x - p.x, u.y - p.y); if (u.lv === p.lv && d < bd && ok(q) >= R - .01) { bd = d; b = q } } return b }
    const a = snap(from), z = snap(to); if (a < 0 || z < 0) return null
    const g = new Float32Array(N * this.D.length).fill(1e9), came = new Int32Array(g.length).fill(-1), heap = [], goal = P(z), est = p => Math.hypot(p.x - goal.x, p.y - goal.y) + (p.lv !== goal.lv ? 2 : 0)
    const push = (k, f) => { let i = heap.push([f, k]) - 1; while (i) { const q = (i - 1) >> 1; if (heap[q][0] <= heap[i][0]) break; [heap[q], heap[i]] = [heap[i], heap[q]]; i = q } }
    const pop = () => { const t = heap[0], l = heap.pop(); if (heap.length) { heap[0] = l; let i = 0; for (;;) { let m = i, x = 2 * i + 1; if (x < heap.length && heap[x][0] < heap[m][0]) m = x; if (++x < heap.length && heap[x][0] < heap[m][0]) m = x; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m } } return t }
    g[a] = 0; push(a, 0); const done = new Uint8Array(g.length)
    while (heap.length) {
      const [, k] = pop(); if (done[k]) continue; done[k] = 1; if (k === z) break; const p = P(k), i = k % N % W
      for (let dy = -1; dy <= 1; dy++) for (let dx = -1; dx <= 1; dx++) {
        if (!dx && !dy || i + dx < 0 || i + dx >= W) continue; let q = k + dy * W + dx; if (q < p.lv * N || q >= (p.lv + 1) * N) continue; let u = P(q); const sw = s?.swap, ua = sw ? u.y : u.x, ub = sw ? u.x : u.y, pb = sw ? p.x : p.y
        if (s && ua < (s.x0 + s.x1) / 2 && ua > s.x0 - .1 && (pb - s.line) * (ub - s.line) < 0) { if (sw ? dy : dx) continue; if (p.lv === 0 && ub > pb) { q += N; u = P(q) } else if (p.lv === 1 && ub < pb) { q -= N; u = P(q) } else continue }
        const d = ok(q); if (d < R - .01 || dx && dy && (ok(k + dx) < R - .03 || ok(k + dy * W) < R - .03)) continue
        const cost = g[k] + Math.hypot(dx, dy) * c * (1 + .1 / d); if (cost < g[q]) { g[q] = cost; came[q] = k; push(q, cost + est(u)) }
      }
    }
    if (z !== a && came[z] < 0) return null
    const raw = []; for (let k = z; k >= 0; k = came[k]) raw.unshift(P(k)); raw[0] = { ...from }; if (this.dist(to.x, to.y, to.lv) >= R - .02) raw[raw.length - 1] = { ...to }
    const out = [raw[0]]; for (let i = 0; i < raw.length - 1;) { let j = raw.length - 1; while (j > i + 1 && !this.line(raw[i], raw[j])) j--; out.push(raw[j]); i = j } return out
  }
}
