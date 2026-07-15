#!/usr/bin/env python3
"""
run_kaggle.py — push a headless Wan/LTX video-gen job to a free Kaggle GPU,
poll it, and pull the resulting MP4s back into ./outputs/.

This is the Path-2 automation: no browser, no tunnel. It wraps the Kaggle
kernels API (enable_gpu=true) so the model runs on Kaggle's free T4 (~30 GPU-hr/wk).

Prereqs (one-time):
  1. Kaggle -> Settings -> API -> "Create New Token" -> downloads kaggle.json
  2. mkdir -p ~/.kaggle && mv kaggle.json ~/.kaggle/ && chmod 600 ~/.kaggle/kaggle.json
  3. Verify your phone on Kaggle (unlocks GPU).

Usage (run with the project venv python):
  PY=/home/ai/ai-lab/.venv/bin/python
  $PY execution/run_kaggle.py push   --scenes test          # build + upload + start job
  $PY execution/run_kaggle.py status                         # check progress
  $PY execution/run_kaggle.py pull                           # download outputs/ when complete

Options for `push`:
  --scenes {test,all}   test = one smoke clip (default); all = the Soulace scenes
  --model {wan5b,ltx}   wan5b = Wan2.2 TI2V-5B (quality); ltx = LTX-Video (fast)
  --width / --height / --frames / --steps   generation params (sane T4 defaults)
  --slug NAME           kaggle kernel slug (default: ai-video-wan-job)
"""
import argparse, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent          # ".../ai generated video"
JOB_DIR = PROJECT / "execution" / "kaggle_job"            # what we push
OUT_DIR = PROJECT / "outputs"
KAGGLE = shutil.which("kaggle") or str(Path(sys.executable).parent / "kaggle")


# --------------------------------------------------------------------------- #
# Scene prompts (kept in sync with prompts/soulace-scenes.md)
# --------------------------------------------------------------------------- #
SCENES_ALL = [
    ("scene1_old_photos",
     "Cinematic close-up of a young man's hands holding old printed photographs, "
     "warm indoor lighting, slow camera push-in, nostalgic mood, shallow depth of field, soft film grain."),
    ("scene2_friends_laughing",
     "Warm nostalgic memory of a group of school friends laughing together outdoors, "
     "golden hour, slightly faded film look, gentle handheld motion, joyful but bittersweet."),
    ("scene3_college_fading",
     "Dreamlike college campus memory slowly fading and desaturating, students walking, "
     "soft focus, light leaks, melancholic transition, slow drift."),
    ("scene4_alone_at_night",
     "Cinematic medium shot of a young Indian man sitting alone on a bed in a dimly lit room at night, "
     "blue phone-screen glow on his face, looking down pensively, warm ambient city light through the window, "
     "shallow depth of field, melancholic."),
    ("scene6_window",
     "Cinematic close-up of a young man looking out a window at a rainy city night, "
     "reflections of city lights on the glass, melancholic expression, slow subtle dolly."),
    ("scene8_reveal",
     "Elegant brand reveal: soft warm light blooming on black, gentle particles, calm hopeful mood, "
     "space for centered logo text, slow ease-in."),
]
SCENES_TEST = [SCENES_ALL[4]]  # the window shot, single clip smoke test


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def kaggle_username() -> str:
    token = Path.home() / ".kaggle" / "kaggle.json"
    if not token.exists():
        sys.exit("ERROR: ~/.kaggle/kaggle.json not found. See prereqs at top of this file.")
    return json.loads(token.read_text())["username"]


def run(cmd, **kw):
    print("+", " ".join(cmd))
    return subprocess.run(cmd, **kw)


