"""Read replay positions for a lightweight browser-based 2D viewer.

This module deliberately does not alter the existing game-analysis pipeline.
The viewer is schematic (not an emulator or frame-perfect game renderer).
"""

from __future__ import annotations

import json
import math
from pathlib import Path

from src.analysis.openings import arrow_value, get_final_frame_indices
from src.match_summary import create_match_summary


# An eight-minute Melee match has about 28,800 active frames at 60 FPS.
# The cap protects the browser from unusually large or malformed replays.
MAX_VIEWER_FRAMES = 40000


def _finite_float(value):
    """Convert a PyArrow number to a finite float; otherwise return None."""
    if value is None or isinstance(value, bool):
        return None
    try:
        number = float(value)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(number):
        return None
    return round(number, 2)


def _integer(value):
    """Convert a frame number, stocks, or facing direction to an integer."""
    if value is None:
        return None
    try:
        return int(value)
    except (TypeError, ValueError, OverflowError):
        return None


def _sample_player(post, index):
    """Read one player's post-frame position and HUD state."""
    position = post.position
    x = _finite_float(arrow_value(position.x, index))
    y = _finite_float(arrow_value(position.y, index))
    direction_column = getattr(post, "direction", None)
    facing = (_integer(arrow_value(direction_column, index))
              if direction_column is not None else None)
    return {
        "x": x,
        "y": y,
        "percent": _finite_float(arrow_value(post.percent, index)),
        "stocks": _integer(arrow_value(post.stocks, index)),
        "facing": facing,
    }


def extract_viewer_data(game):
    """Create finalized, chronological frame samples from a parsed replay.

    An .slp file can hold overwritten rollback frame revisions. Reusing the
    exact same helper as the statistics module prevents rendering old versions.
    Negative pre-game frames are excluded so playback begins at frame zero.
    """
    if len(game.start.players) != 2:
        raise ValueError("Replay Viewer supports two-player singles only.")

    summary = create_match_summary(game)
    frame_ids = game.frames.id
    indices = get_final_frame_indices(frame_ids)
    active_indices = []
    for index in indices:
        frame_id = _integer(arrow_value(frame_ids, index))
        if frame_id is not None and frame_id >= 0:
            active_indices.append((frame_id, index))

    if not active_indices:
        raise ValueError("The replay does not contain any usable gameplay frames.")

    clipped = len(active_indices) > MAX_VIEWER_FRAMES
    if clipped:
        active_indices = active_indices[:MAX_VIEWER_FRAMES]

    posts = [
        game.frames.ports[player.port.value].leader.post
        for player in game.start.players
    ]
    samples = []
    for frame_id, index in active_indices:
        samples.append({
            "frame": frame_id,
            "players": [_sample_player(post, index) for post in posts],
        })

    return {
        "fps": 60,
        "stage": summary["stage"],
        "players": [
            {"name": summary["player_1_name"] or "Player 1",
             "character": summary["player_1_character"]},
            {"name": summary["player_2_name"] or "Player 2",
             "character": summary["player_2_character"]},
        ],
        "frames": samples,
        "truncated": clipped,
        "openings": [],
    }


def read_viewer_data(path):
    """Load one .slp replay and extract its schematic replay data."""
    from src.replay_parser import load_replay
    return extract_viewer_data(load_replay(Path(path), skip_frames=False))


def get_opening_markers(match):
    """Convert existing OPK opening details to clickable timeline markers."""
    markers = []
    for player_index, player in enumerate(match["players"]):
        for opening in player["opk"].get("opening_details", []):
            frame = _integer(opening.start_frame)
            if frame is not None:
                markers.append({
                    "frame": frame,
                    "player": player_index,
                    "kill": bool(opening.did_kill),
                })
    return sorted(markers, key=lambda marker: marker["frame"])


def make_player_html(viewer_data):
    """Create a self-contained HTML player with no remote JavaScript.

    All replay values are JSON data. Unsafe HTML characters in the JSON are
    escaped so uploaded player names cannot inject markup or scripts.
    """
    template = Path(__file__).with_name("replay_player.html").read_text(encoding="utf-8")
    payload = json.dumps(viewer_data, ensure_ascii=False, allow_nan=False, separators=(",", ":"))
    payload = (payload.replace("<", "\\u003c")
                      .replace(">", "\\u003e")
                      .replace("&", "\\u0026")
                      .replace("\u2028", "\\u2028")
                      .replace("\u2029", "\\u2029"))
    return template.replace("/*__MELEE_REPLAY_DATA__*/", payload)
