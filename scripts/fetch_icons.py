#!/usr/bin/env python3
"""Freeze the brand marks used by the badges into data/icons.json.

    python3 scripts/fetch_icons.py [ghidra.svg]

Marks come from simple-icons (CC0). It drops brands between majors (C#, SQL Server, VSCode, LinkedIn
and Oracle are gone from the current one, which is why shields.io stopped drawing them), so
each mark is taken from the newest listed version that still has it.

The BrainX mark comes from its own branding repository.

Ghidra was never in simple-icons: pass a potrace SVG of the official GhidraIcon256.png to refresh it,
otherwise the stored one is kept.
"""
import json
import re
import sys
import urllib.error
import urllib.request
from pathlib import Path

VERSIONS = ["16.0.0", "13.21.0", "9.21.0"]
SLUGS = ["cplusplus", "csharp", "delphi", "python", "typescript", "opengl", "microsoftsqlserver",
         "postgresql", "oracle", "docker", "linux", "hyprland", "visualstudiocode",
         "linkedin", "github", "firefoxbrowser", "googlemaps"]
BRAINX = "https://raw.githubusercontent.com/BrainX-Group/branding/HEAD/logo/render/svg/logo_aeon_whitemode.svg"
OUT = Path(__file__).parent / "data" / "icons.json"


def mark(slug):
    for version in VERSIONS:
        url = f"https://cdn.jsdelivr.net/npm/simple-icons@{version}/icons/{slug}.svg"
        try:
            svg = urllib.request.urlopen(url).read().decode()
        except urllib.error.HTTPError as err:
            if err.code == 404:
                continue
            raise
        return {"box": 24, "d": re.search(r' d="([^"]+)"', svg)[1], "from": f"simple-icons@{version}"}
    sys.exit(f"{slug}: not in any of {VERSIONS}")


def brainx():
    svg = urllib.request.urlopen(BRAINX).read().decode()
    return {"box": 700, "d": " ".join(re.findall(r'<path[^>]* d="([^"]+)"', svg)), "from": "BrainX-Group/branding"}


def ghidra(path):
    svg = Path(path).read_text()
    box = float(re.search(r'viewBox="0 0 ([\d.]+)', svg)[1])
    transform = re.search(r'<g transform="([^"]+)"', svg)[1]
    d = " ".join(" ".join(p.split()) for p in re.findall(r'<path d="([^"]+)"', svg))
    return {"box": box, "d": d, "transform": transform, "from": "potrace of GhidraIcon256.png"}


if __name__ == "__main__":
    old = json.loads(OUT.read_text()) if OUT.exists() else {}
    icons = {slug: mark(slug) for slug in SLUGS}
    icons["brainx"] = brainx()
    if len(sys.argv) > 1:
        icons["ghidra"] = ghidra(sys.argv[1])
    elif "ghidra" in old:
        icons["ghidra"] = old["ghidra"]
    OUT.write_text(json.dumps(icons, indent=1))
    print(OUT, {k: v["from"] for k, v in icons.items()})
