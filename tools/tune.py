"""Make a "late evening" variant of the WoWS 2027 New Year (Christmas) port.

  python -I tune.py install   -> extract original, apply PRESET, write res_mods + Aslain Custom_mods
  python -I tune.py remove    -> delete the override (port goes back to stock)
  python -I tune.py diff      -> show what PRESET changes

Edit PRESET and re-run install; restart the game client to see changes.
Only space.ubersettings is overridden; nothing in res_packages is touched.
"""
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wowspkg  # noqa: E402

SPACE = "Dock_NewYear2027"
IDX_NAME = "spaces_dock_newyear2027.idx"
HERE = wowspkg.ROOT
ORIG = os.path.join(HERE, "extracted", "ny2027", "spaces", SPACE, "space.ubersettings")

# path (tags under <Root>) -> new value.  Original values in comments.
PRESET = {
    # Sun: lower and redder, as just before it sets
    "Weather/Sky/Sun/settings/pitch":            "2.5000",                       # 6.9720
    "Weather/Sky/Sun/settings/color":            "0.9000 0.3000 0.1000 1.0000",  # 2.0 0.7624 0.2906 1.0
    "Weather/Sky/SunDisk/settings/sunDiskBrightness": "12.0000",                 # 30
    "Weather/Sky/SunDisk/settings/sunDiskColor": "6.0000 1.2000 0.0000 1.0000",  # 10 3.342 0 1
    # Sky: dimmer, more stars
    "Weather/Sky/SkyDome/settings/starsBrightness": "8.0000",                    # 3
    "Weather/HDR/Environment/settings/skyLumMultiplier":     "0.0800",           # 0.15
    "Weather/HDR/Environment/settings/ambientLumMultiplier": "0.6500",           # 1.25
    "Weather/HDR/Environment/settings/hdrMapExposureOffset": "-0.4000",          # 0.30
    # Exposure: settle darker overall
    "Weather/HDR/Tonemapping/settings/middleGray": "0.2900",                     # 0.45 (v1 0.32; v2 -10%)
    # Fog: deeper blue dusk haze, weaker sun glow in it
    "Weather/Fog/settings/fogColor":  "0.0120 0.0230 0.0650 1.0000",             # 0.0201 0.0425 0.1 1
    "Weather/Fog/settings/fogDensity": "0.0035",                                 # 0.0030
    "Weather/Fog/settings/sunColor":  "0.8000 0.1500 0.0000 0.2500",             # 1 0.2364 0 0.3131
    # Colour grade: slightly cool
    "Weather/PostFX/ColorGrading/settings/colorGainGlobal": "0.9200 0.9600 1.0800",  # 1 1 1
}


def bin_dir():
    b = os.path.join(wowspkg.game_dir(), "bin")
    builds = [d for d in os.listdir(b) if os.path.isdir(os.path.join(b, d, "idx"))]
    return os.path.join(b, max(builds, key=int))


def ensure_original():
    if not os.path.exists(ORIG):
        idx = os.path.join(bin_dir(), "idx", IDX_NAME)
        wowspkg.extract(idx, os.path.join(HERE, "extracted", "ny2027"), f"spaces/{SPACE}/space.")
    return open(ORIG, encoding="utf-8", newline="").read()


def set_value(text, path, value):
    """Walk nested tags in order starting at <Root>, then replace the <value> text."""
    pos = text.index("<Root>")
    for tag in path.split("/"):
        m = re.compile(r"<%s>" % re.escape(tag)).search(text, pos)
        if not m:
            raise KeyError(path)
        pos = m.end()
    m = re.compile(r"(<value>)(.*?)(</value>)", re.S).search(text, pos)
    old = " ".join(m.group(2).split())
    return text[:m.start(2)] + "\t" + value + "\t" + text[m.end(2):], old


def build():
    text = ensure_original()
    changes = []
    for path, val in PRESET.items():
        text, old = set_value(text, path, val)
        changes.append((path, old, val))
    return text, changes


def targets():
    return [
        os.path.join(bin_dir(), "res_mods", "spaces", SPACE, "space.ubersettings"),
        os.path.join(wowspkg.game_dir(), "Aslain_Modpack", "Custom_mods", "res_mods", "spaces", SPACE, "space.ubersettings"),
    ]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "diff"
    if cmd in ("diff", "install"):
        text, changes = build()
        for p, o, n in changes:
            print(f"{p.split('/')[-1]:22} {o:32} -> {n}")
        if cmd == "install":
            for t in targets():
                os.makedirs(os.path.dirname(t), exist_ok=True)
                open(t, "w", encoding="utf-8", newline="").write(text)
                print("wrote", t)
    elif cmd == "remove":
        for t in targets():
            d = os.path.dirname(t)
            if os.path.isdir(d):
                shutil.rmtree(d)
                print("removed", d)
