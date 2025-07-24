import pytest
import numpy as np
from unittest.mock import MagicMock, patch
import pygame as pg

from character import (
    CharacterPhysics, CharacterState, CharacterAnimation,
    CharacterCombat, Character
)


# Ensure pygame display is initialized for Surface operations
@pytest.fixture(scope="session", autouse=True)
def pygame_display():
    pg.init()
    pg.display.set_mode((1, 1))
    yield
    pg.quit()


# --- CharacterPhysics Tests ---

@pytest.fixture
def dummy_rect():
    return pg.Rect(0, 0, 50, 100)


def test_physics_jump_only_on_ground(dummy_rect):
    phys = CharacterPhysics(rect=dummy_rect, x=0, y=0)
    phys._on_ground = True
    phys.jump(500)
    assert phys._velocity[1] == -500
    assert not phys._on_ground
    # Should not jump if not on ground
    phys._on_ground = False
    phys._velocity[1] = 0
    phys.jump(500)
    assert phys._velocity[1] == 0


def test_physics_update_applies_gravity(dummy_rect):
    phys = CharacterPhysics(rect=dummy_rect, x=0, y=0)
    initial_y = phys.y
    phys.update(0.1)
    assert phys.y > initial_y


def test_physics_update_applies_friction(dummy_rect):
    phys = CharacterPhysics(rect=dummy_rect, x=0, y=0)
    phys._on_ground = True
    phys._velocity[0] = 100
    phys.update(0.1)
    assert phys._velocity[0] < 100


def test_physics_move_x_sets_velocity(dummy_rect):
    phys = CharacterPhysics(rect=dummy_rect, x=0, y=0)
    phys.move_x(100)
    assert phys._velocity[0] == 100


def test_physics_apply_velocity(dummy_rect):
    phys = CharacterPhysics(rect=dummy_rect, x=0, y=0)
    delta = np.array([10.0, -20.0])
    phys.apply_velocity(delta)
    assert np.allclose(phys._velocity, delta)


def test_physics_resolve_environment_collisions(dummy_rect):
    phys = CharacterPhysics(rect=dummy_rect, x=0, y=0)
    ground = pg.Rect(0, 90, 200, 10)
    phys.rect.y = 95
    phys.y = 95
    phys._velocity[1] = 10
    phys.resolve_environment_collisions(ground)
    assert phys.rect.bottom == ground.top
    assert phys._velocity[1] == 0
    assert phys._on_ground


# --- CharacterAnimation Tests ---

@pytest.fixture
def animation_files(tmp_path):
    # Create dummy sprite sheet and metadata
    sprite_path = tmp_path / "sprite.png"
    meta_path = tmp_path / "meta.json"
    # Create a 2x2 px surface for sprite
    pg.init()
    surf = pg.Surface((2, 2), pg.SRCALPHA)
    pg.image.save(surf, str(sprite_path))
    # Minimal metadata
    meta = {
        "frames": {
            "0": {"frame": {"x": 0, "y": 0, "w": 2, "h": 2}},
        },
        "animations": {
            "idle": {"frames": [0], "loop": True},
            "walk_forward": {"frames": [0], "loop": True},
            "jump": {"frames": [0], "loop": False},
            "punch": {"frames": [0], "loop": False},
            "double_punch": {"frames": [0], "loop": False},
            "kick": {"frames": [0], "loop": False},
            "double_kick": {"frames": [0], "loop": False},
        }
    }
    import json
    with open(meta_path, "w") as f:
        json.dump(meta, f)
    return str(sprite_path), str(meta_path)


def test_animation_loads_and_faces(animation_files):
    sprite_path, meta_path = animation_files
    anim = CharacterAnimation(sprite_path, meta_path, fps=1, scale=1, side='right')
    assert anim.current_frame is not None
    anim.face('left')
    assert anim.side == 'left'
    anim.face('right')
    assert anim.side == 'right'
    anim.start_animation('idle')
    assert anim.state == 'idle'


def test_animation_invalid_side(animation_files, capsys):
    sprite_path, meta_path = animation_files
    anim = CharacterAnimation(sprite_path, meta_path, fps=1, scale=1, side='right')
    anim.face('invalid')
    captured = capsys.readouterr()
    assert "Invalid side" in captured.out


def test_animation_update_loops(animation_files):
    sprite_path, meta_path = animation_files
    anim = CharacterAnimation(sprite_path, meta_path, fps=1, scale=1, side='right')
    anim.start_animation('idle')
    anim.update(1.1)  # Should advance frame and loop
    assert anim.state == 'idle'


def test_animation_start_animation_changes_state(animation_files):
    sprite_path, meta_path = animation_files
    anim = CharacterAnimation(sprite_path, meta_path, fps=1, scale=1, side='right')
    anim.start_animation('jump')
    assert anim.state == 'jump'


