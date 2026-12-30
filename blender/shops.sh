#!/bin/bash
# Light and publish shops for the walk-through. usage: bash blender/shops.sh <blender.exe> <bakedir> [numbers, or M for the street, stairs and passage; default all shops]   Finished shops are skipped; AGAIN=1 redoes them.
B="$1"; T="$2"; shift 2; cd "$(dirname "$0")/.."; mkdir -p public/walk/s "$T"
for n in ${*:-1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 101 102 103 104 105 106 107 108 109 110 111 112 113 114 115}; do
  k=S$n; [ $n = M ] && k=M; [ -f "$T/$k.ok" ] && [ -z "$AGAIN" ] && continue; case $n in M) RS=2048; RF=1536;; 101|115) RS=1536; RF=2048;; 13|15|17|21) RS=896; RF=1792;; *) RS=896; RF=1408;; esac; t0=$SECONDS
  RESUME=1 PYTHONUNBUFFERED=1 "$B" -t ${THREADS:-8} -b --factory-startup -P blender/walk.py -- "$T" $k $RS $RF ${SPP:-48} 2>&1 | grep -E "Error:|Traceback|line [0-9]+, in" ; ok=1
  for p in shell furn; do for d in day eve; do "$B" -t ${THREADS:-8} -b --factory-startup -P blender/walkmaps.py -- "$T" ${k}_${p}_$d 2>&1 | grep -E "Error:|line [0-9]+, in|mean" > "$T/last_$k.txt"; grep -q mean "$T/last_$k.txt" || { ok=0; cat "$T/last_$k.txt"; }; done; done
  if [ $ok = 1 ]; then python blender/inset.py "$T/$k.glb" "$T/$k.in.glb" $RS $RF; npx gltf-transform meshopt "$T/$k.in.glb" public/walk/$k.glb --quantize-texcoord 16 --quantize-position 16 >/dev/null 2>&1; node blender/phone.mjs "$T/$k.in.glb" "$T/$k.s.glb" >/dev/null; npx gltf-transform meshopt "$T/$k.s.glb" public/walk/s/$k.glb --quantize-texcoord 16 --quantize-position 16 >/dev/null 2>&1; cp "$T/$k.json" public/walk/
    python - "$T" $k <<'P'
import sys,numpy as np; from PIL import Image
T,k=sys.argv[1:]
for p in ('shell_day','shell_eve','furn_day','furn_eve'):
    i=Image.fromarray(np.load(f'{T}/{k}_{p}_8.npy')); h=i.resize((i.width//2,)*2,Image.BOX); i.save(f'public/walk/{k}_{p}.avif',quality=88,subsampling='4:4:4',speed=6); h.save(f'public/walk/s/{k}_{p}.avif',quality=88,subsampling='4:4:4',speed=6); h.save(f'public/walk/{k}_{p}.webp',quality=88,method=4)
P
    rm -f "$T/last_$k.txt" "$T/$k"_*.npy "$T/$k"_*.clean "$T/$k.in.glb" "$T/$k.s.glb"; touch "$T/$k.ok"; echo "DONE $n in $((SECONDS-t0)) s, $(du -ck public/walk/$k* | tail -1 | cut -f1) KB, phone $(du -ck public/walk/s/$k* | tail -1 | cut -f1) KB, $(date +%H:%M)"; else echo "FAILED $n"; fi
done
