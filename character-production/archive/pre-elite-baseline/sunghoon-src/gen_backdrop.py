"""Elegant royal violet / rose studio sweep texture used only for preview renders."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "textures"
W, H = 900, 1200
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
u = xx / W
v = yy / H   # 0 top, 1 bottom

# backdrop gradient: deep violet at top -> rose-magenta glow behind figure -> plum floor
top = np.array([38, 20, 74], np.float32)
mid = np.array([126, 47, 108], np.float32)
low = np.array([84, 29, 80], np.float32)
floor = np.array([35, 20, 48], np.float32)
arr = np.zeros((H, W, 3), np.float32)
for c in range(3):
    arr[..., c] = np.where(v < 0.58, top[c] + (mid[c] - top[c]) * (v / 0.58) ** 0.85,
                           mid[c] + (low[c] - mid[c]) * ((v - 0.58) / 0.42))
# lower horizon turns into a dark stage floor
fl = np.clip((v - 0.70) / 0.30, 0, 1) ** 1.35
arr = arr * (1 - fl[..., None] * 0.62) + floor * (fl[..., None] * 0.62)
# big soft rose halo behind the model (center upper-mid)
g1 = np.exp(-(((u - 0.52) / 0.34) ** 2 + ((v - 0.34) / 0.24) ** 2))
arr += g1[..., None] * np.array([62, 18, 34], np.float32)
# cool violet accent halo on camera-left
g2 = np.exp(-(((u - 0.12) / 0.23) ** 2 + ((v - 0.48) / 0.30) ** 2))
arr += g2[..., None] * np.array([22, 18, 56], np.float32)
# warm gold bounce near lower right
g3 = np.exp(-(((u - 0.86) / 0.20) ** 2 + ((v - 0.68) / 0.16) ** 2))
arr += g3[..., None] * np.array([34, 14, 8], np.float32)
# subtle vignette
vig = 1 - 0.26 * np.clip(((u - 0.5) / 0.62) ** 2 + ((v - 0.5) / 0.7) ** 2, 0, 1.3)
arr *= vig[..., None]
rng = np.random.default_rng(12)
arr += rng.normal(0, 1.1, (H, W, 1))
im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
im = im.filter(ImageFilter.GaussianBlur(0.6))
im.save(OUT / "studio_backdrop.jpg", quality=94, subsampling=0)
print("backdrop written")
