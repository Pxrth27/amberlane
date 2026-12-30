"""python blender/stills.py <renderdir>   Turn the finished renders into the site's webp images."""
import sys, os, glob
from PIL import Image
src, out = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'public', 'images'); os.makedirs(out + '/rooms', exist_ok=True)
for f in sorted(glob.glob(src + '/*.png')):
    n = os.path.basename(f)[:-4]; im = Image.open(f).convert('RGB')
    if n == 'closing' and im.width == 2000: im.save(out + '/closing.webp', quality=84, method=6)
    elif n == 'u3-living-wide' and im.width == 2000: im.save(out + '/living.webp', quality=84, method=6)
    elif im.width == 800: im.save(f'{out}/rooms/{n}.webp', quality=82, method=6)
    else: print('skipped', n, im.size)
