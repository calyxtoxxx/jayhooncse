# Pipeline Evaluation — character production on RTX 5060 Ti 16 GB

Probe date: 2026-12-22 (Asia/Manila) · scout: `pipeline-scout` · machine: Windows, RTX 5060 Ti 16 GB (driver 621.47), 31.85 GB RAM, Blender 5.3.1, Edge installed, internet working, no credentials in the environment.

Machine-readable evidence: [`probe-results.json`](probe-results.json). Raw responses, API descriptors and test artifacts are in [`../probes/`](../probes/).

> **Bottom line:** No-key text-to-image works (Pollinations / Sana, watermarked, 1 image per 45 s) and `edge-tts` works. Google Flow is only a login-gated marketing page for us. Public no-key image-to-3D Spaces expose valid APIs but **every generation attempt was rejected by the anonymous ZeroGPU quota** — no GLB was produced. ComfyUI + Comfy Tatami are fully installed but stopped; Tatami is an image-to-PBR-material pipeline, not image-to-mesh. For the task at hand the strongest feasible route is a **Blender-built character from references, optionally with Tatami materials**, with local TripoSR/Hunyuan3D as an optional approved enhancement, not a dependency.

---

## 1. Google Flow — reachable, not usable

| Check | Result |
|---|---|
| `GET https://labs.google/fx/tools/flow` | 200, redirects to `https://flow.google.com/` |
| `GET https://labs.google/fx/tools/flow/project` | 200, redirects to `https://flow.google.com/project` |
| Page title | “Google Flow - AI Creative Studio for Video, Images & Custom Tools” |
| Auth evidence | Google bar contains `aria-label="Sign in"` linking to `accounts.google.com/ServiceLogin?...continue=https://flow.google.com/` |
| Credentials / browser session | None available; `huggingface.co/api/whoami-v2` is also unauthenticated (401) |

Flow is a Google-account product. Without the user's own signed-in Google session there is no way to create images/videos, and no bypass was attempted. Treat Flow as **unavailable** for this production.

## 2. Free / no-key image and text endpoints

### Pollinations image — works, with hard limits

Tested (see [`probes/pollinations_test_flux.jpg`](../probes/pollinations_test_flux.jpg), 768×768, 46,439 bytes, 0.82 s):

```
GET https://image.pollinations.ai/prompt/<urlencoded prompt>?width=768&height=768&seed=42&nologo=true&model=flux
```

* Actually served by **Sana** (`image.pollinations.ai/models` returns `["sana"]`; EXIF software field is `sana`), not Flux.
* Output is a coherent stylized 3D-cartoon bust (hooded explorer girl, round glasses, soft clay-like shading), but the **pollinations.ai watermark remains bottom-right despite `nologo=true`**. Crop/mask it or keep the art as reference only.
* **Rate limit:** anonymous tier is **1 image per 45 seconds per network**; a second request returned HTTP 402 `FREE_LIMIT` (“get unlimited … with a Pollinations API key”). Expect queueing when generating many concepts; higher resolution is untested.
* Free / no key; paid API key at `https://enter.pollinations.ai/` removes limits. No secret embedded.

### Pollinations text — only the plain GET worked

| Call | Result |
|---|---|
| `GET https://text.pollinations.ai/Reply%20with%20exactly%20PONG?model=openai` | **200 `PONG`** (0.52 s) |
| `GET https://text.pollinations.ai/models` | 200; only anonymous model is `openai-fast` (aliases `openai`, `gpt-oss`, …), described as “GPT-6 Luna, no reasoning (Azure)” |
| `POST https://text.pollinations.ai/openai` (`model: openai`) | 402 `FREE_LIMIT` (1 reply / 45 s per network) |
| Same POST with `model: openai-fast` | **400** `Invalid model or alias: "openai/gpt-6-luna:classic"` |
| `GET .../text?model=openai-fast` | **400** same invalid alias |

So the OpenAI-compatible route advertised by the models list is currently broken for anonymous clients, and the working plain GET is limited to one reply per 45 s. **Not dependable as the conversational runtime.** Safer runtime options: the locally installed Qwen4/Basalt endpoint on `127.0.0.1:9931` (per `comfy-tatami/README.md`; it was down at probe time), a local small LLM, or scripted/branched dialogue in the web app. Pollinations may be used opportunistically as a fallback.

### Hugging Face public inference

* `api-inference.huggingface.co` → DNS failure (`getaddrinfo failed`); the legacy free public inference host is gone/unusable here.
* `router.huggingface.co/v1/models` → 200 catalogue, but sampling requires an HF token. No anonymous image generation there.

