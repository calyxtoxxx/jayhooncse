import sys, json, traceback, time
from gradio_client import Client
OUT = "character-production/probes/"
sid = sys.argv[1]
slug = sid.replace("/", "__")
t0 = time.time()
try:
    c = Client(sid, verbose=False)
    info = c.view_api(return_format="dict", print_info=False)
    info["_probe"] = {"elapsed": round(time.time() - t0, 1)}
    json.dump(info, open(OUT + "gradio_api_" + slug + ".json", "w", encoding="utf-8"), indent=1, default=str)
    print("OK", sid, round(time.time() - t0, 1), "s; endpoints:", list((info.get("named_endpoints") or {}).keys()))
    for name, ep in (info.get("named_endpoints") or {}).items():
        print(" ", name, "params:", [(p.get("parameter_name"), p.get("python_type", {}).get("type")) for p in ep.get("parameters", [])], "->", [r.get("python_type", {}).get("type") for r in ep.get("returns", [])])
    for name, ep in (info.get("unnamed_endpoints") or {}).items():
        print("  unnamed", name, "params:", [(p.get("parameter_name"), p.get("python_type", {}).get("type")) for p in ep.get("parameters", [])])
except Exception as e:
    print("FAIL", sid, type(e).__name__, str(e)[:500])
    traceback.print_exc(limit=2)
