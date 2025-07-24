import pytest
from unittest.mock import MagicMock, patch
import pygame as pg

import main


# --- Scene Abstract Base ---

def test_scene_methods_raise():
    scene = main.Scene()
    with pytest.raises(NotImplementedError):
        scene.handle_event(None)
    with pytest.raises(NotImplementedError):
        scene.update(0)
    with pytest.raises(NotImplementedError):
        scene.draw(None)


# --- StartingMenuScene ---

@pytest.fixture(autouse=True, scope="session")
def pygame_display():
    pg.init()
    pg.display.set_mode((1, 1))
    yield
    pg.quit()


@patch("main.GameState")
@patch("main.pygame_gui.UIManager")
@patch("main.pygame_gui.elements.UILabel")
@patch("main.pygame_gui.elements.UIButton")
def test_starting_menu_scene_init(mock_button, mock_label, mock_ui_manager, mock_gamestate):
    mock_screen = MagicMock()
    mock_screen.width = 800
    mock_screen.height = 600
    mock_gamestate.return_value.screen = mock_screen
    scene = main.StartingMenuScene()
    assert hasattr(scene, "ui_manager")
    assert hasattr(scene, "title_label")
    assert hasattr(scene, "start_button")


@patch("main.GameState")
@patch("main.pygame_gui.UIManager")
@patch("main.pygame_gui.elements.UILabel")
@patch("main.pygame_gui.elements.UIButton")
def test_starting_menu_scene_handle_event_triggers_scene_change(mock_button, mock_label, mock_ui_manager,
                                                                mock_gamestate):
    mock_screen = MagicMock()
    mock_screen.width = 800
    mock_screen.height = 600
    mock_gamestate.return_value.screen = mock_screen
    scene = main.StartingMenuScene()
    scene.start_button = "button"
    event = MagicMock()
    event.type = main.pygame_gui.UI_BUTTON_PRESSED
    event.ui_element = "button"
    with patch("pygame.event.post") as mock_post:
        scene.handle_event(event)
        assert mock_post.called
        posted_event = mock_post.call_args[0][0]
        assert posted_event.type == main.CHANGE_SCENE
        assert posted_event.scene == "GameFightScene"


@patch("main.GameState")
@patch("main.pygame_gui.UIManager")
@patch("main.pygame_gui.elements.UILabel")
@patch("main.pygame_gui.elements.UIButton")
def test_starting_menu_scene_update_and_draw(mock_button, mock_label, mock_ui_manager, mock_gamestate):
    mock_screen = MagicMock()
    mock_screen.width = 800
    mock_screen.height = 600
    mock_gamestate.return_value.screen = mock_screen
    scene = main.StartingMenuScene()
    scene.ui_manager = MagicMock()
    scene.update(0.1)
    scene.ui_manager.update.assert_called_with(0.1)
    screen = MagicMock()
    scene.draw(screen)
    scene.ui_manager.draw_ui.assert_called_with(screen)


# --- Camera Singleton ---

def test_camera_singleton():
    cam1 = main.Camera(800, 600)
    cam2 = main.Camera(1024, 768)
    assert cam1 is cam2
    assert cam1.vw == 800
    assert cam2.vw == 800  # Singleton keeps first init values


def test_camera_move_and_set_position():
    cam = main.Camera(800, 600)
    cam.set_position(10, 20)
    assert (cam.x, cam.y) == (10, 20)
    cam.move(5, -5)
    assert (cam.x, cam.y) == (15, 15)


def test_camera_apply_and_world_to_screen():
    cam = main.Camera(800, 600)
    cam.set_position(100, 50)
    rect = pg.Rect(120, 70, 10, 10)
    screen_rect = cam.apply(rect)
    assert screen_rect.topleft == (20, 20)
    assert cam.world_to_screen((120, 70)) == (20, 20)


# --- GameFightScene ---

@patch("main.Character")
@patch("main.GameState")
def test_game_fight_scene_init_and_subscriptions(mock_gamestate, mock_character):
    mock_state = MagicMock()
    mock_state.screen.width = 800
    mock_state.screen.height = 600
    mock_state.screen = MagicMock()
    mock_state.event_manager = MagicMock()
    mock_gamestate.return_value = mock_state
    mock_character.return_value = MagicMock()
    scene = main.GameFightScene()
    assert hasattr(scene, "characters")
    assert hasattr(scene, "ground_rect")
    # Subscriptions should be called for each character
    assert mock_state.event_manager.subscribe.call_count >= 12


@patch("main.GameState")
def test_game_fight_scene_handle_event_delegates(mock_gamestate):
    mock_state = MagicMock()
    mock_state.screen.width = 800
    mock_state.screen.height = 600
    mock_state.screen = MagicMock()
    mock_state.event_manager = MagicMock()
    mock_gamestate.return_value = mock_state
    scene = main.GameFightScene()
    event = MagicMock()
    scene.handle_event(event)
    mock_state.event_manager.handle_event.assert_called_with(event)
