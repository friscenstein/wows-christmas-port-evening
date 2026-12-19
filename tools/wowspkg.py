"""Read-only reader for World of Warships .idx/.pkg resource archives.

Usage:
  python -I wowspkg.py list    <idx> [filter]
  python -I wowspkg.py extract <idx> <out_dir> [filter]

The .pkg is found in <game>/res_packages via the volume name stored in the idx.
Nothing in the game folder is written.
"""
import os
import struct
import sys
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # repo root


def game_dir():
    """World of Warships folder: $WOWS_DIR, else first line of <repo>/wows_dir.txt."""
    p = os.environ.get("WOWS_DIR")
    cfg = os.path.join(ROOT, "wows_dir.txt")
    if not p and os.path.exists(cfg):
        p = open(cfg, encoding="utf-8").readline().strip()
    if not p or not os.path.exists(os.path.join(p, "WorldOfWarships.exe")):
        sys.exit("Set WOWS_DIR or put your World of Warships folder path in wows_dir.txt")
    return p


def read_idx(path):
    d = open(path, "rb").read()
    magic, _, _, _ = struct.unpack_from("<4sIII", d, 0)
    assert magic == b"ISFP", "not an idx file"
    n_nodes, n_files, n_vols, _, p_nodes, p_files, p_vols = struct.unpack_from("<IIIIQQQ", d, 16)
    base = 16

    def cstr(off, ln):
        return d[off:off + ln].split(b"\0")[0].decode("utf-8", "replace")

    nodes = {}
    off = base + p_nodes
    for _ in range(n_nodes):
        ln, ptr, nid, parent = struct.unpack_from("<QQQQ", d, off)
        nodes[nid] = (cstr(off + ptr, ln), parent)
        off += 32

    def full(nid):
        parts = []
        while nid in nodes:
            name, parent = nodes[nid]
            parts.append(name)
            nid = parent
        return "/".join(reversed(parts))

    files = []
    off = base + p_files
    for _ in range(n_files):
        rid, vid, foff, comp, _flags, csize, crc, usize, _pad = struct.unpack_from("<QQQIIIIII", d, off)
        files.append(dict(path=full(rid), offset=foff, comp=comp, csize=csize, usize=usize))
        off += 48

    vols = []
    off = base + p_vols
    for _ in range(n_vols):
        ln, ptr, vid = struct.unpack_from("<QQQ", d, off)
        vols.append(cstr(off + ptr, ln))
        off += 24
    return files, vols


def pkg_path(idx_path, vol):
    game = os.path.abspath(os.path.join(os.path.dirname(idx_path), "..", "..", ".."))
    return os.path.join(game, "res_packages", vol)


def extract(idx_path, out_dir, flt=""):
    files, vols = read_idx(idx_path)
    with open(pkg_path(idx_path, vols[0]), "rb") as pkg:
        for f in files:
            if flt not in f["path"]:
                continue
            pkg.seek(f["offset"])
            raw = pkg.read(f["csize"])
            data = zlib.decompress(raw, -15) if f["comp"] else raw
            dest = os.path.join(out_dir, *f["path"].split("/"))
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            open(dest, "wb").write(data)
            print(f"{len(data):>10}  {f['path']}")


if __name__ == "__main__":
    cmd, idx = sys.argv[1], sys.argv[2]
    if cmd == "list":
        files, vols = read_idx(idx)
        flt = sys.argv[3] if len(sys.argv) > 3 else ""
        print("volume:", vols)
        for f in files:
            if flt in f["path"]:
                print(f"{f['usize']:>10} c{f['comp']}  {f['path']}")
    elif cmd == "extract":
        extract(idx, sys.argv[3], sys.argv[4] if len(sys.argv) > 4 else "")
