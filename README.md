# AI Generated Video — Project

> 🚧 **Status: Work in progress.** Actively evolving — pipelines, docs, and outputs here are experimental, not a finished product.

Goal: **make professional AI-generated videos as cheaply (ideally free) as possible**, and find the workflow that's actually worth repeating. We test the realistic paths, compare quality vs. effort vs. cost, then standardize on a winner.

This is a **testbed**, not a finished system. We try things, write down what actually works, and keep the receipts.

---

## The three paths we're testing

Each has a detailed doc in `docs/`. Pick based on the trade-off you care about right now.

| # | Path | Cost | Quality | Can be automated? | Doc |
|---|------|------|---------|-------------------|-----|
| 1 | **Rented GPU + Wan** (ComfyUI on RunPod/Vast.ai) | ~$0.30–0.80/hr | High, no watermark, full control | ✅ Fully | [docs/01-rented-gpu-wan.md](docs/01-rented-gpu-wan.md) |
| 2 | **Free cloud GPU** (Kaggle / Colab / HF Spaces) | ₹0 | Medium (quantized, slower) | ⚠️ Semi (notebook cells) | [docs/02-free-cloud-gpu.md](docs/02-free-cloud-gpu.md) |
| 3 | **Manual web tools** (Veo / Kling / Seedance / Hailuo …) | ₹0 (daily credits) | Highest single-clip (Veo) | ❌ Manual only | [docs/03-manual-web-tools.md](docs/03-manual-web-tools.md) |

> **Honest note on automation:** the web tools in path 3 have no free API and sit behind logins + captchas + daily-credit dashboards. They can't be scripted or tested by an agent — they're click-by-hand. Paths 1 and 2 run open-source models we control, so those are the ones we can genuinely automate and iterate on.

---

## Directory layout

```
ai generated video/
├── README.md                 ← this file (overall project + status)
├── docs/                     ← one detailed playbook per path
│   ├── 01-rented-gpu-wan.md
│   ├── 02-free-cloud-gpu.md
│   └── 03-manual-web-tools.md
├── prompts/                  ← reusable scene prompts (per video)
│   └── soulace-scenes.md
├── execution/                ← scripts we write as we automate (paths 1 & 2)
├── outputs/                  ← generated clips (gitignored)
└── reference/                ← source material
    └── Free_AI_Video_Generation_Guide.md
```

## How a "video" is actually made

AI tools generate **short clips (5–8s each)**. A finished video = several clips + text overlays + music, chained in an editor. So every path shares the same back half:

1. **Generate** clips (the path-specific part — see the three docs)
2. **Assemble** clips + text + music into one video
   - Quick/social: **CapCut**
   - Pro/color: **DaVinci Resolve**
   - Programmatic + repeatable: **Remotion** (we already have a working Remotion setup in `projects/FIFA Website/marketing/reel-the-drop` — reuse that for data-driven text/timing over AI B-roll)

## What "professional" requires (regardless of path)

- **Character consistency** → use image-to-video with a fixed reference image (Midjourney/SDXL face), not pure text-to-video.
- **Consistent grading** → fix look in the editor, not per clip.
- **Sound** → most free gen is silent; add VO + music + SFX in the editor. (Our Remotion project already does local TTS voiceover.)
- **Resolution** → free tiers cap at 480–768p; upscale at the end (Topaz / free `Real-ESRGAN` / Resolve).

---

## Status log

Update this as we test. Keep it honest — note failures too.

