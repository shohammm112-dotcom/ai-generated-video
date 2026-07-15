# Lessons Learned — AI Video Gen on Kaggle

A running log of every mistake/gotcha and its fix, so we (and the hivemind LLMs) never repeat them.

| # | Mistake / Gotcha | Symptom | Fix | Status |
|---|------------------|---------|-----|--------|
| 1 | Account not phone-verified | `Temporary failure in name resolution` — kernel had no internet despite `enable_internet: true` | Verify phone at kaggle.com/settings (unlocks internet + GPU) | ✅ Fixed |
| 2 | Assumed free GPU = T4 | Drew a **P100**; Kaggle's PyTorch dropped P100 support (`sm_60` incompatible) → crash | Added a **guard cell** that aborts in ~20s on any GPU older than sm_70 | ✅ Fixed |
| 3 | Expected API to pick the GPU | Pushed via CLI got **random** P100/T4; 6/6 were P100 one session | Can't pick via API. Manually select **GPU T4 ×2** in the editor → **Save & Run All** | ✅ Workaround |
| 4 | Thought VAE tiling fixes video OOM | LTX still OOM'd allocating **9.29 GiB** at decode | LTX `enable_tiling()` is **spatial**; the hog is **temporal** (all 121 frames decoded at once). Tiling alone doesn't fix it | ⚠️ Understood |
| 5 | Added `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` as a blind fix | Baseline GPU memory **ballooned 4.7 GB → 13.7 GB**, made OOM worse | Reverted the flag. Don't add allocator flags without measuring | ✅ Reverted |
| 6 | Used only 1 of the 2 T4s | `enable_model_cpu_offload()` runs on a single GPU; the 2nd T4 (16 GB) sat idle while GPU 0 OOM'd | Use `device_map` so components spread across both GPUs | ✅ Helped |
| 7 | `device_map="balanced"` put VAE + transformer on the SAME GPU | `{'text_encoder':0,'transformer':1,'vae':1}` → decode OOM'd on GPU 1 by ~0.6 GB | Tried a custom dict to isolate VAE → **blocked** (see #8) | ❌ Blocked |
| 8 | Assumed diffusers accepts a custom `device_map` dict | `device_map must be a string` → fell back to single-GPU → same 50 MB-short OOM | **LTX only accepts string device_map** (`"balanced"`/`"auto"`); can't pin VAE to its own GPU. Multi-GPU path abandoned for LTX. Real fixes: slightly lower res (free) or bigger GPU (A100). | ✅ Understood |

## Process gotchas (not code)

- **Editor vs CLI versions:** `run_kaggle.py push` uploads new code, but the browser editor keeps whatever code was last loaded. After a CLI push, the editor's *Save & Run All* still runs the editor's copy unless you refresh/reopen. (In our case the new guard line confirmed the fixed code did run — but watch for this.)
- **Each real run costs:** one manual T4 click + ~6 min. So fix as much as possible per attempt; use `--dry-run` to sanity-check the generated job for free first.
- **Free-T4 ceiling:** 16 GB can't decode a 5s (121-frame) clip at 480×832 on a single GPU — the first attempt was only ~50 MB short. Levers: fewer frames, lower res, both T4s, or a bigger GPU (A100).

## Key numbers (T4, LTX)

- Smoke test that worked: 832×480, 49 frames, 25 steps → ~5 min, valid clip.
- OOM threshold: 480×832, 121 frames → decode wants ~9.29 GiB in one allocation.
- bf16 on T4 works but is slow (no native bf16 tensor cores).
