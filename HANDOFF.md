# HANDOFF — AI Generated Video project

Cross-agent handoff (written 2026-06-30, for continuation in Antigravity CLI / any agent). Everything here is verified from actual runs — no assumptions. When something is unverified/research, it says so.

## 1. What this project is
Make professional AI videos as cheaply as possible. Working path today = **free Kaggle GPU** running open-source video models via 🤗 diffusers, driven headlessly from the terminal. Project dir: `/home/ai/ai-lab/projects/ai generated video`.

## 2. Current status (verified)
- ✅ Pipeline works end-to-end: auth → push job → run on Kaggle GPU → pull clips → stitch.
- ✅ Delivered a **20s reel** "The Boundary": `outputs/boundary/boundary-final-ltx.mp4` (20.17s, 4×5.04s LTX clips at 384×672, stitched with ffmpeg). Copy also in `/mnt/c/Users/Shoha/Downloads/`.
- ✅ First smoke clip: `outputs/smoke-test/scene6_window-ltx.mp4`.
- ⚠️ Quality verdict: LTX @384×672 on free T4 = **draft only**. Not enough for polished/character work.
- ⏸️ GPU quota spent for now; Wan comparison deferred.

## 3. Environment (verified paths)
- **Python/venv (use this for everything):** `/home/ai/ai-lab/.venv/bin/python` and `/home/ai/ai-lab/.venv/bin/kaggle` (Kaggle CLI 2.2.3).
- **Kaggle token:** `~/.kaggle/kaggle.json`, username `shoham112` (chmod 600). Phone-verified ✓.
- **ffmpeg (for stitching):** portable binary via `imageio-ffmpeg`; get path with `python -c "import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())"`.
- OS: Windows + WSL2 Ubuntu. Project is WSL-native (`/home/...`) → use Linux tools.
- Kaggle kernel used: `shoham112/boundary-ltx` (web: https://www.kaggle.com/code/shoham112/boundary-ltx).

## 4. The working pipeline — exact commands
Orchestrator: `execution/run_kaggle.py` (subcommands `push`/`status`/`pull`; models `ltx`/`wan5b`; `--scenes-file`, `--dry-run`).

```bash
PY=/home/ai/ai-lab/.venv/bin/python
cd "/home/ai/ai-lab/projects/ai generated video"

# The EXACT command that produced the 20s reel:
$PY execution/run_kaggle.py push --model ltx \
    --scenes-file prompts/boundary-scenes.json \
    --width 384 --height 672 --frames 121 --steps 30 --slug boundary-ltx

# then run on a T4 (manual step, see gotcha #3), then:
$PY execution/run_kaggle.py status --slug boundary-ltx
$PY execution/run_kaggle.py pull   --slug boundary-ltx   # -> outputs/<slug>/outputs/*.mp4
```
Stitch (ffmpeg concat, clips are identical params):
```bash
FF=$($PY -c "import imageio_ffmpeg;print(imageio_ffmpeg.get_ffmpeg_exe())")
# concat.txt lists: file '<abs path to each scene mp4>' in order
"$FF" -y -f concat -safe 0 -i concat.txt -c copy outputs/boundary/boundary-final-ltx.mp4
```

## 5. CRITICAL gotchas (learned the hard way — see docs/lessons-learned.md)
1. **Phone verification is mandatory** — else kernels get no internet (`Temporary failure in name resolution`) despite `enable_internet:true`. Already done for this account.
2. **Free GPU is random P100 or T4; the API CANNOT pick.** P100 (sm_60) crashes — Kaggle's PyTorch dropped it. `run_kaggle.py` has a guard that aborts P100 in ~20s.
3. **To force a T4: do it in the browser.** Open the kernel → Edit → Settings → Accelerator → **GPU T4 ×2** + Internet On → **Save Version → Save & Run All (Commit)**. The API push alone draws random GPUs (drew 6/6 P100s once). This manual click is required each run.
4. **VAE-decode OOM is the wall.** A 16 GB T4 cannot decode a 5s (121-frame) clip at 480×832 (needs ~9.3 GB in one allocation). Fix used: **lower resolution to 384×672** (~6 GB decode, fits with margin).
5. **Things that did NOT work:** LTX `enable_tiling()` is spatial-only (didn't fix temporal decode OOM); `PYTORCH_CUDA_ALLOC_CONF=expandable_segments` made baseline memory worse; multi-GPU `device_map` is **blocked for LTX** (diffusers requires a *string* map like "balanced", can't pin VAE to its own GPU; "balanced" parks VAE+transformer together → still OOM).
6. **Editor vs CLI version:** after a CLI `push`, the browser editor keeps its own loaded copy — reopen/refresh so Save & Run All runs the new version.
7. **Committed kernels don't expose partial output/logs mid-run** — clips are only pullable after status = COMPLETE.

## 6. Known-good settings (LTX, free T4)
- Model `ltx` (`Lightricks/LTX-Video`), single-GPU `enable_model_cpu_offload()`.
- Resolution **384×672** (÷32), **121 frames** (= 5.04s @24fps), **30 steps**, guidance 3.0, `decode_timestep=0.03, decode_noise_scale=0.025`.
- ~9–10 min per scene on T4; ~49 min for 4 scenes.
- Smoke envelope that also worked: 832×480, 49 frames, 25 steps (~5 min).

## 7. Roadmap / next steps (priority order)
1. ⭐ **Wan 2.2 14B via ComfyUI + GGUF** (research, NOT yet run) — the path to real quality on a free 16 GB T4 (community: ~8 GB peak @480p). Full plan: `docs/04-comfyui-wan-gguf.md`. Ref video: https://youtu.be/CfdyO2ikv88. Build a headless ComfyUI Kaggle job (install ComfyUI + ComfyUI-GGUF, download Wan 2.2 14B Q5 + umt5 + vae, run a workflow JSON, save mp4).
2. **Rented A100** (Path 1, `docs/01-rented-gpu-wan.md`) — paid (~$1/hr) but fast/full-res/no-OOM, fully automatable (SSH). For when free hardware isn't enough.
3. **Soulace characters** — image-to-video with a fixed reference face (Midjourney/SDXL → Wan/LTX I2V) for consistency. Scenes drafted in `prompts/soulace-scenes.md`.
4. **R&D** — higher res, upscaling (Real-ESRGAN), audio (Remotion skills), Kaggle Dataset model-caching to skip re-downloads.

## 8. File map
- `README.md` — overview + status log + roadmap.
- `execution/run_kaggle.py` — the orchestrator (push/status/pull).
- `execution/kaggle_wan_video.ipynb` — manual interactive Kaggle notebook (Wan, diffusers).
- `prompts/boundary-scenes.json|md` — the 20s "Boundary" script. `prompts/soulace-scenes.md` — Soulace app scenes.
- `docs/01-rented-gpu-wan.md`, `02-free-cloud-gpu.md`, `03-manual-web-tools.md` — the 3 paths.
- `docs/04-comfyui-wan-gguf.md` — Wan 2.2 GGUF R&D plan (next priority).
- `docs/lessons-learned.md` — all 8 mistakes + fixes.
- `outputs/boundary/` — final video + clips + log. `outputs/smoke-test/` — first clip.
- Reusable skill (for any agent): `~/.claude/skills/ai-video-kaggle/` (SKILL.md + bundled run_kaggle.py).
- Obsidian: `my-AI-brain/Projects/ai-generated-video.md`, `my-AI-brain/Skills/AI-Video-Kaggle.md`.
