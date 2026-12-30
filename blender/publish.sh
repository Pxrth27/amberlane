#!/bin/bash
# Bake + export groups, then compress into public/. usage: bash blender/publish.sh <blender.exe> <tmpdir> homes shell site
set -e; B="$1"; T="$2"; shift 2; cd "$(dirname "$0")/.."
for g in "$@"; do
  [ -n "$READY" ] || "$B" -b --factory-startup -P blender/export.py -- "$T" $g 2>&1 | grep -E "Error|Traceback|line [0-9]+, in|OVERLAP|exported" | grep -v HIP || true
  for m in $g $([ $g = homes ] && echo rooms); do
  python - "$T/$m.glb" <<'Q'
# give every material a colour of its own by a hair, or the optimiser merges look-alikes and their names are lost
import sys,json,struct
f=sys.argv[1]; b=open(f,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); rest=b[20+n:]
for i,m in enumerate(j.get('materials',[])):
    p=m.setdefault('pbrMetallicRoughness',{}); c=p.get('baseColorFactor',[1,1,1,1]); c[2]=max(0,round(c[2]*.98-i*1e-4,6)); p['baseColorFactor']=c
o=json.dumps(j,separators=(',',':')).encode(); o+=b' '*(-len(o)%4); open(f,'wb').write(b[:8]+struct.pack('<I',20+len(o)+len(rest))+struct.pack('<I',len(o))+b[16:20]+o+rest)
Q
  npx gltf-transform optimize "$T/$m.glb" "public/models/$m.glb" --compress meshopt --simplify false --instance false --palette false --flatten false --join false --prune-attributes false --texture-compress false >/dev/null 2>&1
  done
  [ $g = shops ] && node blender/split.mjs public/models/shops.glb public/models >/dev/null && rm public/models/shops.glb
  [ $g = shops ] || python -c "import json,sys;json.dump(json.load(open('$T/$g.json')),open('public/data/$g.json','w'),separators=(',',':'))"
done
python - "$T" <<'P'
import sys,glob,os
from PIL import Image
for f in glob.glob(sys.argv[1]+'/*.png'): Image.open(f).convert('L').save('public/textures/ao/'+os.path.basename(f)[:-4]+'.webp',quality=82)
P
ls -la public/models | awk '{print $5,$9}'
