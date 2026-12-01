import numpy as np, glob, os, sys
from PIL import Image
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
W, H = 1920, 1080
yy, xx = np.mgrid[0:H, 0:W].astype(float)
# keep the right/centre (pack) area, fade every edge into the slide colour #061A17
d = np.maximum(np.abs((xx - 0.62 * W) / (0.52 * W)), 0) ** 2 + ((yy - 0.52 * H) / (0.56 * H)) ** 2
mask = np.clip(1.25 - d, 0, 1)[..., None]
mask = mask * mask * (3 - 2 * mask)
C = np.array([6, 26, 23], float)
for i, f in enumerate(sorted(glob.glob(src + "/f*.png"))):
    a = np.array(Image.open(f).convert("RGB"), float)
    k = min(1.0, i / 18.0); k = k * k * (3 - 2 * k)      # fade in from the slide colour, not from black
    Image.fromarray(np.clip(C + (a - C) * mask * k, 0, 255).astype(np.uint8)).save(dst + "/" + os.path.basename(f))
print("done")
