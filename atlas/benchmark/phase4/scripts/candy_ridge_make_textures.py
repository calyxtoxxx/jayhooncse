"""Phase 4 Candy 'mini mountains' - compact rock-candy texture set.

Generates <=1024px tileable base-colour JPEGs in
atlas/benchmark/textures/phase4_candy_ridge/ (owned by the candy-ridge team).
Run with the host Pillow/NumPy interpreter.  Textures are intentionally
base-colour only (roughness/emission are scalar material values) so the three
GLBs stay well inside the 5 MB budget.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter

HERE = Path(__file__).resolve().parent
BENCH = HERE.parents[1]
OUT = BENCH / "textures" / "phase4_candy_ridge"
OUT.mkdir(parents=True, exist_ok=True)
S = 512


def fft_noise(seed, beta=1.8, lo=0.0, hi=1.0, shape=(S, S)):
    """Smooth tileable noise normalised to 0..1 (FFT-filtered white noise)."""
    rng = np.random.default_rng(seed)
    white = rng.standard_normal(shape)
    spec = np.fft.fft2(white)
    fy = np.fft.fftfreq(shape[0])[:, None] * shape[0]
    fx = np.fft.fftfreq(shape[1])[None, :] * shape[1]
    rad = np.sqrt(fx * fx + fy * fy)
    rad[0, 0] = 1.0
    filt = 1.0 / (rad ** beta)
    filt[0, 0] = 0.0
    if lo > 0:
        filt *= (rad >= lo)
    if hi < 1.0:
        filt *= np.exp(-(rad / (hi * shape[0] * 0.5)) ** 2)
    out = np.real(np.fft.ifft2(spec * filt))
    out -= out.min()
    out /= max(1e-9, out.max())
    return out


def ramp(s, stops):
    """Interpolate colour stops [(pos, (r,g,b)), ...] for array s in 0..1."""
    pos = np.array([p for p, _ in stops], dtype=np.float64)
    cols = np.array([c for _, c in stops], dtype=np.float64)
    out = np.zeros(s.shape + (3,), dtype=np.float64)
    for ch in range(3):
        out[..., ch] = np.interp(s, pos, cols[:, ch])
    return out


def strata(seed, stops, warp=0.045, fleck=0.55, vein=0.35, grain=0.11,
           dark_edge=0.06, crystal=0.35, size=S):
    """Tileable sedimentary sugar-crystal strata: gentle wavy horizontal bands,
    sugar grain, bright crystal flecks and thin crystalline fracture lines."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float64) / size
    w1 = fft_noise(seed, 2.1, shape=(size, size)) - 0.5
    w2 = fft_noise(seed + 11, 1.35, shape=(size, size)) - 0.5
    s = (yy + warp * 0.9 * w1 + warp * 0.32 * w2) % 1.0
    col = ramp(s, stops)
    # soft ledge-like shading at band boundaries (sedimentary micro-ledges)
    grad = np.abs(np.gradient(s, axis=0))
    grad = grad / (grad.mean() + 1e-9)
    col *= (1.0 - dark_edge * np.clip(grad - 0.8, 0, 3))[..., None]
    col += (dark_edge * 0.9 * np.clip(grad - 1.2, 0, 3))[..., None] * 0.3 * np.array([1.0, 0.86, 0.9])
    # crystalline grain
    g1 = fft_noise(seed + 23, 0.25, shape=(size, size)) - 0.5
    g2 = fft_noise(seed + 37, 0.9, lo=8, shape=(size, size)) - 0.5
    col *= (1.0 + grain * 2.0 * g1 + grain * 0.8 * g2)[..., None]
    # bright sugar flecks
    sp = fft_noise(seed + 41, 0.0, shape=(size, size))
    mask = np.clip((sp - (1.0 - 0.035 * fleck * 6)) / 0.06, 0, 1)
    col = col * (1 - mask[..., None] * 0.55) + np.array([1.0, 0.975, 0.985]) * mask[..., None] * 0.55
    # crystalline fracture lines (warped diagonal iso-lines)
    n3 = fft_noise(seed + 53, 1.7, shape=(size, size))
    for i, (fx, fy, amp) in enumerate(((3, 2, 1.0), (5, -3, 0.6), (2, -5, 0.5))):
        phase = (xx * fx + yy * fy + 2.1 * n3 + 0.11 * i) % 1.0
        d = np.minimum(phase, 1.0 - phase)
        line = np.exp(-(d / 0.012) ** 2)
        col = col * (1 - amp * vein * 0.45 * line[..., None]) + np.array([1.0, 0.97, 0.98]) * (amp * vein * 0.45 * line[..., None])
    # soft faceted crystal mosaic (low-frequency tone variation)
    cm = fft_noise(seed + 67, 1.1, lo=6, shape=(size, size)) - 0.5
    col *= (1.0 + crystal * 0.16 * cm)[..., None]
    return np.clip(col, 0, 1)


