"""Generate compact, seamlessly tiling rock albedo + normal detail maps.

Run with host Python (numpy + Pillow):
    python horizon_textures.py
Outputs: phase4/textures/Phase4_Horizon_rock_albedo.png (1024)
         phase4/textures/Phase4_Horizon_rock_normal.png (512)
The albedo is a near-neutral, high-key granite grain multiplied by the mesh's
authored vertex colours; the normal map carries fine fracture / bedding relief.
"""
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
TEX = HERE.parent / "textures"
TEX.mkdir(exist_ok=True)


def fbm_fft(n, rng, beta=2.1, stretch=(1.0, 1.0), lo=1.0, hi=None):
    white = rng.standard_normal((n, n))
    F = np.fft.fft2(white)
    ky = np.fft.fftfreq(n)[:, None] * stretch[1] * n
    kx = np.fft.fftfreq(n)[None, :] * stretch[0] * n
    k = np.sqrt(kx * kx + ky * ky)
    k[0, 0] = 1.0
    filt = k ** (-beta)
    filt[k < lo] = 0.0
    if hi is not None:
        filt[k > hi] = 0.0
    filt[0, 0] = 0.0
    out = np.real(np.fft.ifft2(F * filt))
    out = (out - out.mean()) / (out.std() + 1e-9)
    return out


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def main():
    n = 1024
    rng = np.random.default_rng(90417)
    # multi-scale grain
    broad = fbm_fft(n, rng, beta=2.3, lo=1.0, hi=18.0)
    med = fbm_fft(n, rng, beta=1.9, lo=6.0, hi=90.0)
    fine = fbm_fft(n, rng, beta=1.2, lo=40.0, hi=380.0)
    # anisotropic bedding: thin streaks along U (horizontal)
    bed = fbm_fft(n, rng, beta=2.0, stretch=(0.30, 1.0), lo=2.0, hi=160.0)
    bed2 = fbm_fft(n, rng, beta=1.8, stretch=(0.55, 1.0), lo=4.0, hi=240.0)
    # fracture veins from zero-crossings of a smooth periodic field
    vfield = fbm_fft(n, rng, beta=2.5, lo=1.0, hi=28.0)
    vein = 1.0 - smoothstep(0.0, 0.085, np.abs(vfield))
    vfield2 = fbm_fft(n, rng, beta=2.2, lo=3.0, hi=60.0)
    vein2 = 1.0 - smoothstep(0.0, 0.060, np.abs(vfield2))

    alb = 0.830 + 0.042 * broad + 0.040 * med + 0.036 * fine + 0.030 * bed2
    alb -= 0.20 * (smoothstep(0.8, 1.8, bed))            # dark mica / bedding seams
    alb += 0.040 * (smoothstep(1.0, 2.0, bed2))          # pale feldspar streaks
    alb -= 0.34 * vein + 0.15 * vein2                     # fractures
    # mineral flecks (periodic wrap handled by modulo)
    speck = np.zeros((n, n))
    yy = rng.integers(0, n, 5200)
    xx = rng.integers(0, n, 5200)
    speck[yy, xx] = rng.uniform(-0.20, 0.14, 5200)
    # 3x3 soft splat, wrap
    sp = speck.copy()
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1):
            if dx == 0 and dy == 0:
                continue
            sp += 0.35 * np.roll(np.roll(speck, dy, axis=0), dx, axis=1)
    alb += sp
    alb = np.clip(alb, 0.28, 1.0)
    rgb = np.stack([alb * 1.0, alb * 0.985 + 0.005 * med, alb * 0.962 + 0.008 * bed2], axis=-1)
    rgb = np.clip(rgb, 0.0, 1.0)
    im = Image.fromarray((rgb * 255 + 0.5).astype(np.uint8), "RGB")
    ap = TEX / "Phase4_Horizon_rock_albedo.png"
    im.save(ap, optimize=True)
    print("albedo", ap, ap.stat().st_size, "mean", rgb.mean(axis=(0, 1)).round(3))

    # normal map at 512 (downsampled from 1024 height for anti-aliased normals)
    height = 0.62 * med + 0.36 * fine + 0.55 * bed2 + 0.20 * broad - 1.10 * vein - 0.45 * vein2
    h = height.reshape(n // 2, 2, n // 2, 2).mean(axis=(1, 3))
    m = n // 2
    # periodic Sobel-like gradient
    gx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    gy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    strength = 2.6
    nx = -gx * strength
    ny = gy * strength          # OpenGL-style (+Y up in texture space)
    nz = np.ones_like(nx)
    L = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / L, ny / L, nz / L
    nrm = np.stack([nx * 0.5 + 0.5, ny * 0.5 + 0.5, nz * 0.5 + 0.5], axis=-1)
    nim = Image.fromarray((np.clip(nrm, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")
    npth = TEX / "Phase4_Horizon_rock_normal.png"
    nim.save(npth, optimize=True)
    print("normal", npth, npth.stat().st_size)


if __name__ == "__main__":
    main()
