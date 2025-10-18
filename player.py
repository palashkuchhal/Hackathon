import pygame


class Player:
    """Encapsulates player state, sprite, and upgrade hooks."""

    COLOR = (30, 144, 255)
    IMAGE_PATHS = {"left": "submarine left.png", "right": "submarine right.png"}
    DISPLAY_SIZE = 128
    _IMAGE_CACHE = {}

    def __init__(self, screen_size, size=24, speed=300, strength=1):
        self.screen_size = screen_size
        self.speed = speed
        self.strength = strength
        self.size = size
        self.rect = None
        self._images = {}
        self._fallback_surface = None
        self._facing = "right"
        self._current_surface = None
        self._rebuild_rect()
        self._refresh_visuals()
        self.max_fuel = 100
        self.fuel = self.max_fuel

    @property
    def surface(self):
        return self._current_surface or self._fallback_surface

    def _rebuild_rect(self, center=None):
        if center is None:
            center = (self.screen_size[0] // 2, self.screen_size[1] // 2)
        self.rect = pygame.Rect(0, 0, self.size, self.size)
        self.rect.center = center

    def _load_image(self, direction):
        path = self.IMAGE_PATHS.get(direction)
        if not path:
            return None
        key = (direction, self.DISPLAY_SIZE)
        if key in self._IMAGE_CACHE:
            return self._IMAGE_CACHE[key]
        try:
            surf = pygame.image.load(path).convert_alpha()
            surf = pygame.transform.smoothscale(surf, (self.DISPLAY_SIZE, self.DISPLAY_SIZE))
        except Exception:
            surf = None
        self._IMAGE_CACHE[key] = surf
        return surf

    def _refresh_visuals(self):
        self._images = {direction: self._load_image(direction) for direction in ("left", "right")}
        self._fallback_surface = pygame.Surface((self.DISPLAY_SIZE, self.DISPLAY_SIZE), pygame.SRCALPHA)
        self._fallback_surface.fill(self.COLOR)
        self._update_current_surface()

    def _update_current_surface(self):
        self._current_surface = self._images.get(self._facing) or None

    def set_direction(self, direction):
        if direction not in ("left", "right"):
            return
        if direction != self._facing:
            self._facing = direction
            self._update_current_surface()

    def increase_speed(self, amount):
        self.speed += amount

    def increase_strength(self, amount):
        self.strength += amount

    def increase_size(self, amount):
        self.size += amount
        center = self.rect.center
        self._rebuild_rect(center=center)

    def consume_fuel(self, amount):
        self.fuel = max(0, self.fuel - amount)

    def refuel(self, amount=None):
        if amount is None:
            self.fuel = self.max_fuel
        else:
            self.fuel = min(self.max_fuel, self.fuel + amount)

    def draw(self, surface):
        sprite = self.surface
        draw_rect = sprite.get_rect(center=self.rect.center)
        surface.blit(sprite, draw_rect)

    def increase_fuel_capacity(self, amount):
        self.max_fuel += amount
        self.fuel += amount
