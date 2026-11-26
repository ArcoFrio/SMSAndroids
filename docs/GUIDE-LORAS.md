# The LoRAs: what Arco trained, how to use them, how training works

Arco trains his own LoRAs for **Anima** (the model all his character art uses) on his PC. This guide is the map;
the detail lives next to the files. Path shorthands: `<AI Gen>` = `%USERPROFILE%\source\repos\- AI Gen`,
`<Forge>` = `<AI Gen>\sd-webui-forge-neo`, `<LG>` = `<AI Gen>\- LORA Generation`,
`<Jobs>` = `<AI Gen>\Anima-Standalone-Trainer-2.2.0\training-ui\jobs`, `<FL>` = `<Forge>\models\Lora`.

Read first, in the art workspace: `<AI Gen>\HANDOFF.md` (how a concept LoRA is built there, the history of each
concept job, prompting lessons), `<AI Gen>\README.md` (rating words, LoRA cards) and
`<AI Gen>\DialogueForge\IMAGEGEN_CONTEXT.md` (Forge Neo presets and model files).

## 1. What's installed

Every LoRA Arco trained sits in `<FL>\Anima\` with a **card**: a `.json` beside it (activation text, preferred
weight, negative text, notes) and a `.preview.png`. **The card's notes are the usage instructions**; read them
before using a LoRA. Base model for all of them: `anima-base-v1.0` (text encoder `waiANIMA_v10Base10_txt`, VAE
`qwenImage_qwenImageVAE`).

### Characters (`<FL>\Anima\Character\NIKKE\`, `...\Character\Starmaker Story\`)

- **NIKKE (23)**: `[ANIMA]_NIKKE_<Name>`: Anis, Centi, Cinderella, Dorothy, Elegg, Frima, Guilty, Helm,
  Little_Mermaid, Maiden, Marciana, Mary, Mast, Naga, Neon, Pepper, Rapi, Rosanna, Sakura, Tia, Tove, Viper, Yan.
- **Starmaker Story (59)**: `[ANIMA]_SmS_<Name>` (Alice's is `_v3`).
- **Triggers**: one character trigger (`nk<name>` for NIKKE, `sms<name>` for Starmaker, e.g. `nkanis`, `smszuri`)
  plus one **outfit trigger** per trained outfit (`anisdefault`, `anissummer`, `anisstar`, `anisstarlight`,
  `anisttstar`...). The card's activation text lists the character's look and each outfit's pieces, with the outfits
  separated by `||`: keep one, delete the others. The character trigger without an outfit trigger gives no particular
  outfit (that's how nude pictures were trained).
- **Rating words**: every training caption starts with `safe`, `sensitive`, `nsfw` or `explicit`, so nudity is tied
  to `nsfw`/`explicit` rather than to the character, and `safe` in a prompt keeps her clothed. The cards and the
  workspace README recommend one in every prompt; Arco's own saved prompts don't use one (he steers with the outfit
  tags), so it's optional.
- An outfit trigger brings the outfit back **exactly as trained** (e.g. a top on the breasts). To change a piece
  (top pulled down), drop the outfit trigger and list the pieces by hand.
- No preferred weight is recorded for characters (1.0 is the usual).
- Clash: NIKKE Sakura and Starmaker Sakura both use the outfit trigger `sakuradefault`. Don't load both.

### Style (`<FL>\Anima\Style\`)

There are three Starmaker Story style LoRAs. **Load one per prompt:** the NPC and Sprite LoRAs reuse the main style's
`sms_npc` and `sms_sprite` triggers with new meanings, so loading two of them mixes those meanings.

- `[ANIMA]_SmS_Style`: the main style, for **scenes and busts**. The trigger is `sms_style` plus one category:
  `sms_scene` (CG scenes) or `sms_bust` (dialogue busts). It also has two older categories, which still work:
  `sms_npc` (the level NPCs as full-body cut-outs) and `sms_sprite` (minigame figures in the normal style). The vat
  monsters were made with this LoRA and `sms_sprite`.
- `[ANIMA]_SmS_NPC` (26 Nov 2026, the final epoch, 12): trigger `sms_npc`, without `sms_style`. Use it for
  **full-body figures and other art that's neither a bust nor a scene**, in the game's normal style: the NPCs in
  places, minigame figures, monsters. Arco counts monsters as NPC art, not Sprite. Add
  `simple background, white background, full body` for a cut-out. The training captions had `huge breasts` and
  `thick thighs` removed, so women come out with the game's NPC build unless the body block says otherwise. It hasn't
  been tried yet with a character LoRA.
- `[ANIMA]_SmS_Sprite` (26 Nov 2026, the final epoch, 16): trigger `sms_sprite`. Use it **only for chibi and strongly
  stylized minigame sprites**: the Tabletop RPG's 8-bit characters, the cafe game's bugs, chibis. Everything it makes
  is pixel art. Add `chibi` for a chibi and `no humans` for a creature or an object.
- The dataset notes (`<LG>\- Games\Starmaker Story\Style|NPC|Sprite\selection_notes.md`) say what each LoRA was
  trained on.
- `starmaker.safetensors` (`@starmaker`) is a Civitai download, not Arco's.

### Concepts (`<FL>\Anima\Concept\`)

| LoRA | Trigger(s) | Weight / negative | What it's for |
| --- | --- | --- | --- |
| `[ANIMA]_Concept_AdhesiveBraV6` | `adhesive bra,` then `clasped` or `unclasped`, then `<colour> bra` (`beige bra`...) | **1.3**, negative `strapless bra, bra strap` | Two stick-on cups, no straps or band, underboob free (Rapi's underwear bust). `underboob` with `clasped` puts the cups higher. Breasts come out big. |
| `[ANIMA]_Concept_BreastsPulledUp` | `breasts pulled up,` + an optional cause: `breast lift, grabbing own breast` / `grabbing another's breast`, `wardrobe malfunction, open shirt, collared shirt`, `falling, midair` | **1.0**, negative `face hidden behind breasts` | Breasts pulled up toward the head: tall, pressed together, underside visible and lit like the ribcage. Strongest from the front. |
| `[ANIMA]_Concept_HalfInvertedNipplesV2` (v1 kept) | `half-inverted nipples`, then `tip sunk`, `tip half out` or `tip out` | 1.0 | The tip state barely shows in a whole-picture img2img; a nipple-only inpaint does (see the body guide). |
| `[ANIMA]_Concept_DisplacedSwimsuitV2` | `displaced swimsuit`, then one position: `top under breasts`, `top over breasts`, `pushed between breasts`, `pushed outside breasts`, `one side out`, `top untied`, `bottom around thighs` | 1.0 | The state of the swimsuit, not the act of moving it. |
| `[ANIMA]_Concept_NippleColor` | `ghost nipples`, or `ringed areolae` with `light ring` / `dark ring` | 1.0 | Nipple and areola colour. The word "ring" elsewhere in a prompt gives gold nipple rings. |
| `[ANIMA]_Concept_Raptures` | `<type> rapture, husk rapture` or `servant rapture` (60 types) | 1.0 | NIKKE's Rapture enemies, trained on renders of the game's models. |

