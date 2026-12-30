# Amberlane website

One-page site for Amberlane, a sample property brand, with a live 3D model of the building.

    npm install
    npm run dev       # http://localhost:5183
    npm run build     # finished site goes to dist/, upload that folder to any static host

## Where to change things

- `index.html`: headings, text, phone numbers, email, registration and disclaimer (all sample details)
- `src/ride.js`: the 3D scenes of the page, with the camera and the hour in each one
- `src/content.js`: room notes, one building fact per floor (`FACTS`), amenities, location map
- `src/style.css`: colours, type and layout of the page. `src/walk.css`: the same for the walk inside
- `src/main.js`: scrolling, the floors bar, opening a floor, dialogs and the booking form. `src/interiors.js`: the room gallery with its plan
- `src/finder.js`: "Which light is yours?", saved list and compare. `src/shops.js`: the shops bar
- `src/world.js`: the 3D building, one day of light (`DAY`), and which windows are lit (`lights`). `src/materials.js`: surfaces
- `src/tour.js`, `src/walk.js`, `src/nav.js`: the walk inside a home or shop
- `STATUS` in `src/content.js`: availability per home, empty until supplied
- `public/images/`: photos and room images

Links that open a place directly: `#floor-7`, `#finder`, `#location`, `#walk=A-601`, `#homes=A-601,B-302`.
The design and the research behind it are in `DESIGN.md`. Earlier designs are kept in `_work/design-before-lift/` and `_work/design-lift/`.

## Rebuilding the 3D model (optional, needs Blender 5)

    bash blender/publish.sh <path to blender.exe> <temp folder> homes shell site
    blender -b --factory-startup -P blender/interiors.py -- <render folder> final
    blender -b --factory-startup -P blender/closing.py -- <render folder> final
    python blender/stills.py <render folder>

Phones and tablets get their own light copy of the building in `public/models/s/`, merged into few pieces so scrolling stays
smooth. Make it again after any change to the 3D models or the soft shadows, or phones will keep showing the old building:

    node blender/lite.mjs

`src/layout.js` says how the modules make up the building and is shared by the page and that script. `src/surfaces.js` lists the surfaces.

Light for the walk-in homes (20 to 30 minutes per home type):

    blender -b --factory-startup -P blender/walk.py -- <bake folder> U3 1536 2048 150     # then U2 and PH
    bash blender/walk.sh <path to blender.exe> <bake folder> U3 U2 PH

Settings go in front of the first command: `RESUME=1` carries on after a stop, `DAY=1` redoes only the daylight,
`GPU=1` uses an NVIDIA card. `walk.sh` cleans the light, blends the joins and writes `public/walk/`, with half-size
copies for phones in `public/walk/s/`.

Every piece of furniture and every fitting is drawn in `blender/furniture.py`, with the shape tools in `blender/kit.py`.
`blender/showroom.py` photographs single pieces, so a new shape can be judged before the long bake. The clear layers
(varnish, lacquer, glaze) and the room exposure are in `src/walk.js`.

Moving or adding any furniture changes the light layout, so bake that home again in full. Then run
`publish.sh ... homes` so the floor view matches; it writes `homes.glb` (the building's floors) and `rooms.glb`
(interiors, loaded after the first screen).

## The shops

- `src/tour.js` and `src/walk.js` hold the visit: street, staircase, passage, gate, inside.
- `blender/shops.py`: the 36 shops, their sizes, gates, toilets and interiors. `blender/shopfit.py`: shelves, counters, goods, machines.
- `blender/mall.py`: the street, the shops' staircase, the passage and the 36 numbered gates (called `M` in file names).
- `STATUS` in `src/content.js` also takes `"Shop 101": "Sold"` and so on.

    blender -b --factory-startup -P blender/shops.py -- shops.json          # plans, then copy to public/data/shops.json
    blender -b --factory-startup -P blender/shoptest.py -- <folder> 5 101   # quick test photos of shops
    blender -b --factory-startup -P blender/malltest.py -- <folder> stairs  # and of the way to them
    bash blender/shops.sh <path to blender.exe> <bake folder> M 5 101       # light them, about 30 minutes each

Links: `#walk=Shops` (the street), `#walk=To-101` (walk to a gate), `#walk=Shop-101` (straight in).
The uses shown, such as restaurant or salon, are ideas and not tenants.

All names, contacts, the address, the map and the registration number are samples. Room images are artist's impressions.