# --------------------------------------------------------------------------- #
# Build the headless notebook the kernel will execute
# --------------------------------------------------------------------------- #
def build_notebook(args) -> dict:
    if getattr(args, "scenes_file", None):
        data = json.loads(Path(args.scenes_file).read_text())
        scenes = [(d["name"], d["prompt"]) for d in data]
    else:
        scenes = SCENES_TEST if args.scenes == "test" else SCENES_ALL
    scenes_py = "SCENES = [\n" + "".join(
        f"    ({name!r}, {prompt!r}),\n" for name, prompt in scenes
    ) + "]\n"

    if args.model == "wan5b":
        install = (
            "!pip install -q 'git+https://github.com/huggingface/diffusers.git'\n"
            "!pip install -q -U transformers accelerate ftfy sentencepiece imageio imageio-ffmpeg\n"
        )
        load = (
            "import torch\n"
            "from diffusers import AutoencoderKLWan, WanPipeline\n"
            "MODEL_ID='Wan-AI/Wan2.2-TI2V-5B-Diffusers'\n"
            "vae=AutoencoderKLWan.from_pretrained(MODEL_ID, subfolder='vae', torch_dtype=torch.float32)\n"
            "pipe=WanPipeline.from_pretrained(MODEL_ID, vae=vae, torch_dtype=torch.bfloat16)\n"
            "pipe.enable_model_cpu_offload()\n"
            "try: pipe.vae.enable_tiling()\n"
            "except Exception: pass\n"
            "GUIDANCE=5.0\n"
            "EXTRA={}\n"
        )
    else:  # ltx — fast, low-VRAM
        install = (
            "!pip install -q 'git+https://github.com/huggingface/diffusers.git'\n"
            "!pip install -q -U transformers accelerate imageio imageio-ffmpeg sentencepiece\n"
        )
        load = (
            "import torch\n"
            "from diffusers import LTXPipeline\n"
            # Single-GPU: cpu-offload keeps only the active module on the T4, so during
            # the VAE decode the GPU is nearly free. Resolution is tuned so the temporal
            # decode tensor fits the 16 GB T4 with margin (multi-GPU is blocked for LTX —
            # diffusers only accepts a string device_map, see docs/lessons-learned.md).
            "import torch\n"
            "pipe=LTXPipeline.from_pretrained('Lightricks/LTX-Video', torch_dtype=torch.bfloat16)\n"
            "pipe.enable_model_cpu_offload()\n"
            "try: pipe.vae.enable_tiling(); pipe.vae.enable_slicing()\n"
            "except Exception as e: print('vae tiling n/a:', e)\n"
            "GUIDANCE=3.0\n"
            "EXTRA=dict(decode_timestep=0.03, decode_noise_scale=0.025)\n"
        )

    gen = (
        "import os, time\n"
        "from diffusers.utils import export_to_video\n"
        "os.makedirs('/kaggle/working/outputs', exist_ok=True)\n"
        f"{scenes_py}"
        "NEG='blurry, low quality, distorted, deformed, watermark, text, extra limbs, jpeg artifacts'\n"
        f"W,H,N,STEPS,FPS={args.width},{args.height},{args.frames},{args.steps},24\n"
        "for name, prompt in SCENES:\n"
        "    out=f'/kaggle/working/outputs/{name}.mp4'\n"
        "    t0=time.time()\n"
        "    frames=pipe(prompt=prompt, negative_prompt=NEG, width=W, height=H,\n"
        "                num_frames=N, num_inference_steps=STEPS, guidance_scale=GUIDANCE, **EXTRA).frames[0]\n"
        "    export_to_video(frames, out, fps=FPS)\n"
        "    print(f'[{name}] {time.time()-t0:.0f}s -> {out}', flush=True)\n"
        "    del frames; import gc; gc.collect(); torch.cuda.empty_cache()\n"  # free between scenes
        "print('JOB COMPLETE')\n"
    )

    # Guard: Kaggle assigns T4 or P100 at random. The pre-installed PyTorch
    # dropped support for the P100 (sm_60), so abort in ~2s instead of wasting
    # minutes downloading the model only to crash at inference time.
    guard = (
        "import torch\n"
        "assert torch.cuda.is_available(), 'No GPU attached — enable the accelerator.'\n"
        "cap = torch.cuda.get_device_capability(0)\n"
        "name = torch.cuda.get_device_name(0)\n"
        "print(f'GPU: {name} | compute sm_{cap[0]}{cap[1]}', flush=True)\n"
        "if cap[0] < 7:\n"
        "    raise SystemExit(f'ABORT: {name} (sm_{cap[0]}{cap[1]}) is unsupported by this PyTorch "
        "(needs sm_70+, i.e. a T4). Re-push to reroll for a T4, or use the notebook and pick GPU T4 x2.')\n"
    )

    def code(src):
        return {"cell_type": "code", "metadata": {}, "execution_count": None,
                "outputs": [], "source": src}

    return {
        "cells": [code(guard), code(install), code(load), code(gen)],
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"}, "accelerator": "GPU",
        },
        "nbformat": 4, "nbformat_minor": 5,
    }