**Weights above about 1.4 damage the picture.** The exception that worked: a masked inpaint of a small area (the
half-inverted LoRA at 1.5 on nipple circles only).

### Older Illustrious LoRAs

`<FL>\Illustrious\Styles\[ILLUSTRIOUS]_SmS_*` and `...\Characters\...\[ILLUSTRIOUS]_*` are Arco's older Kohya LoRAs
for Illustrious models (no cards, triggers mostly unknown). He works in Anima now; everything else under
`Illustrious` and `Pony` is Civitai downloads.

## 2. Using them in Forge

- Forge Neo, preset **`anima`** (Euler a, Normal, 32 steps, CFG 5.5, Shift 3). The prompt format is in
  [GUIDE-SD-BODY-PROPORTIONS.md](GUIDE-SD-BODY-PROPORTIONS.md).
- **LoRA Deck** (Arco's extension, repo `<repos>\sd-lora-deck`) replaces the Lora tab with a card browser: folders are
  tabs; a click adds `<lora:name:weight>`, the activation text (asking which `||` alternative) and the negative text;
  weights of LoRAs already in the prompt can be changed on the card; search, favourites, recent, and an optional
  "Organize tags" prompt layout.
- Through the API, add the same `<lora:[ANIMA]_Concept_...:weight>` text to the prompt.

## 3. How training works on Arco's PC

The trainer is **Anima Standalone Trainer 2.2.0** (`<AI Gen>\Anima-Standalone-Trainer-2.2.0`), driven by batch files
in `<LG>`. **Training takes the whole GPU and hours to days: never start it without Arco's OK.** His PC has crashed
under long all-core / GPU loads; keep that in mind.

1. **Pictures.** Booru pulls with **Grabber** (`<LG>\Grabber.lnk`, mostly Gelbooru) into `<LG>\[Grabber]\...`;
   `[Grabber tags]` mirrors them with WD-tagger captions so the pulls can be searched by tag; `[Grabber frames]` holds
   frames picked from gif/webm/mp4 pulls (`kohya_ss\tools\anim_frames.py`; `frames.json` records the source and
   time). Starmaker characters and the style come from the game's own files (`build_dataset.bat` ->
   `sms_build_dataset.py`: flattened on white, cropped, upscaled with 2x-AnimeSharpV4; pixel art marked
   `"upscale": "nearest"` in the manifest is enlarged with nearest-neighbour instead). Raptures are CPU renders of
   NIKKE's 3D models. Concepts also use pictures drawn in Forge (with the concept's earlier version or from Arco's
   sketches) and picked by eye. **Downloading needs Arco's OK, and is off while his work-safe mode is on.**
