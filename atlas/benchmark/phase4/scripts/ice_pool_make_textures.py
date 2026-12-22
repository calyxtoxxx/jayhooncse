"""Generate compact, tileable detail maps for the Phase 4 frozen-bog ice sheet.

Outputs (1024 px, under atlas/benchmark/phase4/textures/phase4_ice_pool/):
  pool_ice_detail_basecolor.jpg  neutral frost/scour/fracture mottling (multiplies vertex colour)
  pool_ice_detail_normal.png     tangent-space micro relief (grain, scrape ridges, hairline cracks)
  pool_ice_detail_roughness.jpg  gloss variation (polished lanes vs rime patches vs frost cracks)

Run with the host Pillow/NumPy python:
  python.exe ice_pool_make_textures.py
"""
from __future__ import annotations
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / "textures" / "phase4_ice_pool"
OUT.mkdir(parents=True, exist_ok=True)
N = 1024


def spectral(n, seed, beta=2.0, sx=1.0, sy=1.0, kmin=0.0, kmax=1e9):
    """Periodic (tileable) gaussian random field via spectral synthesis."""
    rng = np.random.default_rng(seed)
    fx = np.fft.fftfreq(n)[:, None] * n  # cycles per tile
    fy = np.fft.fftfreq(n)[None, :] * n
    mag = np.sqrt((fx * sx) ** 2 + (fy * sy) ** 2)
    mag[0, 0] = 1.0
    amp = mag ** (-beta / 2.0)
    amp[mag < kmin] = 0.0
    amp[mag > kmax] = 0.0
    amp[0, 0] = 0.0
    phase = rng.uniform(0, 2 * math.pi, (n, n))
    spec = amp * np.exp(1j * phase)
    field = np.real(np.fft.ifft2(spec))
    field -= field.mean()
    field /= field.std() + 1e-9
    return field


def periodic_blur(mask, radius):
    """Gaussian blur with wrap-around via FFT."""
    n = mask.shape[0]
    fx = np.fft.fftfreq(n)[:, None]
    fy = np.fft.fftfreq(n)[None, :]
    g = np.exp(-2 * (math.pi ** 2) * (radius ** 2) * (fx ** 2 + fy ** 2))
    return np.real(np.fft.ifft2(np.fft.fft2(mask) * g))


def draw_wrapped(draw_fn, n=N):
    """Draw on a 3x3 tiled canvas then fold so lines wrap seamlessly."""
    im = Image.new("L", (n, n), 0)
    dr = ImageDraw.Draw(im)
    draw_fn(dr, 0, 0)
    a = np.asarray(im, dtype=np.float32) / 255.0
    out = a.copy()
    # wrap contributions from neighbours
    out += np.roll(a, n, axis=0) + np.roll(a, -n, axis=0)
    out += np.roll(a, n, axis=1) + np.roll(a, -n, axis=1)
    return np.clip(out, 0, 1)


def crack_mask(seed, count, length=(180, 520), width=2, branch=True):
    rng = np.random.default_rng(seed)

    def draw(dr, ox, oy):
        for c in range(count):
            x = rng.uniform(0, N)
            y = rng.uniform(0, N)
            ang = rng.uniform(0, 2 * math.pi)
            L = rng.uniform(*length)
            pts = [(ox + x, oy + y)]
            steps = int(L / 14)
            for s in range(steps):
                ang += rng.uniform(-0.36, 0.36)
                if rng.random() < 0.12:
                    ang += rng.choice([-1.0, 1.0]) * rng.uniform(0.4, 0.9)
                x += math.cos(ang) * 14
                y += math.sin(ang) * 14
                pts.append((ox + x, oy + y))
                if branch and s == steps // 2:
                    ba = ang + rng.choice([-1, 1]) * rng.uniform(0.5, 1.0)
                    bx, by = x, y
                    bp = [(ox + bx, oy + by)]
                    for q in range(int(steps * 0.4)):
                        ba += rng.uniform(-0.4, 0.4)
                        bx += math.cos(ba) * 12
                        by += math.sin(ba) * 12
                        bp.append((ox + bx, oy + by))
                    dr.line(bp, fill=int(rng.uniform(110, 210)), width=max(1, width - 1))
            dr.line(pts, fill=int(rng.uniform(160, 255)), width=width)
    return draw_wrapped(draw)


