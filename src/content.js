// Text for the floor explorer. Room names and sizes come from the exported plan data.
export const ROOM_NOTES = {
  living: 'The widest room in the home, with a full wall of glass to the light.', kitchen: 'A stone worktop, a steel sink and a tiled splashback.', dining: 'Set between the drawing room and the kitchen.',
  bedroom: 'The largest bedroom, with its own bathroom.', bedroom2: 'A quiet room with wide sliding windows.', bedroom3: 'Close to the entrance. Works well for guests or as a study.',
  bath: 'Tiled walls, hidden pipes and a walk-in shower.', balcony: 'Open to the air, shaded by the balcony above.', lounge: 'A family space that looks down into the double-height drawing room.', terrace: 'Your own garden terrace, open to the sky.',
}
/** Extra notes for the walk, by plan type and room. */
export const WALK_NOTES = {
  'PL-living': 'Double height, with glass on both levels.', 'PL-balcony': 'Open to the sky beside the double-height glass.', 'PL-kitchen': 'The stairs to the upper level start here.', 'PU-bedroom': 'Slides open to the garden terrace.', 'PU-bath': 'Tiled walls, hidden pipes and a walk-in shower.',
  Store: 'Closed storage beside the kitchen.', 'Wash yard': 'A place for the washing machine and drying.', 'Common toilet': 'For guests and the second bedroom.', Bathroom: 'Tiled walls, hidden pipes and a walk-in shower.',
}
/** Which homes are sold or reserved. Fill this in and the finder shows it, for example { 'A-501': 'Sold', 'B-302': 'Reserved' }. Empty means the site makes no claim. */
export const STATUS = {}
export const TYPES = { U3: { name: '3 BHK', img: 'u3' }, U2: { name: '2 BHK', img: 'u2' }, PL: { name: 'Penthouse, lower level', img: 'u3' }, PU: { name: 'Penthouse, upper level', img: 'pu' } }
/** How it is built: one fact for each floor the lift passes. */
export const FACTS = {
  2: ['Structure.', 'A reinforced concrete frame with solid block walls.'], 3: ['Walls.', 'Smooth painted walls inside. A weatherproof textured finish outside.'], 4: ['Kitchen.', 'A stone worktop, a steel sink and a tiled splashback.'],
  5: ['Flooring.', 'Large tiles throughout. A light finish on the terrace to keep it cool.'], 6: ['Doors and windows.', 'A solid main door, smooth inner doors and wide sliding windows.'], 7: ['Bathrooms.', 'Tiled walls, hidden pipes and simple, well made fittings.'], 8: ['Electrical.', 'Hidden wiring, modular switches and safety breakers.'],
  9: ['Double height.', 'The drawing room rises through two floors, with glass on both.'], 10: ['Garden terrace.', '14 by 22 feet beside the bedroom, open to the sky.'],
}
/** Homes on one level: { tower, unit, type, name } */
export function homes(l) {
  if (l === 0) return []
  if (l === 1) return [{ tower: 'A', unit: 2, type: 'U3', name: 'A-001' }, { tower: 'B', unit: 2, type: 'U2', name: 'B-001' }, { tower: 'B', unit: 3, type: 'U2', name: 'B-002' }]
  const n = (Math.min(l, 9) - 1) * 100, A = [0, 1, 2, 3].map(u => ({ tower: 'A', unit: u, type: l === 10 ? 'PU' : l === 9 ? 'PL' : 'U3', name: `A-${n + u + 1}` })), B = (l === 10 ? [] : l === 9 ? [2, 3] : [0, 1, 2, 3]).map(u => ({ tower: 'B', unit: u, type: 'U2', name: `B-${n + u + 1}` }))
  return [...A, ...B]
}
const I = { car: 'M3 15v-4l2-5h14l2 5v4M3 11h18M3 15h18v3h-3v-2H6v2H3zM7 13h1M16 13h1', lift: 'M5 3h14v18H5zM12 3v18M8 10l1-2 1 2M14 14l1 2 1-2', guest: 'M5 21V4h8a4 4 0 0 1 0 9H5', kids: 'M4 20 10 5h4l6 15M8 12h8M12 5v8M9.5 17h5', bench: 'M4 9h16M4 13h16M6 13v6M18 13v6M6 9V6M18 9V6', gazebo: 'M3 10 12 4l9 6zM6 10v10M18 10v10M4 20h16M9 16h6', gym: 'M3 9v6M6 7v10M18 7v10M21 9v6M6 12h12', guard: 'M12 3l7 3v5c0 5-3 8-7 10-4-2-7-5-7-10V6zM9 12l2 2 4-4', lawn: 'M3 20h18M6 20c0-4-1-6-2-8M8 20c0-6 1-9 3-12M13 20c0-5 1-7 3-9M17 20c0-3 1-5 3-6', tree: 'M12 21v-8M12 13a5 5 0 1 0-4-8 4.5 4.5 0 0 0-1 8zM12 13h4a4 4 0 0 0 1-7.500', water: 'M12 3s6 7 6 11a6 6 0 0 1-12 0c0-4 6-11 6-11zM9.500 14.500A2.500 2.500 0 0 0 12 17', cctv: 'M3 6l14 3-1.500 5L3 10.500zM17 10l3 1-1 3-3-1M7 12v4H3', fire: 'M9 8h6v13H9zM10 8V5h4v3M14 5l4-1M9 12h6', power: 'M13 3 5 14h6l-1 7 8-11h-6z' }
export const AMENITIES = [['car', 'Covered parking'], ['lift', 'Lifts in both towers'], ['guest', 'Visitor parking'], ['kids', 'Play area'], ['bench', 'Garden seating'], ['gazebo', 'Gazebos'], ['gym', 'Gym'], ['guard', 'Security desk'], ['lawn', 'Lawn for gatherings'], ['tree', 'Shade trees'], ['water', 'Water at all hours'], ['cctv', 'Camera security'], ['fire', 'Fire safety'], ['power', 'Backup power']].map(([k, t]) => `<li><svg viewBox="0 0 24 24" aria-hidden="true"><path d="${I[k]}"/></svg>${t}</li>`).join('')