# --- CharacterCombat Tests ---

def test_combat_attack1_triggers_animation():
    anim = MagicMock()
    combat = CharacterCombat(anim)
    combat.attack1()
    anim.start_animation.assert_called_with('punch')


def test_combat_attack2_triggers_animation():
    anim = MagicMock()
    combat = CharacterCombat(anim)
    combat.attack2()
    anim.start_animation.assert_called_with('kick')


def test_combat_shield_triggers_idle():
    anim = MagicMock()
    combat = CharacterCombat(anim)
    combat.shield()
    anim.start_animation.assert_called_with('idle')


def test_combat_combo_resets_on_timeout():
    anim = MagicMock()
    combat = CharacterCombat(anim, combo_timeout=0.1)
    combat._last_attack_time = 0.2
    combat._attack1_combo_index = 1
    combat.attack1()
    assert combat._attack1_combo_index == 1  # Should reset to 0 then increment to 1


def test_combat_combo_cycles():
    anim = MagicMock()
    combat = CharacterCombat(anim)
    for _ in range(3):
        combat.attack1()
    assert anim.start_animation.call_count == 3


# --- Character (Facade) Tests ---

@pytest.fixture
def dummy_player():
    class DummyPlayer:
        MOVE_RIGHT = "MOVE_RIGHT"
        MOVE_LEFT = "MOVE_LEFT"
        JUMP = "JUMP"
        FACE_RIGHT = "FACE_RIGHT"
        FACE_LEFT = "FACE_LEFT"
        ATTACK_MAIN = "ATTACK_MAIN"
        ATTACK_SECONDARY = "ATTACK_SECONDARY"
        SHIELD = "SHIELD"

    return DummyPlayer


@pytest.fixture
def character_facade(dummy_player):
    anim = MagicMock()
    # Provide a real pygame.Surface for .get_rect() to work
    anim.current_frame = pg.Surface((10, 10), pg.SRCALPHA)
    anim.current_mask = MagicMock()
    phys = MagicMock()
    combat = MagicMock()

    def anim_cls(*a, **k): return anim

    def phys_cls(*a, **k): return phys

    def combat_cls(*a, **k): return combat

    char = Character(
        player=dummy_player,
        x=0, y=0, facing='right',
        animation_cls=anim_cls,
        physics_cls=phys_cls,
        combat_cls=combat_cls
    )
    return char, anim, phys, combat


def test_character_update_delegates(character_facade):
    char, anim, phys, _ = character_facade
    char.update(0.1)
    anim.update.assert_called_with(0.1)
    phys.update.assert_called_with(0.1)


def test_character_collide_ground_delegates(character_facade):
    char, _, phys, _ = character_facade
    ground = MagicMock()
    char.collide_ground(ground)
    phys.resolve_environment_collisions.assert_called_with(ground)


def test_character_handle_held_actions_move_right(character_facade, dummy_player):
    char, anim, phys, _ = character_facade
    char.handle_held_actions({dummy_player.MOVE_RIGHT})
    anim.start_animation.assert_called_with('walk_forward')
    phys.move_x.assert_called_with(120)


def test_character_handle_held_actions_move_left(character_facade, dummy_player):
    char, anim, phys, _ = character_facade
    char.handle_held_actions({dummy_player.MOVE_LEFT})
    anim.start_animation.assert_called_with('walk_forward')
    phys.move_x.assert_called_with(-120)


def test_character_jump(character_facade, dummy_player):
    char, anim, phys, _ = character_facade
    char.jump(dummy_player.JUMP)
    phys.jump.assert_called()
    anim.start_animation.assert_called_with('jump')


def test_character_face_right_and_left(character_facade, dummy_player):
    char, anim, _, _ = character_facade
    char.face_right(dummy_player.FACE_RIGHT)
    anim.face.assert_called_with('right')
    char.face_left(dummy_player.FACE_LEFT)
    anim.face.assert_called_with('left')


def test_character_attack1(character_facade, dummy_player):
    char, _, _, combat = character_facade
    char.attack1(dummy_player.ATTACK_MAIN)
    combat.attack1.assert_called()


def test_character_attack2(character_facade, dummy_player):
    char, _, _, combat = character_facade
    char.attack2(dummy_player.ATTACK_SECONDARY)
    combat.attack2.assert_called()


def test_character_shield(character_facade, dummy_player):
    char, _, _, combat = character_facade
    char.shield(dummy_player.SHIELD)
    combat.shield.assert_called()


def test_character_sprite_and_mask(character_facade):
    char, anim, _, _ = character_facade
    anim.current_frame = "frame"
    anim.current_mask = "mask"
    assert char.sprite == "frame"
    assert char.mask == "mask"


def test_character_position_property(character_facade):
    char, _, phys, _ = character_facade
    phys.x = 10
    phys.y = 20
    assert char.position == (10, 20)
