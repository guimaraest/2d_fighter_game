"""
decouples camera logic and pivot offset from main
"""
import pygame as pg
from config import *
from state import GameState

class Camera:
    def __init__(self, vw=SCREEN_WIDTH, vh=SCREEN_HEIGHT):
        self._vw, self._vh = vw, vh
        self._world_pos = pg.Vector2(0, 0)

    def set_position(self, x, y):
        self._world_pos.update(x, y)

    def world_to_screen(self, world_point: tuple):
        return (
            world_point[0] - self._world_pos.x,
            world_point[1] - self._world_pos.y
        )

    def rect_world_to_screen(self, world_rect: pg.Rect):
        return world_rect.move(-self._world_pos.x, -self._world_pos.y)

    @property
    def viewport_size(self):
        return (self._vw, self._vh)

class RenderEngine:
    def __init__(self, screen, camera):
        self._screen = screen
        self._camera = camera
        self._debug_mode = False
        GameState().event_manager.subscribe(ACTION.TOGGLE_DEBUG, self.toggle_debug)

    def toggle_debug(self, action):
        self._debug_mode = not self._debug_mode

    def _draw_ground(self, ground_rect, color=GROUND_COLOR):
        screen_rect = self._camera.rect_world_to_screen(ground_rect)
        pg.draw.rect(self._screen, color, screen_rect)

    def _draw_character(self, character):
        # Character exposes world position + sprite
        sprite = character.sprite
        rect = sprite.get_rect(topleft=character.blit_position)  # position is now center
        screen_rect = self._camera.rect_world_to_screen(rect)
        self._screen.blit(sprite, screen_rect)

    def _draw_debug_info(self, characters, ground_rect):
        """Draws all debug information."""

        for char in characters:
            screen_blit_pos = self._camera.world_to_screen(char.blit_position)
            rect = char.sprite.get_rect(topleft=screen_blit_pos)
            screen_rect = self._camera.rect_world_to_screen(rect)
            pg.draw.rect(self._screen, DEBUG.RENDER_RECT_COLOR, screen_rect, 1)

            screen_pos = self._camera.world_to_screen(char.position)
            pg.draw.circle(self._screen, DEBUG.POS_COLOR, screen_pos, 3)

            pg.draw.circle(self._screen, DEBUG.BLIT_POS_COLOR, screen_blit_pos, 3)
            
    def draw_scene(self, characters, ground_rect):
        self._screen.fill(SKY_COLOR)
        self._draw_ground(ground_rect)

        for char in characters:
            self._draw_character(char)

        if self._debug_mode:
            self._draw_debug_info(characters, ground_rect)
