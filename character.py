import pygame as pg
import json
import numpy as np
from config import *
from state import GameState


class AbstractCharacterSubsystem:
    def update(self, dt):
        raise NotImplementedError


class CharacterPhysics(AbstractCharacterSubsystem):
    def __init__(self, rect, x=0, y=0, gravity=GRAVITY, friction=FRICTION):
        self._on_ground = False
        self.rect = rect
        self.x = x
        self.y = y
        self._velocity = np.array([0.0, 0.0])
        self._gravity = gravity
        self._friction = friction

    def jump(self, strength):
        # Allow jump only if on the ground
        if self._on_ground:
            self._velocity[1] = -strength  # Simple fixed jump velocity upwards
            self._on_ground = False

    def update(self, dt):
        # gravity
        self._velocity[1] += self._gravity * dt

        # horizontal ground friction
        if self._on_ground:
            self._velocity[0] *= self._friction

        # integrate
        self.x += self._velocity[0] * dt
        self.y += self._velocity[1] * dt

        self.rect.x = int(self.x)
        self.rect.y = int(self.y)

    def resolve_environment_collisions(self, ground):
        # Simple ground collision detection and resolution
        if self.rect.colliderect(ground):
            # Place character on top of the ground
            self.rect.bottom = ground.top
            self.y = self.rect.y
            self._velocity[1] = 0
            self._on_ground = True


    def apply_velocity(self, velocity_delta: np.ndarray):
        self._velocity += velocity_delta

    def move_x(self, dx):
        self._velocity[0] = dx



class CharacterState(AbstractCharacterSubsystem):
    def __init__(self, animation_manager):
        self.animation_manager = animation_manager

    def update(self, dt):
        pass  # Update logic if needed, e.g., animation timing

    def handle_event(self, event):
        key_to_animation = {
            pg.K_RIGHT: "walk_forward",
            pg.K_LEFT: "walk_backwards",
            pg.K_a: "punch",
            pg.K_s: "double_punch",
            pg.K_k: "kick",
            pg.K_l: "double_kick",
            pg.K_SPACE: "jump"
        }

        if event.type == pg.KEYDOWN:
            # Flip character direction based on input
            if event.key == pg.K_RIGHT:
                self.animation_manager.face('right')
            elif event.key == pg.K_LEFT:
                self.animation_manager.face('left')

            # Trigger the corresponding animation
            animation = key_to_animation.get(event.key)
            if animation:
                self.animation_manager.start_animation(animation)


