# Ledvar — brand kit

The Ledvar mark: horizontal bars stacked like a ledger (append-only layers), with the second row
shifted and highlighted — **what changed**. No letterform.

## Colors

| Role | Hex |
|---|---|
| Ink (slate) | `#2A2F3A` |
| Accent (amber) | `#E0A43B` |
| Paper (near-white bg) | `#FBFBF8` |
| Light bars (on dark bg) | `#F4F4EF` |

## Files

| Path | What it is | Use for |
|---|---|---|
| `svg/ledvar-mark.svg` | mark, full color | logo anywhere (scalable) |
| `svg/ledvar-mark-mono.svg` | mark in `currentColor` (one color) | inherits text color |
| `svg/ledvar-mark-ondark.svg` | light bars + amber | placing on a dark background |
| `svg/ledvar-lockup.svg` | mark + “ledvar” wordmark | README headers, docs |
| `png/ledvar-{16..512}.png` | transparent mark, raster | README, chats, anywhere PNG is needed |
| `favicon/favicon.svg` · `favicon/favicon.ico` | favicon (SVG + .ico 16→256) | **website** browser tab |
| `app-icon/ledvar-app-{dark,light,transparent}.ico` | app icon, .ico 16→256 | **Windows .exe** icon |
| `app-icon/ledvar-app-256.png` | app icon, solid bg | Linux `.desktop` (if ever packaged) |
| `avatar/avatar-{dark,light}.png` | 512×512, solid bg | GitHub org avatar, social profiles |
| `social/banner-{dark,light}.svg` · `.png` | 1280×640 | GitHub “Social preview” (upload the PNG) |

## Notes

- **Favicon vs app icon vs avatar are different jobs.** Favicon → website. App icon (`.ico`) → the
  Windows executable. Avatar → GitHub org / profile (needs a solid background, hence the `avatar/`
  files, not the transparent mark).
- **The wordmark uses a system sans** (`system-ui`) in the SVGs. For a fixed, portable wordmark it
  can later be converted to outlines.
- **Social banners** ship as both SVG and 1280×640 PNG (the PNG rendered with `rsvg-convert`) —
  upload `social/banner-dark.png` (or light) straight to GitHub’s Social preview.
- Regenerate the rasters from `scratchpad/gen_brand.py` (stdlib-only). Accent color is a single
  constant — swap it there to recolor everything.