def frosting(seed, base, light, shadow, swirl=0.05, sparkle=0.5, size=S):
    """Soft piped-frosting: swirled pastel cream with sugar sparkle."""
    xx, yy = np.mgrid[0:size, 0:size].astype(np.float64) / size
    n1 = fft_noise(seed, 2.2, shape=(size, size)) - 0.5
    n2 = fft_noise(seed + 7, 1.4, shape=(size, size)) - 0.5
    # domain-warped swirl bands (tileable because inputs are periodic)
    u = (xx + swirl * 4.0 * n1) % 1.0
    v = (yy + swirl * 4.0 * n2) % 1.0
    ph = (2.0 * (u + v) + 0.8 * np.sin(2 * np.pi * (u - v))) 
    band = 0.5 + 0.5 * np.sin(2 * np.pi * ph)
    band = band ** 2.2
    col = (np.array(shadow) * (1 - band[..., None]) * 0.55 + np.array(base) * (0.45 + 0.55 * band[..., None]))
    hi = np.clip((band - 0.55) / 0.45, 0, 1)
    col = col * (1 - 0.55 * hi[..., None]) + np.array(light) * 0.55 * hi[..., None]
    # soft cloudy variation
    nc = fft_noise(seed + 31, 2.0, shape=(size, size)) - 0.5
    col *= (1 + 0.10 * nc)[..., None]
    # sparkle grains
    sp = fft_noise(seed + 47, 0.0, shape=(size, size))
    m = np.clip((sp - 0.984) / 0.012, 0, 1) * sparkle
    col = col * (1 - 0.8 * m[..., None]) + np.array([1.0, 0.99, 0.98]) * 0.8 * m[..., None]
    return np.clip(col, 0, 1)


def save(name, arr, quality=88):
    img = Image.fromarray((np.clip(arr, 0, 1) * 255.0 + 0.5).astype(np.uint8), "RGB")
    path = OUT / f"{name}.jpg"
    img.save(path, quality=quality, subsampling=1, optimize=True)
    print(f"{name}.jpg  {img.size}  {path.stat().st_size / 1024:.1f} kB")


def lerp3(a, b, t):
    return tuple(a[i] * (1 - t) + b[i] * t for i in range(3))


