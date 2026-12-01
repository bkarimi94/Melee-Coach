# Visual asset sources and usage

The Streamlit dashboard recognizes **all 26 Melee character names** and the
six competitive stages in the project's existing `src/melee_data.py`.

It uses image references from **SmashWiki**:

- Melee character portrait gallery: https://www.ssbwiki.com/Category:Characters_(SSBM)
- Melee stage screenshot gallery: https://www.ssbwiki.com/Category:Stages_(SSBM)
- Image reuse policy: https://www.ssbwiki.com/SmashWiki:Image_copyrights

The names of each matched image file are in `src/ui_assets.py`.
`python scripts/download_artwork.py` requests a web-size thumbnail from
SmashWiki's MediaWiki API and saves it to this `assets/` directory. This
optional script requires internet access and may not work if the site rejects
automated downloads. The app will otherwise attempt a direct online image
link, with a colored placeholder if it cannot be loaded. You may also put
images in these folders yourself using the mapped filenames.

**Copyright:** Nintendo and other respective rights holders own game imagery.
SmashWiki hosts many game screenshots and character images under its own
fair-use rationale, which does **not** automatically give other projects a
license to reproduce or redistribute those images. This project does not
include copies of the artwork in the source ZIP. Before releasing a public
app or redistributing downloaded images, consider rights/permission and your
own fair-use circumstances. For classroom demonstrations, showing a limited
amount of game imagery for identification may be different from broad public
redistribution; this is not a legal determination.

**Stage coverage:** Yoshi's Story is shown with the themed fallback because a
specific original Melee screenshot filename was not verified. The other five
listed tournament stages have mapped source files.

The app's code and its statistics do not depend on these images.
