#!/bin/bash
# Clean light maps and publish the walk-through homes, two maps at a time. usage: bash blender/walk.sh <blender.exe> <bakedir> [U3 U2 PH]
B="$1"; T="$2"; shift 2; cd "$(dirname "$0")/.."; mkdir -p public/walk
for n in "$@"; do read RS RF < <(python -c "import numpy as np,sys;print(*[np.load(sys.argv[1]+k+'_mask.npy',mmap_mode='r').shape[0] for k in ('shell','furn')])" "$T/${n}_"); python blender/inset.py "$T/$n.glb" "$T/$n.in.glb" $RS $RF; npx gltf-transform meshopt "$T/$n.in.glb" "public/walk/$n.glb" --quantize-texcoord 16 --quantize-position 16 >/dev/null 2>&1; cp "$T/$n.json" "public/walk/$n.json"
  mkdir -p public/walk/s; node blender/phone.mjs "$T/$n.in.glb" "$T/$n.s.glb"; npx gltf-transform meshopt "$T/$n.s.glb" "public/walk/s/$n.glb" --quantize-texcoord 16 --quantize-position 16 >/dev/null 2>&1      # phones
  for d in day eve; do for p in shell furn; do ("$B" -t 2 -b --factory-startup -P blender/walkmaps.py -- "$T" ${n}_${p}_$d 2>&1 | grep -E "Error|Traceback|line [0-9]+, in|mean"
    python - "$T/${n}_${p}_${d}_8.npy" "public/walk/${n}_${p}_$d" <<'P'
import sys,numpy as np
from PIL import Image
i=Image.fromarray(np.load(sys.argv[1])); import os; d,b=os.path.split(sys.argv[2]); os.makedirs(d+'/s',exist_ok=True); i.resize((i.width//2,)*2,Image.BOX).save(f'{d}/s/{b}.avif',quality=90,subsampling='4:4:4',speed=6); i.save(sys.argv[2]+'.avif',quality=93,subsampling='4:4:4',speed=6); i.save(sys.argv[2]+'.webp',quality=94,method=4) # webp only for browsers without avif
P
  ) & done; wait; done; done
rm -f "$T"/_in*.exr "$T"/_out*.exr; ls -la public/walk | awk '{print $5,$9}'
