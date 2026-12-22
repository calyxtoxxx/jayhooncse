"""Host-side quick shaded probe of the horizon heightfields (no Blender needed)."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import horizon_terrain as ht

OUT = HERE.parent / "renders"


def render_probe(name, d, suffix=""):
    rock = ht.rock_colors(d)
    snow = ht.snow_colors(d)
    # face-level snow mask as the mesh will use
    sf = d["snow"]
    fm = 0.25 * (sf[:-1, :-1] + sf[:-1, 1:] + sf[1:, 1:] + sf[1:, :-1])
    snowface = fm > 0.50
    # per-vertex display colour: snow where majority of neighbouring faces are snow
    col = rock.copy()
    sm = sf > 0.5
    col[sm] = snow[sm]
    # simple sun+sky relight (linear)
    n = np.stack([d["nxv"], d["nyv"], d["nzv"]], axis=-1)
    L = np.array([-0.45, -0.52, 0.72]); L = L / np.linalg.norm(L)
    ndl = np.clip((n * L).sum(-1), 0, 1)
    sky = 0.5 + 0.5 * n[..., 2]
    # ambient occlusion-ish from concavity
    ao = np.clip(1.0 + d["conc"] * 0.025, 0.55, 1.08)
    light = ((0.30 + 0.95 * ndl) * sky * ao)[..., None] * np.array([1.10, 0.98, 0.84])
    srgb = np.clip(col * light * 1.25, 0, 1) ** (1 / 2.2)
    img = (np.clip(srgb, 0, 1) * 255).astype(np.uint8)[::-1]
    # silhouette on sky background
    bg = np.zeros_like(img) + np.array([120, 150, 185], dtype=np.uint8)
    mask = (d["z"] > 0.4)[::-1]
    bg[mask] = img[mask]
    Image.fromarray(bg).resize((d["nx"] * 4, d["ny"] * 4), Image.LANCZOS).save(OUT / f"Phase4_Horizon_probe_{name[-1]}{suffix}.png")

    # local maxima diagnostics (window maxima)
    z = d["z"]
    from numpy.lib.stride_tricks import sliding_window_view
    k = 18
    pad = np.pad(z, k, mode="constant")
    wins = sliding_window_view(pad, (2 * k + 1, 2 * k + 1))
    mx = wins.max(axis=(2, 3))
    peaks = np.argwhere((z == mx) & (z > 0.22 * z.max()))
    order = np.argsort(-z[peaks[:, 0], peaks[:, 1]])
    print(f"--- {name} grid {d['nx']}x{d['ny']} zmax {z.max():.2f} snowverts {(sf>0.5).mean():.3f} snowfaces {snowface.mean():.3f}")
    for ii in order[:10]:
        j, i = peaks[ii]
        print("   local max x=%7.1f y=%7.1f z=%6.1f" % (d["X"][j, i], d["Y"][j, i], z[j, i]))


if __name__ == "__main__":
    names = sys.argv[1:] or list(ht.RANGES)
    for nm in names:
        full = nm if nm.startswith("Phase4_") else "Phase4_HorizonRange" + nm
        render_probe(full, ht.generate_range(full))
