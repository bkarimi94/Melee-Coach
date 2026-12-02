"""Melee Coach — polished Streamlit interface.

This file changes presentation only. Existing Slippi parsing, OPK, neutral,
opening-damage, feedback, multi-replay and CSV calculations are unchanged.
"""

import html
import os
import tempfile

import pandas as pd
import streamlit as st

from src.batch_analysis import analyze_one_replay, flatten_match_results
from src.ui_assets import artwork_src, number_of_local_images
from src.replay_viewer import extract_viewer_data, get_opening_markers, make_player_html
from src.replay_parser import load_replay
import streamlit.components.v1 as components


DASHBOARD_CSS = """
<style>
:root { --mc-ink:#eaf1ff; --mc-muted:#a3b0c9; --mc-card:#17233e;
        --mc-border:rgba(151,178,225,.16); --mc-blue:#67d6ff; }
.stApp { background:radial-gradient(ellipse at 52% -16%,#1b3159 0%,transparent 47%),
        linear-gradient(140deg,#090f20 0%,#0c1426 57%,#11132b 100%); }
.block-container { max-width:1250px; padding-top:1.5rem; padding-bottom:4rem; }
header[data-testid="stHeader"] { background:transparent; }
[data-testid="stSidebar"] { background:#0b1428; border-right:1px solid var(--mc-border); }
h1,h2,h3 { letter-spacing:-.025em; }
.mc-banner { border:1px solid rgba(105,164,255,.22); border-radius:23px;
   background:linear-gradient(109deg,rgba(24,42,80,.95),rgba(20,24,55,.86)),
              radial-gradient(circle at 83% 18%,rgba(80,189,246,.26),transparent 34%);
   padding:29px 34px 26px; margin-bottom:18px; box-shadow:0 13px 50px rgba(0,0,0,.16); }
.mc-eyebrow { color:#8dd8ff; font-weight:800; letter-spacing:.22em;
   font-size:.69rem; text-transform:uppercase; }
.mc-heading { font-size:clamp(2.1rem,5vw,3.6rem);font-weight:900;color:#f7f9ff;
   margin:5px 0 4px;line-height:1.06;letter-spacing:-.055em; }
.mc-heading em { color:#70ddff;font-style:normal; }
.mc-subheading { color:#b5c4df; margin:11px 0 0; font-size:.98rem; }
.mc-kicker { font-size:.72rem; font-weight:800; letter-spacing:.16em;
   text-transform:uppercase; color:#7bc9f4; margin:17px 0 10px; }
.mc-feature { border:1px solid var(--mc-border); border-radius:20px; background:#131f37;
   margin:3px 0 12px; padding:11px; overflow:hidden; }
.mc-fighter { border:1px solid rgba(170,192,233,.16); border-radius:16px;
   background:#131b2e; overflow:hidden; }
.mc-fighter-top { display:flex;justify-content:space-between;align-items:center;
   padding:10px 14px; color:#a9c9ef; font-size:.66rem;font-weight:800;
   letter-spacing:.09em; }
.mc-fighter-top .mc-tag { color:#edf5ff; }
.mc-fighter-art { min-height:210px; position:relative; display:flex;
   align-items:end;justify-content:center; overflow:hidden; background-position:center;
   background-repeat:no-repeat; background-size:cover,contain,cover; }
.mc-fighter-art .mc-watermark { position:absolute; bottom:-17px; left:0;right:0;
   text-align:center; font-size:clamp(2.4rem,5vw,5.5rem); font-weight:900;
   letter-spacing:-.06em;opacity:.17; color:white; white-space:nowrap;
   overflow:hidden; pointer-events:none; }
.mc-fighter-meta { padding:16px; border-top:1px solid rgba(160,200,255,.11); }
.mc-fighter-meta h3 { margin:0;color:#fff;font-size:1.48rem;line-height:1.1; }
.mc-fighter-meta p { margin:7px 0 0;color:#adbad2;font-size:.84rem;overflow-wrap:anywhere; }
.mc-stage { border:1px solid rgba(170,192,233,.16);border-radius:16px;
   background:#122139; overflow:hidden; height:100%; }
.mc-stage-top {padding:10px 14px;display:flex; justify-content:space-between;
   letter-spacing:.09em;font-size:.66rem;font-weight:800;color:#a9c9ef;}
.mc-stage-art { min-height:210px; position:relative; background-position:center;
    background-size:cover,cover,cover; background-repeat:no-repeat;overflow:hidden; }
.mc-stage-art::after {content:"";position:absolute;left:17%;right:17%;bottom:25%;height:8px;
    border-radius:3px;background:rgba(201,234,255,.45);box-shadow:0 6px 26px rgba(124,201,251,.35);}
.mc-stage-art::before {content:"";position:absolute;top:29%;left:34%;right:34%;height:5px;
    border-radius:3px;background:rgba(201,234,255,.33);}
.mc-stage-label {padding:16px; border-top:1px solid rgba(160,200,255,.11); }
.mc-stage-label h3 { margin:0;color:#fff;font-size:1.15rem;line-height:1.25; }
.mc-stage-label p { margin:7px 0 0;color:#adbad2;font-size:.77rem; }
.mc-versus { display:inline-block;background:linear-gradient(130deg,#8fe8ff,#9d97fa);
    color:#081428; padding:3px 10px;border-radius:8px; font-weight:900;
    font-size:.76rem;letter-spacing:.09em; }
.mc-section {font-size:1.5rem;letter-spacing:-.035em;font-weight:850;
   color:#f1f5ff;margin:22px 0 6px;}
.mc-note {color:#99afd0;font-size:.83rem;margin:0 0 13px;}
.mc-soft {border:1px solid var(--mc-border); border-radius:15px; padding:14px 18px;
    background:rgba(21,33,58,.83); color:#b6c5dc;}
div[data-testid="stMetric"] {border:1px solid rgba(150,186,238,.20); background:#16243e;
    border-radius:15px; padding:13px 16px; box-shadow:0 9px 25px rgba(0,0,0,.1);}
[data-testid="stMetricLabel"] {color:#afbed6;}
[data-testid="stMetricValue"] {color:#f2faff;}
[data-testid="stFileUploader"] { border:1px dashed rgba(101,210,255,.32);
    border-radius:18px; padding:9px; background:rgba(20,36,63,.76); }
[data-testid="stDataFrame"] {border:1px solid var(--mc-border);border-radius:12px;overflow:hidden;}
[data-testid="stExpander"] {border:1px solid var(--mc-border);
    border-radius:12px;background:#101c34;}
.mc-footer {margin-top:28px; color:#8ea2c4;font-size:.76rem;
    border-top:1px solid var(--mc-border);padding-top:16px; }
.mc-sidebar-brand {font-size:1.5rem;font-weight:900;letter-spacing:-.045em;
    color:#f4f7ff;margin-bottom:9px;}
.mc-sidebar-brand span{color:#73d9ff;}
.mc-line {height:1px;background:rgba(150,179,220,.18);margin:15px 0;}
@media(max-width:850px){.mc-banner{padding:22px}.mc-fighter-art,.mc-stage-art{min-height:150px}}
</style>
"""