class CharacterAnimation(AbstractCharacterSubsystem):
    def __init__(self, sprite_sheet_path, sprite_metadata_path, fps=FPS, scale=SCALE, side='right'):
        self.fps = fps

        self.sprite_sheet = pg.image.load(sprite_sheet_path).convert_alpha()
        self.sprite_metadata, self.animation_metadata = self._load_metadata(sprite_metadata_path)
        self.frame_rects = self._get_frame_rects()

        self.current_frame_index = 0
        self.current_animation_frame_index = 0
        self.frame_cooldown = 1 / fps
        self.current_frame_screentime = 0
        self.state = 'idle'
        self.side = side

        first_rect = self.frame_rects[0]
        self.sprite_width = first_rect.width * scale
        self.sprite_height = first_rect.height * scale

        self.frames = {
            'right': self._slice_frames(),
            'left': [pg.transform.flip(f, True, False) for f in self._slice_frames()]
        }

        self.masks = {
            'right': [pg.mask.from_surface(f) for f in self.frames['right']],
            'left': [pg.mask.from_surface(f) for f in self.frames['left']]
        }

        self.current_frame = self.frames[self.side][0]
        self.current_mask = self.masks[self.side][0]

    def _load_metadata(self, metadata_path):
        with open(metadata_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        sorted_frame_keys = sorted(data['frames'].keys(), key=lambda name: int(''.join(filter(str.isdigit, name))))
        animation_frame_keys = data['animations']

        return [data['frames'][name]['frame'] for name in sorted_frame_keys], animation_frame_keys

    def _get_frame_rects(self):
        return [pg.Rect(f['x'], f['y'], f['w'], f['h']) for f in self.sprite_metadata]

    def _slice_frames(self):
        frames = []
        for rect in self.frame_rects:
            # extract the raw frame
            raw = self.sprite_sheet.subsurface(rect)
            # scale to the target size and preserve alpha
            frame = pg.transform.scale(raw, (self.sprite_width, self.sprite_height)).convert_alpha()
            frames.append(frame)
        return frames

    def start_animation(self, animation_state):
        if animation_state is not None:
            if self.state != animation_state:
                self.current_animation_frame_index = 0
                self.state = animation_state

    def face(self, side):
        if side not in ('left', 'right'):
            print(f"[Warning] Invalid side '{side}': must be 'left' or 'right'")
            return

        if side != self.side:
            self.side = side

    def update(self, dt):
        """dt in s"""

        self.current_frame_screentime += dt
        animation = self.animation_metadata[self.state]
        if self.current_animation_frame_index >= len(animation['frames']):
            if animation['loop']:
                self.current_animation_frame_index = 0
            else:
                self.state = 'idle'
                animation = self.animation_metadata['idle']
                self.current_animation_frame_index = 0

        if self.current_frame_screentime >= self.frame_cooldown:
            self.current_frame_index = animation['frames'][self.current_animation_frame_index]
            self.current_animation_frame_index += 1
            self.current_frame_screentime -= self.frame_cooldown
            self.current_frame = self.frames[self.side][self.current_frame_index]
            self.current_mask = self.masks[self.side][self.current_frame_index]

class CharacterCombat(AbstractCharacterSubsystem):
    def __init__(self, animation_manager, combo_timeout=0.5):
        self.animation_manager = animation_manager
        self._combo_timeout = combo_timeout

        self._last_attack_time = 0
        self._attack1_combo_index = 0
        self._attack2_combo_index = 0

        self._combo_sequences = {
            'attack1': ['punch', 'double_punch'],
            'attack2': ['kick', 'double_kick']
        }

    def update(self, dt):
        self._last_attack_time += dt

    def attack1(self):
        if self._last_attack_time > self._combo_timeout:
            self._attack1_combo_index = 0

        combo = self._combo_sequences['attack1']
        anim = combo[self._attack1_combo_index]
        self.animation_manager.start_animation(anim)

        self._attack1_combo_index = (self._attack1_combo_index + 1) % len(combo)
        self._last_attack_time = 0

    def attack2(self):
        if self._last_attack_time > self._combo_timeout:
            self._attack2_combo_index = 0

        combo = self._combo_sequences['attack2']
        anim = combo[self._attack2_combo_index]
        self.animation_manager.start_animation(anim)

        self._attack2_combo_index = (self._attack2_combo_index + 1) % len(combo)
        self._last_attack_time = 0

    def shield(self):
        self.animation_manager.start_animation('idle')

class Character:
    def __init__(self, player, x, y, facing='right', animation_cls=CharacterAnimation, physics_cls=CharacterPhysics, combat_cls=CharacterCombat):
        """
        Facade for subsystems
        """
        self.player = player
        self._animation = animation_cls(SPRITESHEET, METADATA, side=facing)
        self._physics = physics_cls(rect=self.sprite.get_rect(), x=x, y=y)
        self._combat = combat_cls(self._animation)

    def update(self, dt):
        self._animation.update(dt)
        self._physics.update(dt)

    def collide_ground(self, ground_rect):
        self._physics.resolve_environment_collisions(ground_rect)

    def handle_held_actions(self, held_actions):
        if self.player.MOVE_RIGHT in held_actions:
            self._animation.start_animation('walk_forward')
            self._physics.move_x(WALK_SPEED)
        elif self.player.MOVE_LEFT in held_actions:
            self._animation.start_animation('walk_forward')
            self._physics.move_x(-WALK_SPEED)

    def jump(self, action):
        self._physics.jump(JUMP_STRENGTH)
        self._animation.start_animation('jump')

    def face_right(self, action):
        self._animation.face('right')

    def face_left(self, action):
        self._animation.face('left')

    def attack1(self, action):
        self._combat.attack1()

    def attack2(self, action):
        self._combat.attack2()

    def shield(self, action):
        self._combat.shield()

    @property
    def sprite(self):
        return self._animation.current_frame

    @property
    def mask(self):
        return self._animation.current_mask

    @property
    def position(self):
        return (self._physics.x, self._physics.y)








