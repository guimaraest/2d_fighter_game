from config import EVENT_MAP, ACTION
import pygame

class EventManager:
    def __init__(self):
        """
        observer for pygame events
        """
        self.listeners = []
        self.event_action_map = EVENT_MAP

    def subscribe(self, callback):
        self.listeners.append(callback)

    def handle_event(self, event):
        action = self._map_event_to_action(event)
        if action:
            for callback in self.listeners:
                callback(action)

    def _map_event_to_action(self, event):
        type_map = self.event_action_map.get(event.type)
        if not type_map:
            return None

        if event.type in (pygame.KEYDOWN, pygame.KEYUP):
            return type_map.get(event.key)
        if event.type in (pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
            return type_map.get(event.button)
        if event.type == pygame.USEREVENT:
            # adjust this if your user event carries a different attribute for code
            return type_map.get(getattr(event, 'code', None))

        # if type_map is a direct action (not nested), return it
        if isinstance(type_map, str):
            return type_map

        return None

class GameState:
    """Singleton"""
    _instance = None

    def __new__(cls, *args, **kwargs):
        """Singleton logic"""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if not self._initialized:
            self.running = True
            self.current_scene = None
            self.selected_character_p1 = None
            self.selected_character_p2 = None
            self.screen = None
            self.event_manager = EventManager()
            self.volume = 0.7

            # Singleton logic
            self._initialized = True