# Handoff from the art workspace (10-26 Nov 2026)

A long session in Arco's art workspace (`%USERPROFILE%\source\repos\- AI Gen`, "AI Gen" below) made art for this
mod. It started as LoRA training for the mod's characters, and from 24 Nov it reworked the pack's places (parallax
layers, the Mountain Lab with its specimen vats and monsters, the Harbor Home rooms). This file says what was done,
what state the pack is in and what is still open. How to do the work is in three guides beside it:

- [GUIDE-PLACES-AND-MONSTERS.md](GUIDE-PLACES-AND-MONSTERS.md): how places move in the game, the tools, Arco's layering
  rules, the vat monsters.
- [GUIDE-SD-BODY-PROPORTIONS.md](GUIDE-SD-BODY-PROPORTIONS.md): generating characters in Arco's own Anima prompt format.
- [GUIDE-LORAS.md](GUIDE-LORAS.md): the LoRAs he trained, their triggers, and how training works on his PC.

Paths use the shorthands of the places guide: `<AI Gen>`, `<Forge>` (`<AI Gen>\sd-webui-forge-neo`), `<Pack>`
(`<Forge>\output\- STARMAKER MOD-\SMSAndroidsPack`, Arco's working pack folder), `<Tries>`
(`<Forge>\output\- ART TRIES -`).

## Where things are

- **Everything was written into Arco's working pack folder `<Pack>`** (pictures in `Locations\`, `modpack.json`
  edited line by line). Nothing was committed anywhere: `modpack.json` also carries Arco's own uncommitted edits.
  This repo gets it all on the next `Tools/Game/export-pack.ps1` (run it while the ModForge editor is closed). The
  `modpack.json.bak-*` backups beside it come along and are ignored by git here.
- **If Arco saves from a ModForge editor that had the pack open from before an edit**, that edit is lost. After his
  next save, check that these objects still exist: `LivingCouchMid` (living room), `LabVatL1` (Mountain Lab),
  `CorridorN1Front`, `SecretBeachNear`, `BedroomFront`, `BathroomNear`, `GiftShopPalm`.
