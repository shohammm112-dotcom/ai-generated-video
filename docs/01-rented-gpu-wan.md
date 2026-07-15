# Path 1 — Rented GPU + Wan (ComfyUI)

**The professional, automatable, near-free path.** Rent a GPU by the hour, run an open-source video model (Wan 2.2) in ComfyUI. Unlimited generations, no watermark, commercial use allowed (Apache-2.0). This is the only path an agent can fully set up, run, and iterate on.

## TL;DR cost

| GPU | Provider | ~Price/hr | 5s clip @ 720p | Notes |
|-----|----------|-----------|----------------|-------|
| RTX 4090 (24GB) | RunPod / Vast.ai | ~$0.34–0.44 | ~2–4 min | Best value. Recommended. |
| RTX 3090 (24GB) | Vast.ai | ~$0.20–0.30 | ~4–6 min | Cheapest 24GB. |
| A100 (40/80GB) | RunPod | ~$0.79–1.19 | ~1–2 min | Overkill unless 14B model + long clips. |
| L4 / A10 (24GB) | RunPod | ~$0.40 | ~3–5 min | Fine fallback. |

**Validate the whole pipeline for ~$2–5.** You only pay while the pod runs — **stop it when idle.**

## Why Wan
- Truly unlimited, no watermark, commercial-OK (Apache-2.0).
- Runs locally/on rented GPU → your data stays put.
- 5B model fits 24GB comfortably; 14B for max quality.
- Models on Hugging Face: `Wan-AI/Wan2.2-T2V-A14B`, `Wan-AI/Wan2.2-TI2V-5B`.

> Check for a newer Wan release before downloading — the ecosystem moves fast. The workflow below is version-agnostic.

---

## Setup (RunPod, fastest)

### 1. Account + pod
1. Sign up at https://runpod.io, add ~$10 credit.
2. **Deploy → Pods → GPU**: pick **RTX 4090**.
3. Template: **"ComfyUI"** (community) or **"RunPod PyTorch 2.x"** if rolling our own.
4. Set container disk ≥ 30GB, volume ≥ 50GB (models are large).
5. Expose ports **8188** (ComfyUI) and **22** (SSH). Deploy.

### 2. Get in
- **Web terminal** from the pod page, or **SSH** (RunPod gives a command like `ssh root@<ip> -p <port> -i ~/.ssh/id_ed25519`).
- Once we have SSH details in `.env`, I can drive this end to end.

### 3. ComfyUI + models
If template didn't include ComfyUI:
```bash
git clone https://github.com/comfyanonymous/ComfyUI && cd ComfyUI
pip install -r requirements.txt
```
Download Wan model files (use `huggingface-cli download` with an HF token):
```bash
pip install -U "huggingface_hub[cli]"
huggingface-cli download Wan-AI/Wan2.2-TI2V-5B --local-dir ./wan2.2-5b
# place files:
#   *_vae.safetensors            -> models/vae/
#   umt5_xxl_*scaled.safetensors -> models/text_encoders/
#   wan2.2_ti2v_5B_*.safetensors -> models/diffusion_models/
```

### 4. Run
```bash
python main.py --listen 0.0.0.0 --port 8188
```
Open `https://<pod-id>-8188.proxy.runpod.net`. In ComfyUI:
`Workflow → Browse Templates → Video → "Wan2.2 5B video generation"`, set the prompt, **Run (Ctrl+Enter)**.

### 5. Generate + pull clips
- Outputs land in `ComfyUI/output/`. Download via the UI or `scp` to `outputs/`.
- For batches, use the **ComfyUI API** (`/prompt` endpoint) — this is how we automate (see below).

### 6. STOP THE POD
Billing runs while the pod exists. **Stop or terminate** when done. (Stop keeps the volume for next time at a small storage cost; terminate kills everything.)

---

## Automation plan (what goes in `execution/`)

ComfyUI exposes an HTTP API, so we can script generation:

- `execution/comfy_generate.py` — POST a workflow JSON + prompt to `/prompt`, poll `/history`, download the result.
- `prompts/soulace-scenes.md` → a small JSON of `{scene, prompt, ref_image, duration}` → loop → one clip per scene.
- Combine with our existing **Remotion** project to overlay text/timing, or `ffmpeg concat` for a quick stitch.

This is the payoff vs. the web tools: **one command → all 8 scenes → assembled draft.**

## Vast.ai alternative (cheaper)
- https://vast.ai — bid on spot GPUs, often **30–50% cheaper** than RunPod.
- Search a template with ComfyUI preinstalled; same flow after that.
- Trade-off: spot instances can be interrupted; fine for batch gen, save outputs often.

## Free-GPU variant
No spend at all? See **[02-free-cloud-gpu.md](02-free-cloud-gpu.md)** — same Wan model on Kaggle/Colab, just slower and session-limited.

## Gotchas / self-anneal notes
- **VRAM OOM** on 14B → use the 5B model or a GGUF-quantized build, or lower resolution/frames.
- **Slow first run** → model load + compile; subsequent runs are faster.
- **HF gated download** → set `HF_TOKEN` env var.
- **Don't leave the pod running.** Set a phone reminder; this is the only real way to overspend.
- Record actual price + clip time in the README status log so we know the true cost per video.

## What I need from you to run this
1. A RunPod (or Vast.ai) account with a little credit.
2. The pod's **SSH connection string** + an HF token → drop into a local `.env` (never commit).
3. Then I can install, download models, generate test clips, and pull them into `outputs/`.
