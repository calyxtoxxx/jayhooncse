"""Lossy image-transcode pass for the two Candy landmark GLBs (host Python).

Keeps geometry, materials and image semantics untouched; re-encodes only the
embedded PNG texture maps as JPEG so the exported assets fit their byte budget.
Usage: python candy_glb_optimize.py path/to/asset.glb
"""
import io
import json
import struct
import sys
from pathlib import Path
from PIL import Image

p = Path(sys.argv[1])
d = p.read_bytes()
magic, version, total = struct.unpack_from("<4sII", d, 0)
assert magic == b"glTF" and version == 2
jlen, jtype = struct.unpack_from("<I4s", d, 12)
assert jtype == b"JSON"
j = json.loads(d[20:20 + jlen])
boff = 20 + jlen
blen, btype = struct.unpack_from("<I4s", d, boff)
assert btype == b"BIN\x00"
bin0 = boff + 8
blob = d[bin0:bin0 + blen]

views = j["bufferViews"]
img_by_view = {im["bufferView"]: im for im in j.get("images", [])}
new_parts = []
new_views = []
off = 0
converted = 0
for i, v in enumerate(views):
    data = blob[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]]
    if i in img_by_view and img_by_view[i].get("mimeType") == "image/png":
        im = Image.open(io.BytesIO(data)).convert("RGB")
        name = img_by_view[i].get("name", "")
        q = 92 if "normal" in name else (86 if "roughness" in name else 89)
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=q, subsampling=0 if "normal" in name else 1)
        data = buf.getvalue()
        img_by_view[i]["mimeType"] = "image/jpeg"
        converted += 1
    nv = dict(v)
    nv["byteOffset"] = off
    nv["byteLength"] = len(data)
    new_parts.append(data)
    new_views.append(nv)
    pad = (-len(data)) % 4
    if pad:
        new_parts.append(b"\x00" * pad)
    off += len(data) + pad
j["bufferViews"] = new_views
newblob = b"".join(new_parts)
j["buffers"][0]["byteLength"] = len(newblob)
js = json.dumps(j, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
js += b" " * ((-len(js)) % 4)
out = bytearray()
out += b"glTF" + struct.pack("<II", 2, 12 + 8 + len(js) + 8 + len(newblob))
out += struct.pack("<I4s", len(js), b"JSON") + js
out += struct.pack("<I4s", len(newblob), b"BIN\x00") + newblob
p.write_bytes(out)
print(f"optimized {p.name}: {len(d)} -> {len(out)} bytes, {converted} images -> JPEG")