## 3. Image-to-3D — public Spaces reachable, generation blocked by ZeroGPU quota

Installed `gradio_client 2.7.2`. API introspection worked anonymously against several RUNNING ZeroGPU Spaces (hardware `zero-a10g`):

| Space | Stage | Usable API found | Generation attempt |
|---|---|---|---|
| `microsoft/TRELLIS.2` | RUNNING | `/start_session`, `/generate_glb` (image, seed, resolution 512/1024/1536, decimation_target, texture_size, sampler params) | `start_session` OK; `/generate_glb` → **AppError: requested GPU duration (360 s) larger than maximum allowed; subscribe to HF PRO** (10.9 s) |
| `tencent/Hunyuan3D-2` | RUNNING | `/generation_all` (caption, image, mv images, steps, guidance, seed, octree_resolution, rembg, chunks) | **AppError: ZeroGPU quota exceeded — 135 s requested vs 104 s left** (7.8 s) |
| `TencentARC/InstantMesh` | RUNNING | `/preprocess` → `/generate_mvs` → `/make3d` | preprocessing + multiview OK; `/make3d` → **AppError: 60 s requested vs 0 s left** (twice) |
| `trellis-community/TRELLIS` | RUNNING | `/preprocess_image`, `/generate_and_extract_glb` | not attempted (quota exhausted) |
| `tencent/Hunyuan3D-2.1`, `dylanebert/Hunyuan3D-2.1` | RUNNING | `/shape_generation`, `/generation_all`, `/on_export_click` | not attempted (quota exhausted) |
| `gokaygokay/Flux-TRELLIS` | RUNNING | `/generate_flux_image`, `/image_to_3d`, `/extract_glb` | not attempted |
| `microsoft/TRELLIS` | CONFIG_ERROR | torch pin incompatible with ZeroGPU | — |
| `stabilityai/TripoSR` | RUNTIME_ERROR | pip build failure on the Space | — |
| `VAST-AI/CharacterGen` | RUNTIME_ERROR | xet download failure | — |
| `tencent/Hunyuan3D-2mini-Turbo` | RUNNING | `/config` → HTTP 500 (could not fetch API info) | — |
| `Human3DAIGC/Make-A-Character` | RUNNING on CPU-basic | not probed (not image-conditioned in the named-model sense) | — |

Other searched candidates were PAUSED / BUILD_ERROR / RUNTIME_ERROR (full table in `probe-results.json`). A broader scan of 168 hits for “image to 3d”, “image-to-3d”, “Hunyuan3D 2.1”, “TRELLIS.2”, “TripoSG” etc. found only **cpu-basic toy** Gradio apps outside ZeroGPU — no working no-quota served checkpoint. Test input was the Pollinations portrait; `/make3d` never ran, so **no textured mesh was produced**.

**Why it failed:** anonymous ZeroGPU allowance is per-network and was only ~104 s; TRELLIS.2 needs 360 s (PRO-only), Hunyuan3D-2 asks 135 s, InstantMesh's final step 60 s. A free HF token raises the limit, HF PRO enables longer jobs. The Spaces themselves are alive and the APIs are correct — this is a quota/auth wall, not an API bug. Retrying later without a token is possible but unreliable for production.

### Local image-to-3D feasibility (not downloaded — would need lead approval)

The ComfyUI embedded Python already proves the GPU stack: **Python 3.13.14, torch 2.14.1+cu130, `torch.cuda.is_available() == True`, RTX 5060 Ti**. PyTorch's own index lists `cp312-win_amd64` wheels for **cu130 and cu128** (e.g. `torch-2.14.1+cu130`), so a fresh Python 3.12 venv on Blackwell is viable. Feedstock details:

| Option | Weights & licence | Hardware / deps | Assessment |
|---|---|---|---|
| **TripoSR** (`stabilityai/TripoSR`) | MIT; HF repo ~1.5–2 GB incl. ViT/transformer | torch ≥2.0; needs its repo (no PyPI package — 404), pinned older transformers conflict with ComfyUI env 5.21.0 → own venv; `trimesh`, `omegaconf`, `onnxruntime`; 6 GB VRAM recommended | Easiest local install, seconds per image, fits 16 GB; coarse texture/geometry — useful for props/base blocking, weak on character faces |
| **Hunyuan3D-2.1** (`tencent/Hunyuan3D-2.1`) | tencent-hunyuan-community (custom); shape ~3.4B + paint 1.3B; tens of GB with variants | torch cu128/cu130, custom CUDA rasterizer/renderer extensions (Windows build pain), 16 GB tight — mini/turbo + low-VRAM flags; minutes per asset | Best-quality accessible single-image textured mesh for characters, but download + build risk |
| **InstantMesh** (`TencentARC/InstantMesh`) | Apache-2.0 | Zero123++ + InstantMesh; nvdiffrast on Windows painful; ~12 GB VRAM | Medium quality; hosted `make3d` would have been the quick path if quota existed |
| **TRELLIS / TRELLIS.2** | see repo; TRELLIS.2 is 4B-class | >24 GB VRAM locally | Not practical on 16 GB; hosted needs PRO |
| **TripoSG / CharacterGen / Make-A-Character** | TripoSG MIT | no working public endpoint found; not assessed locally | Skip |

