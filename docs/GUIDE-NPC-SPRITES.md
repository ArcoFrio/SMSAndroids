# NPC sprites: from a generated picture to a pose in a room

How the Harbor Home NPC poses are made and set up in the pack: Arco's own pipeline, scripts that run it without
the web UI, the blink sprites, and placement. Written for an agent; the author is **Arco**. The first job done this
way was Rapi's Harbor Home poses (2026-12-01); its folder is the worked example and its scripts are the tools.

Generating the source pictures is in [GUIDE-SD-BODY-PROPORTIONS.md](GUIDE-SD-BODY-PROPORTIONS.md) (his prompt format,
the `[ANIMA]_SmS_NPC` LoRA). How places move, and the simulator used for previews, are in
[GUIDE-PLACES-AND-MONSTERS.md](GUIDE-PLACES-AND-MONSTERS.md).

**Path shorthands** (never write the real user folder into tracked files):

| Name | Path |
| --- | --- |
| `<Forge>` | `%USERPROFILE%\source\repos\- AI Gen\sd-webui-forge-neo` |
| `<Pack>` | `<Forge>\output\- STARMAKER MOD-\SMSAndroidsPack` (Arco's working pack folder) |
| `<Sources>` | `<Forge>\output\- STARMAKER MOD-\Sources\<Character>` (his generated pictures, newest last) |
| `<Tries>` | `<Forge>\output\- ART TRIES -` |
| `<Job>` | `<Tries>\NPC tries\<Character> <what> <date>` (one folder per job; the example: `Rapi HH 2026-12-01`) |

---

## 1. Arco's pipeline and settings

In this order, each on the previous step's output. **The raw picture goes into the background remover (Anime Cutout, formerly PBRemTools) first** (Arco's
correction, 2026-12-01): no resizing or cleanup before it.

1. **Anime Cutout** (Forge extension `sd-anime-cutout`, which replaced PBRemTools on 2026-12-02: the same tools and
   settings, the ToonOut mask model instead of anime-seg's; it keeps solid furniture she leans on more often, so check
   the cleanup): Segment Anything **off**; *tile division BG Removers* **on**; h split and
   v split **256**; cluster num **500**; alpha threshold **240**; mask content ratio **0.1**; cascadePSP **off**.
