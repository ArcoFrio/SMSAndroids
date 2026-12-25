"""AnisDialogueHHDefaultMovie stands aside when Rapi is in the living room too, for the shared pre-movie dialogue.

  python -I Tools/Game/pack_movie_both_2026_11_06.py <modpack.json in> <modpack.json out>

The dispatcher plays the first passing dialogue in pack order, not the most specific, so a shared dialogue and a solo
one must never pass together. The group is what the solo dialogue itself asks of its own character, for the other.
Only the dialogue BEFORE the movie: a follow-up belongs to whoever was picked, even if someone walked in meanwhile.
Idempotent; keeps the editor's formatting (2-space indent, CRLF) so the diff is only the change.
"""
import json
import sys

KEY = "AnisDialogueHHDefaultMovie"
RAPI_HERE = {"type": "All", "conditions": [
    {"type": "VariableCompare", "params": {"name": "Voyeur_SeenRapi", "value": "true", "comparison": "equals"}},
    {"type": "VariableCompare", "params": {"name": "HarborHome_Visit_Rapi", "value": "true", "comparison": "equals"}},
    {"type": "VariableStartsWith", "params": {"name": "Location_Rapi", "value": "HarborHomeLivingRoom", "ignoreCase": "false"}},
], "negate": True}

path_in, path_out = sys.argv[1], sys.argv[2]
raw = open(path_in, encoding="utf-8", newline="").read()
d = json.loads(raw)
conditions = next(x for x in d["dialogues"] if x["key"] == KEY)["startConditions"]
if RAPI_HERE in conditions:
    print("nothing to do")
else:
    # Before the talk card's condition, which stays last as on the character's other dialogues.
    at = next(i for i, c in enumerate(conditions) if c.get("params", {}).get("name") == "HarborHome_TalkSelected")
    conditions.insert(at, RAPI_HERE)
    print(KEY + ": stands aside when Rapi is here")

text = json.dumps(d, ensure_ascii=False, indent=2)
if "\r\n" in raw:
    text = text.replace("\n", "\r\n")
open(path_out, "w", encoding="utf-8", newline="").write(text + raw[len(raw.rstrip()):])
