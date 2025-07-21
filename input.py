from config import ACTION
import pygame as pg
import json

class EventManager:
    def __init__(self):
        self.listeners = {}
        self._key_map = {
            pg.K_w: ACTION.PLAYER1.JUMP,
            pg.K_d: ACTION.PLAYER1.FACE_RIGHT,
            pg.K_a: ACTION.PLAYER1.FACE_LEFT,
            pg.K_f: ACTION.PLAYER1.ATTACK_MAIN,
            pg.K_g: ACTION.PLAYER1.ATTACK_SECONDARY,
            pg.K_r: ACTION.PLAYER1.SHIELD,

            pg.K_UP: ACTION.PLAYER2.JUMP,
            pg.K_RIGHT: ACTION.PLAYER2.FACE_RIGHT,
            pg.K_LEFT: ACTION.PLAYER2.FACE_LEFT,
            pg.K_KP1: ACTION.PLAYER2.ATTACK_MAIN,
            pg.K_KP2: ACTION.PLAYER2.ATTACK_SECONDARY,
            pg.K_KP3: ACTION.PLAYER2.SHIELD,
        }

        self._held_key_map = {
            pg.K_a: ACTION.PLAYER1.MOVE_LEFT,
            pg.K_d: ACTION.PLAYER1.MOVE_RIGHT,

            pg.K_LEFT: ACTION.PLAYER2.MOVE_LEFT,
            pg.K_RIGHT: ACTION.PLAYER2.MOVE_RIGHT,
        }

        self.event_action_mappers = {
            pg.KEYDOWN: self._map_key_event,
            pg.KEYUP: self._map_key_event,
            pg.MOUSEBUTTONDOWN: self._map_mouse_event,
            pg.MOUSEBUTTONUP: self._map_mouse_event,
            pg.USEREVENT: self._map_user_event,
        }
        self.load_mappings_from_json('dynamic_files/keymap.json')
        print(self._key_map)
        print(self._held_key_map)

    def load_mappings_from_json(self, json_path):
        with open(json_path, 'r') as f:
            data = json.load(f)

        def get_pg_constant(name):
            const = getattr(pg, name, None)
            if const is None:
                print(f"[WARN] Unknown pygame constant: '{name}'")
            return const

        def get_action_constant(name):
            obj = ACTION  # starting point

            for part in name.split("."):
                obj = getattr(obj, part, None)
                if obj is None:
                    print(f"[WARN] Unknown action constant path: '{name}' (failed at '{part}')")
                    return None

            return obj

        self._key_map = {
            get_pg_constant(k): get_action_constant(v)
            for k, v in data.get("key_map", {}).items()
            if get_pg_constant(k) is not None
        }

        self._held_key_map = {
            get_pg_constant(k): get_action_constant(v)
            for k, v in data.get("held_key_map", {}).items()
            if get_pg_constant(k) is not None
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

    def handle_held_keys(self):
        for key in self._held_key_map:
            action = self._held_key_map[key]
            if action in self.listeners:
                for callback in self.listeners[action]:
                    callback(action)