def main():
    # --- sugar-quartz strata ------------------------------------------------
    save("rose_sugar", strata(101, [
        (0.00, (0.84, 0.42, 0.58)), (0.10, (0.93, 0.54, 0.67)), (0.24, (0.965, 0.66, 0.75)),
        (0.36, (0.992, 0.86, 0.90)), (0.46, (0.95, 0.60, 0.72)), (0.58, (0.88, 0.46, 0.62)),
        (0.66, (0.95, 0.62, 0.73)), (0.78, (0.995, 0.92, 0.94)), (0.86, (0.975, 0.76, 0.83)),
        (1.00, (0.84, 0.42, 0.58)),
    ], fleck=0.7, vein=0.45, crystal=0.5, dark_edge=0.05))
    save("berry_sherbet", strata(151, [
        (0.00, (0.70, 0.18, 0.36)), (0.10, (0.85, 0.33, 0.51)), (0.24, (0.95, 0.55, 0.68)),
        (0.36, (0.992, 0.83, 0.87)), (0.46, (0.88, 0.38, 0.56)), (0.58, (0.78, 0.25, 0.44)),
        (0.68, (0.94, 0.52, 0.66)), (0.80, (0.995, 0.90, 0.90)), (0.90, (0.90, 0.42, 0.60)),
        (1.00, (0.70, 0.18, 0.36)),
    ], fleck=0.7, vein=0.42, crystal=0.55, dark_edge=0.05))
    save("pink_quartz", strata(202, [
        (0.00, (0.91, 0.50, 0.64)), (0.12, (0.965, 0.62, 0.72)), (0.26, (0.995, 0.78, 0.82)),
        (0.38, (0.97, 0.66, 0.75)), (0.50, (0.995, 0.88, 0.87)), (0.60, (0.93, 0.55, 0.68)),
        (0.74, (0.98, 0.72, 0.79)), (0.86, (0.998, 0.93, 0.92)), (1.00, (0.91, 0.50, 0.64)),
    ], fleck=0.65, vein=0.35, crystal=0.55, dark_edge=0.045))
    save("mint_sugar", strata(303, [
        (0.00, (0.48, 0.78, 0.68)), (0.10, (0.58, 0.87, 0.78)), (0.24, (0.74, 0.93, 0.86)),
        (0.36, (0.90, 0.975, 0.93)), (0.46, (0.64, 0.89, 0.81)), (0.58, (0.52, 0.82, 0.72)),
        (0.68, (0.78, 0.94, 0.87)), (0.80, (0.95, 0.985, 0.95)), (0.90, (0.65, 0.89, 0.81)),
        (1.00, (0.48, 0.78, 0.68)),
    ], fleck=0.6, vein=0.4, crystal=0.5, dark_edge=0.05))
    save("white_sugar", strata(404, [
        (0.00, (0.88, 0.80, 0.86)), (0.12, (0.975, 0.94, 0.95)), (0.26, (1.0, 0.985, 0.98)),
        (0.38, (0.955, 0.86, 0.90)), (0.50, (0.99, 0.97, 0.96)), (0.62, (0.985, 0.90, 0.92)),
        (0.76, (1.0, 0.99, 0.985)), (0.88, (0.94, 0.84, 0.89)), (1.00, (0.88, 0.80, 0.86)),
    ], fleck=0.45, vein=0.3, crystal=0.4, dark_edge=0.045))
    save("berry_seam", strata(505, [
        (0.00, (0.56, 0.04, 0.16)), (0.16, (0.74, 0.10, 0.27)), (0.32, (0.88, 0.22, 0.38)),
        (0.46, (0.78, 0.14, 0.31)), (0.58, (0.95, 0.44, 0.52)), (0.70, (0.82, 0.17, 0.34)),
        (0.84, (0.93, 0.36, 0.46)), (1.00, (0.56, 0.04, 0.16)),
    ], fleck=0.35, vein=0.45, crystal=0.4, grain=0.09, dark_edge=0.05))
    save("rose_glass", strata(606, [
        (0.00, (0.97, 0.74, 0.83)), (0.14, (1.0, 0.90, 0.93)), (0.28, (0.99, 0.96, 0.97)),
        (0.42, (0.985, 0.82, 0.89)), (0.56, (1.0, 0.94, 0.96)), (0.68, (0.96, 0.77, 0.86)),
        (0.82, (0.995, 0.97, 0.975)), (1.00, (0.97, 0.74, 0.83)),
    ], fleck=0.8, vein=0.55, crystal=0.75, dark_edge=0.04, grain=0.07))
    save("geode_opal", strata(707, [
        (0.00, (0.62, 0.50, 0.82)), (0.10, (0.80, 0.68, 0.92)), (0.22, (0.92, 0.80, 0.96)),
        (0.33, (0.72, 0.86, 0.90)), (0.44, (0.95, 0.90, 0.98)), (0.54, (0.74, 0.60, 0.90)),
        (0.66, (0.98, 0.88, 0.94)), (0.78, (0.84, 0.94, 0.92)), (0.90, (0.70, 0.56, 0.88)),
        (1.00, (0.62, 0.50, 0.82)),
    ], warp=0.09, fleck=0.95, vein=0.6, crystal=0.9, dark_edge=0.10, grain=0.08))

    # --- piped frosting -----------------------------------------------------
    save("frost_cream", frosting(811, (0.985, 0.93, 0.84), (1.0, 0.985, 0.94), (0.88, 0.74, 0.66), swirl=0.07, sparkle=0.5))
    save("frost_mint", frosting(822, (0.70, 0.91, 0.83), (0.92, 0.985, 0.95), (0.48, 0.78, 0.69), swirl=0.06, sparkle=0.45))
    save("frost_rose", frosting(833, (0.98, 0.66, 0.77), (1.0, 0.86, 0.90), (0.86, 0.46, 0.60), swirl=0.06, sparkle=0.45))
    print("textures done ->", OUT)


if __name__ == "__main__":
    main()
