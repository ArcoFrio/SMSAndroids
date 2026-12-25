"""The world map strips' moving line (the bloom's pulse, the shine's sweep) and the talk card's press, measured
frame by frame and caught in a burst of 1080p shots.

  python -I Tools/Game/look_glow.py <name> [press]     # press: the card only; to %TEMP%\\SMSAndroids-ingame\\look-<name>\\

Export the pack first (export-pack.ps1). Starts the test copy through launch.ps1 (its own desktop, muted, the test
save only) and closes it. track.txt and press.txt hold every frame's values (groupAlpha is the bloom's, anchored
the streak's, localScale the card's); burst_NN.png the shots.
"""
import os
import shutil
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bridge import Bridge, TEST  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = "SMSAndroidsPack"
MAP = "World_Map/Canvas/Core"
STRIP = MAP + "/Radial_Buttons/Shopside/Mall/AndroidsMapIcons"
CARD = "9_MainCanvas/Pack_hhtalk/HHTalk/Talk_Anis"
OUT = os.path.join(os.environ["TEMP"], "SMSAndroids-ingame", "look-" + sys.argv[1])
SHOTS = os.path.join(TEST, r"BepInEx\plugins\SMSModForge\DebugBridge\a0\shots")
mf, sa = Bridge("mf"), Bridge("sa")
CROWD = {"Anis": "Mall", "Centi": "Mall", "Dorothy": "Mall", "Rapi": "Mall", "Rosanna": "Mall", "Sakura": "Mall",
         "Tove": "Gasstation", "Viper": "Gasstation"}


def ps(script, *args):
    return subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-File", os.path.join(HERE, script)] + list(args),
                          capture_output=True, text=True)


def shot(name):
    mf.ask("shot " + name)
    src = os.path.join(SHOTS, name + ".png")
    for _ in range(50):
        if os.path.exists(src):
            break
        time.sleep(0.1)
    time.sleep(0.3)
    shutil.move(src, os.path.join(OUT, name + ".png"))


def tracked(seconds, name, paths):
    print(sa.ask("track %s %s %s" % (seconds, name, "|".join(paths))))
    time.sleep(seconds + 1)
    shutil.copy(os.path.join(sa.dir, name + ".txt"), os.path.join(OUT, name + ".txt"))


os.makedirs(OUT, exist_ok=True)
ps("stop.ps1")
out = ps("launch.ps1", "-Width", "1920", "-Height", "1080")
if out.returncode != 0:
    raise SystemExit(out.stdout + out.stderr)
try:
    print(mf.ask("wait-ingame 180", timeout=240))
    time.sleep(8)
    for who, where in CROWD.items():
        mf.ask("pset %s Location_%s %s" % (PACK, who, where))
    mf.ask("travel pack:%s.HarborHouseEntrance" % PACK)
    time.sleep(4)
    if "press" not in sys.argv[2:]:
        mf.ask("set-active World_Map true")
        time.sleep(2.5)
        mf.ask("press %s/District_Buttons/Shoppingdistrict" % MAP)
        time.sleep(2.5)
        tracked(8, "track", [STRIP + "/Glow", STRIP + "/Shine/Streak",
                             MAP + "/Radial_Buttons/Shopside/Gasstation/AndroidsMapIcons/Glow"])
        for i in range(14):
            shot("burst_%02d" % i)
        mf.ask("press %s/Radial_Buttons/Shopside/Return" % MAP)
        time.sleep(2.5)
        mf.ask("set-active World_Map false")
    # The talk card held down: smaller while held, back on release, no second dip on the click.
    for name, value in (("HarborHome_Bought", "true"), ("HarborHome_FirstVisited", "true"), ("HarborHome_Visit_Anis", "true"),
                        ("HarborHome_VisitList", "[]"), ("Location_Anis", "HarborHomeKitchenSink")):
        mf.ask("pset %s %s %s" % (PACK, name, value))
    time.sleep(2)
    for _ in range(40):                  # anything that started meanwhile, clicked through
        if "True" not in mf.ask("playing"):
            break
        line = mf.ask("line")
        choices = [c.split("|")[0].strip() for c in line.split("choice: ")[1:]]
        mf.ask("press-text " + choices[-1] if choices else "next")
        time.sleep(0.5)
    print(mf.ask("travel pack:%s.HarborHomeKitchen" % PACK))
    time.sleep(4)
    print(sa.ask("track 3 press " + CARD))
    time.sleep(0.5)
    print(mf.ask("pointer enter ANIS"))
    time.sleep(0.6)
    print(mf.ask("pointer down ANIS"))
    time.sleep(0.4)
    shot("press_held")
    print(mf.ask("pointer up ANIS"))
    print(mf.ask("pointer exit ANIS"))
    time.sleep(2)
    shutil.copy(os.path.join(sa.dir, "press.txt"), os.path.join(OUT, "press.txt"))
finally:
    ps("stop.ps1")
print(OUT)
