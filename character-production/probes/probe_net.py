import json, time, urllib.request, urllib.error, ssl, os, sys

OUT = os.path.dirname(os.path.abspath(__file__))
UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
results = {}

def fetch(name, url, data=None, headers=None, timeout=25, save=None, method=None):
    h = {"User-Agent": UA}
    if headers: h.update(headers)
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    t0 = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            body = r.read()
            info = {"ok": True, "status": r.status, "final_url": r.geturl(), "content_type": r.headers.get("Content-Type"), "bytes": len(body), "sec": round(time.time()-t0, 2)}
            if save:
                with open(os.path.join(OUT, save), "wb") as f: f.write(body)
                info["saved"] = save
            try:
                txt = body.decode("utf-8", "replace")
                info["body_head"] = txt[:500]
            except Exception: pass
            results[name] = info
    except urllib.error.HTTPError as e:
        body = e.read()
        results[name] = {"ok": False, "status": e.code, "sec": round(time.time()-t0, 2), "body_head": body.decode("utf-8", "replace")[:500]}
    except Exception as e:
        results[name] = {"ok": False, "error": repr(e)[:300], "sec": round(time.time()-t0, 2)}
    print(name, json.dumps({k: v for k, v in results[name].items() if k != "body_head"}), "|", results[name].get("body_head", "")[:160].replace("\n", " "))

if __name__ == "__main__":
    which = sys.argv[1] if len(sys.argv) > 1 else "all"
    if which in ("all", "flow"):
        fetch("flow_labs", "https://labs.google/fx/tools/flow", timeout=25)
        fetch("flow_fx", "https://labs.google/fx/tools/flow/project", timeout=25)
        fetch("flow_about", "https://flow.google/", timeout=25)
    if which in ("all", "poll"):
        prompt = "stylized 3d cartoon character portrait, original young explorer girl, big expressive eyes, teal hooded cloak, brass goggles, warm Pixar-like clay render, bust, neutral beige background, clean silhouette, game-ready concept art"
        import urllib.parse
        url = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + "?width=768&height=768&seed=42&nologo=true&model=flux"
        fetch("pollinations_image_flux", url, timeout=120, save="pollinations_test_flux.jpg")
        url2 = "https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt) + "?width=768&height=768&seed=42&nologo=true"
        fetch("pollinations_image_default", url2, timeout=120, save="pollinations_test_default.jpg")
        fetch("pollinations_models", "https://image.pollinations.ai/models", timeout=25)
        payload = json.dumps({"model": "openai", "messages": [{"role": "user", "content": "Reply with exactly: PONG. Nothing else."}], "temperature": 0, "max_tokens": 20}).encode()
        fetch("pollinations_text_openai", "https://text.pollinations.ai/openai", data=payload, headers={"Content-Type": "application/json"}, timeout=60, save="pollinations_text_openai.json")
        fetch("pollinations_text_get", "https://text.pollinations.ai/Reply%20with%20exactly%20PONG?model=openai", timeout=60, save="pollinations_text_get.txt")
        fetch("pollinations_text_models", "https://text.pollinations.ai/models", timeout=30, save="pollinations_text_models.json")
    if which in ("all", "hf"):
        fetch("hf_whoami", "https://huggingface.co/api/whoami-v2", timeout=20)
        fetch("hf_spaces_trellis", "https://huggingface.co/api/spaces?search=TRELLIS&limit=15&sort=likes&direction=-1", timeout=25, save="hf_spaces_trellis.json")
        fetch("hf_spaces_hunyuan3d", "https://huggingface.co/api/spaces?search=Hunyuan3D&limit=20&sort=likes&direction=-1", timeout=25, save="hf_spaces_hunyuan3d.json")
        fetch("hf_spaces_triposr", "https://huggingface.co/api/spaces?search=TripoSR&limit=10&sort=likes&direction=-1", timeout=25, save="hf_spaces_triposr.json")
        fetch("hf_spaces_charactergen", "https://huggingface.co/api/spaces?search=CharacterGen&limit=10&sort=likes&direction=-1", timeout=25, save="hf_spaces_charactergen.json")
        fetch("hf_spaces_instantmesh", "https://huggingface.co/api/spaces?search=InstantMesh&limit=10&sort=likes&direction=-1", timeout=25, save="hf_spaces_instantmesh.json")
        fetch("hf_spaces_makecharacter", "https://huggingface.co/api/spaces?search=Make-A-Character&limit=10&sort=likes&direction=-1", timeout=25, save="hf_spaces_makecharacter.json")
        payload = json.dumps({"inputs": "a red apple"}).encode()
        fetch("hf_inference_public_sdxl", "https://api-inference.huggingface.co/models/stabilityai/stable-diffusion-xl-base-1.0", data=payload, headers={"Content-Type": "application/json"}, timeout=40)
        fetch("hf_router_models", "https://router.huggingface.co/v1/models", timeout=25)
    if which in ("all", "misc"):
        fetch("edge_speech_voices", "https://speech.platform.bing.com/consumer/speech/synthesize/readaloud/voices/list?trustedclienttoken=6A5AA1D4EAFF4E9FB37E23D68491D6F4", timeout=25)
        # free image gen alternatives (no-key pages)
        fetch("perchance", "https://perchance.org/ai-text-to-image-generator", timeout=25)
        fetch("pollinations_home", "https://pollinations.ai/", timeout=25)
        fetch("hf_home", "https://huggingface.co/", timeout=25)
        fetch("civitai", "https://civitai.com/", timeout=25)
    with open(os.path.join(OUT, "net_probe_%s.json" % which), "w", encoding="utf-8") as f:
        json.dump(results, f, indent=1)
