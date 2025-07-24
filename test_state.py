import pytest
from unittest.mock import patch, MagicMock
import pygame as pg

from state import GameState


# --- Key Criteria and Responsibilities for GameState ---
# 1. Singleton: Only one instance exists.
# 2. Initializes core attributes: running, current_scene, selected_character_p1/p2, screen, event_manager, volume.
# 3. event_manager is an EventManager instance.
# 4. screen can be set to a pygame.Surface.
# 5. Attributes persist across multiple instantiations.

def test_gamestate_singleton():
    gs1 = GameState()
    gs2 = GameState()
    assert gs1 is gs2


def test_gamestate_initial_attributes():
    # Reset singleton to ensure __init__ runs and EventManager is called
    GameState._instance = None
    with patch("state.EventManager") as mock_em:
        gs = GameState()
        assert hasattr(gs, "running")
        assert hasattr(gs, "current_scene")
        assert hasattr(gs, "selected_character_p1")
        assert hasattr(gs, "selected_character_p2")
        assert hasattr(gs, "screen")
        assert hasattr(gs, "event_manager")
        assert hasattr(gs, "volume")
        mock_em.assert_called_once()


def test_gamestate_event_manager_instance():
    from input import EventManager
    # Reset singleton to avoid MagicMock from previous patch
    GameState._instance = None
    gs = GameState()
    assert isinstance(gs.event_manager, EventManager)


def test_gamestate_screen_can_be_surface():
    gs = GameState()
    surf = pg.Surface((100, 100))
    gs.screen = surf
    assert gs.screen is surf


def test_gamestate_attributes_persist():
    gs1 = GameState()
    gs1.running = False
    gs2 = GameState()
    assert gs2.running is False
