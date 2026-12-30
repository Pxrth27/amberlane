// How the building is put together from its modules. Read by the page (src/world.js) and by the script that prepares the phone model (blender/lite.mjs).
// Homes around each tower: [mirror x, mirror y, y offset]. Order matches the numbering 1,2,3,4.
export const QA = [[1, 1, 2.2], [-1, 1, 2.2], [-1, -1, -2.2], [1, -1, -2.2]]
export const QB = [[1, 1, -9.75], [1, -1, 9.75], [-1, -1, 9.75], [-1, 1, -9.75]]
export const B = { x: 3, z: -29.7 }
const A = m => QA.map(([sx, sz, z]) => [m, sx, sz, 0, z]), Bq = (m, q = QB) => q.map(([sx, sz, z]) => [m, sx, sz, B.x, B.z + z]), ca = ['CA', 1, 1, 0, 0], cb = ['CB', 1, 1, B.x, B.z]
/** Copies of modules that make one floor of one tower: [[module, mirror x, mirror z, x, z]] */
export const SRC = { Atyp: [...A('U3'), ca], Btyp: [...Bq('U2'), cb], A9: [...A('PL'), ca], A10: [...A('PU'), ca], B9: [...Bq('U2', QB.slice(2)), cb], G0: [['G', 1, 1, 0, 0]], G1: [['F1', 1, 1, 0, 0]], A1: [['U3', -1, -1, 0, -2.2], ca], B1: [...Bq('U2', QB.slice(2)), cb], A0: [ca], B0: [cb] }
const P = ['ext', 'leaf', 'glass', 'glow'], typ = [2, 3, 4, 5, 6, 7, 8]
/** Everything that stands from the start: [slot, copies, floors, parts] */
export const SLOTS = [['Atyp', SRC.Atyp, typ, P], ['Btyp', SRC.Btyp, typ, P], ...[['A9', 9], ['A10', 10], ['B9', 9], ['G0', 0], ['G1', 1], ['A1', 1], ['B1', 1], ['A0', 0], ['B0', 0]].map(([n, l]) => [n, SRC[n], [l], P]),
  ['G2', [['T2', 1, 1, 0, 0]], [2], ['ext', 'furn', 'leaf']], ['A11', [['RA', 1, 1, 0, 0]], [11], ['ext']], ['B9r', [['RB1', 1, 1, B.x, B.z]], [9], ['ext', 'furn', 'leaf']], ['B10', [['RB2', 1, 1, B.x, B.z]], [10], ['ext']]]
/** Which homes the windows of a slot belong to; shops ask with tower 'S'. */
export const LIT = { Atyp: ['A', 0, 1, 2, 3], Btyp: ['B', 0, 1, 2, 3], A9: ['A', 0, 1, 2, 3], A10: ['A', 0, 1, 2, 3], B9: ['B', 2, 3], A1: ['A', 2], B1: ['B', 2, 3], G0: ['S', 0], G1: ['S', 0] }
/** Phone model: every point knows its floor by one number, 12 floors for each group. X: furnished floors 9 and 10, seen from the terrace. */
export const GROUP = { A: 0, B: 12, G: 24, X: 36 }
/** Pieces drawn in one plain colour share one material on phones; these keep their own. */
export const OWN = new Set(['glass', 'railglass', 'glow', 'lit', 'lamp', 'tail', 'city', 'cityleaf', 'citydark', 'cityroad', 'cityground', 'cityline'])