2. **Datasets**: `<LG>\- Games\<game>\- Characters\<name>\` and `<LG>\- Concepts\<group>\<name>\` (groups `- Body`,
   `- Clothing`, `- NIKKE`), each with `dataset\<group>\` (pictures + `.txt` captions), `manifest.json`,
   `selection_notes.md` (what was picked and why, which epoch is in use and how it was tested) and
   `finish_dataset.bat`.
3. **Captions**: WD EVA02 large v3 at 0.35, spaces instead of underscores, a rating word (`rate_captions.py`).
   `finish_dataset.bat` rebuilds `<name> (Format)\img\<repeats>_<folder>` with `prep_anime_dataset.py`: triggers
   first, character/game names and each outfit's specific details removed, small pictures upscaled.
4. **A job** is `<Jobs>\<job>\config.toml`, `dataset.toml`, `sample_prompts.txt`. Shared settings: AdamW8bit, cosine,
   bf16, 1024 px with buckets 512-2048, batch 2, samples every 2 epochs, state saved every epoch. Characters: rank 32,
   alpha 32, LR 5e-5, 10-20 epochs. Concepts: rank 16, LR 1e-4 (5e-5 for some), AdaLN layers skipped, `keep_tokens`
   covering the triggers, no caption shuffle. The style also trains AdaLN.
5. **Running**: `train_overnight.bat` has `RUN_*` switches and the character lists; wrappers call it with one job set:
   `train_all.bat` (days), `train_nikke.bat`, `train_starmaker.bat`, `train_adhesive_bra.bat`,
   `train_perky_breasts.bat`, `train_style.bat` (the main Starmaker style), `train_sms_sets.bat` (the Starmaker NPC
   and Sprite LoRAs) (`closeforge` first closes Forge for the GPU). Each job runs `finish_dataset` first,
   skips finished jobs, and stops if under 15 GB are free. **Stop** = close the window; **resume** = run the same
   file again (`build_merged_config.py` resumes from the newest state and repairs one broken by a crash). To retrain,
   rename the final LoRA (or `delete_old_trainings.bat`). Progress: `<LG>\overnight_summary.txt`.
6. **Outputs**: `<Jobs>\<job>\output\` (every epoch) and `output\sample\`. Pick an epoch by testing it in Forge on
   fixed seeds, and note it in `selection_notes.md`.
7. **Install**: `install_lora_cards.bat` copies each final LoRA into `<FL>\Anima\...` with its card from
   `<LG>\lora_cards\` (keeping Arco's weight, negative and LoRA Deck framing) and a preview from the samples
   (`previews.json`). `make_lora_cards.py` rebuilds cards from the triggers and the hand-written `outfits.json`. The
   AdhesiveBra and BreastsPulledUp cards were installed by hand and exist only in Forge.

## 4. Arco's rules and lessons for datasets

- **No minors, ever**: exclude anything childlike; searches carry `-loli -flat_chest -small_breasts -comic`.
- Look at every picture; tagger output is often wrong. Crop rather than drop crowded or covered pictures; drop
  anti-AI art.
- Sex acts may appear but must stay a minority of a concept's pictures, so the concept doesn't turn into the act.
- Keep every caption tag except the concept itself, so only the concept goes into the trigger; keep real Danbooru tags
  (half-inverted v1 failed partly because `puffy nipples` and `inverted nipples` were removed).
- Use an existing Danbooru tag as a trigger only if it means exactly the concept (`perky breasts` was rejected: it
  means something else).
- Hands on the clothing go in their own folder at 1 repeat, so the trigger learns the state, not the act (displaced
  swimsuit v2). Framing shared by half the pictures becomes part of the trigger (breasts pulled up v1).
- Arco judges samples himself and gives precise notes (e.g. the adhesive bra must also push the breasts together; the
  breast lift is clothing or hands holding them up, not the woman pushing them). Show him sample sheets on fixed seeds
  before each retrain.
