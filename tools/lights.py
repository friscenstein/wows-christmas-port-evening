"""Add soft, invisible fill lights to the WoWS 2027 Christmas port town.

  python -I lights.py install   -> write modified garland-tree prefabs to res_mods + Aslain Custom_mods
  python -I lights.py remove    -> delete them (port back to stock lights)

How it works: the port's own lamps are 'particles/env_lightSource.xml' effect nodes inside
prefabs, with Intensities = [R, G, B, size, 1, 1].  The four Christmas-tree garland prefabs
(one per decoration style; only one is shown) place their nodes in world coordinates, so we
append the same set of extra light nodes to all four. Node keys MUST be hex strings
(e.g. "f1110000"); a key like "dbg00001" makes the game drop the node silently.  Edit FILL_LIGHTS and re-run install.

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

# Calibrated in game 12/18: [6,0,0] size 10 floods the whole ship + market; 0.5 was invisible.
WARM = [1.0, 0.7, 0.42]     # soft warm white (the tree light is 1.8 1.0 0.6)
SIZE = 6.0                  # roughly the reach in world units; 10 covers the whole ship

# (name, x, y, z, [r, g, b], size)
FILL_LIGHTS = [
    ("fill_north",       -93.0, 2.6, 20.0, WARM, SIZE),
    ("fill_north_hill",  -87.0, 3.4, 25.0, WARM, SIZE),
    ("fill_east_market", -93.0, 2.2,  8.0, WARM, SIZE),
    ("fill_east",        -87.0, 2.3, 10.0, WARM, SIZE),
    ("fill_south",       -93.0, 2.8,  1.0, WARM, SIZE),
    ("fill_far_east",    -81.0, 2.5,  8.0, WARM, SIZE),
    ("fill_quay_south", -104.0, 1.6,  0.0, WARM, SIZE),
    ("fill_ship",       -104.0, 2.0, 16.0, [0.80, 0.57, 0.36], 5.0),
    # Over the ship. Spawn centre (-107.37, 19.97), yaw -2.954 rad, so the hull runs about N-S.
    # Lights sit 4 units fore/aft of centre, 1.5 units toward the town, 2.8 up.
    ("ship_fore",      -106.64, 2.8, 15.76, [1.61, 1.15, 0.71], 6.0),   # v1.1: +15%
    ("ship_aft",       -105.16, 2.8, 23.62, [1.61, 1.15, 0.71], 6.0),
    # Hull sides: 3.5 units out from the centreline (side axis (0.983, -0.186)), low, so they
    # graze the hull at an angle. The water side (west) is the side the port camera sees.
    # Starboard = water side (bow points south, so starboard is west, the side the camera sees).
    ("ship_side_water", -110.81, 1.6, 20.62, [1.26, 0.90, 0.56], 6.0),   # v1.1: +5%
    ("ship_side_town",  -103.93, 1.6, 19.32, [1.08, 0.77, 0.48], 6.0),   # port side, v1.1: -10%
    # Starboard quarter: 6 units aft of centre, 3.5 out to starboard, for the dark stern.
    ("ship_stern_side", -109.69, 1.6, 26.52, [1.30, 0.93, 0.57], 6.0),
    # "2027" sign on the hill, origin (-74.5, 3.0, 26.2), facing about (-0.72, -0.69) toward the harbour.
    # This light sits 2.5 units in front of it.
    ("sign_2027",       -76.30, 5.3, 24.47, [1.10, 0.95, 0.80], 5.0),   # raised from 4.0 (pooled on the snow)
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
