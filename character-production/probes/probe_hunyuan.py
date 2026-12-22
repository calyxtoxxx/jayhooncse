import sys, time, shutil, os, json, traceback
from gradio_client import Client, handle_file
OUT = os.path.dirname(os.path.abspath(__file__))
space = sys.argv[1] if len(sys.argv) > 1 else "tencent/Hunyuan3D-2"
slug = space.replace("/", "__")
img = sys.argv[2] if len(sys.argv) > 2 else os.path.join(OUT, "pollinations_test_flux.jpg")
res = {"space": space, "image": img, "t0": time.strftime("%H:%M:%S")}
t0 = time.time()
try:
    c = Client(space, verbose=True)
    out = c.predict(caption="a stylized cartoon explorer girl bust", image=handle_file(img), mv_image_front=None, mv_image_back=None,
                    mv_image_left=None, mv_image_right=None, steps=5.0, guidance_scale=5.0, seed=42.0, octree_resolution=256.0,
                    check_box_rembg=True, num_chunks=8000.0, randomize_seed=False, api_name="/generation_all")
    res["elapsed_sec"] = round(time.time() - t0, 1)
    res["raw_output"] = str(out)[:1500]
    # returns: filepath, filepath, str, dict, float  (mesh, texture?, ...)
    def maybe_copy(p, dst):
        if isinstance(p, str) and os.path.isfile(p):
            shutil.copyfile(p, os.path.join(OUT, dst))
            return {"saved": dst, "bytes": os.path.getsize(os.path.join(OUT, dst))}
        return None
    if isinstance(out, (tuple, list)):
        res["outputs"] = [str(o)[:300] for o in out]
        for i, o in enumerate(out):
            ext = ".glb" if i == 0 else (".png" if i == 1 else "")
            if ext:
                info = maybe_copy(o, "hunyuan3d2_probe" + ext)
                if info: res["mesh" if i == 0 else "texture"] = info
    res["ok"] = True
    print("RESULT:", json.dumps(res), flush=True)
except Exception as e:
    res["elapsed_sec"] = round(time.time() - t0, 1)
    res["ok"] = False
    res["error"] = repr(e)[:800]
    traceback.print_exc(limit=3)
    print("RESULT:", json.dumps(res), flush=True)
json.dump(res, open(os.path.join(OUT, "hunyuan_" + slug + "_result.json"), "w", encoding="utf-8"), indent=1)
