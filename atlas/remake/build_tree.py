"""Build the standalone gnarled tree used around the hill."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import bpy  # noqa: E402

from common import reset_scene, join_by_material, print_stats, export_glb, MODELS_DIR  # noqa: E402
from treegen import build_tree  # noqa: E402


def main():
    reset_scene()
    build_tree(height=8.2, base_r=0.62, seed=7, canopy=34, leaves=True, roots=6, branches=7)
    join_by_material("Gnarled")
    print_stats("gnarled_tree")
    out = MODELS_DIR / "gnarled_tree.glb"
    export_glb(out)
    print("WROTE", out, out.stat().st_size)


if __name__ == "__main__":
    main()
