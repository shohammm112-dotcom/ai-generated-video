# Path 2 — Free Cloud GPU (Kaggle / Colab / HF Spaces)

**₹0 version of Path 1.** Run the same open-source Wan model on a free cloud GPU. Slower and session-limited, but genuinely free and no watermark. Good for proving the workflow before spending anything.

## The free GPU options

| Service | Free GPU | Free limit | Best for |
|---------|----------|------------|----------|
| **Kaggle Notebooks** | T4 (16GB) ×2 or P100 | **~30 hrs/week**, 12hr/session | ⭐ Best free quota. Recommended. |
| **Google Colab (free)** | T4 (16GB) | A few hrs/day, can disconnect | Quick tests; unreliable uptime. |
| **HF Spaces (existing demos)** | Shared | Queue-based, varies | Zero setup, just type a prompt; slowest. |
| **Lightning AI / Modal / SageMaker Lab** | Varies | Free credits/tiers | Fallbacks if above are saturated. |

> 16GB cards (T4) can't run full Wan 14B. Use the **5B model** or a **GGUF-quantized** build, lower resolution (480p), and short clips (≤5s).

---

## ⭐⭐ Fully automated (no browser): `run_kaggle.py`

We can skip the Kaggle web UI entirely. `../execution/run_kaggle.py` uses the **Kaggle kernels API** to push a headless GPU job, run it on a free T4, and pull the MP4s back into `outputs/`. This is the route an agent can drive end-to-end.

**One-time setup:**
1. Kaggle → **Settings → API → "Create New Token"** → downloads `kaggle.json`.
2. `mkdir -p ~/.kaggle && mv ~/Downloads/kaggle.json ~/.kaggle/ && chmod 600 ~/.kaggle/kaggle.json`
3. **Verify your phone** on Kaggle (unlocks GPU).

**Run it** (use the project venv python):
```bash
PY=/home/ai/ai-lab/.venv/bin/python
$PY execution/run_kaggle.py push   --scenes test            # 1 smoke clip on Wan 5B
$PY execution/run_kaggle.py status                          # poll progress
$PY execution/run_kaggle.py pull                            # download to outputs/
```
Options: `--model {wan5b,ltx}` (ltx = LTX-Video, much faster on T4), `--scenes {test,all}`, `--width/--height/--frames/--steps`. Note: the kernels API assigns the GPU (T4 or P100) — you can't pick.

The interactive notebook below is still handy for hands-on tweaking; the script is for repeatable batch runs.

---

## ⭐ Ready-to-run notebook

A working notebook lives at [`../execution/kaggle_wan_video.ipynb`](../execution/kaggle_wan_video.ipynb). It uses **`diffusers` (WanPipeline)** instead of the ComfyUI+tunnel method below — it writes the MP4 straight to Kaggle output with **no port-forwarding**, which is far less fragile on a free session. Upload it to Kaggle, set Accelerator → GPU T4 x2, Internet → On, run top to bottom.

The ComfyUI+tunnel steps below are kept as a fallback / for the interactive GUI.

---

## Recommended: Kaggle (best free quota)

### 1. Setup
1. Sign up at https://kaggle.com, **verify phone** (required to unlock GPU).
2. **Create → New Notebook.**
3. Right panel → **Accelerator → GPU T4 ×2** (or P100). **Internet → On.**

### 2. Install + download model (notebook cells)
```python
!git clone https://github.com/comfyanonymous/ComfyUI
%cd ComfyUI
!pip install -q -r requirements.txt
```
```python
from huggingface_hub import hf_hub_download  # add HF token in Kaggle Secrets if gated
# download the 5B (or quantized GGUF) Wan files into models/diffusion_models, /vae, /text_encoders
```

### 3. Run ComfyUI with a public URL
Kaggle has no port forwarding, so tunnel it:
```python
!npm install -g localtunnel  # or use cloudflared / pyngrok
import subprocess, threading
threading.Thread(target=lambda: subprocess.run(
    ["python","main.py","--listen","0.0.0.0","--port","8188"])).start()
!npx localtunnel --port 8188
```
Open the printed URL → use ComfyUI normally.

### 4. Generate + download
- Run the Wan video template, then download from `ComfyUI/output/` (or save to Kaggle output and download the notebook output zip).

### 5. Easier alternative — Wan2GP
https://github.com/deepbeepmeep/Wan2GP — friendlier UI, built-in queue + gallery, designed for low-VRAM. Often a smoother free-tier experience than raw ComfyUI.

### 6. Zero-setup alternative — HF Spaces
- Go to https://huggingface.co/spaces, search **"Wan 2.2"** (or current Wan).
- Type a prompt, wait in the shared queue, download. No install, but slow and quality/availability vary.

---

## Automation plan
- The notebook itself is the "script" — we keep a known-good `.ipynb` (or a `execution/kaggle_wan.py` cell dump) in the repo so any new session is copy-paste.
- Same ComfyUI API trick as Path 1 can batch scenes once the server is up behind the tunnel.

## Gotchas / self-anneal notes
- **Session resets wipe everything** → re-download models each session (or cache to Kaggle Datasets / Drive).
- **T4 = 16GB** → 5B or quantized only; expect 480p and longer render times (several min/clip).
- **Tunnels drop** → localtunnel/ngrok can be flaky; cloudflared tends to be most stable.
- **Weekly quota** → Kaggle ~30hr/wk resets; plan batch sessions.
- **Colab free** will disconnect on idle and may give no GPU at peak — Kaggle is the more dependable free option.

## When to graduate to Path 1
If render times or session limits get annoying, the same workflow on a **rented RTX 4090 (~$0.34/hr)** is dramatically faster for a couple dollars. The notebook work here transfers directly.
