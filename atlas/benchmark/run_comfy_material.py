"""Run the installed Comfy Tatami Image-to-Material graph on the glacial ice tile.

Uses only the local ComfyUI API (127.0.0.1:8188).  The source image must first
be placed in ComfyUI/input by texture_sources.py.  Outputs are copied into
benchmark/textures/ice_ai/ and summarised in comfy_result.json.
"""
from __future__ import annotations

import json
import shutil
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORKFLOW = Path(r"F:\jayhooncse\comfy-tatami\workflow\Comfy Tatami - Image to Material (API).json")
COMFY = "http://127.0.0.1:8188"
OUT = HERE / "textures" / "ice_ai"
COMFY_OUTPUT = Path(r"F:\AI\ComfyUI\ComfyUI_windows_portable\ComfyUI\output")


def get(url):
    with urllib.request.urlopen(url, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def post(url, obj):
    data = json.dumps(obj).encode("utf-8")
    req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode("utf-8"))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wf = json.loads(WORKFLOW.read_text(encoding="utf-8"))
    wf["99"]["inputs"]["image"] = "atlas_glacial_ice.png"
    for nid, prefix in {"69": "atlas_ice/glacial_basecolor", "66": "atlas_ice/glacial_roughness",
                        "91": "atlas_ice/glacial_normal", "82": "atlas_ice/glacial_height",
                        "79": "atlas_ice/glacial_ao"}.items():
        wf[nid]["inputs"]["filename_prefix"] = prefix
    started = time.time()
    res = post(COMFY + "/prompt", {"prompt": wf, "client_id": "atlas-benchmark"})
    pid = res["prompt_id"]
    print("queued", pid, flush=True)
    hist = None
    for _ in range(360):
        time.sleep(2)
        h = get(COMFY + "/history/" + pid)
        if pid in h and h[pid].get("outputs"):
            hist = h[pid]
            break
        if pid in h and h[pid].get("status", {}).get("status_str") == "error":
            raise RuntimeError(json.dumps(h[pid].get("status"), indent=2)[:4000])
    if not hist:
        raise TimeoutError("Comfy prompt did not finish in 12 minutes")
    copied = {}
    for nid, out in hist["outputs"].items():
        for item in out.get("images", []):
            src = COMFY_OUTPUT / item.get("subfolder", "") / item["filename"]
            if not src.exists():
                src = COMFY_OUTPUT / item["filename"]
            dst = OUT / item["filename"]
            if src.exists():
                shutil.copy2(src, dst)
                copied[nid] = {"file": dst.name, "source": str(src), "bytes": dst.stat().st_size}
    summary = {
        "prompt_id": pid, "elapsed_seconds": round(time.time() - started, 2),
        "workflow": str(WORKFLOW), "input": "atlas_glacial_ice.png",
        "engine": "ComfyUI 0.49.0 / Comfy Tatami Qwen-Image-Edit-2509 int8 + Marigold v2",
        "outputs": copied, "status": hist.get("status", {}),
    }
    (HERE / "comfy_result.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
