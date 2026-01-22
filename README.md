# 2D Fighter (Mortal Kombat clone)

WORK IN PROGRESS

A Python Pygame 2D fighting game with physics-based combat, animation systems, and event-driven architecture.

## Usage

- Python 3.7+

```bash
pip install -r requirements.txt
```

```bash
python main.py
```

Move with AWSD, attack with F and G (player 1)

Move with arrow keys, attack with numpad 1 and 2 (player 2)

**Player 1:**
- W: Jump
- A: Move Left
- D: Move Right
- F: Main Attack
- G: Secondary Attack

**Player 2:**
- Up arrow: Jump
- Left arrow: Move Left
- Right arrow: Move Right
- Numpad 1: Main Attack
- Numpad 2: Secondary Attack

Key bindings and game constants can be found and edited in `config.py` and `dynamic_files/keymap.json`.

## Features

- **Dual-Player Combat**: Two-player local fighting mechanics with independent character control
- **Physics System**: Gravity, friction, and collision detection for realistic character movements
- **Animation System**: Use of sprite sheet animations with frame management driven by metadata
- **Combat System**: Combo attack sequences with hitbox/hurtbox collision detection
- **Event-Driven Architecture**: A flexible event management system with switchable keybindings
- **UI System**: Menu scenes using pygame_gui integration
- **Camera & Rendering**: An orthographic camera system with a layered scene rendering

## Project Structure

```
Mortal Kombat/
├── main.py              # Game loop and scene management
├── event.py             # Event manager and input handling
├── state.py             # Global game state (singleton)
├── character.py         # Character class and subsystems (physics, animation, combat)
├── config.py            # Configuration constants
├── render.py            # Rendering engine and camera
├── dynamic_files/
│   └── keymap.json      # Input keybinding configuration
└── README.md
```

## Core Systems

### Event Manager (event.py)

- Completely separated gameplay logic through pub/sub events
- Input mappings that can be modified using JSON
- Support for key press, key hold and mouse events, also custom events
- Individual treatment for single-press actions and held actions

### Game State (state.py)

- Global game state kept using the singleton pattern
- Current scene, chosen characters, volume and event manager control

### Character System (character.py)

The Facade Design Pattern: The `Character` class acting as a front to the three subsystems exposed

- `CharacterPhysics`: Measuring velocity, applying gravity, collision detection
- `CharacterAnimation`: Managing sprites and handling frames
- `CharacterCombat`: Executing attacks, implementing hitbox/hurtbox logic
- Rendering supporting facing direction and position

### Rendering (render.py)

- Orthographic camera implementation
- Multi-layer scene rendering (supports z-index)
- Rendering of sprites, masks for collision demonstration

## Architecture Highlights

- **Subsystem Pattern**: Character logic is organized into independent, testable subsystems
- **Event-Driven**: Handling of actions is achieved through events, thus allowing them to be decoupled
- **Configurable**: Customizable keys mappings are achieved by using JSON
- **Extensible**: New features can be added using template methods and interfaces

## TODO

Collision (hitboxes & hurtboxes)
HP system
Specials
Many characters
GUI