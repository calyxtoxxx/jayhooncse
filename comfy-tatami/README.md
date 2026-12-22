# Comfy Tatami on the RTX 5060 Ti 16 GB

**Short answer: yes — I installed it, ran the official Image-to-Material workflow end to end, and it succeeded on the 16 GB card.**

![Comfy Tatami input and five PBR maps](contact-sheet.jpg)

## Measured result

| | |
|---|---|
| Machine | NVIDIA GeForce RTX 5060 Ti, 16 GB VRAM, driver 621.47, 32 GB RAM |
| ComfyUI | **0.49.0** portable (fresh install), torch 2.14.1+cu130, frontend 1.61.21 |
| Workflow | **Comfy Tatami: Image to Material** — the official template |
| Input | official `stratified_sandstone.png`, 2048 × 2048, no text prompt |
| Result | **success**, all five maps written at 2048 × 2048 |
| Total run time | **123.9 seconds** (ComfyUI `Prompt executed in 123.90 seconds`) |
| Peak GPU memory | **15,750 MiB used**, 301 MiB free, sampled every 2 s with `nvidia-smi` |
| GPU utilization | up to **100%** in those samples |
| Model download | 12 files, **29.79 GB** (27.74 GiB), every file SHA-256 verified |

The 16 GB card runs it, but with little headroom: the 19.5 GB base model is streamed by ComfyUI's DynamicVRAM, and the sampled peak leaves only about 0.3 GB free. Nothing else should be using the GPU during a run. Qwen4 was paused and unloaded for the test.

`results.json` records the prompt ID, timestamps, sampled GPU figures, output hashes, dimensions and modes, and every model file's expected SHA-256. Peak is from 2-second samples, so it is an observation, not an internal ComfyUI counter.

## Outputs

All five are in [`output/`](output/README.txt):

- [`tatami_basecolor_00001.png`](output/tatami_basecolor_00001.png) — RGB, 8-bit sRGB
- [`tatami_normal_00001.png`](output/tatami_normal_00001.png) — RGB, 8-bit, DirectX convention (Y up)
- [`tatami_height_00001.png`](output/tatami_height_00001.png) — grayscale, 16-bit
- [`tatami_roughness_00001.png`](output/tatami_roughness_00001.png) — grayscale, 8-bit
- [`tatami_ao_00001.png`](output/tatami_ao_00001.png) — grayscale, 8-bit

Comfy Tatami does not predict metalness.

## What is installed

- ComfyUI **v0.49.0 portable**: `F:\AI\ComfyUI\ComfyUI_windows_portable`
- Qwen-Image-Edit-2509 int8 base, five `comfy_tatami_*` LoRAs, three Marigold v2 VAEs and three conditioning embeddings, in the install's `ComfyUI\models\` folders. See [`model-manifest.json`](model-manifest.json) for names, sizes and SHA-256 values.
- The official **Image-to-Material** template, imported into the ComfyUI workflow sidebar under **Workflows → Comfy Tatami - Image to Material**:
  - [`Comfy Tatami - Image to Material.json`](workflow/Comfy%20Tatami%20-%20Image%20to%20Material.json) — UI workflow (the same format as the official template)
  - [`Comfy Tatami - Image to Material (API).json`](workflow/Comfy%20Tatami%20-%20Image%20to%20Material%20%28API%29.json) — converted graph used for the API run
- The official sample texture is in [`input/stratified_sandstone.png`](input/stratified_sandstone.png).

The portable build's bundled template package is 0.11.135, which predates the Tatami templates. The saved workflow above came from the official `Comfy-Org/workflow_templates` repository, so it appears in the UI without updating ComfyUI or its template package.

## Run it again

At the end of this test I left **Qwen4/Basalt running and loaded** on port 9931 again; ComfyUI is installed but stopped, so the launcher can manage the GPU handoff.

1. Double-click [`start-comfyui.cmd`](F:/AI/ComfyUI/start-comfyui.cmd) (or run [`start-comfyui.ps1`](F:/AI/ComfyUI/start-comfyui.ps1) from PowerShell).
   - It pauses Qwen4/Basalt with its built-in `/pause {"unload":true}` call and waits for RAM/VRAM to be released.
   - It starts ComfyUI at **http://127.0.0.1:8188**.
   - When ComfyUI exits, it calls `/wake` to bring Qwen4 back. That handoff was tested: ComfyUI came up, and after it exited Qwen4 was loaded again in ~14 s.
2. In the ComfyUI UI, open **Workflows → Comfy Tatami - Image to Material**.
3. In **Load Image**, keep the sample or upload your own flat, top-down texture. Use square textures around 1024–2048 px.
4. Press **Run** (or the Queue button).

`Seamless Tiling` and `Seamless Tiling (VAE)` are on in the template. That is right for a tiling texture. Set both pairs to `false` for a photo that should not wrap at the edges.

If the launcher is interrupted and Qwen4 needs resuming, run [`wake-qwen4.ps1`](F:/AI/ComfyUI/wake-qwen4.ps1). If Qwen4 itself was closed, start it with [start-qwen4.cmd](F:/local%20ai/start-qwen4.cmd).

The manual equivalent, if you start ComfyUI another way, is:

```powershell
# Free the GPU (Qwen4's own API; wait until /health says loaded=false)
Invoke-RestMethod http://127.0.0.1:9931/pause -Method Post -ContentType 'application/json' -Body '{"unload":true}'

# After ComfyUI is finished, unload its cached models, then restore Qwen4
Invoke-RestMethod http://127.0.0.1:8188/free -Method Post -ContentType 'application/json' -Body '{"unload_models":true,"free_memory":true}'
Invoke-RestMethod http://127.0.0.1:9931/wake -Method Post -ContentType 'application/json' -Body '{}'
```

The two models cannot sit in VRAM together: Qwen4 occupies roughly 15 GB when loaded. Pause it before a Tatami run. `/pause` discards Qwen4's live engine state (weights reload on wake), as documented by Basalt.

## Scope and caveats

- This is the **Image to Material** workflow only. The Text to Material template adds MiniMax-H3 Image (≈19.5 GB), a ≈25 GB text encoder and a ≈1 GB VAE — about 49 GB more downloads, roughly 79 GB total. That was not downloaded or tested.
- The sample was the official 2048 × 2048 texture and the test was one run. It is enough to confirm the workflow works on this card, not to promise throughput on every texture or every app state.
- Peak measurement was sampled, not hardware-counter exact. With just 301 MiB free at the sampled peak, close heavy apps before rerunning.
- Reference: [Comfy Tatami model page](https://comfy.org/comfy-tatami/), [Hugging Face weights](https://huggingface.co/Comfy-Org/Comfy-Tatami), [official workflow](https://comfy.org/hub/workflows/comfy-tatami-image-to-material/).