@st.cache_data(show_spinner=False)
def analyze_uploaded_file(file_bytes, original_name):
    """Analyze one upload; preserve the existing tested replay pipeline."""
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".slp", delete=False) as temp_file:
            temp_file.write(file_bytes)
            temp_path = temp_file.name
        result = analyze_one_replay(temp_path)
        result["filename"] = original_name
        return result
    finally:
        if temp_path is not None and os.path.exists(temp_path):
            os.remove(temp_path)


@st.cache_data(show_spinner=False)
def viewer_from_uploaded_bytes(file_bytes):
    """Read frames for the selected replay, caching the resulting plain data."""
    temp_path = None
    try:
        with tempfile.NamedTemporaryFile(suffix=".slp", delete=False) as temp_file:
            temp_file.write(file_bytes)
            temp_path = temp_file.name
        game = load_replay(temp_path, skip_frames=False)
        return extract_viewer_data(game)
    finally:
        if temp_path is not None and os.path.exists(temp_path):
            os.remove(temp_path)


def _escape(value):
    """Escape player-provided names before inserting them into HTML cards."""
    return html.escape(str(value or "Unknown"), quote=True)


def _visual_background(kind, name, tint):
    """Build a visual with a colored fallback if image downloads fail."""
    src = artwork_src(kind, name)
    gradient = (
        "linear-gradient(0deg,rgba(12,18,37,.77),rgba(12,18,37,.05) 57%),"
    )
    tint_gradient = f"radial-gradient(ellipse at center,{tint},#111b32)"
    if src:
        safe_src = _escape(src)
        return f"background-image:{gradient}url(&quot;{safe_src}&quot;),{tint_gradient};"
    return f"background-image:{gradient}{tint_gradient};"


