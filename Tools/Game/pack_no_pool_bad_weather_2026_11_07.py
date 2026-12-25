"""Anis does not roam to the Harbor Home pool in bad weather.

  python -I Tools/Game/pack_no_pool_bad_weather_2026_11_07.py <modpack.json in> <modpack.json out>

HHRoam picks from one list per branch, with no way to take spots off it per character, so anyone named in
HarborHome_NoPoolInBadWeather gets a branch of their own in bad weather, picking from the list without the pool. Every
branch that can pick the pool stands aside for them: each branch has its own timer, so without that an ordinary branch
whose timer had run out would still fire and send them there. Idempotent; keeps the editor's formatting (2-space
indent, CRLF) so the diff is only the change.
"""
import copy
import json
import sys

WHO = "HarborHome_NoPoolInBadWeather"
SPOTS = "HarborHome_Spots"
NO_POOL = "HarborHome_Spots_NoPool"
BRANCH_NOTE = ("Anyone in " + WHO + " picks from " + NO_POOL + " in bad weather: the first branch below is theirs, and "
               "the branches that can pick the pool stand aside for them.")

path_in, path_out = sys.argv[1], sys.argv[2]
raw = open(path_in, encoding="utf-8", newline="").read()
d = json.loads(raw)
done = []


def var(name):
    return next((v for v in d["variables"] if v["name"] == name), None)


def add_list(name, values, description):
    if not var(name):
        at = d["variables"].index(var(SPOTS)) + 1
        d["variables"].insert(at, {"name": name, "type": "List", "defaultValue": json.dumps(values), "persisted": False,
                                   "description": description})
        done.append("variable " + name)


add_list(WHO, ["Anis"], "Harbor Home visitors who do not roam to the pool in bad weather (rain or snow). Add a name "
                        "and they follow it too, with no other change.")
add_list(NO_POOL, [s for s in json.loads(var(SPOTS)["defaultValue"]) if "Pool" not in s],
         "HarborHome_Spots without the pool, for the visitors in " + WHO + " in bad weather. A spot added to "
         "HarborHome_Spots goes here too.")

in_list = {"type": "ListContains", "params": {"list": WHO, "value": "{char}"}}
bad_weather = {"type": "Weather", "params": {"state": "BadWeather"}}
stands_aside = {"type": "All", "conditions": [in_list, bad_weather], "negate": True}

rule = next(r for r in d["integrationRules"] if r["key"] == "HHRoam")


def picks_from(branch):
    return next(a["params"]["fromList"] for a in branch["actions"] if a["type"] == "PickRandomFromList")


ordinary = [b for b in rule["branches"] if picks_from(b) == SPOTS]
if not any(picks_from(b) == NO_POOL for b in rule["branches"]):
    # Where it may fire from is exactly where the ordinary branches may: each one's own conditions, without what they
    # all share (the switch, the timer, being on the visit list) and without the stand-aside below.
    shared = {"HarborHome_Roaming", "Timer", "HarborHome_VisitList"}

    def own(c):
        return not (c["type"] == "Timer" or c.get("params", {}).get("name") in shared or c.get("params", {}).get("list") in shared
                    or c == stands_aside)
    first = ordinary[0]
    shared_conditions = [c for c in first["conditions"] if not own(c)]
    places = [{"type": "All", "conditions": [copy.deepcopy(c) for c in b["conditions"] if own(c)]} for b in ordinary]
    actions = copy.deepcopy(first["actions"])
    next(a for a in actions if a["type"] == "PickRandomFromList")["params"]["fromList"] = NO_POOL
    rule["branches"].insert(0, {**copy.deepcopy({k: v for k, v in first.items() if k not in ("conditions", "actions")}),
                                "conditions": copy.deepcopy(shared_conditions) + [copy.deepcopy(in_list), copy.deepcopy(bad_weather),
                                                                                  {"type": "Any", "conditions": places}],
                                "actions": actions})
    done.append("HHRoam branch for " + WHO)
for branch in ordinary:
    if stands_aside not in branch["conditions"]:
        branch["conditions"].append(copy.deepcopy(stands_aside))
        done.append("HHRoam stand-aside")
if BRANCH_NOTE not in rule["description"]:
    rule["description"] = rule["description"].rstrip() + " " + BRANCH_NOTE
    done.append("HHRoam description")

text = json.dumps(d, ensure_ascii=False, indent=2)
if "\r\n" in raw:
    text = text.replace("\n", "\r\n")
open(path_out, "w", encoding="utf-8", newline="").write(text + raw[len(raw.rstrip()):])
print(("%d change(s): " % len(done)) + ", ".join(done) if done else "nothing to do")
