# R&D — Wan 2.2 14B (GGUF) in ComfyUI on free/low-VRAM GPUs

**Status:** Reference / not yet run. This is the likely path to *quality* video (Wan 2.2 **14B**) on a **free 16 GB T4** — where our diffusers approach OOM'd.

**Source video:** "How To Use WAN 2.2 in ComfyUI: The BEST FREE AI Video Model" — https://youtu.be/CfdyO2ikv88

## Why this beats our current (diffusers) approach

| | Our diffusers pipeline | ComfyUI + GGUF |
|---|---|---|
| Model | LTX / Wan 5B (fp16/bf16) | **Wan 2.2 14B** (quantized) |
| Fits 16 GB T4? | Only at low res (OOM at 480×832/5s) | **Yes** — ~8 GB peak at 480p on 12 GB cards |
| VAE decode | spatial tiling only → still OOM'd | **temporal+spatial tiling** → fits |
| Memory trick | cpu offload (single GPU) | GGUF quant + **block-level** offload |
| Quality | draft | **noticeably better (14B)** |

## What to download (16 GB T4 target)

- **Wan 2.2 14B GGUF** — quant **Q5_K_S / Q5_0** (good) or **Q8** (16 GB handles it). Wan 2.2 14B is a 2-expert (high-noise/low-noise) model — grab both expert GGUFs.
- **Text encoder:** `umt5_xxl` (GGUF Q5_K_M or fp8).
- **VAE:** standard `wan2.2_vae`.
- ComfyUI-GGUF custom node (loads GGUF unets).

## Low-VRAM levers (in priority order)

1. **GGUF quantization** — biggest win.
2. **Fewer frames** — 41 frames (~2.5 s @16 fps) vs 81 cuts peak VRAM ~30%.
3. **480p** resolution.
4. **Block-level CPU offload** + **tiled VAE decode** (ComfyUI nodes).

## How we'd run it on Kaggle (the open question)

ComfyUI isn't headless-friendly like diffusers. Two options:
- **A) Headless API:** start ComfyUI in the kernel, POST a workflow JSON to its `/prompt` endpoint, poll `/history`, save outputs to `/kaggle/working` → pull with our existing `run_kaggle.py` pattern. Most automatable.
- **B) Tunnel + GUI:** cloudflared tunnel to the ComfyUI UI for interactive work. Fragile on Kaggle (see `02-free-cloud-gpu.md`), good for one-off exploration.

**Next experiment:** build a Kaggle job (option A) that installs ComfyUI + ComfyUI-GGUF, downloads Wan 2.2 14B Q5 + umt5 + vae, runs a text/image-to-video workflow JSON headless at 480p / ~41–81 frames, saves the mp4. Compare quality vs our LTX `boundary` reel.

## Caveats
- First run downloads several GB (cache as a Kaggle Dataset to avoid re-downloading — see `02-free-cloud-gpu.md`).
- Still the **manual T4 ×2** selection (P100s can't run it; same as our LTX flow).
- 14B is slower than LTX even quantized — expect longer gen times; start with few frames.

## Sources
- [Wan 2.2 VRAM requirements (willitrunai)](https://willitrunai.com/blog/wan-2-2-vram-requirements)
- [Wan 2.2 requirements 8/12/16/24 GB (wan27.org)](https://wan27.org/blog/wan-2-2-requirements-guide)
- [Run Wan 2.2 I2V GGUF in ComfyUI, low VRAM (Next Diffusion)](https://www.nextdiffusion.ai/tutorials/how-to-run-wan22-image-to-video-gguf-models-in-comfyui-low-vram)
- [Wan 2.2 14B low-VRAM ComfyUI workflow (GitHub)](https://github.com/Cordux/ComfyUI-Wan2.2-workflow)
