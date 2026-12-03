# Compact site build

Builds the 5 pages in `dist/` (home, neurotoxin, dermal-fillers, skin-rejuvenation, wellness) from the old
per-treatment pages (kept in git history, commit 7d7fd12) plus the Vercel repo images.

    python tools/compact/build.py <old pages dir> <vibeology repo>/public <out dir>

Edit page copy directly in `dist/*.html` unless you rebuild from scratch.
Embed heights for Wix are in `cms-csv/wix-import-5-pages.csv`.
