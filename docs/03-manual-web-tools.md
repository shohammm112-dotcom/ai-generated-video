# Path 3 — Manual Web Tools (Veo / Kling / Seedance / Hailuo …)

**100% free, highest single-clip quality, but fully manual.** These are point-and-click web apps with daily free credits. No free API → **cannot be automated or run by an agent.** My role here: supply the scene plan + prompts + tool routing; **you** generate by hand and drop clips into `outputs/`, then we assemble.

Full per-tool details (links, exact steps, credit amounts) live in [`../reference/Free_AI_Video_Generation_Guide.md`](../reference/Free_AI_Video_Generation_Guide.md). This doc is the **operating cheat-sheet**.

## Tool picker

| Need | Use | Why | Watermark |
|------|-----|-----|-----------|
| Best overall quality | **Google Veo 3.1** via [Flow](https://labs.google/flow) | Top quality, ~12 clips/day, 8s, 720p | Yes ("Made with Veo") |
| No watermark + built-in editor | **Google Vids** ([vids.new](https://vids.new)) | 10–12/mo, clean output, timeline | **No** |
| Most daily volume + motion control | **Kling AI** ([klingai.com](https://klingai.com)) | 66 credits/day, Motion Brush | Yes |
| Clean final clips | **Seedance 2.0** ([seedance.tv](https://seedance.tv)) | No watermark, fast, 8s | **No** |
| Realistic faces / emotion | **Hailuo** ([hailuoai.video](https://hailuoai.video)) | Best human faces, Subject Reference | Yes |
| Cinematic camera moves | **Luma** ([lumalabs.ai](https://lumalabs.ai)) | Dolly/zoom feel, ~1/day | Yes |
| Quick throwaway drafts | **Pika** ([pika.art](https://pika.art)) | Fast, 480p | No (but low-res) |

## The professional workflow (free, multi-tool)

Spread generation across tools to beat daily caps and play to each one's strength.

1. **Lock the script & scenes** → `prompts/soulace-scenes.md` (I write/refine these).
2. **Make a reference face** (Midjourney/SDXL) → reuse via **image-to-video** for consistency.
3. **Route shots by strength:**
   - Emotional close-ups → **Hailuo** (faces).
   - Atmospheric/cinematic → **Veo (Flow)** (quality).
   - Final no-watermark clips → **Seedance** or **Vids**.
   - Re-dos / motion control → **Kling** (Motion Brush).
4. **Download** each clip → `outputs/` named `sceneNN-tool.mp4`.
5. **Assemble** → CapCut / DaVinci Resolve / Remotion: add text overlays, music, transitions; grade for a consistent look; upscale to 1080p.
6. **Export** 1080p MP4.

## Pro tips that matter
- **Image-to-video > text-to-video** for character consistency — always seed with the same face.
- **8s clips** where allowed; easier to trim than to stretch.
- **Watermark cleanup:** prefer no-watermark tools (Vids/Seedance/Pika) for hero shots; crop/cover watermarked clips if needed.
- **Daily credits reset at midnight** — batch a day's worth, don't waste runs.
- **Upscaling:** free `Real-ESRGAN` or Resolve to push 480–720p → 1080p at the end.

## Honest limitations
- **No automation / no agent testing** — every clip is hand-made in a browser.
- **Daily caps** make a multi-scene video span a few days unless you spread tools.
- **Inconsistent look** across tools → fix in grading.
- **Login/captcha walls** are why this can't be scripted (that's the whole reason Paths 1 & 2 exist).

## What I can still do for this path
- Write + refine all scene prompts (`prompts/`).
- Tell you exactly which tool + settings + aspect ratio per shot.
- Plan the day-by-day credit budget so a full video gets made fastest.
- Assemble/stitch once clips are in `outputs/` (ffmpeg or Remotion), add VO/music, upscale.
