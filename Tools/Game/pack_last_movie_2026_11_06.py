"""HarborHome_LastMovie: which Harbor Home TV show was watched last, for dialogue that depends on it.

  python -I Tools/Game/pack_last_movie_2026_11_06.py <modpack.json in> <modpack.json out>

HarborHome_Movie cannot say: it is what starts a show, so the show clears it on its first step. Each show now also
empties this variable as it starts and writes its own name on its last step, before HarborHome_MovieOver, so whatever
starts on that already reads it. A new day empties it too (refreshMode Daily). Idempotent; keeps the editor's
formatting (2-space indent, CRLF) so the diff is only the change.
"""
import json
import sys

NAME = "HarborHome_LastMovie"
DESCRIPTION = ("The Harbor Home TV show watched last today (Scifi, Fantasy, News), for dialogue that depends on it: "
               "written on the show's last step, just before HarborHome_MovieOver. Empty before the first show of the "
               "day and while a show plays.")
SHOWS = {"HHMovieScifi": "Scifi", "HHMovieFantasy": "Fantasy", "HHMovieNews": "News"}

path_in, path_out = sys.argv[1], sys.argv[2]
raw = open(path_in, encoding="utf-8", newline="").read()
d = json.loads(raw)
done = []


def setv(value):
    return {"type": "SetVariable", "params": {"name": NAME, "value": value}}


def sets(actions, name):
    return any(a["type"] == "SetVariable" and a["params"].get("name") == name for a in actions)


def after(actions, name):
    """The index just past the SetVariable of that name."""
    return next(i for i, a in enumerate(actions) if a["type"] == "SetVariable" and a["params"].get("name") == name) + 1


if not any(v["name"] == NAME for v in d["variables"]):
    at = next(i for i, v in enumerate(d["variables"]) if v["name"] == "HarborHome_Movie")
    d["variables"].insert(at, {"name": NAME, "type": "String", "defaultValue": "", "persisted": True,
                               "refreshMode": "Daily", "description": DESCRIPTION})
    done.append("variable " + NAME)

for key, show in SHOWS.items():
    nodes = next(x for x in d["dialogues"] if x["key"] == key)["nodes"]
    # Both found by what they already do: the step that clears HarborHome_Movie, the one that sets HarborHome_MovieOver.
    first = next(n for n in nodes if sets(n.get("actionsOnStart") or [], "HarborHome_Movie"))
    last = next(n for n in nodes if sets(n.get("actionsOnStart") or [], "HarborHome_MovieOver"))
    if not sets(first["actionsOnStart"], NAME):
        first["actionsOnStart"].insert(after(first["actionsOnStart"], "HarborHome_Movie"), setv(""))
        done.append(key + " start")
    if not sets(last["actionsOnStart"], NAME):
        last["actionsOnStart"].insert(after(last["actionsOnStart"], "HarborHome_MovieOver") - 1, setv(show))
        done.append(key + " end")

text = json.dumps(d, ensure_ascii=False, indent=2)
if "\r\n" in raw:
    text = text.replace("\n", "\r\n")
open(path_out, "w", encoding="utf-8", newline="").write(text + raw[len(raw.rstrip()):])
print("\n".join(done) or "nothing to do")
