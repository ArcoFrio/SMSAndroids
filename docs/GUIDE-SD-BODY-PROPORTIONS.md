# Generating characters in Arco's prompt format (body proportions)

How Arco generates character art for the mod (busts, NPC sprites, CG scenes, monsters) in Stable Diffusion, and the
body proportions he wants. Read from the metadata of his own pictures (472 PNGs under
`<Forge>\output\- STARMAKER MOD-\Sources\<Character>\`, newest: Rapi, Anis) and from his notes during the vat-monster
rounds (Nov 2026). Path shorthands: `<AI Gen>` = `%USERPROFILE%\source\repos\- AI Gen`, `<Forge>` =
`<AI Gen>\sd-webui-forge-neo`. The LoRAs and their triggers are in [GUIDE-LORAS.md](GUIDE-LORAS.md); turning a
picture into an NPC sprite (background removal, Pixelize, outline, blinks, placement) is in
[GUIDE-NPC-SPRITES.md](GUIDE-NPC-SPRITES.md).

**Start from his format, not a generic one.** Most problems in the monster rounds (breasts spreading apart, wrong
proportions) came from drifting away from it. To read any of his pictures' settings: Forge's PNG Info tab, or
`<Forge>\output\- ART TRIES -\LabVats tries\scripts\read_params.py FOLDER [N latest]`.

## 1. Settings (Forge Neo, preset `anima`)

| Setting | Value |
| --- | --- |
| Model | `anima-base-v1.0`, Module 1 `qwenImage_qwenImageVAE`, Module 2 `waiANIMA_v10Base10_txt` |
| Sampler | Euler a, schedule Normal, **32 steps, CFG 5.5, Shift 3**, RNG CPU |
| Size | 1024 x 1024 (no hires fix) |
| ADetailer | `Anzhc Face seg 640 v4 y11n.pt`, confidence 0.3, dilate 4, mask blur 4, denoise 0.5, inpaint only masked, padding 32 |
| Face restoration | CodeFormer on many txt2img pictures |

Over the API: `override_settings: {"sd_model_checkpoint": "anima-base-v1.0", "forge_additional_modules": [the two
modules]}`, `sampler_name: "Euler a"`, `scheduler: "Normal"`, `steps: 32`, `cfg_scale: 5.5`, and Shift as
`distilled_cfg_scale: 3`.

## 2. The prompt, line by line

One block per line, in this order. **No quality tags** (`masterpiece`, `score_7`...) in his prompts.

1. **LoRAs**: `<lora:[ANIMA]_SmS_Style:1>, <lora:[ANIMA]_NIKKE_<Char>:1>,` (both at 1; concept LoRAs added at the end
   of the line, the adhesive bra at 1.3).
2. **Style**: `sms_style` + the art type: `sms_bust` (dialogue busts), `sms_npc` + `full body` (NPC art),
   `sms_scene` (CG scenes), `sms_sprite` (normal-style minigame figures, used for the vat monsters). Plus `1girl` or
   `1girl, solo, alone`. Since 26 Nov 2026 there are two more style LoRAs, each loaded **instead of**
   `[ANIMA]_SmS_Style`, never together with it (see [GUIDE-LORAS.md](GUIDE-LORAS.md)):
   - `[ANIMA]_SmS_NPC` with `sms_npc, full body`, without `sms_style`, for NPC and monster figures;
   - `[ANIMA]_SmS_Sprite` with `sms_sprite` for chibi or pixel-art minigame sprites.

   Arco's saved prompts below are older and use the main style.
3. **Character**: trigger + outfit trigger, e.g. `nkrapi, rapidefault` or `nkanis, anisdefault`.
4. **Eyes and hair**: `red eyes, long hair, light brown hair,`
5. **Body** (section 3).
6. **Outfit**: starts with `(skindentation:1.5)`, then the outfit's pieces (the LoRA card's list for that outfit).
7. **Pose, action, expression**: short phrases are fine (`good posture, straight back, hand rest, leaning forward,
   straightening bedsheet`); expressions are often weighted down: `(blushing:0.7)`.
8. **Background** (section 4).
9. **Camera**: `side view`, `from behind`, `cowboy shot`, `viewed from below`, `dutch angle`...

His current NPC prompt (Rapi, `Sources\Rapi\00004-1400762767.png`), verbatim:

```
<lora:[ANIMA]_SmS_Style:1>, <lora:[ANIMA]_NIKKE_Rapi:1>,
1girl, sms_style, sms_npc, full body,
nkrapi, rapidefault, 1girl,
red eyes, long hair, light brown hair,
large breasts, curvy, thick thighs, huge ass, (wide hips:0.7), (sagging breasts:0.7), wide hips,
(skindentation:1.5), black jacket, cropped jacket, military jacket, long sleeves, red trim, red necktie, grey shirt, black leotard, black skirt, pleated skirt, black gloves, fingerless gloves, thigh strap, brown thighhighs, rapidefault, black high heels, black beret, headwear,
good posture, straight back, proper, prim, hand rest, leaning forward, looking down, straightening bedsheet,
simple background, monochromatic background, (white background:1.5),
side view
```

A bust (Anis):

```
<lora:[ANIMA]_SmS_Style:1>, <lora:[ANIMA]_NIKKE_Anis:1>,
sms_style, sms_bust, 1girl, solo, alone,
nkanis, anisdefault, yellow eyes, brown hair, short hair, hair between eyes, ahoge,
skindentation, large breasts, curvy, wide hips, thick thighs, plump, midriff, (cleavage:1.2), (bursting breasts:1.2), (stomach:1.2), (navel:1.2), (lower abdomen:1.3),
beret, black headwear, black jacket, open jacket, long sleeves, grey shirt, crop top, black shorts, (low waist short shorts:1.3), thigh strap, black thighhighs, single glove, grey gloves, fingerless gloves,
simple background, monochromatic background, (white background:1.1), (looking at viewer:1.2), standing, cowboy shot, hands on hips, embarrassed, (blushing:0.8)
```

## 3. Body proportions

**The base body block** (his newest, Rapi):

```
large breasts, curvy, thick thighs, huge ass, (wide hips:0.7), (sagging breasts:0.7),
```

Common additions: `stomach, navel, (belly:0.7)` up to `(belly:1.2)`; `huge thighs` / `gigantic ass` for a heavier
build. His characters are curvy and full-figured; don't slim them down. **`sagging breasts` is in every one of his
generations**: keep it (it is not what spreads breasts apart, see section 6).

| Character | Body block (Anima) |
| --- | --- |
| Rapi | `large breasts, curvy, thick thighs, huge ass, (wide hips:0.7), (sagging breasts:0.7)`, sometimes `(belly:0.7-0.8)`; **negative `(huge breasts:5.0)`** (section 5) |
| Anis | `huge breasts, curvy, huge thighs, huge ass, (wide hips:0.7), (sagging breasts:0.8), stomach, navel, (belly:1.2)`; busts `large breasts ... plump, midriff, (cleavage:1.2), (bursting breasts:1.2), (stomach:1.2), (navel:1.2), (lower abdomen:1.3)` |
| Cinderella | `large breasts, (curvy:1.1), thick thighs, midriff, huge ass, wide hips` (up to `(wide hips:1.6)`), `(sagging breasts:0.7)` |
| Marciana | as Cinderella, plus `(belly:1.2), (perky breasts:1.2), pointy breasts` |
| Naga | the base block plus `dark skin, dark-skinned female` |
| Siren (Little Mermaid) | `(skindentation:1.2), medium breasts, curvy, slim` |

From his older SDXL work (for size, not tags): `medium breasts` for Neon, Yan, Siren, Tove, Sarah, Pepper; `huge
breasts` for Amber, Anis, Guilty, Frima, Tia; Viper never muscular; Centi `(abs:1.1), slim waist`. No height tags are
used anywhere.

**Monsters** (vat monsters, Nov 2026; made with the main style before the NPC LoRA existed, and Arco now counts
monsters as NPC art, so new ones would use `[ANIMA]_SmS_NPC`) used the same body logic in `sms_sprite` full-body form (`mature female,
curvy, wide hips, thick thighs, narrow waist, toned stomach` plus a breast size). Arco's notes: larger breasts and a
heavier weight suited the jellyfish; for her floating pose he suggested `uneven breasts` / `bouncing breasts` for
buoyancy, then picked seed 9993 with its motion lines removed; the vanilla monsters keep their game proportions
(sizes measured from his reference pictures).

## 4. Backgrounds

- NPC art and scenes: `simple background, monochromatic background, (white background:1.5),`
- Busts: `simple background, monochromatic background, (white background:1.2), (looking at viewer:1.2),` then
  `standing, cowboy shot,` and the expression.
- The game's pictures are cut out afterwards (`Sources\<Char>\Trans\`); a white background keeps that easy.

## 5. The negative prompt

His base negative, the same in every picture:

```
negative_hand, negative_hand-neg,
bad anatomy, bad proportions,
deformed, deformed anatomy, deformed fingers, multi color skin, mutated, missing fingers, extra fingers, extra limbs,
veins, watermark, gore, pubes, pubic hair, obese, piss, scat, shit, feces, speech bubble,
multiple people, multiple views,
```

(`negative_hand` is plain text here; there's no such embedding installed.) A sixth line holds additions for the
picture:

- **Rapi only**: `loli, (huge breasts:5.0),`. Her LoRA made "large breasts" too large, so he capped it, raising the
  weight from 1.5 to 5.0 over November. **Don't copy that cap to other characters**: "we don't really want to do that
  for the characters here at all".
- Anis: `sideboob,` plus outfit or pose removals. Others: `looking at viewer,` when they must look away; unwanted
  clothing at high weight (`(skirt:3.0)`).
- Keep the whole anatomy block. A short negative without it was one of the causes of breasts spreading apart.

## 6. Lessons from the monster rounds

- **What spreads the breasts apart** (tested on fixed seeds): a short negative without his anatomy block, the tag
  `heavy breasts`, and a `glossy skin, colored skin` ending. Not `sagging breasts`, and barely the quality tags or CFG
  4.5 vs 5.5. **Don't "fix" apart breasts with `breasts together` or a warp**: Arco says it looks like something
  external is pushing them. Redraw at higher denoise in his format instead.
- **Half-inverted nipples**: the LoRA's `tip out` barely shows in a whole-picture img2img. A nipple-only inpaint does:
  circles found by areola colour, whole-res, denoise 0.85, LoRA at 1.5, `(tip out:1.6)`.
- **Pasties**: the word "ring" anywhere gives gold nipple rings. Inpainted pasties grow to the mask size, so mask about
  half the areola, or shrink a finished pasty and paste it. For a nipple seen in profile, paste a narrowed copy of the
  front one so both match.
- **To shrink a cover** (leaf, pasty) so the nipple shows: erase it with a padded mask (bare nipple, denoise 0.85),
  paste the cover back at about 1/3 size centred on the nipple, blend at 0.3 with a roomy mask.
- **Closed eyes**: on an eyeless or masked face, paint the eyes black (no lids); otherwise inpaint only the eyes
  (hand-drawn lid line, then Anima at 0.5), or Anima adds eyebrows. Arco dislikes eyebrows on those faces.
- **Inpaint masks need padding** (~15 px) and should let the redraw reach the nearby edges; a mask hugging a shape
  leaves ghost outlines. Keep a hard limit only where something must not grow (a pasty past the breast outline).
- **Qwen-Image-Edit** keeps the silhouette ("make it slimmer" does almost nothing), flattens genitals into blobs
  (follow with an Anima inpaint there), and times out when the GPU is busy. Arco disliked geometric squashes for
  slimming; use a stretch only as an img2img guide at 0.5.
- Anima generally (from the workspace's `HANDOFF.md`): weights above ~1.4 damage the picture; an outfit trigger brings
  the outfit back exactly as trained (list pieces by hand to change one); the camera must show where the action
  happens; made-up phrases aren't tags; `contrapposto` is the cocked-hip tag; mirror shots: `solo, reflection`,
  negative `2girls, different reflection`.
- **Busts by img2img/inpaint**: denoise 0.7-0.9, mask blur 4, with ControlNet `anima-lllite-inpainting-v2` and
  `anima-lllite-openpose-1`. For the inpaint LLLite use **Preprocessor None** (the `inpaint_*` preprocessors pass no
  mask, and the LLLite then fails silently), masked content `fill`, denoise 0.95-1.0.

## 7. Working rules

- No minors or childlike bodies, ever (his negative carries `loli`).
- Generate a few seeds, show Arco a labelled sheet, and let him pick; he answers by seed number ("9993, without the
  motion lines"). Keep his picks and his hand edits; never overwrite a file he edited.
- The GPU is shared with his own work: ask before long runs, keep batches small.
