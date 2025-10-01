import pytest
from unittest.mock import MagicMock, patch
import pygame as pg

import render
from config import *


# --- Pygame setup fixture ---
@pytest.fixture(autouse=True, scope="session")
def pygame_display():
    pg.init()
    pg.display.set_mode((1, 1))
    yield
    pg.quit()


# --- Camera Tests ---
def test_camera_set_and_convert():
    cam = render.Camera(800, 600)
    cam.set_position(100, 50)
    assert cam.viewport_size == (800, 600)
    # world to screen
    assert cam.world_to_screen((150, 70)) == (50, 20)
    # rect conversion
    rect = pg.Rect(120, 60, 10, 10)
    screen_rect = cam.rect_world_to_screen(rect)
    assert screen_rect.topleft == (20, 10)
    assert screen_rect.size == (10, 10)


# --- RenderEngine Tests ---
@patch("render.GameState")
def test_render_engine_toggle_debug(mock_gamestate):
    # Mock event manager subscription
    mock_event_manager = MagicMock()
    mock_gamestate.return_value.event_manager = mock_event_manager

    screen = MagicMock()
    cam = render.Camera()
    engine = render.RenderEngine(screen, cam)

    # Check subscription
    mock_event_manager.subscribe.assert_called_with(ACTION.TOGGLE_DEBUG, engine.toggle_debug)

    # Toggle debug manually
    assert not engine._debug_mode
    engine.toggle_debug(None)
    assert engine._debug_mode
    engine.toggle_debug(None)
    assert not engine._debug_mode


@patch("pygame.draw.rect")
@patch("pygame.draw.circle")
def test_draw_scene_calls_draw_functions(mock_circle, mock_rect):
    screen = MagicMock()
    cam = render.Camera()
    engine = render.RenderEngine(screen, cam)

    # Mock character
    char_sprite = MagicMock()
    char_sprite.get_rect.return_value = pg.Rect(10, 20, 30, 40)
    char = MagicMock(position=(10, 20), sprite=char_sprite)

    ground_rect = pg.Rect(0, 0, 100, 50)

    # Normal draw
    engine._debug_mode = False
    engine.draw_scene([char], ground_rect)

    # Screen fill called
    screen.fill.assert_called_with(SKY_COLOR)
    # Ground drawn
    mock_rect.assert_called_with(screen, GROUND_COLOR, ground_rect.move(0, 0))
    # Character drawn
    char_rect = char_sprite.get_rect.return_value
    screen.blit.assert_called_with(char_sprite, char_rect.move(0, 0))


@patch("pygame.draw.rect")
@patch("pygame.draw.circle")
def test_draw_scene_with_debug(mock_circle, mock_rect):
    screen = MagicMock()
    cam = render.Camera()
    engine = render.RenderEngine(screen, cam)

    char_sprite = MagicMock()
    char_sprite.get_rect.return_value = pg.Rect(10, 20, 30, 40)
    char = MagicMock(position=(10, 20), sprite=char_sprite)
    ground_rect = pg.Rect(0, 0, 100, 50)

    engine._debug_mode = True
    engine.draw_scene([char], ground_rect)

    # Ground debug rectangle drawn
    mock_rect.assert_any_call(screen, DEBUG_GREEN_COLOR, ground_rect.move(0, 0), 1)
    # Character debug rectangle
    mock_rect.assert_any_call(screen, DEBUG_RED_COLOR, char_sprite.get_rect(topleft=char.position).move(0, 0), 1)
    # Pivot point drawn
    mock_circle.assert_called_with(screen, DEBUG_BLUE_COLOR, (10, 20), 5)
