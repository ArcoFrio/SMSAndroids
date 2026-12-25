"""Every NPC pose fades in when it appears, as before the move to ModForge.

  python -I Tools/Game/pack_npc_fade_in_2026_11_29.py <modpack.json in> <modpack.json out>

The C# mod added the game's own FadeInSprite (2 seconds, the body sprite) to every NPC it made; ModForge builds pack NPC
poses that fade only when their placement asks for it (components: FadeInSprite), and the move gave that to the three
shower poses alone. Each pose with no fade gets one of 2 seconds; a pose that already has one keeps it (the shower's
1 second). Places and the game's own levels alike. Idempotent; keeps the editor's formatting (2-space indent, CRLF).
"""
import json
import sys

FADE = {"type": "FadeInSprite", "fadeDuration": 2.0, "targetAlpha": 1.0, "startDelay": 0.0}

path_in, path_out = sys.argv[1], sys.argv[2]
raw = open(path_in, encoding="utf-8", newline="").read()
d = json.loads(raw)
added, kept = [], []


def walk(objs, where):
    for g in objs or []:
        for pl in g.get("npcs") or []:
            label = "%s %s" % (where, pl.get("name") or pl.get("npc"))
            comps = pl.get("components") or []
            if any(c.get("type") in ("FadeInSprite", "FadeSprite") for c in comps):
                kept.append(label)
                continue
            pl["components"] = comps + [dict(FADE)]
            added.append(label)
        walk(g.get("children"), where)


for p in d["places"]:
    walk(p.get("gameObjects"), p["key"])
for e in d.get("vanillaExtensions", []):
    walk(e.get("gameObjects"), e.get("source", "vanilla"))

text = json.dumps(d, ensure_ascii=False, indent=2)
if "\r\n" in raw:
    text = text.replace("\n", "\r\n")
open(path_out, "w", encoding="utf-8", newline="").write(text + raw[len(raw.rstrip()):])
print("faded in now:", len(added), "| already had a fade:", len(kept), kept)
