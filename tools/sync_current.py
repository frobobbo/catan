"""Refresh current/ from staged release files, including partial Git commits."""
import argparse
import os
from pathlib import Path
import subprocess

os.chdir(Path(__file__).resolve().parents[1])
tile = "OreTileV8_1"
dock = "OreTileV8/Release"
out = Path("current")


def git(*args, data=None):
    return subprocess.run(["git", *args], input=data, stdout=subprocess.PIPE,
                          check=True).stdout


def destination(src):
    name = Path(src).name
    if src.startswith("Terrain/") and not src.startswith("Terrain/Source/"):
        if Path(src).suffix in (".stl", ".3mf", ".png", ".md"):
            return "3DPrint/" + src
    if src == "tools/current-readme.md":
        return "README.md"
    if src.startswith("TileSix/"):
        return "Firmware/" + src
    if src.startswith(dock + "/Boards/"):
        return "PCB/" + src.split("/Boards/", 1)[1]
    if src.startswith(dock + "/STL/") and name.startswith(("Dock fit", "Receiver fit", "Optional plug")):
        return "3DPrint/Tests/" + name
    if src.startswith("OreTileV6_1/") and name.endswith("-closeup.png"):
        return "Instructions/" + name
    if not src.startswith(tile + "/"):
        return
    rel = src[len(tile)+1:]
    if rel.startswith("Color/"):
        return "3DPrint/Lid/" + rel
    if name.endswith(".3mf"):
        return "3DPrint/Lid/" + name
    if name.endswith(".stl") and rel.startswith(("STL/", "Reference/")):
        if name.startswith(("Shore ", "Settlement ", "Road ", "City ")):
            group = "Playing pieces"
        elif name.startswith("Fir repair"):
            group = "Lid/Repairs"
        elif name.startswith("Summit "):
            group = "Lid"
        elif "sample" in name or "gauge" in name or name.startswith(("Side clip - firm", "Side clip - light")):
            group = "Tests"
        else:
            group = "Hardware"
        return f"3DPrint/{group}/{name}"
    if name.endswith((".pdf", ".txt", ".csv", ".png")) and not rel.startswith("Source/"):
        return "Instructions/" + name


def release():
    selected = {}
    for row in git("ls-files", "--stage", "-z").split(b"\0"):
        if not row:
            continue
        meta, src = row.decode().split("\t", 1)
        dest = destination(src)
        if dest:
            if dest in selected or not meta.startswith("100"):
                raise SystemExit("Invalid or duplicate source for " + dest)
            selected[dest] = meta.split()[1]
    required = {"README.md", "3DPrint/Hardware/Base 20mm - D600.stl",
                "3DPrint/Hardware/Dock - 4mm seat.stl", "Firmware/TileSix/TileSix.ino",
                "Instructions/Ore-Tile-V8.1-Guide.pdf", "Instructions/Print and fit.txt",
                "PCB/Tile/Tile-Gerbers.zip", "PCB/Dock/Dock-Gerbers.zip"}
    if required - selected.keys():
        raise SystemExit(f"Missing release files: {required - selected.keys()}")
    # Read exactly what is staged, without pulling unrelated work into the commit.
    blobs = git("cat-file", "--batch", data="".join(h+"\n" for h in selected.values()).encode())
    result = {}
    for dest in selected:
        header, _, blobs = blobs.partition(b"\n")
        size = int(header.split()[-1])
        content, blobs = blobs[:size], blobs[size+1:]
        if dest == "Instructions/Print and fit.txt":
            text = content.decode("utf-8").split("SOURCE   /", 1)[0].rstrip()
            text = text.replace("Reference/V8 wiring.pdf", "V8 wiring.pdf")
            content = (text+"\n").encode()
        result[out / dest] = content
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--hook", action="store_true")
    args = parser.parse_args()
    expected = release()
    tracked = {Path(p.decode()) for p in git("ls-files", "-z", "--", "current").split(b"\0") if p}
    stale = tracked - expected.keys()
    changed = []
    for path, data in expected.items():
        old = path.read_bytes() if path.is_file() else None
        if old is not None and path.suffix in (".md", ".ino", ".csv", ".txt"):
            old = old.replace(b"\r\n", b"\n")
        if old != data:
            if old is not None and path not in tracked:
                raise SystemExit(f"Untracked file in the way: {path}")
            changed.append(path)
    if git("diff", "--name-only", "--", "current"):
        raise SystemExit("Unstaged current/ changes detected. Review them before syncing.")
    if args.check:
        if changed or stale or tracked != expected.keys():
            raise SystemExit(f"Stale current/ files: {changed}, {stale}, {expected.keys()-tracked}")
    else:
        for p in changed:
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_bytes(expected[p])
        for p in stale:
            p.unlink(missing_ok=True)
        if args.hook and (changed or stale or tracked != expected.keys()):
            git("add", "--", *map(str, set(changed) | stale | (expected.keys()-tracked)))
    print(f"current/ · {len(expected)} build files · {len(changed)} updated · {len(stale)} retired")


if __name__ == "__main__":
    main()
