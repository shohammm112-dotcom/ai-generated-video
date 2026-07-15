# Soulace — Scene Prompts

Reusable prompt pack for the Soulace reel (25s, 8 scenes). Works across all three paths — same prompts whether typed into Veo by hand or fed to Wan via the ComfyUI API. Keep aspect ratio consistent (16:9 for YouTube, 9:16 for Reels/Shorts).

**Consistency rule:** generate a single reference face first (Midjourney/SDXL), then use **image-to-video** with that face on every people shot. Same character throughout.

| # | Time | Visual | Text overlay |
|---|------|--------|--------------|
| 1 | 0–2s | Person looking at old photos | "Nobody warns you about this..." |
| 2 | 2–5s | School memories / old friends laughing | "One day... your friends get busy." |
| 3 | 5–8s | College memories fading | "Your family gets occupied." |
| 4 | 8–11s | Person alone in room at night | "Life moves faster than you expected." |
| 5 | 11–14s | WhatsApp chats — "Seen ✓✓" | "And suddenly..." |
| 6 | 14–18s | Looking outside window | "You have stories to tell. Memories to share." |
| 7 | 18–22s | Black screen | "But nobody to tell." |
| 8 | 22–25s | Reveal | "Soulace — Your Unjudged Safe Universe" |

---

## Generation prompts

> Tune wording per tool. Append `8 seconds` and aspect ratio where the tool accepts it. Suggested tool routing in brackets (see `docs/03-manual-web-tools.md`).

**Scene 1 — old photos** *(Hailuo / image-to-video)*
```
Cinematic close-up of a young man's hands holding old printed photographs,
warm indoor lighting, slow camera push-in, nostalgic mood, shallow depth of
field, soft film grain.
```

**Scene 2 — friends laughing** *(Veo/Flow)*
```
Warm nostalgic memory of a group of school friends laughing together outdoors,
golden hour, slightly faded film look, gentle handheld motion, joyful but
bittersweet.
```

**Scene 3 — college memories fading** *(Veo/Flow)*
```
Dreamlike college campus memory slowly fading and desaturating, students
walking, soft focus, light leaks, melancholic transition, slow drift.
```

**Scene 4 — alone at night** *(Hailuo)*
```
Cinematic medium shot. A young Indian man sits alone on a bed in a dimly lit
room at night, blue phone-screen glow on his face, looking down pensively.
Warm ambient city light through the window. Shallow depth of field. Melancholic.
```

**Scene 5 — WhatsApp "Seen"** *(Kling / screen-style, or motion graphic in editor)*
```
Close-up of a phone screen showing a chat with "Seen ✓✓" and no reply,
thumb hovering, dim room, subtle screen glow, quiet and lonely tone.
```
*(Often cleaner to fake in the editor/Remotion than to generate.)*

**Scene 6 — looking out window** *(Luma — camera movement)*
```
Cinematic close-up of a young man looking out a window at a rainy city night,
reflections of city lights on the glass, melancholic expression, warm indoor
light vs cold blue outside, slow subtle dolly.
```

**Scene 7 — black screen** *(editor — title card, no generation needed)*
```
Pure black frame, slow fade. (Make in editor.)
```

**Scene 8 — reveal** *(Seedance — no watermark for the hero shot)*
```
Elegant brand reveal: soft warm light blooming on black, gentle particles,
calm hopeful mood, space for centered logo text, slow ease-in. No text.
```

---

## Notes
- Text overlays (the right column) are added in the **editor**, not generated — keeps typography crisp.
- Scenes 5 and 7 are usually better hand-built (UI mockup / title card) than AI-generated.
- For Path 1/2 (Wan via API), this table becomes the source for a small JSON the `execution/` script loops over.