def main():
    # ------------------------------------------------------------------ masks
    # wind-streak grain, stretched along U (texture x == wind direction in UV)
    streak = spectral(N, 11, beta=1.7, sx=0.22, sy=1.0, kmin=6)
    grain = spectral(N, 12, beta=1.1, sx=1.0, sy=1.0, kmin=24)
    mottle = spectral(N, 13, beta=2.6, sx=1.0, sy=1.0, kmin=2, kmax=28)
    fine = spectral(N, 14, beta=0.8, kmin=90)
    cracks = crack_mask(21, 26, length=(140, 520), width=2, branch=True)
    cracks_fine = crack_mask(22, 45, length=(60, 220), width=1, branch=False)
    cracks_soft = periodic_blur(cracks, 0.8)
    rime = np.clip((spectral(N, 15, beta=2.3, kmin=3, kmax=34) - 0.15) * 1.6, 0, 1)
    rime = periodic_blur(rime, 1.2)

    # ------------------------------------------------------------------ base colour
    # neutral multiplier around 0.93 sRGB: bright frost, slightly darker teal veins
    lum = 0.935 + 0.030 * mottle + 0.022 * streak + 0.016 * grain + 0.014 * fine
    lum += 0.055 * cracks_soft + 0.030 * cracks_fine
    lum += 0.035 * rime
    lum -= 0.035 * np.clip(-streak - 0.4, 0, 2) * 0.6
    r = np.clip(lum - 0.012 - 0.010 * mottle + 0.012 * rime, 0, 1)
    g = np.clip(lum + 0.004, 0, 1)
    b = np.clip(lum + 0.012 + 0.008 * mottle + 0.006 * streak, 0, 1)
    bc = np.stack([r, g, b], axis=-1)

    # sparse bright frozen-bubble specks and dark pin-prick pores
    rng = np.random.default_rng(31)
    specks = Image.new("L", (N, N), 0)
    dr = ImageDraw.Draw(specks)
    for i in range(520):
        x, y = rng.uniform(0, N, 2)
        rr = rng.uniform(0.8, 3.0)
        dr.ellipse([x - rr, y - rr * rng.uniform(0.6, 1.0), x + rr, y + rr * rng.uniform(0.6, 1.0)], fill=int(rng.uniform(80, 220)))
    sp = periodic_blur(np.asarray(specks, dtype=np.float32) / 255.0, 0.7)
    sp = np.clip(sp * 1.6, 0, 1)
    bc = bc + sp[..., None] * np.array([0.07, 0.075, 0.075])
    bc = np.clip(bc, 0, 1)
    Image.fromarray((bc * 255 + 0.5).astype(np.uint8), "RGB").save(OUT / "pool_ice_detail_basecolor.jpg", quality=90, subsampling=0)

    # ------------------------------------------------------------------ height / normal
    height = (0.55 * periodic_blur(streak, 1.0) + 0.22 * periodic_blur(grain, 0.6) + 0.10 * periodic_blur(fine, 0.4)
              - 0.55 * cracks_soft - 0.28 * cracks_fine + 0.25 * rime + 0.10 * mottle
              + 0.35 * periodic_blur(sp, 0.5))
    # emboss-like scraping: add directional high-frequency ribs
    ribs = spectral(N, 17, beta=1.0, sx=0.18, sy=1.0, kmin=30, kmax=140)
    height += 0.12 * ribs
    gy, gx = np.gradient(height)
    strength = 2.6
    nx = -gx * strength
    ny = gy * strength
    nz = np.ones_like(nx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    # keep vectors pointing out of the surface; raise baseline strength a bit for readable relief
    nmap = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1)
    Image.fromarray((np.clip(nmap, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB").save(OUT / "pool_ice_detail_normal.png")

    # ------------------------------------------------------------------ roughness
    rough = 0.30 + 0.12 * mottle + 0.10 * streak - 0.07 * rime + 0.20 * cracks_soft + 0.14 * cracks_fine
    rough += 0.10 * np.clip(-streak, 0, 2) * 0.5 - 0.06 * np.clip(sp, 0, 1)
    rough = np.clip(rough, 0.06, 0.92)
    rg = np.stack([rough, rough, rough], axis=-1)
    Image.fromarray((rg * 255 + 0.5).astype(np.uint8), "RGB").save(OUT / "pool_ice_detail_roughness.jpg", quality=88, subsampling=0)

    for p in sorted(OUT.glob("pool_ice_detail_*")):
        print(p.name, p.stat().st_size)
    print("mean basecolor", bc.mean(axis=(0, 1)), "rough mean", float(rough.mean()))


if __name__ == "__main__":
    main()
