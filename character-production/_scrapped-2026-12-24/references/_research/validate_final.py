"""Final integrity check for the two identity reference collections."""
import os, json, hashlib, sys, re
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()

report = {"ok": True, "subjects": {}, "boards": {}, "checks": []}
all_hashes = {}
for pid in ("jay", "sunghoon"):
    d = os.path.join(ROOT, pid)
    mpath = os.path.join(d, "manifest.json")
    manifest = json.load(open(mpath, encoding="utf-8"))
    recs = list(manifest["items"]) + [manifest["supplemental_official_id"]]
    expected = {r["file"] for r in recs} | {"manifest.json", "README.md", "Narrative.md"}
    actual = set(os.listdir(d))
    if actual != expected:
        report["ok"] = False
        report["checks"].append(f"{pid}: directory mismatch extra={actual-expected} missing={expected-actual}")
    if len(manifest["items"]) != 10:
        report["ok"] = False
        report["checks"].append(f"{pid}: primary count != 10")
    out_items = []
    for rec in recs:
        p = os.path.join(d, rec["file"])
        try:
            with Image.open(p) as im:
                im.verify()
            with Image.open(p) as im:
                w, h, fmt = im.width, im.height, im.format
                im.load()
        except Exception as e:
            report["ok"] = False
            report["checks"].append(f"{pid}/{rec['file']}: cannot open: {e}")
            continue
        hs = sha(p)
        dims_ok = (w == rec["resolution"]["width"] and h == rec["resolution"]["height"])
        hash_ok = (hs == rec["sha256"])
        safe = bool(re.fullmatch(r"[A-Za-z0-9_.-]+", rec["file"]))
        url_ok = rec["final_url"].startswith("https://") and rec["source_page"].startswith("https://")
        if not (dims_ok and hash_ok and safe and url_ok):
            report["ok"] = False
            report["checks"].append(f"{pid}/{rec['file']}: dims_ok={dims_ok} hash_ok={hash_ok} safe={safe} url_ok={url_ok}")
        if hs in all_hashes:
            report["ok"] = False
            report["checks"].append(f"duplicate bytes: {pid}/{rec['file']} == {all_hashes[hs]}")
        all_hashes[hs] = f"{pid}/{rec['file']}"
        out_items.append({"file": rec["file"], "pixels": f"{w}x{h}", "format": fmt, "bytes": os.path.getsize(p), "sha256": hs, "hash_match": hash_ok, "dims_match": dims_ok, "kind": "supplemental" if rec is manifest["supplemental_official_id"] else "primary"})
    report["subjects"][pid] = {"primary": len(manifest["items"]), "supplemental": 1, "images": out_items}

for fn in ("jay_reference_board.jpg", "sunghoon_reference_board.jpg", "identity_reference_overview.jpg"):
    p = os.path.join(ROOT, "boards", fn)
    with Image.open(p) as im:
        im.verify()
    with Image.open(p) as im:
        im.load()
        report["boards"][fn] = {"pixels": f"{im.width}x{im.height}", "format": im.format, "bytes": os.path.getsize(p), "sha256": sha(p)}
for fn in ("README.md", "RESEARCH.md"):
    p = os.path.join(ROOT, fn)
    report["checks"].append(f"{fn}: {'present' if os.path.isfile(p) else 'MISSING'}")
    if not os.path.isfile(p):
        report["ok"] = False
report["total_final_images"] = sum(len(v["images"]) for v in report["subjects"].values())
report["unique_image_hashes"] = len(all_hashes)
with open(os.path.join(ROOT, "_research", "validation_report.json"), "w", encoding="utf-8") as f:
    json.dump(report, f, ensure_ascii=False, indent=2)
print("OK:", report["ok"], "| final images:", report["total_final_images"], "| unique hashes:", report["unique_image_hashes"])
for pid, v in report["subjects"].items():
    print(pid, "primary", v["primary"], "supplemental", v["supplemental"])
    for i in v["images"]:
        print(" ", i["kind"][:4], i["file"], i["pixels"], i["sha256"][:16])
for fn, v in report["boards"].items():
    print("BOARD", fn, v["pixels"], v["format"], v["bytes"])
if report["checks"]:
    print("CHECKS:", *report["checks"], sep="\n  ")
sys.exit(0 if report["ok"] else 1)