2. **Pixelize** (Forge extension `stable-diffusion-webui-pixelization`, Arco's build): Keep resolution **on**,
   Restore hue **on**, Restore saturation **on**, pixel size **2**, colour sharpness **0.65**, outline softness
   **0.3**, Starmaker colors **0.05**. The result is drawn on a **2 x 2 px block grid**: anything drawn on the sprite
   afterwards (blinks, fixes) must keep to that grid.
3. **Paint.NET, Outline Object** (pyrochild): width **2**, softness **250**, colour **black**, not angled, blend
   **Normal**, outside the object only.

**Names, as Anis's are.** The final sprite is 1024 px, transparent, named `<Character>NPC<Spot><nn>.png` in
`<Pack>\NPCs\<Character>\` (e.g. `RapiNPCFridge02.png`), its blink `<same>Blink.png` beside it and its mask
`<same>Mask.png` (Arco's). The NPC's **key** (and display name, and the placement's name) is longer:
`<Character>NPC<Room><Spot><Front|Back><nn>` in the closet and kitchen (`AnisNPCKitchenFridgeFront01`,
`AnisNPCClosetRightBack01`), and `<Character>NPC<Room><Spot><nn>` in the living room (`AnisNPCLivingRoomCouchleft01`).
**Back** = seen from behind, or lying on her back; **Front** = front or side view (Anis's bending fridge pose, a
side view, is Front). The numbering counts per key, not per file: Rapi's ironing pose is file `RapiNPCClosetright02`
but key `RapiNPCClosetRightFront01`. Rapi's first poses (bedroom, gas station, the box pose) predate this and are
named like their files.

## 2. The same pipeline as scripts

`<Job>\scripts\` runs every step outside the web UI with his settings, each checked against his own output (a
control in brackets: the same measure on a different picture, which must come out far worse). Copy the folder
into a new job and change the per-job tables (named below).

| Script | Step | Matches his output |
| --- | --- | --- |
| `pbrem.py <raw> <out> [--edge hard\|soft] [--device cuda]` | Anime Cutout by **unmix** since 12 Dec 2026 (Arco's call after the comparison in `output/- GALLERY TRIES -/Cut switch 2026-12-12`): it calls the extension's own code (`anime_cutout/core.py`: BiRefNet general's shape, the 3 px edge unmixed against the white ground). `--edge hard` (the default here) cuts the alpha at half for pixelize: 0 or 255, no light rim. CPU by default, 20-30 s a picture. `--method tile` gives the old ToonOut + tile division cut (it left a grey, speckled line), `pbrem.tile-backup.py.txt` is the script as it was. | The SMSGallery jobs' unmix (the same method, his pick of 9 Dec) |
| `cleanup.py <name>...` | Takes the room's own furniture out and keeps held props (section 3). Per-picture table `SPEC`. | - |
| `pixelize.py [--device cuda] <in> <out>` | Pixelize: imports the extension's own `postprocessing_pixelization.py` with the web UI stubbed and runs its `process()` step for step. | Mean colour difference 0.01 against his final box sprite (87 for another sprite) |
| `outline.py <in> <out>` | Outline Object: alpha against distance measured off his sprite (255 at 1 px, ~182 to 2 px, a soft tail to 4 px), black, under the figure. | Mean alpha difference 2.0 |
| `inpaint_eyes.py [name...]` | Closed eyes inpainted on the source picture through Forge's API, 4 seeds a pose (section 4). Per-pose tables `SRC`, `REMOVE`; eye boxes from `blink.py`'s `EYES`. | His recipe, read from his own inpaints' metadata |
| `blink_from_inpaint.py <name>=<seed>...` | The chosen inpaint through the sprite's own steps, cut out as the blink (section 4). | Away from the eyes the result is the shipped sprite (mean difference 0.01-0.12) |
| `place_rapi.py preview <dir>` / `install` | Placement preview and install (section 5). Per-job table `POSES`, `HEIGHT`, `X_FROM`. | - |
| `sheet.py`, `room_npcs.py` | Contact sheets; a room as the game draws it with chosen poses in it. | - |
| `ingame_rapi_hh.py` | The in-game check (section 6). | - |

**Pixelize needs the GPU:** about 7.7 GB of video memory and 9 s a picture on CUDA; on the processor it would need
about 8 GB of RAM. Arco often leaves a model loaded in LM Studio (llama-server, ~15 GB of the card). His rule: if it
is holding the GPU while it is needed, **and it can be shown to be idle**, it may be ejected.

Work in `<Job>` in numbered folders: `1_pbrem`, `2_clean`, `3_pixel`, `4_final` (outlined), `5_blink`, with a copy
of each source as `<source>.raw.png`, and a contact sheet after each step.

## 3. Furniture out, props kept

A pose generated on a stool, a base or at a counter brings that furniture with it, and the room already has its
own. PBRemTools keeps it (it is foreground to the model) and sometimes punches holes in a held prop (a book's white
pages). `cleanup.py` uses Segment Anything (vit_b, CPU, `sam_util.py` in `<Tries>\Places pass\HarborHomeKitchen`) **on
the raw picture**, from a few prompt points per thing, in `SPEC`:

- `keep`: added back to the cut-out (the book in Rapi's reading pose);
- `drop`: removed (a counter, a stool including its far leg, a floor base): one prompt per part, since SAM missed a
  leg seen apart from the seat;
- `erase`: boxes cleared by hand where SAM leaves an edge; `red=True` limits a box to saturated red (hue <= 12 or
  >= 345, saturation >= 160, value >= 50), so a red seat's rim goes and her skin and stockings don't.

Then specks under 40 px go and holes under 60 px inside her are filled. Look at `2_clean\<name>_check.png` before
pixelizing: furniture is the one thing in this pipeline a person has to judge.

## 4. Blink sprites: inpainted, never drawn

**The closed eyes are inpainted with Stable Diffusion, not drawn.** (A first version drew a lid line over a skin
patch in code; Arco: "I meant for you to use inpaint to get those done properly".) The game shows the blink over the
sprite now and then (`blink`: minWait 2, maxWait 5, hold 0.2). A back view has no blink: its `blink.sprite` is `""`,
as Anis's are.

**His inpaint recipe** (from his words and his own inpaints' metadata, `output\img2img-images\2026-11-30`):

- the source picture's own prompt, with **the eye tags removed** (`red eyes`, any `looking ...`, `half-closed eyes`),
  **`eyes closed` added**, and **the expression tags switched to `neutral expression`** (`concentrated`,
  `light smile`, ...). Tags written into a sentence go too (`and looking inside`);
- img2img inpaint, **the mask over the eyes only**, **inpaint area: whole picture** (his pointer: the model gets the
  face better; with "only masked" and 32 px padding the crop was nearly all eye, and the prompt's heavily weighted
  props - an iron, a necktie - were drawn into the eyes);
- denoising 0.77, mask blur 4, masked content original, a fresh seed, ADetailer on (Anzhc Face seg 640 v4,
  confidence 0.3, denoising 0.5, only masked, padding 32);
- the picture's own settings otherwise: anima-base-v1.0 (anima preset, its VAE and text encoder), Euler a / Normal,
  32 steps, CFG 5.5, Shift 3 (the API's `distilled_cfg_scale`).

**The scripts:**

1. Start Forge with its API: `<Forge>\run-api-noupdate.bat` (no extension updates). From an agent's shell, clear
   `NoDefaultCurrentDirectoryInExePath` first (the shell sets it, and cmd then cannot run `webui.bat` from its own
   folder) and start it hidden with `Start-Process ... -WorkingDirectory <Forge>`.
2. `inpaint_eyes.py [name...]`: per pose, the edited prompt (`REMOVE` lists each pose's eye and expression tags), a
   mask of ellipses round the eye boxes (`EYES` in `blink.py`, grown 10 px), 4 seeds -> `6_inpaint\<name>_<i>.png`,
   with the prompt and seeds in `<name>.json`, and `inpaint_check.png` (source and the 4 seeds, face crops). **Pick a
   seed per pose by looking** - the cleanest lid, nothing drawn into the eye (one seed drew black bars).
3. Free the card for Pixelize: `POST /sdapi/v1/unload-checkpoint` (Forge holds ~9 GB with anima loaded; Pixelize
   needs ~7.7 GB of 16).
4. `blink_from_inpaint.py <name>=<seed> ...`: the cleaned cut-out (`2_clean`) with the inpainted pixels over the
   mask (grown by the blur, softened), through `pixelize.py` (run in Forge's venv Python, for torch) and
   `outline.py` -> `7_closed\<name>.png`; then the blink is cut from that picture by the edge rule below
   -> `5_blink\<name>Blink.png`, and `blink_check.png`.
   **Its control**: away from the eyes the closed picture must be the shipped sprite, since it is the same picture
   through the same steps; it prints the mean difference (0.01-0.12 for Rapi's seven, against 18-27 over the eyes).

**The blink's edge (Arco, 2026-12-08): a small fully opaque core and a wide soft edge.** A blink with a flat,
narrow fade reads as a patch. The rule:

- **Core, fully opaque:** exactly the pixels where the blink must win: where the closed-eyes picture differs from
  the open one by more than 36 (sum over R, G, B: the open eye, its lashes, the new lid), plus, inside the eye
  mask, every pixel where the sprite itself differs from the closed look, so nothing of the open eye can show
  through. Widened by one 2 px block, on the grid. Nothing else is opaque.
- **Edge:** from the core, alpha falls off over **12 px** with a smoothstep (soft at both ends), never past the
  sprite's own alpha. It was 5 px, linear.
- **Colour outside the core:** the sprite's own pixels plus the change between the open and closed pictures, which
  is zero where nothing changed, so the soft edge fades into exactly what is under it, even where this pipeline's
  colours differ slightly from the sprite's.
- **Check it prints:** the largest difference of the sprite's open eye still visible under the blink, inside the
  eye mask (should stay under the core's 36), and the control above.

**Sprites Arco made himself** (no `2_clean` here, e.g. Rapi's swimsuit poses, `<Tries>\NPC tries\Rapi Swim
2026-12-08`): `swim_jobs.py` + `swim_blinks.py inpaint` / `build` do the same from his files.

- **Finding each sprite's original:** match the sprite against every picture with settings in `Sources` and
  Forge's `txt2img-images` / `img2img-images`, mirrored too, by pixels (a pixelized sprite is about 2-16 from its
  original; a mirror image is common). A sprite with no match was edited before pixelizing: his PBRemTools copy
  in `Sources\<Character>\Trans` (saved from Paint.NET, no settings) is the init picture, on white, with the prompt
  of the picture it came from.
- **Offset:** he often moves the figure inside the 1024 canvas after pixelizing (Rapi's: up 6-14 px, sometimes
  2-6 sideways, always whole 2 px blocks). Find it by matching the open eyes (`offsets.json`) and move the closed
  picture by it; without it the blink lands beside the eyes.
- Eye boxes are read on the sprite from a gridded crop (`heads_grid.png`) and checked as rings over the face
  (`eye_masks_check.png`) before any inpaint.
- No blink for a face turned away, eyes already closed, or asleep.

`blink_check.png` shows each pose open, blinking and the blink alone, zoomed. Look at it before installing.

### Fixing a pose's art by inpaint

The same way (Forge's API, the source picture's own prompt and settings, whole picture as context, a mask only
where it changes), on the **source picture**, before PBRemTools; then the whole pipeline again and the blink rebuilt
on the new cut-out (the eye inpaint is reused when the face is untouched: check the face's pixels are unchanged).
`inpaint_fix.py` holds the jobs of the first fix (Rapi's ironing pose: her tie under the iron, her far leg closer).

**When the change moves something, sketch it first.** A mask and a prompt alone kept the iron where it was (masked
content "original" holds the composition) and, at 0.9, dropped the leg or drew cloth in its place. What worked:

- draw the change roughly into the picture (`sketch_tie.py`: the tie's red strip laid along the board to under the
  iron, with the art's outline; `sketch_leg.py`: the far leg cut out by its colour and swung about its hip, drawn
  only over background, its old place filled with the surrounding background's average);
- inpaint over the sketch at 0.5-0.6, the mask only what changed. Start the mask where the change must meet
  something (at the iron's edge, not inside it): from inside, the model ended the tie short of the iron;
- a few pixels the model will not join (a sliver between the tie and the iron) are painted by hand
  (`fix_join.py`), on the 2 px grid's scale they vanish after Pixelize.

Keep each step's picture (`8_fix\`) and the old sprite (`_v1`), and check that nothing outside the masks changed.

## 5. Placement in the rooms

**A character's poses go where another's already are, the same way.** Rapi's Harbor Home poses follow Anis's: the
same spots, the same tree, and **where a room has two spots and Anis has two poses at one and one at the other
(2:1), Rapi gets 1:2**, so the two don't crowd the same spot.

The tree, per spot (built by `place_rapi.py install`, as Anis's are):

```
place.gameObjects -> NPCs (role npcRoot) -> <Spot> -> <Character> -> Default
  Default: components [RandomChildActivator, reshuffleOnEnable], activeConditions [Location_<Character> equals <Location>],
           startActive false, deactivateWhenUnmet true
  Default.npcs: one placement per pose - body {x, y, scale}, shadow at the feet (scaleX 1, scaleY 0.3), blink at
           identity, startActive false, components [FadeInSprite 2.0 s], deactivateWhenUnmet true
```

`<Location>` is the place plus the spot (`HarborHomeKitchenFridge`): the values the roaming lists
(`HarborHome_Spots`, `HarborHome_Spots_NoPool`) hand out. The random child picks one pose each time the room is
entered. One outfit (`Default`) for Rapi; Anis has Default and Swim nodes with outfit conditions.

Size and position (`place_rapi.py`):

- **Size by the figure, not the face.** Her height on screen is the reference Anis pose's height on screen times
  `HEIGHT[name]`: 1.05 for the same kind of pose (Rapi is a little taller), less for a lower pose beside a taller
  one, more for a taller. Sizing by eye-to-chin length was tried first and dropped: profile and tilted heads misread
  it, and a Rapi matched by head at Anis's floor point stood a head shorter than her.
- **Align by contact.** The pose's lowest row (or its seat row, for a pose sitting above its lowest pixels) and the
  middle of it go to the reference Anis pose's. `X_FROM` takes x from another Anis pose where a seat is shared
  (the left couch poses sit where Anis lies).
- **Drift with the seat.** Where the Anis pose on the same seat drifts (the couches: her placements have
  `parallaxDisabled: false` and a `parallaxStrength`), the new pose takes the same three values, the reversal
  written out as `false` (an unset one inherits the back picture's). Otherwise she slides over the couch as the
  mouse moves. `match_anis_drift.py` does it after the install (it also gave the box pose Arco placed by hand the
  2 s FadeInSprite every other pose has).
- `preview` renders each room at rest with each new pose, Anis's reference faint behind it (`room_<place>_rapi.png`).
  Look at them all before installing.

Installing:

- **The ModForge editor must be closed** (it holds the pack in memory and writes it back); back up
  `modpack.json` first (`.bak-<job>`; the export leaves `.bak` files out).
- The script refuses to write unless the manifest round-trips byte for byte. The editor writes exponents as C#
  does (`1E-08`); Python writes `1e-08`, and the script converts them back.
- Copy `4_final\*.png` and `5_blink\*Blink.png` into `<Pack>\NPCs\<Character>\`. The mask is left `""`: the
  shader then gets no mask and nothing jiggles until Arco paints one. **Masks and the final say on size and
  position are Arco's**: every value written is a starting point.

## 6. Checking

1. `SMSAndroids\Tools\Game\export-pack.ps1`: syncs `<Pack>` into the repo and exports to the Androids test copy;
   read its issues list for anything new.
2. `python -I <Job>\scripts\ingame_rapi_hh.py` (from `SMSAndroids\Tools\Game`): launches the test copy (test save
   only), turns roaming off, puts the character at each spot and enters the room until every pose of the spot has
   been drawn, reading each one's FadeInSprite alpha at arrival and after the fade (test bridge `fades 5_Levels`),
   with a shot per pose. Its control: the character elsewhere, and none of her poses may show.
3. Things only the game shows: the fade, the blink, the shadow's place, the pose's depth against the furniture.

## 7. Lessons

- Keep the raw picture: the cleanup works on it, not on the cut-out.
- Check a key against its file name: the box pose's key is `RapiNPClosetright01` (missing a C) while its file is
  `RapiNPCClosetright01.png`. It works, but a search for `RapiNPCCloset` misses it.
- A scripted step is only as good as its control: each of the scripts above was compared with Arco's own output of
  the same picture, and with a different picture, before it was used.
