# Vector Studio

Makes original vector art by the batch: 1880 styles in 71 categories, with titles, keywords and the upload CSV ready for **Adobe Stock** and other stock sites. It also makes wallpapers for your desktop and phone.

- **Windows app**: preview, customize, generate batches, review, export and upload.
- **[Phone page](https://kefirman9000.github.io/vector-studio/)**: runs in the browser, nothing to install. Scroll or swipe through wallpapers made for your screen, customize them and save them, or switch to stock art and send your picks to the PC app.

What changed in each version is in the [changelog](CHANGELOG.md).

## Run

- **Exe**: open the newest green run of [Build Windows release](../../actions/workflows/release.yml) and download **VectorStudio-exe** at the bottom (needs a GitHub login). Published versions, when there are any, are under [Releases](../../releases).
- **From source**: install Python 3.10 or later, then double-click `run.bat`.
- **Build the exe yourself**: `build_exe.bat` puts it in `dist\VectorStudio.exe`.

## What it makes

| | |
|---|---|
| **Backgrounds** | abstract, modern gradients, retro 3D and dither, op art, textures, tech, AI, cybersecurity, finance, science, isometric scenes, world maps |
| **Patterns and elements** | seamless patterns, icon sets, badges, frames, borders, infographics, stickers, emblems, mandalas |
| **Underground** | cyber sigils, chrome thorns, bleeding ink, hot rod flames, barbed wire, 3D heads and abstract portraits, heat camera, dragged photocopies, rhinestones, moths, little beasts, charms, all with sliders and 3D movement in videos |
| **People** | concept scenes, pop graffiti figures, abstract faces, pixel, chibi, risograph and halftone characters |
| **Printables** | calendars, planners, kids worksheets, cards, wedding stationery, posters, labels |
| **Themes** | food, travel, music, sports, games, casino, beauty, school, kids, zodiac, flags of the world |
| **Holidays** | Christmas, New Year, Valentine's, Easter, Halloween, Thanksgiving, Lunar New Year, Diwali, Ramadan and Eid, Hanukkah and more, with a calendar of what to make now |

## Wallpapers

- **PC**: Preview → 🖼 Wallpaper draws the design at an exact screen size, sets it as your desktop wallpaper, or sends it to your phone with a QR code.
- **Phone page**: opens in wallpaper mode. ⬇ Save makes a picture at your screen's size.

## Adobe Stock rules built in

Based on Adobe's account submission guidelines and the vector technical and design requirements pages:

- **Artboard 15–65 MP** at offset (0,0), RGB only, and inside Adobe's size limit per category (4800 px per side for design elements, 7200 px for large digital designs). The size presets meet all of these.
- **Under 45 MB**: real files are usually 0.01–1 MB.
- **Upload format**: one standalone file per design, either EPS (Illustrator EPS 10 compatible) or SVG. No ZIP files and no JPEG previews, since Adobe no longer takes those for vectors.
- **No text** (so there's nothing to outline), **no logos, brands, characters or copied designs**. Everything is drawn from geometry the app generates.
- **Flat solid colors only**: no transparency, gradients, filters or embedded rasters, so files open cleanly in Illustrator, Inkscape, CorelDRAW, Affinity and Figma.
- **Named layers** (Background, Waves, Icons, Containers…).
- **Similar content**: each design is fingerprinted, and near-duplicates are skipped, including against your past batches.
- **Metadata**: Title Case titles under 200 characters, plus 30–40 unique lowercase keywords. The most relevant keywords come first because Adobe weighs the first 10 most. Titles and keywords never include brand names, artist names or "in the style of".
- The designs are made by code (procedural), **not by a generative AI model**.

## Output

```
VectorStudio/pattern_20261207_170702/
  upload/                     <- upload these files to Adobe Stock
  previews/                   <- JPEG previews for your own review (do not upload)
  adobe_stock_metadata.csv    <- Contributor portal "Upload CSV" (Filename, Title, Keywords, Category, Releases)
  metadata.json               <- titles, descriptions, keywords, seeds
  report.txt                  <- compliance check for every file
```

## Updates

The app checks for a newer version when it starts and shows a banner; **Check for updates** does it on demand.

- **Running from source** (`run.bat`): the app follows the `main` branch. When a newer version is pushed there, **Check for updates** offers it, downloads it, installs any new requirements and restarts. No release is needed.
- The **exe** downloads the new `VectorStudio.exe`, swaps it in after the app closes, and restarts.
- **Source** installs run `git pull` in a git clone, or otherwise download the release source.

### Releasing a new version

1. Bump `__version__` in `vsg/version.py` (for example to `1.2.0`) and push it to `main`.
2. On GitHub, open **Releases**, then **Draft a new release**. Type the tag `v1.2.0` and choose "Create new tag on publish", then click **Publish release**.
3. GitHub Actions builds `VectorStudio.exe` on Windows and attaches it to that release, and every installed copy then offers the update.

## Where things are

| | |
|---|---|
| `app.py`, `simple_ui.py` | the Windows app; `upload_ui.py`, `dreamstime_ui.py` and `style_finder.py` are parts of it |
| `vsg/` | the design code: one module per family of styles, plus export, metadata and upload |
| `docs/` | the phone page (GitHub Pages); `web/build.py` lists the design code it downloads |
| `extensions/` | the Dreamstime browser extension and its installer |
| `vsg/brickparts.py` | sizes of common bricks for imported builds, measured from the [LDraw Parts Library](https://www.ldraw.org) by its authors (CC BY) |
| `tests/`, `tools/` | checks and small build helpers; `tests/check_all.py` draws every style and opens the app, on GitHub after every push |

### Checks

Every push is checked ([Check](../../actions/workflows/check.yml)): every style is drawn once, letters keep their holes, a sample of old designs still looks the same, and the window opens and works. If a style is meant to look different now, run `python tests/check_designs.py --update` and commit `tests/designs.json` with it.
