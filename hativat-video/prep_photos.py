# Builds img/ (resized photos, blurred backgrounds, dims.js) from photos/
from PIL import Image, ImageFilter, ImageEnhance
import glob, json, os
os.makedirs('img', exist_ok=True); dims = {}
for f in sorted(glob.glob('photos/*/*.jpg')):
    n = os.path.splitext(os.path.basename(f))[0]
    im = Image.open(f).convert('RGB'); im.thumbnail((1500, 1500), Image.LANCZOS)
    im.save(f'img/{n}.jpg', quality=88); dims[n] = [im.width, im.height]
    sm = im.copy(); sm.thumbnail((420, 420)); sm.save(f'img/{n}_sm.jpg', quality=82)
    b = im.copy(); b.thumbnail((480, 480)); b = b.filter(ImageFilter.GaussianBlur(14)); b = ImageEnhance.Brightness(b).enhance(.55)
    b.save(f'img/{n}_bg.jpg', quality=80)
open('img/dims.js', 'w').write('const DIMS=' + json.dumps(dims) + ';')