- Work folders: `<Tries>\<Thing> tries\` per job (sources, layers, `scripts\`, `pack_backup\` with the replaced pack
  pictures) and `<Tries>\Places pass\<PlaceKey>\` for the Harbor Home pass (`v2\`, `v3\`, `v4\` per round). Tools:
  `<Tries>\Place tools\` (simulator, pack editor, installers, `BRIEF.md`).
- Rules Arco gave for this work: ask before installing anything into the pack; back up the pack files and
  `modpack.json` first; ask before downloads or long GPU runs (the GPU is shared with his own work); a work-safe mode
  may be on (no adult, piracy or booru sites; local work only).

## What was done, in order

1. **10-14 Nov: LoRAs** (the original purpose). Concept LoRAs for Anima: displaced swimsuit, half-inverted nipples v2,
   adhesive bra (for Rapi's underwear bust), breasts pulled up; datasets from booru pulls (Grabber), video frames and
   pictures drawn and picked by eye; overnight training queues. See [GUIDE-LORAS.md](GUIDE-LORAS.md).
2. **10-23 Nov: Forge tools** (not mod work): the LoRA Deck extension (its own repo, `sd-lora-deck`), a mirror-shot
   pose helper, an inpaint line tool, a fix for img2img shrinking pictures, faster interrupt, edge cleanup after
   magic-wand cutouts.
3. **20-24 Nov: place art fixes**: the Gift Shop interior's view through the window extended (`GiftShopInteriorB`),
   the living room's balcony view extended, the sofa arm nearest the camera cut out as its own overlay
   (`HHomeLivingRoomS.png`, object `CouchArmOverlay`), the pool's loungers restyled into their own file
   (`HHomePoolChairs.png`; they had never been referenced, which is why they were missing in game) and its railings
   fixed. Scripts: `<Tries>\Place tools\session_scripts\`, `<Tries>\PoolChairs tries\scripts\`.
4. **24-25 Nov: the Mountain Lab**: Arco's new lab picture split into 3 parallax layers, six specimen vats with a
   monster each (the 4 vanilla monsters plus a jellyfish and a doll, designed in rounds with Arco), the vats and
   monsters as separate textures (for animation later), two desk overlays.
5. **25-26 Nov: the lab's corridors N-1 and N-2** (3 layers; N-2 is the mirrored twin with its own decor), **the 18
   dorm rooms** (Arco's new room + a flipped twin, alternating; 2 layers), **the new Secret Beach** (4 layers + a rock
   object in front of characters).
6. **26 Nov: the parallax model was verified** against the game's code: objects and the secondary layer are children
   of the root, so their strength adds to the root's. Several places had layers moving the wrong way; all were fixed.
7. **26 Nov: the Harbor Home places and the Gift Shop re-layered** (kitchen, living room, pool, entrance, bedroom,
   closet, bathroom, Gift Shop, Gift Shop interior), with two rounds of Arco's notes, then the bathroom glass tuned,
   and the living room sofa split in three depths with Anis's left spot riding the middle.

## The places as installed

Design depths (35 x depth = art px a layer moves when the mouse is at the screen edge; read them yourself with
`sms_parallax.motion_table(load_place(KEY))`). Sort order in brackets where it matters.

| Place (key) | Layers, back to front | Notes |
| --- | --- | --- |
| `MountainLab` | `MountainLabB` 0.57 · `MountainLab` 0.95 with 6 monsters `LabMonster<L1..R3>` [-9], 6 vats `LabVat*` [-8] (textures `MountainLabVatGreen/Blue`), desk overlays `LabDeskLeft/Right` [-7] · `LabFront` 1.46 [1] | Installer `Place tools\install_lab.py`; art `<Tries>\MountainLab tries\`, `LabVats tries\vat_final\` (`placements.json`) |
| `MountainLabCorridorNikke1` / `Nikke2` | `...N1B`/`N2B` 0.51 · `...N1`/`N2` 0.95 · `CorridorN1Front`/`N2Front` 1.65 [-9] | Floor and ceiling fade between layers, walls hard (Arco's pick). `NCorridor tries\` |
| `MountainLabRoomNikke<Name>` (18) | `MountainLabRoomB` (or `TwinB`) 0.51 · `MountainLabRoom` (or `Twin`) 0.95 | Room A and the twin alternate in pack order (Anis A, Centi twin, ...). `LabRoom tries\` |
| `SecretBeach` | sky `SecretBeachB` 0.19 · `SecretBeachFar` 0.38 · `SecretBeach` 0.76 · `SecretBeachNear` 1.27 · rocks `SecretBeachRock` 1.27 [1] | Anis set to 0.8 (the sand under her). Old masks cleared: Arco draws the new water mask (any layer can take it). `SecretBeach tries\` |
| `HarborHomeKitchen` | window view `HHomeKitchenB` 0.35 · counters `HHomeKitchen` + `KitchenWall` 0.78 · `KitchenFridge` + `FridgeOpenOverlay` 1.08 | Arco chose the fridge moving more than the counters (it stands in front), between his old separation and the first pass |
| `HarborHomeLivingRoom` | sea `HHomeLivingRoomB` 0.30 · `LivingBalcony` 0.45 · `LivingWall` (walls + floor) 0.62 · room `HHomeLivingRoom` 0.80 (plant, TV group, sofa far end) · `LivingCouchMid` 0.90 · `LivingCouchNear` + `CouchArmOverlay` [2] 1.00 | NPC spot `Couchleft` has a `ParallaxMouseEffect` component (0.1041) so Anis rides the sofa's middle; `Couchright` stays on the room. Scripts `Places pass\HarborHomeLivingRoom\v4\` |
| `HarborHomePool` | far sea `HHomePoolB` 0.28 · `PoolSeaNear` 0.45 · pool `PoolFar` 0.62 · near deck `HHomePool` + `PoolChairs` 0.80 | |
| `HarborHouseEntrance` | `HHomeEntranceB` 0.35 · `EntranceHouse` 0.80 · big tree + near lawn `HHomeEntrance` 1.00 | Its mask `HHomeEntranceMask.png` was drawn for an older picture and doesn't fit |
| `HarborHomeBedroom` | `HHomeBedroomB` 0.60 · `HHomeBedroom` 0.70 · `BedroomMid2` 0.80 · `BedroomFront` 0.90 | Bed split: head end with the nightstands, duvet fading, foot end in front. UI hotspots `Player_Room_Buttons` 0.0474 |
| `HarborHomeCloset` | closet `HHomeClosetB` 0.50 · walls `HHomeCloset` 0.62 · `ClosetNear1` 0.71 · `ClosetNear2` 0.80 | Side walls fade forward |
| `HarborHomeBathroom` | sea view `HHomeBathroomB` 0.15 (keeps its jiggle mask) · `BathroomBack` 0.50 · room `HHomeBathroom` 0.60 · `BathroomNear` 0.75 · `ShowerGlassOverlay` 0.65 [1] | Objects carry `BlankMask.png` so only the sea jiggles |
| `GiftShop` | (root reversed: everything moves with the mouse) sky `GiftShopAltB` 0.20 · `GiftShopSea` 0.50 · building `GiftShopAlt` 0.95 · `GiftShopPalm` 1.40 | One palm for both variants; backdrop mask = `BlankMask.png` so the palm's own mask works |
| `GiftShopInterior` | (root reversed) view `GiftShopInteriorB` 0.17 · room `GiftShopInterior` 0.82 · `GiftShopInteriorShelves` 1.05 · `GiftShopInteriorLamps` 1.15 | The room moves as one box; shelf units and lamps in front |

Backups of `modpack.json` (in `<Pack>`): `.bak-parallaxfix`, `.bak-mountainlab`, `.bak-ncorridor`, `.bak-ncorridor2`,
`.bak-labrooms`, `.bak-secretbeach`, `.bak-houseplaces`, `.bak-houseplaces2`, `.bak-giftshop`,
`.bak-v2-HarborHomeLivingRoom-HarborHomePool`, `.bak-gsi-v2`, `.bak-kitchen2`, `.bak-v2-bbc`, `.bak-glass065`,
`.bak-sofa-v3`, `.bak-sofa-v4`. Replaced pictures are in each job's `pack_backup\`.

## Open items

**Nothing has been checked in the game.** Every result was checked in the simulator only (`sms_parallax.py`, built
from the game's and ModForge's code), at rest and at the four extreme mouse positions. Worth an in-game look:

1. The living room's `Couchleft` spot: first use of a `ParallaxMouseEffect` component on an NPC container. Anis on
   the left of the sofa should move with its middle cushions; check also that the ModForge editor keeps the
   component when Arco saves.
2. The bedroom's hotspots (`Player_Room_Buttons` at 0.0474) still line up with what they click.
3. The Gift Shop palm still sways (it relies on the `BlankMask.png` backdrop mask).
4. The Mountain Lab's monsters and vats sit right in game (positions are world units computed from the art).

**Arco's decisions (asked, not answered):**

5. **Gift Shop built art never shows.** The integration rule `GiftShopArt` (a `SetSprite` on `place:GiftShop` when
   `GiftShop_BuildCounter >= 1`) was dropped on 2026-09-10, alone, between `modpack.pre-migration-20260910-084544.json`
   and `...-093234.json`. The built pictures are ready (`GiftShop.png`, `GiftShopSeaBuilt.png`). Restoring it is his
   call.
6. Five first-pass pictures in `Locations\` are no longer used by anything: `HHomeBedroomRoom.png`,
   `HHomeClosetNear.png`, `HHomeBathroomBackWall.png`, `HHomeBathroomFront.png`, `GiftShopInteriorBack.png`
   (copies are in `<Tries>\Places pass\`). Delete or keep.

**Arco's own to-dos:** water/jiggle masks for the new Secret Beach and the entrance; bubble overlays on the vats;
animating the vat monsters later (they are separate textures for that).

**Known small leftovers** (seen at the extreme mouse positions, zoomed in): the living room's floor fade shows plank
lines faintly doubled; a few pixels of fill where the bed's duvet side meets the nightstands; a 1-2 px tick where the
bathroom's horizon meets the window frame; 1-2 px specks where sofa seams meet the arm's top corner; in Anis's lying
pose her hips can slip about 3 px against the far back cushion; small leftovers at the Gift Shop interior's right
post. Other middle-layer objects of the Mountain Lab were not audited for missing fill behind carts (one such hole
was fixed).

**Not touched:** every other place of the pack keeps its old layering.
