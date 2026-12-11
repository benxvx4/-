# Gives every photo the same look: neutral white balance, matched levels, gentle S-curve,
# navy shadows and warm highlights. Writes img/g/<name>.jpg (+ _sm, _bg) from img/<name>.jpg.
from PIL import Image, ImageFilter, ImageEnhance
import numpy as np, json, os
os.makedirs('img/g', exist_ok=True)
DIMS = json.loads(open('img/dims.js').read()[11:].rstrip(';\n'))
def grade(a):
    a = a.astype(np.float32) / 255
    m = a.reshape(-1, 3).mean(0); a = a * np.clip(1 + .35 * (m.mean() / m - 1), .92, 1.08)  # mild white balance, capped so coloured light survives
    y = a @ np.array([.299, .587, .114], np.float32)
    lo, hi = np.percentile(y, [.8, 99.6]); a = (a - lo) / max(hi - lo, 1e-3)          # matched levels
    a = np.clip(a, 0, 1); y = a @ np.array([.299, .587, .114], np.float32)
    s = a * a * (3 - 2 * a); a = a * .3 + s * .7                                   # S-curve
    y = (a @ np.array([.299, .587, .114], np.float32))[..., None]
    a = y + (a - y) * .88                                                            # a touch less saturation
    sh = np.clip(1 - y * 2.2, 0, 1); hl = np.clip(y * 1.6 - .6, 0, 1)
    a = a * (1 - .3 * sh) + np.array([.03, .07, .17], np.float32) * .3 * sh        # navy shadows
    a = a * (1 - .16 * hl) + np.array([1, .88, .7], np.float32) * .16 * hl            # warm highlights
    a = a * .97 + .015                                                               # lifted blacks, softer whites
    return (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)
def run():
  for n in DIMS:
    im = Image.fromarray(grade(np.asarray(Image.open(f'img/{n}.jpg').convert('RGB'))))
    im.save(f'img/g/{n}.jpg', quality=90)
    sm = im.copy(); sm.thumbnail((420, 420)); sm.save(f'img/g/{n}_sm.jpg', quality=84)
    b = im.copy(); b.thumbnail((480, 480)); b = ImageEnhance.Brightness(b.filter(ImageFilter.GaussianBlur(14))).enhance(.55); b.save(f'img/g/{n}_bg.jpg', quality=80)
  print('graded', len(DIMS))
if __name__ == '__main__': run()