| Date | Path | What we tried | Result | Cost | Notes |
|------|------|---------------|--------|------|-------|
| 2026-06-28 | — | Project scaffolded, 3 path docs written | ✅ Ready to test | ₹0 | Next: pick a path and run a single test clip |
| 2026-06-28 | 2 | Wrote Kaggle notebook (`execution/kaggle_wan_video.ipynb`, diffusers/WanPipeline) | ✅ Ready to run | ₹0 | Upload to Kaggle, T4 x2 + Internet On, run cells. Not yet executed. |
| 2026-06-28 | 2 | Built headless automation: `execution/run_kaggle.py` (push/status/pull via Kaggle kernels API, GPU on). Installed kaggle CLI 2.2.3 into `/home/ai/ai-lab/.venv` | ✅ Code verified offline | ₹0 | Models: wan5b (quality) / ltx (fast). |
| 2026-06-28 | 2 | Token placed; pushed LTX smoke test (`ai-video-smoke-ltx`). **Aborted by user after ~4 min** to conserve GPU quota | ⏹️ Cancelled (auth + push + GPU run all confirmed working) | ~4 min quota | Pipeline mechanically works end-to-end. |
| 2026-06-30 | 2 | Hit **no-internet** error → fixed by phone-verifying Kaggle account. Then hit **P100 GPU incompatibility** (Kaggle's PyTorch dropped sm_60) | ✅ Diagnosed + guarded | — | Added GPU-guard cell to `run_kaggle.py` (aborts in ~20s on P100). API GPU assignment is random & can't pick T4. |
| 2026-06-30 | 2 | Auto-reroll loop drew **6/6 P100s** (API roulette). Switched to **manual T4 ×2** via Kaggle notebook editor (Save & Run All) | ✅ **FIRST CLIP GENERATED** | ~5 min T4 | `outputs/scene6_window-ltx.mp4` (LTX, 832×480, 49f, T4, 295s). Full pipeline proven: auth→push→T4→generate→pull. |
| 2026-06-30 | 2/7 | "The Boundary" 20s reel: hit repeated **VAE-decode OOM** at 480×832/121f. Multi-GPU blocked (LTX needs string device_map). Fix = **lower res 384×672** → fit single-GPU with margin | ✅ **20s VIDEO DONE** | ~49 min T4 | 4 clips (5.04s each) → stitched `outputs/boundary-final-ltx.mp4` (20.17s). Copied to Downloads. See `docs/lessons-learned.md`. |

## Where things stand (2026-06-30)

✅ **Proven:** the free Kaggle pipeline works end-to-end — auth → push → manual T4 → generate → pull → stitch. First 20s reel ("The Boundary") delivered for ₹0.

⚠️ **Honest quality verdict:** LTX at 384×672 on a free T4 is a *draft*. It does **not** meet today's bar for polished/character-driven content. The free T4 hit a hard memory ceiling that forced low resolution. Better quality requires a bigger GPU.

## Roadmap / Next steps

1. **Wan 2.2 quality (the priority R&D).** ⭐ New finding: **Wan 2.2 14B via ComfyUI + GGUF quantization fits a free 16 GB T4** (community: ~8 GB peak at 480p) — where our diffusers approach OOM'd. This is likely how we hit "today's quality" *for free*, without paying for an A100 yet. Full plan in `docs/04-comfyui-wan-gguf.md`. (Deferred — GPU quota spent for now.) The simpler `run_kaggle.py --model wan5b` is a fallback but lower quality than 14B-GGUF.
2. **Better GPU (the real unlock)** — move to **Path 1: rented A100** (`docs/01-rented-gpu-wan.md`). ~$1/hr, no OOM, full-res 5s clips in ~30–60s each, fully automatable (no manual T4 clicks). This is what makes "today's quality" achievable.
3. **Soulace characters** — build consistent characters for the Soulace app via **image-to-video** with a fixed reference face (Midjourney/SDXL → Wan/LTX I2V). Character consistency across scenes is the key R&D item. Scene prompts already drafted in `prompts/soulace-scenes.md`.
4. **R&D / quality + detailing** — higher resolution, more steps, upscaling (Real-ESRGAN/Topaz), better prompts, motion control, and audio (VO/music via the Remotion skills).
5. **Explore other file directories** — survey existing project dirs for reusable assets/infra later.

## Key artifacts
- Pipeline: `execution/run_kaggle.py` (push/status/pull, `--model ltx|wan5b`, `--scenes-file`)
- Lessons/gotchas: `docs/lessons-learned.md`
- Hivemind skill: `~/.claude/skills/ai-video-kaggle/`
- Final video: `outputs/boundary/boundary-final-ltx.mp4`
