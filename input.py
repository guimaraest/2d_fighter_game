from config import ACTION
import pygame as pg

class EventManager:
    def __init__(self):
        """
        observer for pygame events
        """
        self.listeners = {}  # dict mapping ACTION enum → list of callbacks
        self.event_action_mappers = {
            pg.KEYDOWN: self._map_key_event,
            pg.KEYUP: self._map_key_event,
            pg.MOUSEBUTTONDOWN: self._map_mouse_event,
            pg.MOUSEBUTTONUP: self._map_mouse_event,
            pg.USEREVENT: self._map_user_event,
        }

        self._key_map = {
            # PLAYER1 keys
            pg.K_w: ACTION.PLAYER1.JUMP,
            pg.K_d: ACTION.PLAYER1.FACE_RIGHT,
            pg.K_a: ACTION.PLAYER1.FACE_LEFT,
            pg.K_f: ACTION.PLAYER1.ATTACK_MAIN,
            pg.K_g: ACTION.PLAYER1.ATTACK_SECONDARY,
            pg.K_r: ACTION.PLAYER1.SHIELD,

            # PLAYER2 keys
            pg.K_UP: ACTION.PLAYER2.JUMP,
            pg.K_RIGHT: ACTION.PLAYER2.FACE_RIGHT,
            pg.K_LEFT: ACTION.PLAYER2.FACE_LEFT,
            pg.K_KP1: ACTION.PLAYER2.ATTACK_MAIN,
            pg.K_KP2: ACTION.PLAYER2.ATTACK_SECONDARY,
            pg.K_KP3: ACTION.PLAYER2.SHIELD,
        }

    def subscribe(self, action, callback):
        self.listeners.setdefault(action, []).append(callback)

    def handle_event(self, event):
        action = self._map_event_to_action(event)
        if action and action in self.listeners:
            for callback in self.listeners[action]:
                callback(action)

    def unsubscribe(self, action, callback=None):
        listeners = self.listeners.get(action)
        if not listeners:
            return
        if callback is None:
            # remove all callbacks for this action
            del self.listeners[action]
        else:
            try:
                listeners.remove(callback)
            except ValueError:
                pass
            else:
                if not listeners:
                    del self.listeners[action]

    def _map_event_to_action(self, event):
        mapper = self.event_action_mappers.get(event.type)
        return mapper(event) if mapper else None

    def _map_key_event(self, event):
        if event.type == pg.KEYDOWN:
            return self._key_map.get(event.key)
        else:
            return ACTION.EMPTY

    def _map_mouse_event(self, event):
        mouse_map = {
            # button_number: Action.ACTION_NAME,
        }
        return mouse_map.get(event.button)

    def _map_user_event(self, event):
        user_event_map = {
            # 'event_code': Action.ACTION_NAME,
        }
        return user_event_map.get(getattr(event, 'code', None))