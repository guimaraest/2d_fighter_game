"""
decouples camera logic and pivot offset from main
"""
import pygame as pg
from config import *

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
        self.screen = screen
        self.camera = camera

    def draw_ground(self, ground_rect, color=GROUND_COLOR):
        screen_rect = self.camera.rect_world_to_screen(ground_rect)
        pg.draw.rect(self.screen, color, screen_rect)

    def draw_character(self, character):
        # Character exposes world position + sprite
        sprite = character.sprite
        rect = sprite.get_rect(topleft=character.position)  # position is now center
        screen_rect = self.camera.rect_world_to_screen(rect)
        self.screen.blit(sprite, screen_rect)

    def draw_scene(self, characters, ground_rect):
        self.screen.fill(SKY_COLOR)
        self.draw_ground(ground_rect)

        for char in characters:
            self.draw_character(char)
