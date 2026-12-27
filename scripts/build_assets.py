#!/usr/bin/env python3
"""Build every static asset of the profile README into assets/.

    python3 scripts/build_assets.py            # all
    python3 scripts/build_assets.py icons      # one group: icons, badges, header, notebook, footer

The GIF has its own film in the studio and the commit graph is drawn by the GitHub Action.
"""
import sys
from pathlib import Path

from icons import ICONS, bolt, crown
from kit import svg
from panels import FOCUS, FOOTER, HEADER, LINES, PAGE, PAPERS, badge, footer, header, notebook_page

ASSETS = Path(__file__).parent.parent / "assets"

# file name: (label, mark)
LINKS = {
    "site": ("brainx.dev", "firefoxbrowser"),
    "linkedin": ("LinkedIn", "linkedin"),
    "kromos": ("@Kromos-Group", "github"),
    "location": ("Hortolândia · SP · BR", "googlemaps"),
}
ARSENAL = {
    "cpp": ("C++", "cplusplus"),
    "csharp": ("C#", "csharp"),
    "delphi": ("Delphi", "delphi"),
    "python": ("Python", "python"),
    "typescript": ("TypeScript", "typescript"),
    "glsl": ("GLSL", "opengl"),
    "sqlserver": ("SQL Server", "microsoftsqlserver"),
    "postgresql": ("PostgreSQL", "postgresql"),
    "oracle": ("Oracle", "oracle"),
    "docker": ("Docker", "docker"),
    "linux": ("Linux", "linux"),
    "hyprland": ("Hyprland", "hyprland"),
    "vscode": ("VSCode", "visualstudiocode"),
    "ghidra": ("Ghidra", "ghidra"),
}


def icons():
    for name, (draw, label, box) in ICONS.items():
        yield f"icons/{name}.svg", svg(64, 64, draw, label, box)


def badges():
    for i, (name, (label, mark)) in enumerate(LINKS.items()):
        yield f"badges/{name}.svg", svg(*badge(label, mark, i, size=13, height=36))
    for i, (name, (label, mark)) in enumerate(ARSENAL.items()):
        yield f"badges/{name}.svg", svg(*badge(label, mark, i))


def notebook():
    label = "name: Caio Pontes, alias: DCaioP, focus: " + ", ".join(FOCUS)
    for theme in PAPERS:
        yield f"notebook{'' if theme == 'light' else '-' + theme}.svg", svg(*PAGE, lambda: notebook_page(theme), label)


def one(name, size, draw, label):
    return lambda: iter([(f"{name}.svg", svg(*size, draw, label))])


GROUPS = {
    "icons": icons,
    "badges": badges,
    "header": one("header", HEADER, lambda: header(crown, bolt), ". ".join(LINES)),
    "notebook": notebook,
    "footer": one("footer", FOOTER, lambda: footer(bolt), "Go beyond your limits. Plus Ultra!"),
}


def main():
    wanted = sys.argv[1:] or list(GROUPS)
    if unknown := set(wanted) - set(GROUPS):
        sys.exit(f"unknown group: {', '.join(unknown)}. Groups: {', '.join(GROUPS)}")
    for group in wanted:
        for name, content in GROUPS[group]():
            out = ASSETS / name
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(content)
            print(f"{len(content) / 1024:6.1f} KB  assets/{name}")


if __name__ == "__main__":
    main()