def fighter_card(player, number):
    """Render one character portrait and player name (presentation only)."""
    character = _escape(player["character"])
    name = _escape(player["name"])
    number = int(number)
    tint = "#204f66" if number == 1 else "#54406b"
    return f"""
<div class="mc-fighter">
  <div class="mc-fighter-top"><span>PLAYER 0{number}</span><span class="mc-tag">{character.upper()}</span></div>
  <div class="mc-fighter-art" style="{_visual_background('characters', player['character'], tint)}">
    <span class="mc-watermark">{character.upper()}</span>
  </div>
  <div class="mc-fighter-meta"><h3>{character}</h3><p>{name}</p></div>
</div>"""


def stage_card(stage_name):
    """Render an optional actual stage screenshot, with a safe fallback."""
    stage = _escape(stage_name)
    style = _visual_background("stages", stage_name, "#244a64")
    return f"""
<div class="mc-stage">
  <div class="mc-stage-top"><span>STAGE PREVIEW</span><span class="mc-versus">VS</span></div>
  <div class="mc-stage-art" style="{style}"></div>
  <div class="mc-stage-label"><h3>{stage}</h3><p>Super Smash Bros. Melee</p></div>
</div>"""


def show_player(player):
    """Display existing metrics and advice, with clearer visual hierarchy."""
    st.markdown(f"**{_escape(player['name'])} · {_escape(player['character'])}**")
    opk = player["opk"]
    neutral = player["neutral"]
    damage = player["damage"]
    ratio = neutral["neutral_win_ratio"]
    opk_text = "N/A" if opk["opk"] is None else f"{opk['opk']:.2f}"
    neutral_text = "N/A" if ratio is None else f"{ratio * 100:.1f}%"
    damage_value = damage["average_damage"]
    damage_text = "N/A" if damage_value is None else f"{damage_value:.1f}%"

    col1, col2, col3 = st.columns(3)
    col1.metric("Openings / Kill", opk_text)
    col2.metric("Neutral Win Rate", neutral_text)
    col3.metric("Est. Damage / Opening", damage_text)
    st.caption(
        f"{opk['openings']} openings  ·  {opk['kills']} kills  ·  "
        f"{neutral['neutral_wins']} neutral wins  ·  "
        f"{neutral['neutral_losses']} neutral losses"
    )
    with st.container(border=True):
        st.markdown("**Coaching observations**")
        for note in player["feedback"]:
            st.write(f"• {note}")


