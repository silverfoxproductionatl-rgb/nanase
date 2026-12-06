# AIKAWA NANASE website renewal proposal

A card based renewal sample of https://www.nanase.jp/ by **Silver Fox Production ATL, Inc.**
This is a proposal site, not the official website. Every page carries `noindex`, and `robots.txt` blocks crawlers.

Preview: https://silverfoxproductionatl-rgb.github.io/nanase/

## Structure
- Japanese pages at the root (`/`, `/news/`, `/live/`, `/discography/`, `/profile/`, `/contact/`)
- English pages under `/en/` with the same structure; the JP / EN switch keeps you on the same page
- `assets/css/style.css` and `assets/js/main.js`: one shared card component (open, swipe or drag left and right, arrows, keyboard, trackpad, swipe down or Esc or outside click to close, scroll position kept)
- `src/`: the generator. `data.py` holds all content, `build.py` writes the HTML, `style.css` and `main.js` are the sources

## Updating
```
python3 src/build.py .     # run from the repo root; rebuilds every page
```
The build adds a content hash (`?v=...`) to the CSS and JS links, so browsers load the latest files after each deploy.

## Publishing
GitHub Pages, branch `main`, folder `/`. Every push to `main` redeploys automatically.

## Before going live
- Replace the photo frames with supplied images (put them in `assets/img/` and update `build.py`)
- Remove the proposal strip, the `noindex` meta and the `Disallow: /` line in `robots.txt`
- Point `BASE` in `build.py` at the production domain
