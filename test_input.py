import pytest
from unittest.mock import patch, mock_open, MagicMock
import pygame as pg

from input import EventManager
from config import ACTION


@pytest.fixture
def keymap_json(tmp_path):
    # Minimal valid keymap
    data = {
        "key_map": {
            "PLAYER1.JUMP": "K_w",
            "PLAYER1.ATTACK_MAIN": "K_j"
        },
        "held_key_map": {
            "PLAYER1.MOVE_RIGHT": "K_d",
            "PLAYER1.MOVE_LEFT": "K_a"
        }
    }
    path = tmp_path / "keymap.json"
    import json
    with open(path, "w") as f:
        json.dump(data, f)
    return str(path)


@pytest.fixture
def event_manager(keymap_json):
    with patch("input.EventManager.load_mappings_from_json") as mock_load:
        em = EventManager()
        # Manually set mappings for tests
        em._key_map = {
            pg.K_w: ACTION.PLAYER1.JUMP,
            pg.K_j: ACTION.PLAYER1.ATTACK_MAIN
        }
        em._held_key_map = {
            pg.K_d: ACTION.PLAYER1.MOVE_RIGHT,
            pg.K_a: ACTION.PLAYER1.MOVE_LEFT
        }
        yield em


def test_load_mappings_from_json_reads_file(tmp_path):
    # Test that mappings are loaded and parsed
    data = {
        "key_map": {"PLAYER1.JUMP": "K_w"},
        "held_key_map": {"PLAYER1.MOVE_RIGHT": "K_d"}
    }
    path = tmp_path / "keymap.json"
    import json
    with open(path, "w") as f:
        json.dump(data, f)
    with patch("input.pg") as mock_pg:
        mock_pg.K_w = 119
        mock_pg.K_d = 100
        em = EventManager()
        em.load_mappings_from_json(str(path))
        assert 119 in em._key_map
        assert 100 in em._held_key_map


def test_subscribe_and_handle_event(event_manager):
    called = []

    def cb(action):
        called.append(action)

    event_manager.subscribe(ACTION.PLAYER1.JUMP, cb)
    event = MagicMock()
    event.type = pg.KEYDOWN
    event.key = pg.K_w
    event_manager.handle_event(event)
    assert called and called[0] == ACTION.PLAYER1.JUMP


def test_unsubscribe_removes_callback(event_manager):
    called = []

    def cb(action):
        called.append(action)

    event_manager.subscribe(ACTION.PLAYER1.JUMP, cb)
    event_manager.unsubscribe(ACTION.PLAYER1.JUMP, cb)
    event = MagicMock()
    event.type = pg.KEYDOWN
    event.key = pg.K_w
    event_manager.handle_event(event)
    assert not called


def test_unsubscribe_all_callbacks(event_manager):
    cb1 = lambda a: None
    cb2 = lambda a: None
    event_manager.subscribe(ACTION.PLAYER1.JUMP, cb1)
    event_manager.subscribe(ACTION.PLAYER1.JUMP, cb2)
    event_manager.unsubscribe(ACTION.PLAYER1.JUMP)
    assert ACTION.PLAYER1.JUMP not in event_manager.listeners


def test_get_active_actions(event_manager):
    # Patch pg.key.get_pressed to simulate held keys
    with patch("input.pg.key.get_pressed") as mock_get_pressed:
        # Simulate K_d is pressed
        pressed = [0] * 512
        pressed[pg.K_d] = 1
        mock_get_pressed.return_value = pressed
        actions = event_manager.get_held_actions()
        assert ACTION.PLAYER1.MOVE_RIGHT in actions


def test_handle_event_calls_correct_callback(event_manager):
    called = []

    def cb(action):
        called.append(action)

    event_manager.subscribe(ACTION.PLAYER1.ATTACK_MAIN, cb)
    event = MagicMock()
    event.type = pg.KEYDOWN
    event.key = pg.K_j
    event_manager.handle_event(event)
    assert called and called[0] == ACTION.PLAYER1.ATTACK_MAIN


def test_handle_event_with_unknown_key(event_manager):
    # Should not call any callback for unmapped key
    called = []

    def cb(action):
        called.append(action)

    event_manager.subscribe(ACTION.PLAYER1.JUMP, cb)
    event = MagicMock()
    event.type = pg.KEYDOWN
    event.key = 9999  # unmapped key
    event_manager.handle_event(event)
    assert not called


def test_map_event_to_action_returns_none_for_unknown(event_manager):
    event = MagicMock()
    event.type = 9999  # unknown event type
    assert event_manager._map_event_to_action(event) is None


def test_map_key_event_returns_empty_for_keyup(event_manager):
    event = MagicMock()
    event.type = pg.KEYUP
    event.key = pg.K_w
    assert event_manager._map_key_event(event) == ACTION.EMPTY
