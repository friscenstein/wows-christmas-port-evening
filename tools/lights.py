"""Add soft, invisible fill lights to the WoWS 2027 Christmas port town.

  python -I lights.py install   -> write modified garland-tree prefabs to res_mods + Aslain Custom_mods
  python -I lights.py remove    -> delete them (port back to stock lights)

How it works: the port's own lamps are 'particles/env_lightSource.xml' effect nodes inside
prefabs, with Intensities = [R, G, B, size, 1, 1].  The four Christmas-tree garland prefabs
(one per decoration style; only one is shown) place their nodes in world coordinates, so we
append the same set of extra light nodes to all four.  Edit FILL_LIGHTS and re-run install.

Town map (world units): quay/market x -108..-96, z 0..20 (ground ~0.1);
houses inland x -96..-75, z -7..+29 (ground ~0.8-2.1).  Ship spawn ~(-106, 18).
"""
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wowspkg  # noqa: E402

IDX_NAME = "spaces_dock_newyear2027.idx"
PREFAB_DIR = "content/prefabs/Dock_NewYear2027/d_NewYear2027_garlandTree"
HOSTS = [f"{PREFAB_DIR}/d_NewYear2027_garlandTree{i}.prefab" for i in (1, 2, 3, 4)]
HERE = wowspkg.ROOT
ORIG_ROOT = os.path.join(HERE, "extracted", "ny2027p")

WARM = [0.55, 0.38, 0.22]   # soft warm white (the tree light is 1.8 1.0 0.6)
SIZE = 5.0                  # tree light uses 4.0, kiosk lamps 0.4-1.2

# (name, x, y, z, [r, g, b], size)
FILL_LIGHTS = [
    ("fill_north",       -93.0, 2.6, 20.0, WARM, SIZE),
    ("fill_north_hill",  -87.0, 3.4, 25.0, WARM, SIZE),
    ("fill_east_market", -93.0, 2.2,  8.0, WARM, SIZE),
    ("fill_east",        -87.0, 2.3, 10.0, WARM, SIZE),
    ("fill_south",       -93.0, 2.8,  1.0, WARM, SIZE),
    ("fill_far_east",    -81.0, 2.5,  8.0, WARM, SIZE),
    ("fill_quay_south", -104.0, 1.6,  0.0, WARM, SIZE),
    ("fill_ship",       -104.0, 2.0, 16.0, [0.45, 0.32, 0.20], 4.0),
]


def bin_dir():
    b = os.path.join(wowspkg.game_dir(), "bin")
    builds = [d for d in os.listdir(b) if os.path.isdir(os.path.join(b, d, "idx"))]
    return os.path.join(b, max(builds, key=int))


def original(path):
    local = os.path.join(ORIG_ROOT, *path.split("/"))
    if not os.path.exists(local):
        wowspkg.extract(os.path.join(bin_dir(), "idx", IDX_NAME), ORIG_ROOT, path)
    return json.load(open(local, encoding="utf-8"))


def node(name, x, y, z, rgb, size):
    return {
        "transform": [[1.0, 0.0, 0.0, 0.0], [0.0, 1.0, 0.0, 0.0], [0.0, 0.0, 1.0, 0.0], [x, y, z, 1.0]],
        "name": name,
        "components": {"Effect component": {
            "Effect path": "particles/env_lightSource.xml",
            "Intensities": [rgb[0], rgb[1], rgb[2], size, 1.0, 1.0]}},
    }


def roots():
    return [os.path.join(bin_dir(), "res_mods"),
            os.path.join(wowspkg.game_dir(), "Aslain_Modpack", "Custom_mods", "res_mods")]


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "install":
        for host in HOSTS:
            data = original(host)
            kids = data["rootNode"]["children"]
            for i, (name, x, y, z, rgb, size) in enumerate(FILL_LIGHTS):
                kids[f"f111{i:04x}"] = node(name, x, y, z, rgb, size)
            text = json.dumps(data, indent="\t")
            for r in roots():
                dest = os.path.join(r, *host.split("/"))
                os.makedirs(os.path.dirname(dest), exist_ok=True)
                open(dest, "w", encoding="utf-8", newline="").write(text)
            print(f"{host.split('/')[-1]}: +{len(FILL_LIGHTS)} lights")
        print("installed to:", *roots(), sep="\n  ")
    elif cmd == "remove":
        for r in roots():
            d = os.path.join(r, *PREFAB_DIR.split("/"))
            if os.path.isdir(d):
                shutil.rmtree(d)
                print("removed", d)
    else:
        print(__doc__)
