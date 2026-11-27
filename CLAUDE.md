# AI generated video

Cheap professional video. The working path is a free Kaggle GPU, headless, via `execution/run_kaggle.py`. This file is a bias, not a script. If a run contradicts it, trust the run and update `docs/lessons-learned.md`.

## Verify before you burn quota

- Python and Kaggle CLI live in `/home/ai/ai-lab/.venv`. Project is WSL-native. Do not use Windows Python.
- Free GPU is random P100 or T4. The API cannot pick. P100 crashes. Force **GPU T4 x2** and Internet On in the browser, then Save and Run All. A CLI push alone is not a run.
- After `push`, refresh the editor. It keeps the old kernel until you do.
- Clips are pullable only when status is COMPLETE. Do not claim a reel exists without the file under `outputs/`.

## Known-good envelope

LTX on a free T4: **384x672**, 121 frames, 30 steps, `enable_model_cpu_offload()`. 480x832 at 121 frames OOMs in VAE decode. Tiling and `expandable_segments` did not fix that. Do not retry them unless you have a new reason.

```bash
PY=/home/ai/ai-lab/.venv/bin/python
$PY execution/run_kaggle.py push --model ltx --scenes-file prompts/boundary-scenes.json --width 384 --height 672 --frames 121 --steps 30 --slug <slug>
$PY execution/run_kaggle.py status --slug <slug>
$PY execution/run_kaggle.py pull --slug <slug>
```

Stitch with the `imageio-ffmpeg` binary, concat demuxer, `-c copy`, only when every clip shares the same params.

## Where the reasoning lives

`HANDOFF.md` is the verified status. `docs/lessons-learned.md` is the mistake log. Next quality path is `docs/04-comfyui-wan-gguf.md`, not another LTX resolution guess. Rented GPU notes are in `docs/01-rented-gpu-wan.md`. Do not spend paid GPU time without being asked.

Never commit `~/.kaggle/kaggle.json` or paste tokens into prompts, notebooks, or commits.
