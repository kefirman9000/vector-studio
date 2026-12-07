# Vector Studio

A Windows desktop app that batch-generates original vector art for **Adobe Stock**, with titles, keywords and the Contributor CSV ready to go.

**What it makes**

| Category | Styles |
|---|---|
| Abstract backgrounds | layered waves, low poly, Bauhaus grid, organic blobs, halftone, Memphis confetti, isometric cubes, sunburst |
| Seamless patterns | scattered motifs, simple florals, polka dots, chevron, fish scales, wave lines, honeycomb, terrazzo, triangle grid |
| Icon sets | 9 to 16 icon sheets in 8 themes, as outline, circle, rounded-square or duotone line icons, with editable strokes |
| Badges, frames, dividers | blank badge sets, single badges, decorative frames, divider sets |

## New in 1.1

- **Seasonal packs**: Christmas, Winter, Valentine's Day, Easter, Spring, Summer, Autumn and Halloween, each with its own motifs, palettes, icon themes and keywords. A **Seasonal motifs + copy space** background style is new too.
- **Make-ahead calendar**: the app shows which seasons to make now, since buyers shop 1–3 months ahead. Click the hint to use it.
- **Review before export**: *Make candidates to review* fills a thumbnail grid. Click a tile to keep or reject it, double-click to see it full size with its metadata, then *Export kept*.
- **Variety controls**: styles rotate evenly, palettes aren't reused until the pool is used up, and look-alikes are skipped.
- **Pick today's upload**: copies a varied subset of a batch (different styles, palettes and looks) into `upload_today_<date>` with its own CSV, and remembers what was already picked.
- **Honest seasonal metadata**: if a design only uses seasonal colors, it's labeled "Christmas Colors" and doesn't get Christmas motif keywords.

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

## Run

- **Exe**: download `VectorStudio.exe` from [Releases](../../releases) and run it.
- **From source**: install Python 3.10 or later, then double-click `run.bat`.
- **Build the exe yourself**: `build_exe.bat` puts it in `dist\VectorStudio.exe`.

## Updates

The app checks the latest GitHub release on startup and shows a banner when a newer version is out. You can also click **Check for updates**.
- The **exe** downloads the new `VectorStudio.exe`, swaps it in after the app closes, and restarts.
- **Source** installs run `git pull` in a git clone, or otherwise download the release source.

### Releasing a new version

1. Bump `__version__` in `vsg/version.py` (for example to `1.2.0`) and push it to `main`.
2. On GitHub, open **Releases**, then **Draft a new release**. Type the tag `v1.2.0` and choose "Create new tag on publish", then click **Publish release**.
3. GitHub Actions builds `VectorStudio.exe` on Windows and attaches it to that release, and every installed copy then offers the update.