def main():
    st.set_page_config(page_title="Melee Coach | Replay Analytics", page_icon="🎮", layout="wide")
    st.markdown(DASHBOARD_CSS, unsafe_allow_html=True)

    with st.sidebar:
        st.markdown('<div class="mc-sidebar-brand">MELEE<span>COACH</span></div>', unsafe_allow_html=True)
        st.caption("Replay analytics · match insights")
        st.markdown('<div class="mc-line"></div>', unsafe_allow_html=True)
        st.markdown("**Dashboard**")
        st.caption("1. Upload replays\n\n2. Inspect a match\n\n3. Compare statistics\n\n4. Download CSV")
        st.markdown('<div class="mc-line"></div>', unsafe_allow_html=True)
        st.caption("Supports two-player singles. Opening damage is estimated; neutral classifications still require broad replay validation.")
        portraits, stages = number_of_local_images()
        st.caption(f"Artwork stored locally: {portraits}/26 portraits · {stages}/5 stage images")
        st.caption("Optional artwork setup: `python scripts/download_artwork.py`")

    st.markdown("""
<div class="mc-banner">
  <div class="mc-eyebrow">Super Smash Bros. Melee · Replay intelligence</div>
  <div class="mc-heading">MELEE <em>COACH</em></div>
  <div class="mc-subheading">Turn your Slippi replays into matchup insights, measurable progress, and focused practice.</div>
</div>""", unsafe_allow_html=True)

    uploaded_files = st.file_uploader(
        "Upload Slippi replay files", type=["slp"], accept_multiple_files=True,
        help="Select one or more .slp files from completed two-player matches.",
    )
    if not uploaded_files:
        st.markdown('<div class="mc-soft">🎮 Upload a .slp replay above to reveal the matchup, character portraits, stage preview, statistics and coaching notes.</div>', unsafe_allow_html=True)
        return

    matches = []
    successful_uploads = []
    with st.spinner("Reading and analyzing replays..."):
        for uploaded in uploaded_files:
            try:
                matches.append(analyze_uploaded_file(uploaded.getvalue(), uploaded.name))
                successful_uploads.append(uploaded)
            except Exception as error:
                st.error(f"Could not analyze {uploaded.name}: {error}")
    if not matches:
        st.warning("None of the uploaded replays could be analyzed.")
        return

    st.success(f"Analyzed {len(matches)} replay(s) successfully.")
    rows = flatten_match_results(matches)
    data = pd.DataFrame(rows)

    st.markdown('<div class="mc-section">Featured matchup</div>', unsafe_allow_html=True)
    chosen = st.selectbox(
        "Select a match", options=list(range(len(matches))),
        format_func=lambda i: f"Game {i+1} · {matches[i]['filename']}",
    )
    selected = matches[chosen]
    summary = selected["summary"]
    players = selected["players"]
    left, middle, right = st.columns([1, 1.12, 1], gap="medium")
    with left:
        st.markdown(fighter_card(players[0], 1), unsafe_allow_html=True)
    with middle:
        st.markdown(stage_card(summary["stage"]), unsafe_allow_html=True)
    with right:
        st.markdown(fighter_card(players[1], 2), unsafe_allow_html=True)

    st.caption(
        f"Starting stocks: {summary['starting_stocks']}  ·  "
        f"Game timer: {summary['timer_seconds']} seconds  ·  "
        f"File: {selected['filename']}"
    )

    st.markdown('<div class="mc-section">Interactive replay viewer</div>', unsafe_allow_html=True)
    st.caption("Optional 2D visualization of recorded positions—not full Melee video or emulation.")
    if st.toggle("Load the selected match in the 2D replay viewer", key=f"viewer_{chosen}"):
        with st.spinner("Preparing finalized replay frames..."):
            try:
                viewer_data = viewer_from_uploaded_bytes(successful_uploads[chosen].getvalue())
                viewer_data["openings"] = get_opening_markers(selected)
                components.html(make_player_html(viewer_data), height=780, scrolling=True)
            except Exception as error:
                st.error(f"Replay Viewer could not load this match: {error}")

    st.markdown('<div class="mc-section">Match performance</div>', unsafe_allow_html=True)
    for index, player in enumerate(players):
        with st.expander(f"Player {index+1} · {player['name']} ({player['character']})", expanded=True):
            show_player(player)

    st.markdown('<div class="mc-section">Session overview</div>', unsafe_allow_html=True)
    overview1, overview2, overview3 = st.columns(3)
    overview1.metric("Replays analyzed", len(matches))
    overview2.metric("Player records", len(data))
    overview3.metric("Different stages", len(set(data["Stage"].dropna())))

    st.markdown('<div class="mc-section">All replay statistics</div>', unsafe_allow_html=True)
    st.caption("One row per player in each uploaded replay. You can scroll horizontally for more columns.")
    st.dataframe(data, use_container_width=True, hide_index=True)
    st.download_button(
        "⬇ Download CSV report",
        data=data.to_csv(index=False).encode("utf-8"),
        file_name="melee_coach_statistics.csv", mime="text/csv",
    )

    if len(matches) > 1:
        st.markdown('<div class="mc-section">Performance trends</div>', unsafe_allow_html=True)
        player_names = sorted(data["Player"].dropna().unique().tolist())
        selected_player = st.selectbox("Player to compare", player_names)
        player_rows = data[data["Player"] == selected_player].copy()
        if len(player_rows) > 1:
            player_rows["Replay Number"] = range(1, len(player_rows) + 1)
            st.caption("Graphs follow upload order. Replays are not automatically sorted by date.")
            graph_left, graph_right = st.columns(2)
            with graph_left:
                st.markdown("**Neutral Win Rate (%)**")
                st.line_chart(player_rows.set_index("Replay Number")[["Neutral Win Rate (%)"]])
            with graph_right:
                st.markdown("**Openings per Kill**")
                st.line_chart(player_rows.set_index("Replay Number")[["OPK"]])
        else:
            st.info("To see a trend, upload multiple replays featuring the same player name.")

    st.markdown("""
<div class="mc-footer">
  Melee Coach · Educational analytics project · CPSC 362<br>
  Character art and stage screenshots, when available, are linked from SmashWiki.
  Game imagery belongs to its respective copyright holders; review usage rights before public distribution.
</div>""", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
