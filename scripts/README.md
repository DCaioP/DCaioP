# How the profile is built

Everything on the page is drawn here, except the snake ([Platane/snk](https://github.com/Platane/snk)) and the visitor counter ([komarev](https://komarev.com)).

| To change | Edit | Run |
| :-- | :-- | :-- |
| Section and project icons | `icons.py` | `python3 scripts/build_assets.py icons` |
| Badges | `LINKS` and `ARSENAL` in `build_assets.py` | `python3 scripts/build_assets.py badges` |
| Header, notebook page, footer | `panels.py` | `python3 scripts/build_assets.py header notebook footer` |
| Commit graph | `activity_graph.py` | `python3 scripts/activity_graph.py --sample /tmp/activity.svg` |
| Colors, squircle, flame, animation | `kit.py` | `python3 scripts/build_assets.py` |
| A brand mark, or new characters | `fetch_icons.py`, `fetch_glyphs.py` | see the top of each file |
| The GIF | `films/dcaiop-readme` in the studio | `prep.sh`, `node render.mjs films/dcaiop-readme`, `gif.sh <this repo>/assets` |

Look before pushing: `node scripts/preview.mjs out.png 0,1,2 assets/icons/*.svg` renders any SVG at the given seconds, on both GitHub themes.

The commit graph is redrawn every 12 hours by `.github/workflows/snake.yml`, which only needs Python's standard library.
