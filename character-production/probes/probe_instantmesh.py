import sys, time, shutil, os, json, traceback
from gradio_client import Client, handle_file
OUT = os.path.dirname(os.path.abspath(__file__))
img = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "pollinations_test_flux.jpg")
res = {"space": "TencentARC/InstantMesh", "image": img, "t0": time.strftime("%H:%M:%S")}
t0 = time.time()
try:
    c = Client("TencentARC/InstantMesh", verbose=True)
    res["preprocess_input"] = str(c.view_api(return_format="dict", print_info=False)["named_endpoints"]["/preprocess"]["parameters"][0].get("parameter_default"))
    r1 = c.predict(input_image=handle_file(img), do_remove_background=True, api_name="/preprocess")
    res["preprocess"] = str(r1)[:300]; print("preprocess:", res["preprocess"], flush=True)
    pimg = r1.get("path") if isinstance(r1, dict) else r1
    if pimg and os.path.isfile(pimg): shutil.copyfile(pimg, os.path.join(OUT, "instantmesh_processed.png"))
    r2 = c.predict(input_image=handle_file(img), sample_steps=30, sample_seed=42, api_name="/generate_mvs")
    res["mvs"] = str(r2)[:300]; print("mvs:", res["mvs"], flush=True)
    r3 = c.predict(api_name="/make3d")
    res["make3d"] = [str(x)[:300] for x in r3] if isinstance(r3, (list, tuple)) else str(r3)[:300]
    for i, o in enumerate(r3 if isinstance(r3, (list, tuple)) else [r3]):
        p = o.get("path") if isinstance(o, dict) else o
        if isinstance(p, str) and os.path.isfile(p):
            ext = os.path.splitext(p)[1] or ".obj"
            dst = "instantmesh_probe_%d%s" % (i, ext)
            shutil.copyfile(p, os.path.join(OUT, dst)); res.setdefault("files", []).append({"saved": dst, "bytes": os.path.getsize(os.path.join(OUT, dst))})
    res["ok"] = True
except Exception as e:
    res["ok"] = False; res["error"] = repr(e)[:700]; traceback.print_exc(limit=3)
res["elapsed_sec"] = round(time.time() - t0, 1)
json.dump(res, open(os.path.join(OUT, "instantmesh_result.json"), "w", encoding="utf-8"), indent=1)
print("RESULT:", json.dumps(res), flush=True)
