import sys, time, shutil, os, json, traceback
from gradio_client import Client, handle_file
OUT = os.path.dirname(os.path.abspath(__file__))
img = sys.argv[1] if len(sys.argv) > 1 else os.path.join(OUT, "pollinations_test_flux.jpg")
res = {"space": "microsoft/TRELLIS.2", "image": img, "t0": time.strftime("%H:%M:%S")}
t0 = time.time()
try:
    c = Client("microsoft/TRELLIS.2", verbose=True)
    try:
        r0 = c.predict(api_name="/start_session")
        res["start_session"] = str(r0)[:300]
        print("start_session:", r0, flush=True)
    except Exception as e:
        res["start_session_error"] = str(e)[:300]
        print("start_session failed (continuing):", e, flush=True)
    out = c.predict(image=handle_file(img), seed=42.0, resolution="512", ss_guidance_strength=7.5, ss_guidance_rescale=0.7,
                    ss_sampling_steps=12.0, ss_rescale_t=5.0, shape_slat_guidance_strength=7.5, shape_slat_guidance_rescale=0.5,
                    shape_slat_sampling_steps=12.0, shape_slat_rescale_t=3.0, tex_slat_guidance_strength=1.0,
                    tex_slat_guidance_rescale=0.0, tex_slat_sampling_steps=12.0, tex_slat_rescale_t=3.0,
                    decimation_target=100000.0, texture_size=1024.0, api_name="/generate_glb")
    res["elapsed_sec"] = round(time.time() - t0, 1)
    res["raw_output"] = str(out)
    p = out if isinstance(out, str) else (out.get("path") if isinstance(out, dict) else str(out))
    if p and os.path.isfile(p):
        dst = os.path.join(OUT, "trellis2_probe.glb")
        shutil.copyfile(p, dst)
        res["saved"] = dst
        res["bytes"] = os.path.getsize(dst)
    res["ok"] = True
    print("RESULT:", json.dumps(res), flush=True)
except Exception as e:
    res["elapsed_sec"] = round(time.time() - t0, 1)
    res["ok"] = False
    res["error"] = repr(e)[:800]
    traceback.print_exc(limit=3)
    print("RESULT:", json.dumps(res), flush=True)
json.dump(res, open(os.path.join(OUT, "trellis2_probe_result.json"), "w", encoding="utf-8"), indent=1)