**Most practical AI route right now:** if a textured AI mesh is genuinely required, either (a) supply a free HF / PRO token and call `microsoft/TRELLIS.2` or `tencent/Hunyuan3D-2` via the saved `gradio_client` scripts, or (b) install **TripoSR locally** in an isolated venv (~2 GB total download, MIT) for fast coarse meshes. Neither was executed here because quota blocked (a) and downloads need approval (b).

## 4. ComfyUI / Comfy Tatami — installed and ready, currently stopped

* **Port 8123 is not ComfyUI.** PID 19904 is the bundled `python -m http.server 8123 --bind 127.0.0.1` serving the static Three.js remake “The Hill Above” (`/` 200 with HUD HTML, `/docs` 404). Do not confuse it with a ComfyUI API.
* **Port 8188 (ComfyUI) refused connection**; **port 9931 (Qwen4/Basalt) refused connection** at probe time. ComfyUI is installed but not running.
* Install: `F:\AI\ComfyUI\ComfyUI_windows_portable` — ComfyUI **0.49.0**, torch **2.14.1+cu130**, log reports Total VRAM 16284 MB / RAM 31850 MB. Only built-in custom nodes (no image-to-3D nodes).
* Models from `comfy-tatami/model-manifest.json`: 12 files, **29.79 GB** (20.5 GB Qwen-Image-Edit-2509 int8 base, 5 × 1.7 GB Tatami LoRAs, 3 Marigold v2 VAEs, 3 embeddings). All verified previously by SHA-256.
* Prior measured run (README): official **Image-to-Material** workflow, 2048×2048, **123.9 s**, peak sampled VRAM **15,750 MiB** (301 MiB free) — runs on the 16 GB card with almost no headroom; nothing else GPU-heavy should run alongside.
* API graph: `comfy-tatami/workflow/Comfy Tatami - Image to Material (API).json` — `LoadImage` → 3 × (`SeamlessTilingVAE` + `VAEEncode`) → `UNETLoader` → `SeamlessTiling` → `ModelSamplingAuraFlow` → per-map LoRA + conditioning → `BasicGuider` + `DisableNoise` + `ManualSigmas("0.5, 0")` + euler → `SamplerCustomAdvanced` → `VAEDecode` → `MarigoldV2PostProcess` → `SaveImageAdvanced` (basecolor, roughness, AO, height 16-bit, normal; **no metalness**). Submittable to `POST http://127.0.0.1:8188/prompt` once started (outputs land under ComfyUI `output/`; API workflow prefixes `tatami_*`).
* Run: `F:\AI\ComfyUI\start-comfyui.cmd` (or `start-comfyui.ps1`) — pauses Qwen4 if present, starts `127.0.0.1:8188`, wakes Qwen4 on exit. No new downloads needed.
* **Scope:** Tatami converts a flat top-down image into **PBR material maps**, not a 3D mesh. Useful for a costume/cloth/leather panel texture on a Blender character; not an image-to-character solution. Text-to-Material would add ~49 GB (total ~79 GB) and was not installed.
* **Licence:** `Comfy-Org/Comfy-Tatami` HF card → **apache-2.0**; ComfyUI itself GPL-3.0.

## 5. Speech / TTS / STT and browser automation

