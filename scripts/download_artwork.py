"""Optional installer for copyrighted SmashWiki portrait/stage thumbnails.

Run with: python scripts/download_artwork.py

These images are NOT owned by this project. Review each image's source page,
use only if permitted for your context, and do not assume the wiki's text
license makes Nintendo's game images freely reusable.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from src.ui_assets import CHARACTER_FILES, STAGE_FILES, artwork_path  # noqa: E402

API = "https://www.ssbwiki.com/api.php"
USER_AGENT = "MeleeCoachEducationalProject/1.0 (noncommercial classroom demonstration)"
MAX_BYTES = 3 * 1024 * 1024


def download_image(kind, name):
    """Resolve one image thumbnail through MediaWiki and save it locally."""
    dest = artwork_path(kind, name)
    if dest is None:
        return "not available"
    if dest.is_file() and dest.stat().st_size > 0:
        return "already saved"

    image_name = f"File:{dest.name}"
    params = urllib.parse.urlencode({
        "action": "query", "format": "json", "prop": "imageinfo",
        "iiprop": "url", "iiurlwidth": 440, "titles": image_name,
    })
    req = urllib.request.Request(f"{API}?{params}", headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=12) as response:
            payload = json.load(response)
        pages = payload["query"]["pages"]
        page = next(iter(pages.values()))
        if "imageinfo" not in page:
            return "image file not found"
        info = page["imageinfo"][0]
        url = info.get("thumburl") or info["url"]
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        with urllib.request.urlopen(req, timeout=15) as response:
            content_type = response.headers.get("Content-Type", "").lower()
            data = response.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES or not content_type.startswith("image/"):
            return "rejected unexpected image response"
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return "saved"
    except (urllib.error.URLError, TimeoutError, KeyError, IndexError, ValueError, OSError) as exc:
        return f"not downloaded ({type(exc).__name__})"


def main():
    print("Melee Coach — optional SmashWiki artwork download")
    print("These are copyrighted game images; check sources and reuse terms.")
    print("This script does NOT affect replay analysis.\n")
    for kind, names in (("characters", CHARACTER_FILES), ("stages", STAGE_FILES)):
        for name in names:
            result = download_image(kind, name)
            print(f"{kind:10} {name:23} {result}")
    print("\nFinished. Re-open/reload Streamlit to see any downloaded images.")


if __name__ == "__main__":
    main()
