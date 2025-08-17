import pygame as pg
import pygame_gui
import json
from config import *
from character import Character
from state import GameState


class Scene:
    def __init__(self):
        self.game_state = GameState()

    def handle_event(self, event):
        raise NotImplementedError

    def update(self, dt):
        raise NotImplementedError

    def draw(self, screen):
        raise NotImplementedError


class StartingMenuScene(Scene):
    def __init__(self):
        screen = GameState().screen
        self.ui_manager = pygame_gui.UIManager((screen.width, screen.height))

        self.title_label = pygame_gui.elements.UILabel(
            relative_rect=pg.Rect((screen.width // 2 - 150, screen.height // 4), (300, 50)),
            text='Awesome Game Title',
            manager=self.ui_manager,
            object_id='#main_menu_title'
        )

        self.start_button = pygame_gui.elements.UIButton(
            relative_rect=pg.Rect((screen.width // 2 - 75, screen.height // 2), (150, 50)),
            text='Start Game',
            manager=self.ui_manager,
            object_id='#start_game_button'
        )

    def handle_event(self, event):
        self.ui_manager.process_events(event)

        if event.type == pygame_gui.UI_BUTTON_PRESSED:
            if event.ui_element == self.start_button:
                start_fight = pg.event.Event(CHANGE_SCENE, {'scene': 'GameFightScene'})
                pg.event.post(start_fight)

    def update(self, dt):
        self.ui_manager.update(dt)

    def draw(self, screen):
        screen.fill(pg.Color('#060607'))
        self.ui_manager.draw_ui(screen)

class GameFightScene(Scene):
    """container for gameplay logic"""

    def __init__(self):
        super().__init__()

        self.state = GameState()
        self.screen = self.state.screen
        self.characters = []

        self.ground_rect = pg.Rect(0, self.screen.height - 100, self.screen.width, 100)

        self.characters.append(Character(player=PLAYER1, x=100, y=200, facing='right'))
        self.characters.append(Character(player=PLAYER2, x=self.screen.width-300, y=200, facing='left'))

        for character, player in zip(self.characters, [ACTION.PLAYER1, ACTION.PLAYER2]):
            self.state.event_manager.subscribe(player.JUMP, character.handle_action)
            self.state.event_manager.subscribe(player.FACE_RIGHT, character.handle_action)
            self.state.event_manager.subscribe(player.FACE_LEFT, character.handle_action)
            self.state.event_manager.subscribe(player.ATTACK_MAIN, character.handle_action)
            self.state.event_manager.subscribe(player.ATTACK_SECONDARY, character.handle_action)
            self.state.event_manager.subscribe(player.SHIELD, character.handle_action)


    def handle_event(self, event):
        self.state.event_manager.handle_event(event)

    def update(self, dt):
        if dt > 3:
            print(f"⚠️ Warning: delta_time = {dt:.2f}s — are you passing milliseconds?")

        for character in self.characters:
            character.update(dt)
            character.collide_ground(self.ground_rect)
            actions = self.state.event_manager.get_held_actions()
            for character in self.characters:
                character.handle_held_actions(actions)

    def draw(self, screen):
        screen.fill(SKY_COLOR)
        pg.draw.rect(screen, GROUND_COLOR, self.ground_rect)

        for character in self.characters:
            screen.blit(source=character.sprite, dest=character.position)

if __name__ == '__main__':
    pg.init()

    game_state = GameState()
    game_state.screen = pg.display.set_mode(SCREEN_SIZE)
    screen = game_state.screen
    pg.display.set_caption('Combat')

    game_state.current_scene = StartingMenuScene()

    clock = pg.time.Clock()

    while game_state.running:
        delta_time = clock.tick(60) / 1000.0

        for event in pg.event.get():
            if event.type == pg.QUIT:
                game_state.running = False

            if event.type == CHANGE_SCENE:
                if event.scene == 'GameFightScene':
                    game_state.current_scene = GameFightScene()
            game_state.current_scene.handle_event(event)

        game_state.current_scene.update(dt=delta_time)
        game_state.current_scene.draw(screen)
        pg.display.flip()

    pg.quit()
