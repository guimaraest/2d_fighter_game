from event import EventManager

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