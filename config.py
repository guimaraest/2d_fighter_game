import pygame as pg
import pygame_gui
import numpy as np
from enum import Enum, auto

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)

CHANGE_SCENE = pg.event.custom_type()

GROUND_COLOR = (80, 150, 80)
SKY_COLOR = (135, 206, 235)
WHITE = (255, 255, 255)

SPRITESHEET = 'assets/base_character_spritesheet.png'
METADATA = 'assets/base_character_metadata.json'
FPS = 12
SCALE = 8

GRAVITY = 1200
FRICTION = 0.8
JUMP_STRENGTH = 500
WALK_SPEED = 120

class ACTION(Enum):
    EMPTY = auto()
    TOGGLE_DEBUG = auto()

class PLAYER1(Enum):
    JUMP = auto()
    FACE_RIGHT = auto()
    FACE_LEFT = auto()
    ATTACK_MAIN = auto()
    ATTACK_SECONDARY = auto()
    SHIELD = auto()
    MOVE_RIGHT = auto()
    MOVE_LEFT = auto()

class PLAYER2(Enum):
    JUMP = auto()
    FACE_RIGHT = auto()
    FACE_LEFT = auto()
    ATTACK_MAIN = auto()
    ATTACK_SECONDARY = auto()
    SHIELD = auto()
    MOVE_RIGHT = auto()
    MOVE_LEFT = auto()

ACTION.PLAYER1 = PLAYER1
ACTION.PLAYER2 = PLAYER2

class DEBUG:
    POS_COLOR = (30, 144, 255)  # Dodger Blue
    BLIT_POS_COLOR = (255, 140, 0)  # Dark Orange
    HURTBOX_COLOR = (50, 205, 50)  # Lime Green
    HITBOX_COLOR = (220, 20, 60)  # Crimson
    RENDER_RECT_COLOR = (238, 130, 238)  # Violet
    TEXT_COLOR = (20, 20, 20)  # Off-black





