"""Visual-only tests: all 26 character references and supported stages."""

from src.ui_assets import (
    CHARACTER_FILES,
    STAGE_FILES,
    artwork_file_page,
    artwork_filename,
    artwork_path,
    artwork_src,
    remote_artwork_url,
)


def test_all_26_character_names_have_references():
    assert len(CHARACTER_FILES) == 26
    assert artwork_filename("characters", "Falco") == "Falco SSBM.jpg"
    assert artwork_filename("characters", "Fox") == "Fox SSBM.jpg"
    assert artwork_filename("characters", "Ice Climbers") == "Ice Climbers SSBM.jpg"


def test_stage_image_names_match_melee_version():
    assert artwork_filename("stages", "Dream Land") == "Dream land.jpg"
    assert artwork_filename("stages", "Battlefield") == "Battlefieldssbm.jpg"
    assert artwork_filename("stages", "Final Destination") == "Final Destination Melee.png"
    assert len(STAGE_FILES) == 6


def test_source_url_is_for_correct_image():
    url = artwork_file_page("characters", "Mr. Game & Watch")
    assert url.startswith("https://www.ssbwiki.com/wiki/File:")
    assert "Mr._Game_%26_Watch_SSBM.jpg" in url
    assert "Dream_land.jpg" in remote_artwork_url("stages", "Dream Land")


def test_absent_assets_gracefully_fall_back():
    assert artwork_src("characters", "No Such Fighter") is None
    assert artwork_src("stages", "No Such Stage") is None
    assert artwork_path("characters", "No Such Fighter") is None
    assert artwork_filename("stages", "Yoshi's Story") is None
