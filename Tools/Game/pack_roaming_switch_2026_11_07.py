"""HarborHome_Roaming: set it to false and nobody roams at Harbor Home, for a dialogue that needs people to stay put.

  python -I Tools/Game/pack_roaming_switch_2026_11_07.py <modpack.json in> <modpack.json out>

HHRoam's conditions and each of its branches carry the check, the branch that brings an invited visitor into the house
included. It is not saved and a new day turns it back on, so a dialogue that forgets cannot leave the house frozen for
good. Idempotent; keeps the editor's formatting (2-space indent, CRLF) so the diff is only the change.
"""
import json
import sys

NAME = "HarborHome_Roaming"
DESCRIPTION = ("Harbor Home visitors roam while this is true (HHRoam). A dialogue sets it to false to keep everyone where "
               "they are, arrivals into the house included, and back to true when done. Back on after a reload or a new "
               "day. Only stops roaming: dialogues and schedule rules can still move someone.")
ON = {"type": "VariableCompare", "params": {"name": NAME, "value": "true", "comparison": "equals"}}

path_in, path_out = sys.argv[1], sys.argv[2]
raw = open(path_in, encoding="utf-8", newline="").read()
d = json.loads(raw)
done = []

if not any(v["name"] == NAME for v in d["variables"]):
    at = next(i for i, v in enumerate(d["variables"]) if v["name"] == "HarborHome_PlayerRoom")
    d["variables"].insert(at, {"name": NAME, "type": "Bool", "defaultValue": "true", "persisted": False,
                               "refreshMode": "Daily", "description": DESCRIPTION})
    done.append("variable " + NAME)

rule = next(r for r in d["integrationRules"] if r["key"] == "HHRoam")
for where in [rule] + rule["branches"]:
    if ON not in where["conditions"]:
        where["conditions"].insert(0, ON)
        done.append("HHRoam guard")

text = json.dumps(d, ensure_ascii=False, indent=2)
if "\r\n" in raw:
    text = text.replace("\n", "\r\n")
open(path_out, "w", encoding="utf-8", newline="").write(text + raw[len(raw.rstrip()):])
print(("%d change(s): " % len(done)) + ", ".join(done) if done else "nothing to do")
