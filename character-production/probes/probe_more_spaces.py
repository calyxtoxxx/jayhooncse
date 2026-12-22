import requests, json, time
OUT = "character-production/probes/"
seen = {}
for q in ["image to 3d", "image-to-3d", "3d generator", "Hunyuan3D 2.1", "TRELLIS.2", "TripoSG", "Step1X-3D", "3D asset"]:
    try:
        r = requests.get("https://huggingface.co/api/spaces", params={"search": q, "limit": 30, "sort": "likes", "direction": -1}, timeout=20)
        for s in r.json(): seen.setdefault(s["id"], s.get("likes", 0))
    except Exception as e: print("search fail", q, e)
print("candidates", len(seen))
rows = []
for sid, likes in sorted(seen.items(), key=lambda x: -x[1])[:45]:
    try:
        j = requests.get("https://huggingface.co/api/spaces/" + sid, timeout=15).json()
        rt = j.get("runtime") or {}; hw = rt.get("hardware") or {}
        cur = hw.get("current"); stage = rt.get("stage")
        rows.append({"id": sid, "likes": likes, "stage": stage, "hw": cur, "sdk": j.get("sdk")})
        if stage == "RUNNING" and cur and not str(cur).startswith("zero"):
            print("NON-ZERO RUNNING:", sid, likes, cur, j.get("sdk"))
    except Exception as e: pass
json.dump(rows, open(OUT + "space_runtime_more.json", "w", encoding="utf-8"), indent=1)
print("RUNNING summary:")
for r in rows:
    if r["stage"] == "RUNNING": print(" ", r["id"], r["likes"], r["hw"], r["sdk"])
