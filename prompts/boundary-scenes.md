# "The Boundary" — 20s Scene Script

**Concept:** A girl crossing the boundary between this world and the next, on a foggy, deserted city street.
**Format:** Portrait 9:16 (`--ar 51:91` ≈ 0.56). Vertical reel.
**Structure:** 4 scenes × 5s = **20s**.

**Shared style (keep consistent across all scenes for continuity):**
> cinematic, foggy deserted city street at night, glowing sodium streetlights, thick volumetric fog, wet reflective asphalt, the same young woman in a long dark coat, melancholic ethereal mood, muted teal-and-amber palette, soft film grain, shallow depth of field.

| # | Time | Beat | Shot |
|---|------|------|------|
| 1 | 0–5s | **Establish** | Wide — lone girl tiny in the distance, utterly still |
| 2 | 5–10s | **Approach** | Medium — she walks forward, lights flicker as she passes |
| 3 | 10–15s | **Threshold** | Close — her calm face, a glowing boundary forms ahead |
| 4 | 15–20s | **Crossing** | She steps into radiant light, silhouette dissolving between worlds |

---

## Generation prompts

**Scene 1 — establish** (`scene1_establish`)
```
Cinematic wide shot of an empty foggy city street at night, glowing sodium
streetlights fading into thick volumetric fog, wet reflective asphalt, a lone
young woman in a long dark coat standing tiny and still in the far distance,
utterly deserted, melancholic ethereal mood, muted teal and amber palette,
slow subtle push-in, soft film grain, shallow depth of field.
```

**Scene 2 — approach** (`scene2_approach`)
```
Cinematic medium tracking shot of a young woman in a long dark coat walking
slowly forward through thick fog on a deserted city street at night, streetlights
flickering as she passes, reflections shimmering on wet asphalt, breath visible
in cold air, melancholic ethereal mood, muted teal and amber palette, soft film
grain, shallow depth of field.
```

**Scene 3 — threshold** (`scene3_threshold`)
```
Cinematic close-up of a young woman's calm, otherworldly face lit by a pale glow
beginning to bloom ahead of her, thick fog brightening, a faint shimmering
boundary of light forming in front of her, deserted foggy city street behind,
melancholic ethereal mood, muted teal turning to warm amber, slow zoom on her
eyes, soft film grain.
```

**Scene 4 — crossing** (`scene4_crossing`)
```
Cinematic shot of a young woman in a long dark coat stepping into a radiant
threshold of light that splits the fog on a deserted city street, her silhouette
slowly dissolving into glowing particles drifting upward, the street fading into
ethereal white-gold light, dreamlike crossing between worlds, soft film grain,
shallow depth of field.
```

---

## Notes
- Machine-readable version for the CLI: [`boundary-scenes.json`](boundary-scenes.json).
- Same prompts feed both LTX and Wan — we generate the set on each, then compare.
- Text/title overlays (if any) are added in the stitch step, not generated.
