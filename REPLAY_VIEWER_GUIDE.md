# Optional 2D Replay Viewer — Melee Coach (December 2026)

## What this adds

- A **Load the selected match in the 2D replay viewer** switch under the featured matchup.
- Two moving colored markers at positions extracted from Slippi post-frame data.
- Dynamic player name, character name, damage percent, stocks, and stage label.
- Playback controls: play/pause, restart, frame stepping, seek slider, 0.5×/1×/2× speed.
- Buttons to jump to opening frames previously detected by Melee Coach's OPK analysis.
- Reuses Melee Coach's rollback-frame filter so only the final recorded version of each frame is visualized.

## What this does not add

This is **not** a video player, authentic Melee gameplay, the Dolphin emulator, or Slippi Lab. The stage diagram is intentionally schematic and approximate. Character models/animations, hitboxes, game effects, sounds, and collisions are **not rendered**. The timing is approximate, at 60 samples per second; it may differ from exact game playback. Two-player singles only.

It does not change any existing OPK, Neutral Win, opening damage, feedback, or CSV functions.

## Installation

Copy these four files into the existing GitHub-connected Melee Coach folder, preserving the paths:

- `app.py` (full updated Streamlit interface)
- `src/replay_viewer.py` (new replay-frame extractor)
- `src/replay_player.html` (new self-contained HTML/JavaScript player)
- `tests/test_replay_viewer.py` (six additional unit tests)

This guide is included as `REPLAY_VIEWER_GUIDE.md`. Existing packages in `requirements.txt` are sufficient; no additional dependencies or copyrighted images are required. This patch is based on the visual-dashboard version previously delivered for this project; back up your `app.py` before applying if you modified it independently.

## Run the project

Python 3.12 recommended. From the project folder with the virtual environment active:

```bash
python -m pytest -v -ra
python -m streamlit run app.py
```

Upload a real `.slp` file, select its matchup, and enable the replay viewer switch. Use the embedded controls to navigate. If the interface has trouble loading the actual Slippi data, verify the post-frame position fields with `peppi-py` and compare its structure with the code; the unit tests use synthetic frame arrays.

## Known limitations

- Single camera/coordinate scale with approximate stage platforms; not exact stage geometry.
- Ice Climbers' partner is not shown separately.
- Some very old or incomplete Slippi files might lack expected fields.
- Playback data is loaded when the viewer switch is enabled, and cached for that file. Very long matches could use more memory.
- Opening markers reflect the existing opening detector; they inherit its accuracy limitations.
- The optional Streamlit embedding uses `streamlit.components.v1.html`. In Streamlit 1.56+ that API is deprecated and may require migration to `st.iframe` or a dedicated component later.
