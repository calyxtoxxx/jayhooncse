"""Run the installed official Comfy Tatami image-to-material workflow on our garments.

Uses only stdlib HTTP. Waits for ComfyUI :8188, uploads each flat swatch, queues
the API workflow with unique prefixes, saves all five maps under materials/tatami.
"""
from __future__ import annotations
import copy
import json
import shutil
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "http://127.0.0.1:8188"
TATAMI = ROOT / "materials" / "tatami"
IN_COMFY = Path(r"F:\AI\ComfyUI\ComfyUI_windows_portable\ComfyUI\input")
OUT_COMFY = Path(r"C:\Users\ADMIN\Documents\ComfyUI\output") if False else None
WORKFLOW = Path(r"F:\jayhooncse\comfy-tatami\workflow\Comfy Tatami - Image to Material (API).json")


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=20) as r:
        return r.read()


def post(path, obj):
    req = urllib.request.Request(BASE + path, data=json.dumps(obj).encode(), headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())


def wait_ready(timeout=120):
    end = time.time() + timeout
    while time.time() < end:
        try:
            s = json.loads(get("/system_stats"))
            return s
        except Exception:
            time.sleep(2)
    raise TimeoutError("ComfyUI did not become ready")


def main():
    jobs = [
        ("jay_plaid", "jay_scarlet_tartan_swatch.png"),
        ("sunghoon_brocade", "sunghoon_raspberry_brocade_swatch.png"),
    ]
    stats = wait_ready()
    print("COMFY READY", stats.get("system", {}).get("comfyui_version"), stats.get("devices", [{}])[0].get("name"), flush=True)
    wf0 = json.loads(WORKFLOW.read_text(encoding="utf-8"))
    report = []
    for tag, fname in jobs:
        src = TATAMI / "inputs" / fname
        shutil.copyfile(src, IN_COMFY / fname)
        wf = copy.deepcopy(wf0)
        for nid, node in wf.items():
            if node["class_type"] == "LoadImage":
                node["inputs"]["image"] = fname
            if node["class_type"] == "SaveImageAdvanced":
                node["inputs"]["filename_prefix"] = f"tatami_{tag}_{node['inputs']['filename_prefix'].replace('tatami_', '')}"
        t0 = time.time()
        resp = post("/prompt", {"prompt": wf, "client_id": "jayhoon-character-production"})
        pid = resp["prompt_id"]
        print("QUEUED", tag, pid, flush=True)
        rec = {"tag": tag, "input": str(src), "prompt_id": pid, "started": t0}
        while True:
            time.sleep(3)
            try:
                hist = json.loads(get("/history/" + pid))
            except Exception:
                continue
            if pid in hist:
                rec["elapsed_s"] = round(time.time() - t0, 1)
                rec["status"] = hist[pid].get("status", {})
                outs = hist[pid].get("outputs", {})
                rec["outputs"] = []
                if not outs:
                    print("NO OUTPUTS", json.dumps(rec)[:2000], flush=True)
                for nid, o in outs.items():
                    for im in o.get("images", []):
                        q = urllib.parse.urlencode({"filename": im["filename"], "subfolder": im.get("subfolder", ""), "type": im.get("type", "output")})
                        data = get("/view?" + q)
                        dest = TATAMI / (tag + "_" + im["filename"].replace(f"tatami_{tag}_", "").replace("_00001_", ""))
                        dest.write_bytes(data)
                        rec["outputs"].append({"file": str(dest), "bytes": len(data), "source": im["filename"]})
                        print("SAVED", dest.name, len(data), flush=True)
                report.append(rec)
                break
            if time.time() - t0 > 900:
                rec["error"] = "timeout"
                report.append(rec)
                print("TIMEOUT", tag, flush=True)
                break
        (TATAMI / "tatami-run-report.json").write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print("ALL DONE", flush=True)


if __name__ == "__main__":
    main()