// Location map. Roads and places are invented, as is the address.
const R = [[24, 'M120 215C420 180 640 250 900 262S1300 210 1520 250', 1], [16, 'M668 -20C690 180 676 420 716 640S740 860 736 960', 1], [11, 'M120 540C380 500 560 560 900 552S1300 600 1520 560'], [11, 'M1130 -20C1112 200 1150 420 1120 620S1090 860 1100 960'], [9, 'M330 -20C350 160 322 380 352 560S340 820 350 960'], [8, 'M120 770C420 740 700 800 1100 768S1360 740 1520 760'], [8, 'M716 640C860 640 960 600 1122 520'], [8, 'M900 262C930 360 910 450 930 552']]
const P = [[498, 330, 'City Park', 14, 5], [560, 470, 'Central School', -14, 5, 'end'], [884, 178, 'Metro Station', 0, -16, 'middle'], [1010, 330, 'Market Square', 14, 5], [1010, 470, 'Public Library', 0, 26, 'middle'], [830, 486, 'Sports Club', 0, -14, 'middle'], [470, 150, 'Bus Stand', 0, -14, 'middle'], [1250, 330, 'Riverside Hospital', 0, -16, 'middle'], [560, 690, 'Cinema', 14, 5], [930, 690, 'Art Museum', 0, 26, 'middle'], [1270, 670, 'Lake Garden', 0, -16, 'middle'], [440, 640, 'Town Hall', 0, 26, 'middle']]
export const MAP = `<svg viewBox="200 40 1240 850" role="img" aria-label="Sample map: Amberlane stands where Amber Lane meets Lantern Road">${R.map(([w, d, m]) => `<path class="r${m ? ' m' : ''}" pathLength="1" stroke-width="${w}" d="${d}"/>`).join('')}${R.map(([, d]) => `<path class="c" d="${d}"/>`).join('')}
<text class="rd" x="1200" y="222" transform="rotate(-2 1200 222)">Lantern Road</text><text class="rd" transform="translate(664 420) rotate(-94)">Amber Lane</text><text class="rd" x="1170" y="566" transform="rotate(4 1170 566)">Garden Avenue</text><text class="rd" transform="translate(1146 180) rotate(88)">Station Road</text><text class="rd" transform="translate(322 480) rotate(-90)">Mill Street</text><text class="rd" x="770" y="764">Lake Road</text>
${P.map(([x, y, t, dx, dy, a]) => `<g class="p"><circle cx="${x}" cy="${y}" r="4.500"/><text x="${x + dx}" y="${y + dy}" text-anchor="${a || 'start'}">${t}</text></g>`).join('')}
<g><circle class="pulse" cx="722" cy="300" r="22"/><circle class="home" cx="722" cy="300" r="9"/><text x="746" y="304" style="font-size:25px;font-weight:600">Amberlane</text><text class="rd" x="746" y="326">1 Amber Lane</text></g></svg>`
