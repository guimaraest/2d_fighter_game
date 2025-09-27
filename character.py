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
        self.sprite_metadata, self.animation_metadata, self.global_pivot = self._load_metadata(sprite_metadata_path)
        self.frame_rects = self._get_frame_rects()

        self.current_frame_index = 0
        self.current_animation_frame_index = 0
        self.frame_cooldown = 1 / fps
        self.current_frame_screentime = 0
        self.state = 'idle'
        self.side = side

        first_rect = self.frame_rects[0]
        self.scale = scale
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

    @property
    def pivot(self):
        if self.global_pivot['use_global']:
            return (self.global_pivot['x'] * self.scale, self.global_pivot['y'] * self.scale)
        else:
            raise NotImplementedError("per frame pivot isnt implemented, metadata error")

    def _load_metadata(self, metadata_path):
        with open(metadata_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        sorted_frame_keys = sorted(data['frames'].keys(), key=lambda name: int(''.join(filter(str.isdigit, name))))
        animation_frame_keys = data['animations']
        global_pivot = data['global_pivot']

        return [data['frames'][name]['frame'] for name in sorted_frame_keys], animation_frame_keys, global_pivot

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


class CharacterCombatDeprecated(AbstractCharacterSubsystem):
    def __init__(self, animation_manager, hurtboxes, x, y, combo_timeout=0.5):
        self.animation_manager = animation_manager
        self.hurtboxes = hurtboxes
        self.x = x
        self.y = y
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

class CharacterCombat(AbstractCharacterSubsystem):
    def __init__(self, hurtboxes, combo_timeout=0.5):
        """
        hurtboxes: dict with keys like 'left', 'right' and values as pg.Mask representing character hurtbox
        combo_timeout: max time between attacks to continue combos
        """
        self.hurtboxes = hurtboxes  # hurtbox masks per facing direction
        self.combo_timeout = combo_timeout

        self.last_attack_time = 0
        self.combo_index_main = 0
        self.combo_index_secondary = 0

        # Define attack sequences by name (attack masks provided externally)
        self.combo_sequences_main = ['punch', 'double_punch']
        self.combo_sequences_secondary = ['kick', 'double_kick']

        self.current_hurtbox = None
        self.current_hitbox = None
        self.facing = 'right'

    def update(self, dt):
        self.last_attack_time += dt

    def update_hurtbox(self, facing):
        # Update current hurtbox mask from stored hurtboxes based on facing
        self.facing = facing
        self.current_hurtbox = self.hurtboxes.get(facing)

    def _compute_hitbox(self, attack_mask):
        if self.current_hurtbox is None:
            return attack_mask.copy()

        hitbox = attack_mask.copy()
        rect = self.current_hurtbox.clip(pg.Rect(0, 0, attack_mask.get_size()[0], attack_mask.get_size()[1]))

        for x in range(rect.left, rect.right):
            for y in range(rect.top, rect.bottom):
                hitbox.set_at((x, y), 0)

        return hitbox

    def attack_main(self, attack_mask):
        if self.last_attack_time > self.combo_timeout:
            self.combo_index_main = 0
        # Get attack name for combo (could be used for logging or logic)
        attack_name = self.combo_sequences_main[self.combo_index_main]

        self.current_hitbox = self._compute_hitbox(attack_mask)

        self.combo_index_main = (self.combo_index_main + 1) % len(self.combo_sequences_main)
        self.last_attack_time = 0

        return attack_name, self.current_hitbox

    def attack_secondary(self, attack_mask):
        if self.last_attack_time > self.combo_timeout:
            self.combo_index_secondary = 0

        attack_name = self.combo_sequences_secondary[self.combo_index_secondary]

        self.current_hitbox = self._compute_hitbox(attack_mask)

        self.combo_index_secondary = (self.combo_index_secondary + 1) % len(self.combo_sequences_secondary)
        self.last_attack_time = 0

        return attack_name, self.current_hitbox

    def shield(self):
        self.current_hitbox = None

class Character:
    def __init__(self, player, x, y, facing='right', animation_cls=CharacterAnimation, physics_cls=CharacterPhysics,
                 combat_cls=CharacterCombat):
        """
        Facade for subsystems
        """
        self.player = player
        self._animation = animation_cls(SPRITESHEET, METADATA, side=facing)
        self._physics = physics_cls(rect=self.sprite.get_rect(), x=x, y=y)
        self._combat = combat_cls(hurtboxes={'left': self._animation.masks['left'][0].get_bounding_rects()[0],
                                             'right': self._animation.masks['right'][0].get_bounding_rects()[0]})

    @property
    def blit_position(self):
        """topleft pos of the sprite in world space for rendering."""
        import numpy as np
        pos = np.array(self.position)
        pivot = np.array(self.pivot)
        return tuple(pos - pivot)

    @property
    def pivot(self):
        return self._animation.pivot

    @property
    def sprite(self):
        return self._animation.current_frame

    @property
    def mask(self):
        return self._animation.current_mask

    @property
    def position(self):
        return (self._physics.x + self.pivot[0], self._physics.y + self.pivot[1])

    @property
    def hurtbox(self):
        return self._combat.current_hurtbox

    @property
    def hitbox(self):
        return self._combat.current_hitbox

    def update(self, dt):
        self._animation.update(dt)
        self._physics.update(dt)
        self._combat.update(dt)

    def collide_ground(self, ground_rect):
        self._physics.resolve_environment_collisions(ground_rect)

    def handle_held_actions(self, held_actions):
        # Animation only, no combat logic here
        if self.player.MOVE_RIGHT in held_actions:
            self._animation.start_animation('walk_forward')
            self._physics.move_x(WALK_SPEED)
        elif self.player.MOVE_LEFT in held_actions:
            self._animation.start_animation('walk_forward')
            self._physics.move_x(-WALK_SPEED)
        else:
            self._physics.move_x(0)

    def handle_action(self, action):
        """
        allows for use of subsystem attribute as args to other subsystems withouth coupled dependencies and for
        detection of keybind combos locally
        """
        if action == self.player.JUMP:
            self._physics.jump(JUMP_STRENGTH)
            self._animation.start_animation('jump')

        elif action == self.player.FACE_RIGHT:
            self._animation.face('right')
            self._combat.update_hurtbox('right')

        elif action == self.player.FACE_LEFT:
            self._animation.face('left')
            self._combat.update_hurtbox('left')

        elif action == self.player.ATTACK_MAIN:
            attack_mask = self._animation.current_mask
            attack_name, hitbox = self._combat.attack_main(attack_mask)
            self._animation.start_animation(attack_name)

        elif action == self.player.ATTACK_SECONDARY:
            attack_mask = self._animation.current_mask
            attack_name, hitbox = self._combat.attack_secondary(attack_mask)
            self._animation.start_animation(attack_name)

        elif action == self.player.SHIELD:
            self._combat.shield()


