# Places and monsters: how the art work is done

How the parallax layering of places and the Mountain Lab vat monsters were made (Nov 2026), so the work can go on
from here. Written for an agent; the author is **Arco**. What was done and what is still open is in
[AI-GEN-HANDOFF-2026-11-26.md](AI-GEN-HANDOFF-2026-11-26.md). NPC sprites and their placement in the rooms:
[GUIDE-NPC-SPRITES.md](GUIDE-NPC-SPRITES.md).

**Path shorthands** used below (never write the real user folder into tracked files):

| Name | Path |
| --- | --- |
| `<AI Gen>` | `%USERPROFILE%\source\repos\- AI Gen` (the art workspace) |
| `<Forge>` | `<AI Gen>\sd-webui-forge-neo` (Stable Diffusion Forge Neo) |
| `<Pack>` | `<Forge>\output\- STARMAKER MOD-\SMSAndroidsPack` (Arco's working pack folder: `modpack.json`, `Locations\`) |
| `<Tries>` | `<Forge>\output\- ART TRIES -` (all art work in progress, one `<Thing> tries` folder per job) |
| `<Tools>` | `<Tries>\Place tools` (simulator, pack editor, installers, the places brief) |
| `<Py>` | `<Forge>\venv\Scripts\python.exe` (has numpy, scipy, cv2, PIL, torch, segment_anything; the system Python lacks cv2) |

Folder names starting with `- ` break `cd` in Bash; quote them or use `./"- AI Gen/..."`.

---

## 1. How the game moves a place (verified, don't re-derive)

Checked against the game's decompiled `ParallaxMouseEffect.cs`, SMSModForge's `PlaceFactory.cs` and the editor's
`PlacePreview.cs` (26 Nov 2026).

- **Every `ParallaxMouseEffect`** sets its own `localPosition = start + sign * strength * (mouse - 0.5)`, vertical at
  half. `sign` is -1, or +1 when `reversed`. `start` is captured in `Start()`.
- **The level root carries the main picture** (`baseSprite`, `parallaxStrength`). The secondary sprite
  (`secondarySprite`) and **every pack object are children of the root: their own strength is ADDED to the root's
  motion.** A backdrop at 0.4 under a 0.75 root moves *more* than the main picture. That was a real bug in several
  places (fixed 26 Nov, backup `modpack.json.bak-parallaxfix`).
- **The level root is scaled 0.79.** In art pixels the root moves 89.0 px per strength unit, a child 70.32 px.
- **Design strengths.** Work in a design strength S per layer: a layer at S moves 70.32 * S art px per unit of mouse
  travel, so about 35 * S px when the mouse is at the screen edge (half that vertically). Convert to the pack with:
  - root: `parallaxStrength = 0.79 * S_root`
  - child (secondary or object): `own = |S - S_root|`, `reversed = S < S_root`
  - `parallaxDisabled: true` on an object = it moves with the root.
  - **An unset `parallaxReversed` is not `false`.** An object is a clone of the back picture (or gets a copy of its
    effect), built after the back picture is set up, so it keeps the back picture's reversal. With a reversed back
    picture (the usual case: it moves less than the root) every object meant to move forward must say
    `"parallaxReversed": false`, or it moves at `S_root - own` instead of `S_root + own`. Found 28 Nov 2026 (the
    corridors' near walls moved least of all); `sms_parallax.py` now reads it the game's way, and
    `<Tools>\set_not_reversed.py` sets the key. Measure a place in the test copy with the test bridge's `effects
    5_Levels/<level>` (strength, reversed, enabled of every layer).
  `sms_parallax.design_to_pack(s_base, s_child)` does it.
- **The camera** (orthographic 5.4, 19.2 x 10.8 units) shows art **x 170-1878, y 88-1048** of the 2048 x 1136
  picture, plus the layers' travel at the screen edges. Older notes say 301-1651 / 174-934; that was wrong.
  Seams outside the window don't matter; props meant to be seen must be inside it.
- **Object positions** are world units: art px = units / 0.79 * 70.32 from the picture centre, y up. Sprites are
  70.32 px per unit, centred. A full-frame object (2048 x 1136 at x 0, y 0) lines up with the level art.
- **Sorting:** secondary -12 and base -10 by default, NPCs/characters 0 (some NPC placements -1). A layer in front of
  characters needs a sorting order above them (e.g. the beach rocks, the lab's front layer, the couch arm at 1-2).
- **UI hotspots** (`isUI`, e.g. `Player_Room_Buttons`) multiply strength by 1000 (canvas units). The bedroom's
  buttons are at 0.0474 so they follow its middle depth.
- **NPC spots** (containers under the `NPCs` node, no sprite) are plain empty GameObjects: their `parallaxStrength`
  does nothing. To make an NPC ride a depth, give the container
  `"components": [{"type": "ParallaxMouseEffect", "parallaxStrength": s, "reversed": false}]`. ModForge attaches
  the game's component by reflection, and the editor round-trips it (`ComponentDef` extension data). Divide `s` by
  the `NPCs` node's scale (living room 0.9605). First used on the living room's `Couchleft` spot (0.1041 = design
  +0.10).
- **Masks (water/jiggle displacement)** are drawn by Arco for one exact picture. If a layer's content changes, say
  so; he redraws them. Material facts (PlaceFactory `SpritePrototype`):
  - pack objects are clones of the backdrop (secondary) sprite and keep its material;
  - without a `secondaryMaskSprite` the backdrop is plain Sprite-Lit-Default, so an object's own `mask` does
    nothing. Fix: set `secondaryMaskSprite` to `Locations/BlankMask.png` (8 x 8 transparent): a file that exists
    gives the jiggle material, and its blank content moves nothing;
  - with a backdrop mask, every object without its own `mask` inherits it (sampled in its own UVs). Opt out with
    `"mask": "Locations/BlankMask.png"`;
  - `maskSprite` (the root's) is never inherited. An empty or missing mask means no wobble.
- **The game reads the exported `.smspack`**, not the folder. Arco exports from ModForge (this repo:
  `Tools/Game/export-pack.ps1`) before anything shows in game.

## 2. The tools

All run with `<Py>`. Read their docstrings.

| Tool | Where | What |
| --- | --- | --- |
| `sms_parallax.py` | `<Tools>` | Renders a place exactly as the game draws it: `load_place(key, modpack=None)`, `render(place, mx, my, overrides, extra, crop)`, `extremes(place, path, box=, scale=)` (rest + 4 extremes sheet), `gif(place, path)`, `motion_table(place)` (each layer's px shift at the edge). A place dict may point at ABSOLUTE paths, so copy it, swap in candidate layers and render. `load_place(key, modpack=<backup>)` renders an old state. |
| `review.py` | `<Tools>` | Builds a proposed place dict from a proposal json over the installed one; `rest_diff(a, b)`. |
| `pack_edit.py` | `<Tools>` | Line edits of `modpack.json` inside one place's block, asserted, CRLF and everything else kept byte for byte: `place_set`, `obj_set(key, name, field, value, after=)`, `obj_del`, `obj_remove`, `obj_add(key, after_obj, obj)`, `save(backup_suffix)` (validates JSON, writes a one-time `modpack.json.<suffix>` backup first). |
| `install_*.py` | `<Tools>` and the place folders | One installer per job; good templates (backup pictures, edit, copy, verify). |
| `hh_tools.py` | `<Tries>\Places pass\HarborHomeKitchen` | `npc_extras(place)` (every NPC placement as a simulator layer, to check characters against the layers), `design(...)`, `seam_sheet(place, boxes, path, extra=, zoom=, grid=)` (zoomed crops at rest + 4 extremes), `before_after_gif(a, b, path)`, `rest_diff`, fills (`rowfill`, `colfill`, `copy_from`, `copy_nearest`, `mirror_down`). |
| `sam_util.py` | same folder | Segment Anything (vit_b, `<Forge>\models\sam\sam_vit_b_01ec64.pth`): `sam_mask(rgb, box=, pos=, neg=)`. Point/box prompts give clean object masks on the CPU. |
| `layerlib2.py` | `<Tries>\Places pass\HarborHomeBedroom` | Per-pixel depth layering: a surface depth field + pinned solids -> N layers with fills (`build`, `pin_field`, `staircase`, `depth_preview`, `place_dict`). Used for the bedroom, closet and bathroom. |
| `BRIEF.md` | `<Tools>` | The brief given to sub-agents for the places pass: rules 1-13. Hand it to any agent doing this work. |
| Forge API helpers | `<Tries>\PoolChairs tries\scripts\pool_chairs.py` (`call`, `b64`), `<Tries>\NCorridor tries\scripts\n2_touches.py` (`inpaint`, `qwen`), `<Tries>\LabVats tries\scripts\round4.py` (`img2img`, `txt2img`), `overnight.py` (`job`, `ensure_forge`: retries and restarts Forge) | Copied out of a session scratchpad; their relative imports and output paths point at the old scratch layout and may need fixing. |

Every finished job keeps its build scripts in its `<Thing> tries\scripts\` folder (corridors, rooms, beach, pool,
vats) or in `<Tries>\Places pass\<PlaceKey>\` (the Harbor Home pass: `v2\`, `v3\`, `v4\` subfolders per round,
`pack_backup\` with the original pictures).

## 3. The workflow for a place

1. **Source.** Arco makes or picks the picture (often a Qwen-Image render under `<Forge>\output\img2img-images\<date>\`).
   Copy it into `<Tries>\<Place> tries\`. Before touching the pack, copy the place's current pictures to a
   `pack_backup\` folder there. Build from originals, never from pack files an earlier pass already replaced.
2. **Fix the art first** when asked (inpaints, see section 6), and get Arco's OK on the fixed picture.
3. **Plan the depths.** Arco sets a cap per place (corridors 3, dorm rooms 2, most places 4; more only when he asks).
   Decide what each layer holds, sketch it if unsure (a tinted depth preview), and keep the place's root strength
   unless Arco wants more motion.
4. **Build.** Segment objects (SAM), make a depth field, cut layers, fill what each layer hides behind the layers in
   front of it, and **check that the stack at rest reproduces the original** (max per-pixel diff over the camera
   window; aim for 0 pixels > 8).
5. **Review in the simulator**, every time: `extremes()` of the whole view, `seam_sheet()` of each seam at 2-4x AND a
   1:1 crop at the four extremes, the NPCs drawn in (`npc_extras`), and a before/after GIF. Look for ghosts, gaps,
   black edges, doubled lines, sliding contact points.
6. **Show Arco**: the GIF and the sheets, with what's left. He reviews every place visually and gives precise notes.
7. **Install only with his OK.** Back up (`PackEdit.save("bak-<job>")`, pictures into `pack_backup\`), edit with
   `pack_edit.py`, copy the pictures (a scanner sometimes locks a pack file for a second: retry the copy), then
   **verify the installed place renders identically to the reviewed one** at rest and the 4 extremes (diff 0).
   Never commit `modpack.json` from the art workspace: it carries Arco's own uncommitted edits. Never write the pack
   while the ModForge editor has it open (its next save would overwrite the edit).
8. Arco exports from ModForge; things that only the game shows (hotspots, masks, NPC components) need an in-game check.

## 4. Arco's layering rules (learned from his feedback)

1. **A room is a box.** Never move a whole wall separately from the walls, floor or ceiling it meets ("Making full
   walls move separate from their back ones is never really good"; a back wall on its own layer "feels detached").
   Where two surfaces meet (a corner line, the floor's back edge), both sides have the same depth.
2. **Smooth along continuous surfaces.** Side walls, floor, ceiling, long counters, a sofa's base, a duvet, sand, sea:
   depth changes along them through fades between layers (smoothstep over tens of rows), as many bands as the layer
   cap allows, so the surface seems to stretch. Cut only along real object edges (a shelf unit's outline, a bed's
   foot, a cushion seam).
3. **Things touching move together**: a bed's head with the nightstands beside it, a counter with the wall it's built
   against, a chair with the desk it's tucked into, wall-mounted things with the wall at that spot, the base of
   anything with the floor under it. Things stand at the depth where they touch the floor; pin the floor around
   their feet to the same layer.
4. **Split long objects along their length**, each part with what it touches (the bed: head end with the
   nightstands, duvet fading, foot end in front; the sofa: far end with the plant, middle, near arm in front).
   He wants this visible: 0.08 of separation was "a bit too small"; 0.10 per step (0.80 / 0.90 / 1.00) was right.
5. **Characters ride the depth they sit or stand on.** If a layer under an NPC moves, give the NPC spot a
   ParallaxMouseEffect component (section 1) or set her strength (Secret Beach Anis 0.2 -> 0.8, the sand under her).
6. **Clean cuts.** A layer must not carry slivers of what's behind it (a speaker carried a strip of door frame), and a
   far layer must not keep halos of what was in front (white railing edges left on the sea). Zoom every cut edge at
   the four extremes.
7. **Window and doorway views are their own far layer** and move less than the room. Extend the view behind the
   frame (inpaint) so it can slide.
8. **Overlays keep their job**: an existing small overlay (shower glass, couch arm, fridge-open state) stays and sits
   on one of the depths, moving with what it belongs to. The shower glass moves "just slightly more" than the wall
   it stands against (0.65 vs 0.60), not with the near layer.
9. **Motion amount**: a root at 0.05 barely moves; typical roots are 0.47-0.75 (design 0.6-0.8) with layers spanning
   about S 0.3 .. 1.2.
10. **Don't touch what he didn't ask about**, and keep his own picks (seeds, versions) unless he says otherwise. He
    sometimes asks for options: give 2-4 labelled ones on one sheet.
11. **Furniture in front of near walls** usually floats or sits off camera (the near walls' floor line is below the
    camera window). Put new props on the end wall or the far floor. The lab "isn't in disrepair": decor, not wear.

## 5. Techniques that work (and what failed)

- **Depth smoothing** = alpha cross-fades: each layer holds the whole picture there, alpha from the depth field
  (`a_near = clip((d - D1)/(D2 - D1))`, `a_mid = clip((d - D0)/(D1 - D0))`). Fade over plain stretches; fading across
  strong lines (panel joints, frames, plank lines) shows them twice at the extremes.
- **Hard cuts** with the front layer 2 px wider than the object, and what's behind filled by edge replication,
  row-wise interpolation (horizontal lines stay level), mirroring, or OpenCV Telea inpaint. Fill wide enough for the
  relative travel (`|S_a - S_b| * 35` px horizontally, half vertically) plus a margin.
- **Outlines belong to the nearer part.** Where two parts at different depths meet, the dark outline line (and its
  antialiased edge) goes with the part in front, or it stays behind as a ghost. Rules that worked on the sofa:
  SAM masks eroded 3 px, the gap given to the nearest-depth part within 6 px; dark pixels (luminance < 90) within
  4 px of a nearer part pulled to it; a 3 px ring of plain surface taken along at each cut. **No blanket ring on
  textured shading** (the sheared strip shows), and a piping or rim band is followed by its brightness, not by a
  fixed offset (a stepped cut through a sloped soft edge leaves a dotted line).
- **Fill sources 2 px clear of the cut**, smoothed with Telea: nearest-pixel fills copy the antialiased edge across
  and leave ladders and dashes.
- **Soft rims un-mixed.** A cut-out with a soft alpha rim (Arco's couch-arm overlay) is un-mixed against what's
  below it at rest (`near = (orig - below * (1 - a)) / a`), so it carries no colour of the background and the rest
  view stays exact. Pixels that can't be un-mixed exactly stay in the layer below.
- **A base or body that meets the floor** fades top to bottom: at its top the depth of what sits on it, at its foot
  the floor's depth. Then nothing slides at either contact.
- **Horizons**: fit the horizon as a straight line; give the ~4 rows of the sky-to-sea blend to the sea; mirror the
  sky downward under the sea layers so no strip of sea shows in the sky layer when the sea drops.
- **Twins**: a flipped twin place (corridor N-2, the twin dorm room) is built by mirroring the original's layers and
  recolouring only what's visible at rest, so the fills keep the original's clean content.
- **Windows and screens**: generate the new content flat (txt2img) and perspective-warp it onto the traced quad;
  inpainting inside a screen drew a whole new monitor.
- **Failed**: a whole back wall on its own layer (detached); geometric squashes and warps of characters; asking Qwen
  for plain surfaces (it adds objects; fill from the picture instead); a 0.08 sofa split (too small).

## 6. Generating and fixing art through Forge

- Forge runs at `http://127.0.0.1:7860` with the API on. Restart it from PowerShell:
  `Start-Process cmd.exe -ArgumentList "/c call ""<Forge>\tmp\start_forge_api.bat"" > ""<Forge>\tmp\forge_start.log"" 2>&1" -WindowStyle Minimized`
  (`overnight.py`'s `ensure_forge()` does it from Python). Endpoints: `/sdapi/v1/txt2img`, `/sdapi/v1/img2img`
  (`mask` + `inpainting_fill` for inpaint), `/sdapi/v1/progress`; pick the model per call with
  `override_settings: {"sd_model_checkpoint": ..., "forge_additional_modules": [...]}`.
- **The GPU is shared** (other agents, Arco's games, Arco's own Forge work). Keep jobs few, crop tightly, a few seeds;
  Qwen-Edit can take 10x longer or time out (30 min) when the GPU is busy. Ask before long GPU runs.
- **Places and props: Qwen-Image** (the base Qwen model, already loaded in Forge), with
  `<lora:Qwen-Image-Lightning-8steps-V2.0-bf16:1>`, LCM, Normal, 8 steps, CFG 1, empty negative. Prefix a style
  sentence describing the place ("Realistic anime style background art. Dark underground lab's ..."). Inpaint inside
  a crop at 2x, then paste back through a feathered mask (`n2_touches.inpaint`). Denoise 0.45 keeps the layout; 0.65+
  moves or adds things. Paint a rough colour guide first when the shape matters (the dorm room door).
- **Restyles and poses: Qwen-Image-Edit** with `<lora:Qwen-Image-Edit-2509-Lightning-4steps-V1.0-bf16:1>`, LCM,
  4 steps, CFG 1. It keeps silhouettes (so "make it slimmer" does little), flattens genitals into blobs (follow with an
  Anima inpaint), and once crashed Forge when switched to mid-session.
- **Characters and monsters: Anima** in Arco's prompt format; see
  [GUIDE-SD-BODY-PROPORTIONS.md](GUIDE-SD-BODY-PROPORTIONS.md) and [GUIDE-LORAS.md](GUIDE-LORAS.md).
- **Inpaint masks need padding** (~15 px). Masks hugging a shape leave ghost outlines and seams. Keep a hard limit only
  where something must not grow.
- Background removal for sprites: flood from the border through near-white/grey pixels so the dark line art stops
  it; BiRefNet (ONNX, `lab_layers.birefnet()`) only to drop specks and to judge enclosed white areas (real gaps score
  ~0.0-0.1, a white mask or highlight 1.0). A rule based on a dark ring of line art wrongly removed a white mask.

## 7. Monsters and the Mountain Lab vats

The lab's six specimen vats (installed 25 Nov): 4 vanilla monsters (tentacle, winged, brute, masked) plus two new ones
Arco picked (jellyfish, doll). Folder `<Tries>\LabVats tries\`, scripts in `scripts\`.

1. **Concepts** in Anima, Arco's format, with the `SmS_Style` LoRA and the `sms_style, sms_sprite` tags so they match
   the game's sprites (`new_monsters.py`, `round*.py` for each feedback round). For new monsters, use the
   `[ANIMA]_SmS_NPC` LoRA (26 Nov 2026) on its own, with `sms_npc, full body`: Arco counts monsters as NPC art (see
   [GUIDE-LORAS.md](GUIDE-LORAS.md)). Other new monsters made on the way
   (axolotl, two vampires, banshee, mummy, flytrap, eldritch, Tralalero) are kept in `finals\` for other uses.
   Overview sheets: `final_new_monsters.jpg`, `final_vanilla_monsters.jpg`.
2. **Floating poses** for the vats: vanilla monsters re-posed with Qwen-Edit from their game art; new ones redrawn in
   Anima (`finals\vat_poses\`). Sizes are set from Arco's canon reference images (`canon_scale.py`), not by eye.
3. **Cutouts** as RGBA (`vat_cutouts.py` -> `finals\cutouts\`). Arco hand-edits some (`winged.png`); never overwrite
   his edits.
4. **Separate textures, always.** Arco animates monsters later, so each monster is its own texture and the vats are
   separate textures too (only two: `vat_green.png`, `vat_blue.png`). He rejected glass "unmixed" out of the scene
   ("hacky, obvious") and separately generated tanks at the wrong camera angle.
5. **Layout** (`vat_final\placements.json`): two mirrored rows around the telescope (centre x 1041), all on the middle
   layer, 8 px between bases. **Align by the bases measured in the rendered scene**, not by the sprites
   (`base_check.py`, `vat_align.py`; `vat_final.py` refuses to rebuild over his hand edits without `--force`).
6. **Install** (`<Tools>\install_lab.py`): each vat = monster object (sort -9) + vat object (sort -8), desk overlays
   redrawn over the inner vats (sort -7), all moving with the middle layer; the lab's foreground layer is an object
   at sort 1, in front of characters.
7. Things Arco disliked on monsters: bat wings on the winged woman (rotate her own blade wings instead), eyebrows on
   eyeless or masked faces, breasts spread apart (see the body guide), squashed "slimming", liquid filled to the brim.
