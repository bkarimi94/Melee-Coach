"""Visual-only helpers for Melee Coach's character and stage artwork.

Nothing here touches Slippi replay parsing or gameplay statistics.
Artwork is optional. The dashboard remains usable if images cannot load.
"""

from __future__ import annotations

import base64
import mimetypes
from pathlib import Path
from urllib.parse import quote

PROJECT_ROOT = Path(__file__).resolve().parent.parent
ASSETS_ROOT = PROJECT_ROOT / "assets"

# Consistent Melee-specific portraits found in SmashWiki's Characters (SSBM)
# image category. All names are original image-page names, not guesses.
CHARACTER_FILES = {
    "Captain Falcon": "Captain Falcon SSBM.jpg",
    "Donkey Kong": "Donkey Kong SSBM.jpg",
    "Fox": "Fox SSBM.jpg",
    "Mr. Game & Watch": "Mr. Game & Watch SSBM.jpg",
    "Kirby": "Kirby SSBM.jpg",
    "Bowser": "Bowser SSBM.jpg",
    "Link": "Link SSBM.jpg",
    "Luigi": "Luigi SSBM.jpg",
    "Mario": "Mario SSBM.jpg",
    "Marth": "Marth SSBM.jpg",
    "Mewtwo": "Mewtwo SSBM.jpg",
    "Ness": "Ness SSBM.jpg",
    "Peach": "Peach SSBM.jpg",
    "Pikachu": "Pikachu SSBM.jpg",
    "Ice Climbers": "Ice Climbers SSBM.jpg",
    "Jigglypuff": "Jigglypuff SSBM.jpg",
    "Samus": "Samus SSBM.jpg",
    "Yoshi": "Yoshi SSBM.jpg",
    "Zelda": "Zelda SSBM.jpg",
    "Sheik": "Sheik SSBM.jpg",
    "Falco": "Falco SSBM.jpg",
    "Young Link": "Young Link SSBM.jpg",
    "Dr. Mario": "Dr. Mario SSBM.jpg",
    "Roy": "Roy SSBM.jpg",
    "Pichu": "Pichu SSBM.jpg",
    "Ganondorf": "Ganondorf SSBM.jpg",
}

# For Yoshi's Story, no appropriate Melee-specific source image was
# confirmed, so the dashboard uses its stylized fallback card.
STAGE_FILES = {
    "Fountain of Dreams": "Fountainofdreams.jpg",
    "Pokémon Stadium": "Pokemonstadium.jpg",
    "Yoshi's Story": None,
    "Dream Land": "Dream land.jpg",
    "Battlefield": "Battlefieldssbm.jpg",
    "Final Destination": "Final Destination Melee.png",
}


def artwork_filename(kind: str, name: str) -> str | None:
    """Return known SmashWiki image filename, or None if unsupported."""
    if kind == "characters":
        return CHARACTER_FILES.get(name)
    if kind == "stages":
        return STAGE_FILES.get(name)
    raise ValueError("Artwork kind must be 'characters' or 'stages'.")


def artwork_path(kind: str, name: str) -> Path | None:
    """Path for a local artwork file, if an image name is known."""
    filename = artwork_filename(kind, name)
    if not filename:
        return None
    return ASSETS_ROOT / kind / filename


def artwork_file_page(kind: str, name: str) -> str | None:
    """Return source file-description page for attribution/reuse checks."""
    filename = artwork_filename(kind, name)
    if not filename:
        return None
    return "https://www.ssbwiki.com/wiki/File:" + quote(filename.replace(" ", "_"))


def remote_artwork_url(kind: str, name: str) -> str | None:
    """MediaWiki's file redirect; used when no local artwork is installed."""
    filename = artwork_filename(kind, name)
    if not filename:
        return None
    return "https://www.ssbwiki.com/Special:Redirect/file/" + quote(filename.replace(" ", "_"))


def artwork_src(kind: str, name: str) -> str | None:
    """Use local images offline, otherwise a source URL if one is known.

    Local images are encoded as data URLs for compatibility with Streamlit's
    inline HTML cards. A missing/broken online image only affects decoration.
    """
    local = artwork_path(kind, name)
    if local and local.is_file():
        mime = mimetypes.guess_type(local.name)[0] or "image/jpeg"
        data = base64.b64encode(local.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{data}"
    return remote_artwork_url(kind, name)


def number_of_local_images() -> tuple[int, int]:
    """Return how many supported portraits/stages exist locally."""
    character_count = sum(
        1 for name in CHARACTER_FILES
        if (path := artwork_path("characters", name)) and path.is_file()
    )
    stage_count = sum(
        1 for name in STAGE_FILES
        if (path := artwork_path("stages", name)) and path.is_file()
    )
    return character_count, stage_count