# --------------------------------------------------------------------------- #
# Commands
# --------------------------------------------------------------------------- #
def cmd_push(args):
    user = kaggle_username()
    slug = re.sub(r"[^a-z0-9-]", "-", args.slug.lower())
    kid = f"{user}/{slug}"

    JOB_DIR.mkdir(parents=True, exist_ok=True)
    nb_path = JOB_DIR / "job.ipynb"
    nb_path.write_text(json.dumps(build_notebook(args), indent=1))

    meta = {
        "id": kid,
        "title": slug,
        "code_file": "job.ipynb",
        "language": "python",
        "kernel_type": "notebook",
        "is_private": True,
        "enable_gpu": True,
        "enable_internet": True,
        "dataset_sources": [],
        "competition_sources": [],
        "kernel_sources": [],
    }
    (JOB_DIR / "kernel-metadata.json").write_text(json.dumps(meta, indent=2))

    scenes_label = Path(args.scenes_file).name if getattr(args, "scenes_file", None) else args.scenes
    cfg = (f"model={args.model}, scenes={scenes_label}, "
           f"{args.width}x{args.height} {args.frames}f {args.steps}steps")

    if args.dry_run:
        print(f"DRY RUN — built job but NOT pushing (no GPU used).")
        print(f"  kernel id : {kid}")
        print(f"  config    : {cfg}")
        print(f"  notebook  : {nb_path}")
        print(f"  metadata  : {JOB_DIR / 'kernel-metadata.json'}")
        print(f"\nInspect the generated code with:  cat '{nb_path}'")
        print(f"When ready, re-run the same command WITHOUT --dry-run to launch.")
        return 0

    print(f"Pushing kernel '{kid}' ({cfg})...")
    r = run([KAGGLE, "kernels", "push", "-p", str(JOB_DIR)])
    if r.returncode == 0:
        print(f"\nStarted. Watch it: https://www.kaggle.com/code/{kid}")
        print(f"Poll with:  python {Path(__file__).name} status --slug {slug}")
        print(f"Pull with:  python {Path(__file__).name} pull   --slug {slug}")
    # remember last slug for convenience
    (JOB_DIR / ".last_slug").write_text(slug)
    return r.returncode


def _resolve_slug(args):
    if args.slug != DEFAULT_SLUG:
        return args.slug
    f = JOB_DIR / ".last_slug"
    return f.read_text().strip() if f.exists() else args.slug


def cmd_status(args):
    kid = f"{kaggle_username()}/{re.sub(r'[^a-z0-9-]', '-', _resolve_slug(args).lower())}"
    return run([KAGGLE, "kernels", "status", kid]).returncode


def cmd_pull(args):
    kid = f"{kaggle_username()}/{re.sub(r'[^a-z0-9-]', '-', _resolve_slug(args).lower())}"
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return run([KAGGLE, "kernels", "output", kid, "-p", str(OUT_DIR)]).returncode


DEFAULT_SLUG = "ai-video-wan-job"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    pp = sub.add_parser("push", help="build + upload + start the GPU job")
    pp.add_argument("--scenes", choices=["test", "all"], default="test")
    pp.add_argument("--model", choices=["wan5b", "ltx"], default="wan5b")
    pp.add_argument("--width", type=int, default=832)
    pp.add_argument("--height", type=int, default=480)
    pp.add_argument("--frames", type=int, default=49)   # 4*k+1
    pp.add_argument("--steps", type=int, default=25)
    pp.add_argument("--slug", default=DEFAULT_SLUG)
    pp.add_argument("--scenes-file", default=None,
                    help="JSON file [{name,prompt},...] to use instead of --scenes presets")
    pp.add_argument("--dry-run", action="store_true",
                    help="build the job + show what would run, but DON'T push (no GPU used)")
    pp.set_defaults(func=cmd_push)

    ps = sub.add_parser("status", help="check job progress")
    ps.add_argument("--slug", default=DEFAULT_SLUG)
    ps.set_defaults(func=cmd_status)

    pl = sub.add_parser("pull", help="download outputs into ./outputs/")
    pl.add_argument("--slug", default=DEFAULT_SLUG)
    pl.set_defaults(func=cmd_pull)

    args = p.parse_args()
    sys.exit(args.func(args))


if __name__ == "__main__":
    main()
