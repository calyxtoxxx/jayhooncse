"""Annotate final stats JSONs with integration notes (host Python)."""
import json
from pathlib import Path

SRC = Path(__file__).resolve().parents[1] / "sources"
p = SRC / "Phase3_IceMountain_stats.json"
d = json.loads(p.read_text(encoding="utf-8"))
d["integration"] = {
    "role": "mountain_castle_portal_replacement",
    "suggested_ice_local_placement": [-14, -6],
    "portal_axis": "+X (asset local; no rotation needed)",
    "threshold_plane_asset_x_m": 26.0,
    "landing_floor_asset_z_m": 40.0,
    "portal_center_lateral_y_m": 0.0,
    "opening_clear_half_width_m": 7.2,
    "springing_z_m": 51.2,
    "apex_z_m": 65.6,
    "outer_hood_projection_x_m": 29.15,
    "threshold_collider_note": "At placement (-14,-6) the threshold facade plane maps to Ice X=+12.0, with the existing landing running out along +X from there; the 11.6 collider stops the player just before/at the jambs. Floor apron top is exactly Z=40.0.",
    "interior_recess": "Vaulted cave passage asset X=6.2..25.95, half-widths 7.1-8.25 m, vault apex 63.6-65.55 m, closed by an inner two-leaf frozen gate at X=13.1. Emissive lanterns/runes only; no runtime lights or colliders embedded.",
    "collision_note": "Visual-only replacement. Re-fit the old 40 m collider to the new footprint. Landing corridor itself is clear at Y in [-7.2, 7.2], Z>=40.",
    "bounds_note": "Blender X/Y horizontal, Z up. GLB is exported Y-up (Blender X,Y,Z -> glTF X,Z,-Y).",
}
p.write_text(json.dumps(d, indent=2), encoding="utf-8")
for n in ("Phase3_IceMountain", "Phase3_IceWallSegment", "Phase3_IceWallTower"):
    s = json.loads((SRC / f"{n}_stats.json").read_text(encoding="utf-8"))
    print(n, "tris", s["triangles"], "glb", s["glb_bytes"], "MB", round(s["glb_bytes"] / 1e6, 3),
          "mats", len(s["materials"]), "integration", bool(s.get("integration")))
