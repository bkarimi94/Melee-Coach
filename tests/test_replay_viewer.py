"""Tests for the optional two-player visualization; no actual replay required."""

from types import SimpleNamespace

from src.replay_viewer import (
    _finite_float,
    extract_viewer_data,
    get_opening_markers,
    make_player_html,
)


class Column(list):
    """Minimal Arrow-like test array."""


def player(name, character, port):
    return SimpleNamespace(
        port=SimpleNamespace(value=port),
        netplay=SimpleNamespace(name=name),
        character=character,
        stocks=4,
    )


def post(x, y, percent, stocks, direction):
    return SimpleNamespace(
        position=SimpleNamespace(x=Column(x), y=Column(y)),
        percent=Column(percent),
        stocks=Column(stocks),
        direction=Column(direction),
    )


def fake_game():
    # Duplicate frame 11: its second occurrence is the corrected version.
    f0 = post([-20, -19, -16, -15], [0, 0, 1, 1], [0, 5, 0, 0], [4]*4, [1]*4)
    f1 = post([20, 19, 17, 15], [0, 0, 1, 0], [0, 0, 0, 8], [4]*4, [-1]*4)
    # create_match_summary expects integer ID values in character + stage.
    start = SimpleNamespace(players=[player('Falco Player', 20, 0), player('Fox Player', 2, 1)], stage=28, timer=480)
    frames = SimpleNamespace(id=Column([10, 11, 11, 12]), ports={
        0: SimpleNamespace(leader=SimpleNamespace(post=f0)),
        1: SimpleNamespace(leader=SimpleNamespace(post=f1)),
    })
    return SimpleNamespace(start=start, frames=frames)


def test_rollbacks_use_last_occurrence_of_duplicate_frame():
    data = extract_viewer_data(fake_game())
    assert [sample['frame'] for sample in data['frames']] == [10, 11, 12]
    assert data['frames'][1]['players'][0]['percent'] == 0
    assert data['frames'][1]['players'][0]['x'] == -16
    assert data['frames'][2]['players'][1]['percent'] == 8


def test_viewer_metadata_and_player_positions():
    data = extract_viewer_data(fake_game())
    assert len(data['players']) == 2
    assert data['frames'][0]['players'][1]['x'] == 20
    assert data['truncated'] is False


def test_no_frame_data_fails_clearly():
    game = fake_game()
    game.frames.id = Column([-2, -1, -1, -1])
    try:
        extract_viewer_data(game)
    except ValueError as error:
        assert 'usable gameplay frames' in str(error)
    else:
        raise AssertionError('Expected missing frame data error')


def test_nan_or_infinite_position_is_hidden_safely():
    assert _finite_float(float('nan')) is None
    assert _finite_float(float('inf')) is None
    assert _finite_float(12.1234) == 12.12


def test_opening_markers_are_sorted():
    def opening(frame, kill):
        return SimpleNamespace(start_frame=frame, did_kill=kill)
    match = {'players': [
        {'opk': {'opening_details': [opening(100, True), opening(40, False)]}},
        {'opk': {'opening_details': [opening(80, False)]}},
    ]}
    assert get_opening_markers(match) == [
        {'frame': 40, 'player': 0, 'kill': False},
        {'frame': 80, 'player': 1, 'kill': False},
        {'frame': 100, 'player': 0, 'kill': True},
    ]


def test_html_escapes_untrusted_player_names():
    data = extract_viewer_data(fake_game())
    data['players'][0]['name'] = '</script><script>alert(1)</script>'
    html = make_player_html(data)
    assert '</script><script>alert(1)</script>' not in html
    assert '\\u003c/script\\u003e' in html
    assert 'requestAnimationFrame' in html
    assert 'const DATA = {' in html