* **pip installs succeeded:** `gradio_client 2.7.2`, `edge-tts 7.4.2`, `requests 2.34.2`, `websockets 17.4` (installed into the bundled runtime Python; scripts land in its `Scripts/`, use `python -m edge_tts`).
* **edge-tts synthesis tested OK:** `python -m edge_tts --voice en-US-JennyNeural --text "Hello! I am a free neural voice test." --write-media character-production/probes/edge_tts_en_US_JennyNeural.mp3` → **25,200-byte MP3**. `--list-voices` returned the full locale list (e.g. af-ZA-AdriNeural). No key, network required; uses Microsoft's Edge read-aloud service — voice availability and terms are third-party and should be treated as non-guaranteed / non-commercial-safe to confirm. Distinct voices are easy to pick per character.
* **Playwright:** not installed; `pip install --dry-run playwright` resolves `playwright 1.66.1` + `greenlet 3.5.6` (wheels available). Edge is installed at `C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe`, so Playwright/`channel="msedge"` avoids a browser download.
* **Browser Web Speech:** Edge exposes `window.speechSynthesis` (TTS) and `SpeechRecognition` (STT routes via an online service and needs mic permission); not exercised. Offline fallback: Windows SAPI via `System.Speech`.

## 6. Comparison and recommendation

| Route | Works today? | Cost / licence | Time to first asset | Character quality | Verdict |
|---|---|---|---|---|---|
| **Blender 5.3.1 procedural / hand-built** | Yes (installed) | Free, own output | Minutes–hours depending on detail | Full control: rig-ready, clean topology, stylized likeness from references | **Primary route** |
| **Pollinations image → concept art/reference** | Yes, 1 per 45 s, Sana, watermark | Free / paid key | <1 min | Good stylized 2D, not 3D | Use for concept/colour reference |
| **Public HF Space image-to-3D** | API reachable, **quota-blocked anonymously** | Free w/ HF token; PRO for TRELLIS.2 360 s | Unknown (1–10 min) | High potential (TRELLIS.2/Hunyuan3D-2.1) | Only with token/PRO or after quota reset |
| **Local TripoSR** | Feasible (not downloaded) | MIT, ~2 GB | Install ~10–20 min + seconds/run | Coarse | Optional fast AI base |
| **Local Hunyuan3D-2.1** | Feasible but risky (not downloaded) | Community licence, tens of GB, custom CUDA builds | Hours | Highest AI quality | Only if approved and time allows |
| **ComfyUI + Tatami** | Installed; start launcher | Apache-2.0 weights; ComfyUI GPL-3.0; already downloaded | ~2–3 min per material at 2K | N/A for geometry; good PBR maps | Apply to materials if time; not a mesh generator |
| **Google Flow** | No — sign-in required | Google account | — | — | Unusable |

**Recommended strongest feasible route:** build the character in **Blender 5.3.1** (procedural + hand-modeled low/mid-poly from the provided base references), use Pollinations/Sana or existing atlas images only as visual reference (watch watermark and 45 s limit), and if material richness is wanted, launch ComfyUI via the existing launcher and generate cloth/leather/metal PBR maps with Tatami (Apache-2.0, 2–3 min, must have exclusive GPU). For dialogue, use voice clips from `edge-tts` and scripted in-page dialogue or the local Qwen4 endpoint rather than Pollinations' flaky text API. For an AI textured mesh, the next best step is a token-enabled TRELLIS.2/Hunyuan3D call or a local TripoSR install — explicitly not required for a complete, presentable character and not yet proven here.

## 7. Reproduction quick reference

```powershell
$py = 'C:\Users\ADMIN\.dsh\dsh-runtimes\dsh-primary-runtime\dependencies\python\python.exe'
& $py character-production\probes\probe_net.py flow     # Flow page/auth signals
& $py character-production\probes\probe_net.py poll     # Pollinations image + text
& $py character-production\probes\probe_net.py hf       # HF spaces discovery / legacy inference
& $py character-production\probes\probe_spaces.py       # runtime stage for candidate Spaces
& $py character-production\probes\probe_gradio.py microsoft/TRELLIS.2
& $py character-production\probes\probe_trellis2.py     # fails: needs 360 s GPU / PRO
& $py character-production\probes\probe_hunyuan.py tencent/Hunyuan3D-2  # fails: quota
& $py character-production\probes\probe_instantmesh.py  # fails at /make3d: quota
& $py -m edge_tts --voice en-US-JennyNeural --text "Hello!" --write-media character-production\probes\out.mp3
```

Artifacts produced: `probes/pollinations_test_flux.jpg` (usable stylized portrait, watermarked), `probes/instantmesh_processed.png` (preprocessed input only), `probes/edge_tts_en_US_JennyNeural.mp3` (working TTS), API descriptors `probes/gradio_api_*.json`, raw responses `probes/net_probe_*.json`, plus failure records `probes/trellis2_probe_result.json`, `probes/hunyuan_tencent__Hunyuan3D-2_result.json`, `probes/instantmesh_result.json`. **No GLB was generated.**
