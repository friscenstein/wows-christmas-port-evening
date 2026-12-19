"""Package the installer + current mod files into dist/ChristmasPort_LateEvening.zip.

Regenerates the mod files from tune.py and lights.py (not from the live game folder),
so the zip always matches the presets in this repo.
"""
import json
import os
import shutil
import sys
import zipfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import wowspkg  # noqa: E402
HERE = wowspkg.ROOT
import lights  # noqa: E402
import tune    # noqa: E402

STAGE = os.path.join(HERE, "installer", "files")
OUT = os.path.join(HERE, "dist", "ChristmasPort_LateEvening.zip")


def write(rel, text):
    p = os.path.join(STAGE, *rel.split("/"))
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8", newline="").write(text)


if os.path.isdir(STAGE):
    shutil.rmtree(STAGE)

text, _ = tune.build()
write(f"res_mods/spaces/{tune.SPACE}/space.ubersettings", text)

for host in lights.HOSTS:
    data = lights.original(host)
    kids = data["rootNode"]["children"]
    for i, (name, x, y, z, rgb, size) in enumerate(lights.FILL_LIGHTS):
        kids[f"f111{i:04x}"] = lights.node(name, x, y, z, rgb, size)
    write("res_mods/" + host, json.dumps(data, indent="\t"))

# Remember the fingerprint of every file we have ever shipped (installer/known_hashes.txt),
# so upgrades don't back up old-version files and uninstall can remove any version.
import hashlib  # noqa: E402
KNOWN = os.path.join(HERE, "installer", "known_hashes.txt")
known = set(open(KNOWN).read().split()) if os.path.exists(KNOWN) else set()
for root, _, files in os.walk(STAGE):
    for f in files:
        known.add("-".join(f"{b:02X}" for b in hashlib.sha256(open(os.path.join(root, f), "rb").read()).digest()))
open(KNOWN, "w", newline="").write("\n".join(sorted(known)) + "\n")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
top = "ChristmasPort_LateEvening"
with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
    for root, _, files in os.walk(os.path.join(HERE, "installer")):
        for f in files:
            full = os.path.join(root, f)
            z.write(full, top + "/" + os.path.relpath(full, os.path.join(HERE, "installer")).replace("\\", "/"))
for i in zipfile.ZipFile(OUT).infolist():
    print(f"{i.file_size:>8}  {i.filename}")
print("->", OUT)
