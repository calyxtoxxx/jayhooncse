import json, sys, time
import requests
OUT = "character-production/probes/"
IDS = ["microsoft/TRELLIS", "microsoft/TRELLIS.2", "trellis-community/TRELLIS", "tencent/Hunyuan3D-2", "tencent/Hunyuan3D-2.1",
       "tencent/Hunyuan3D-2mv", "tencent/Hunyuan3D-2mini-Turbo", "stabilityai/TripoSR", "TencentARC/InstantMesh", "VAST-AI/CharacterGen",
       "Human3DAIGC/Make-A-Character", "dylanebert/Hunyuan3D-2.1", "victor/Hunyuan3D-2.1", "Jbowyer/Hunyuan3D-2.1", "NicolasG2523/Hunyuan3D-2",
       "mukaist/Hunyuan3D-2", "Bton/Hunyuan3D-2.1", "theseanlavery/Hunyuan3D-2-Cyborg", "hysts-mcp/TRELLIS", "mubarak-alketbi/Hunyuan3D-2mini-Turbo",
       "porova/Hunyuan3D-2mini-Turbo", "Nymbo/Character-Generator", "gokaygokay/Flux-TRELLIS"]
res = {}
for sid in IDS:
    try:
        r = requests.get("https://huggingface.co/api/spaces/" + sid, timeout=20)
        j = r.json() if r.status_code == 200 else {}
        rt = j.get("runtime") or {}
        models = j.get("models") or []
        entry = {"status": r.status_code, "stage": rt.get("stage"), "hardware": (rt.get("hardware") or {}).get("current"), "requested_hardware": rt.get("hardware") or {}, "sdk": j.get("sdk"), "host": j.get("host"), "subdomain": j.get("subdomain"), "models": models[:6], "error": rt.get("errorMessage")}
        res[sid] = entry
        print(sid, "|", entry["stage"], "|", entry["hardware"], "| host", entry["host"], "|", str(entry["error"])[:100])
    except Exception as e:
        res[sid] = {"error": repr(e)}
        print(sid, "ERR", repr(e))
    time.sleep(0.2)
json.dump(res, open(OUT + "space_runtime.json", "w", encoding="utf-8"), indent=1)
