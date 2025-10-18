import builtins
import math
import random

import pygame

 
class FishInfo:
    FISH_DATA = {
        "default": {
            "name": "Unknown Fish",
            "description": "No data available.",
            "status": "Unknown",
            "value": 0,
        },
        "blue blubber jellyfish new": {
            "name": "Blubber Jellyfish",
            "description": "A gelatinous drifter that fluoresces in gentle blues.",
            "status": "Low Concern",
            "value": 1,
            "image": "Blue Blubber Jellyfish new.png",
        },
        "blue cod": {
            "name": "Blue Cod",
            "description": "A sleek swimmer prized for its iridescent scales.",
            "status": "Threatened",
            "value": 2,
            "image": "Blue Cod.png",
        },
        "orange finned maseer": {
            "name": "Orange Mahseer",
            "description": "A bright freshwater fish known for its vivid fins.",
            "status": "Critically Endangered",
            "value": 3,
            "image": "Orange Finned maseer.png",
        },
        "craspedacusta jellyfish": {
            "name": "Craspedacusta Jellyfish",
            "description": "A tiny freshwater jellyfish with delicate tentacles.",
            "status": "Low Concern",
            "value": 4,
            "image": "Craspedacusta jellyfish.png",
        },
        "tecopa pupfish": {
            "name": "Tecopa Pupfish",
            "description": "A desert pupfish species historically from hot springs.",
            "status": "Extinct",
            "value": 5,
            "image": "Tecopa Pupfish.png",
        },
    }

    _IMAGE_CACHE = {}

    @classmethod
    def get_data(cls, key):
        if key is None:
            return cls.FISH_DATA["default"].copy()
        if isinstance(key, str):
            return cls.FISH_DATA.get(key.lower(), cls.FISH_DATA["default"]).copy()
        for attr in ("species", "name", "type"):
            if hasattr(key, attr):
                value = getattr(key, attr)
                if isinstance(value, str):
                    return cls.FISH_DATA.get(value.lower(), cls.FISH_DATA["default"]).copy()
        return cls.FISH_DATA["default"].copy()

    @classmethod
    def get_image(cls, path):
        if not path:
            return None
        if path in cls._IMAGE_CACHE:
            return cls._IMAGE_CACHE[path]
        try:
            image = pygame.image.load(path).convert_alpha()
        except Exception:
            image = None
        cls._IMAGE_CACHE[path] = image
        return image

    def __init__(self, *args, **kwargs):
        self.open = True
        self.width, self.height = 480, 260
        self.display_time = kwargs.get("display_time", 3.0)
        self.elapsed = 0.0
        if len(args) == 1 and not isinstance(args[0], str):
            self.fish = args[0]
            data = self.get_data(self.fish)
        else:
            name = args[0] if len(args) > 0 else kwargs.get("name", "Fish")
            description = args[1] if len(args) > 1 else kwargs.get("description", "")
            status = args[2] if len(args) > 2 else kwargs.get("status", "N/A")
            data = {"name": name, "description": description, "status": status}
            self.fish = None
        self.name = data.get("name", "Fish")
        self.description = data.get("description", "")
        self.status = data.get("status", "N/A")
        image_path = data.get("image") or getattr(self.fish, "image_path", None)
        self.image = self.get_image(image_path)
        if self.fish and not self.image and getattr(self.fish, "image_path", None):
            self.image = self.get_image(self.fish.image_path)
        self.surface = pygame.Surface((self.width, self.height), pygame.SRCALPHA)
        screen = pygame.display.get_surface()
        if screen:
            center = screen.get_rect().center
        else:
            center = (400, 300)
        self.rect = self.surface.get_rect(center=center)
        builtins.active_fish_info = self

    def __str__(self):
        return f"{self.name}: {self.description} (Status: {self.status})"

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.close()
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self.close()

    def update(self, dt):
        if not self.open:
            return
        self.elapsed += dt
        if self.elapsed >= self.display_time:
            self.close()

    def close(self):
        self.open = False
        if getattr(builtins, "active_fish_info", None) is self:
            builtins.active_fish_info = None

    def draw(self, surface):
        if not self.open:
            return
        self.surface.fill((12, 44, 78, 235))
        pygame.draw.rect(self.surface, (30, 130, 190), self.surface.get_rect(), 4, border_radius=18)
        inner_rect = self.surface.get_rect().inflate(-24, -24)
        pygame.draw.rect(self.surface, (18, 72, 122), inner_rect, 0, border_radius=14)
        pygame.draw.rect(self.surface, (70, 190, 230), inner_rect, 2, border_radius=14)
        bubble_color = (100, 200, 245)
        for bubble_y, radius in ((20, 6), (55, 5), (90, 4)):
            pygame.draw.circle(self.surface, bubble_color, (self.surface.get_width() - 36, bubble_y), radius)
        font_title = pygame.font.Font(None, 40)
        font_body = pygame.font.Font(None, 24)
        image_area = pygame.Rect(inner_rect.left + 18, inner_rect.top + 18, inner_rect.width // 3, inner_rect.height - 36)
        text_area = pygame.Rect(image_area.right + 20, inner_rect.top + 18, inner_rect.right - (image_area.right + 30), inner_rect.height - 36)
        if self.image:
            img_rect = self.image.get_rect()
            scale = min(image_area.width / img_rect.width, image_area.height / img_rect.height)
            scaled_size = (max(1, int(img_rect.width * scale)), max(1, int(img_rect.height * scale)))
            display_surf = pygame.transform.smoothscale(self.image, scaled_size)
        else:
            display_surf = pygame.Surface((image_area.width, image_area.height), pygame.SRCALPHA)
            pygame.draw.ellipse(display_surf, (120, 200, 240), display_surf.get_rect())
        display_rect = display_surf.get_rect(center=image_area.center)
        self.surface.blit(display_surf, display_rect)
        name_surf = font_title.render(self.name, True, (230, 245, 255))
        self.surface.blit(name_surf, (text_area.left, text_area.top))
        status_surf = font_body.render(f"Status: {self.status}", True, (180, 220, 255))
        self.surface.blit(status_surf, (text_area.left, text_area.top + 46))
        wrapped_desc = self._wrap_text(self.description, font_body, text_area.width)
        y = text_area.top + 80
        for line in wrapped_desc:
            desc_surf = font_body.render(line, True, (210, 230, 250))
            self.surface.blit(desc_surf, (text_area.left, y))
            y += 28
        surface.blit(self.surface, self.rect)

    def _wrap_text(self, text, font, max_width):
        words = text.split()
        if not words:
            return [""]
        lines = []
        current = words[0]
        for word in words[1:]:
            test_line = current + " " + word
            if font.size(test_line)[0] <= max_width:
                current = test_line
            else:
                lines.append(current)
                current = word
        lines.append(current)
        return lines


class Plastic:
    IMAGE_BY_RATING = {
        1: "trash1.png",
        2: "trash2.png",
        3: "trash3.png",
    }
    DISPLAY_SCALE_BY_RATING = {
        1: 2.0,
        2: 2.4,
        3: 2.8,
    }
    DEFAULT_DISPLAY_SCALE = 2.2
    _IMAGE_CACHE: dict[tuple[int, int], pygame.Surface] = {}

    def __init__(self, x, y, size=30, rating=1):
        self.x = x
        self.y = y
        self.size = size
        self.rating = rating
        self.rect = pygame.Rect(self.x, self.y, self.size, self.size)
        scale = self.DISPLAY_SCALE_BY_RATING.get(self.rating, self.DEFAULT_DISPLAY_SCALE)
        self._display_size = max(1, int(self.size * scale))
        self._image = self._load_image()
        self.trapped_fish = None

    def _load_image(self):
        path = self.IMAGE_BY_RATING.get(self.rating)
        if not path:
            return None
        key = (self.rating, self._display_size)
        image = self._IMAGE_CACHE.get(key)
        if image is None:
            try:
                surf = pygame.image.load(path).convert_alpha()
                surf = pygame.transform.smoothscale(surf, (self._display_size, self._display_size))
                self._IMAGE_CACHE[key] = surf
                image = surf
            except Exception:
                image = None
        return image

    def trap_fish(self, fish):
        self.trapped_fish = fish

    def release_trapped(self):
        fish = self.trapped_fish
        self.trapped_fish = None
        return fish

    def draw(self, surface):
        draw_rect = pygame.Rect(0, 0, self._display_size, self._display_size)
        draw_rect.center = self.rect.center
        if self._image:
            surface.blit(self._image, draw_rect)
        else:
            pygame.draw.rect(surface, (255, 0, 0), draw_rect)
        if self.trapped_fish:
            overlay = pygame.Surface((draw_rect.width, draw_rect.height), pygame.SRCALPHA)
            pygame.draw.rect(overlay, (255, 50, 50, 140), overlay.get_rect(), border_radius=12)
            surface.blit(overlay, draw_rect)


class Shop_Item:
    def __init__(self, name, cost, description, image_path=None):
        self.name = name
        self.cost = cost
        self.description = description
        if image_path:
            try:
                self.image = pygame.image.load(image_path).convert_alpha()
            except Exception:
                self.image = None
        else:
            self.image = None


class Fish:
    IMAGE_SPECS = {
        1: ("blue blubber jellyfish new", "Blue Blubber Jellyfish new.png"),
        2: ("blue cod", "Blue Cod.png"),
        3: ("orange finned maseer", "Orange Finned maseer.png"),
        4: ("craspedacusta jellyfish", "Craspedacusta jellyfish.png"),
        5: ("tecopa pupfish", "Tecopa Pupfish.png"),
    }
    _IMAGE_CACHE = {}
    DISPLAY_SCALE = 1.8

    def __init__(self, x, y, size, variant):
        self.rect = pygame.Rect(x, y, size, size)
        self.variant = variant
        species, image_path = self.IMAGE_SPECS.get(variant, ("default", None))
        self.species = species
        self.image_path = image_path
        scale_key = (variant, size)
        if scale_key in self._IMAGE_CACHE:
            self.image = self._IMAGE_CACHE[scale_key]
        else:
            self.image = self._load_image(image_path, size)
            self._IMAGE_CACHE[scale_key] = self.image
        self.direction = random.uniform(0, 2 * math.pi)
        self.speed = random.uniform(30, 50)
        self.turn_timer = 0
        self.turn_interval = random.uniform(2, 5)
        self._position = pygame.Vector2(float(x), float(y))
        self.trapped = False
        self._trap_flash_time = 0.0
        self._trap_flash_interval = 0.3
        self.trapped_plastic = None

    def _load_image(self, path, size):
        if not path:
            return None
        try:
            surf = pygame.image.load(path).convert_alpha()
            display_size = max(1, int(size * self.DISPLAY_SCALE))
            surf = pygame.transform.smoothscale(surf, (display_size, display_size))
            return surf
        except Exception:
            return None

    def update(self, dt, bounds, margin=50):
        if self.trapped:
            self._trap_flash_time += dt
            if self.trapped_plastic:
                self._position.update(self.trapped_plastic.rect.centerx, self.trapped_plastic.rect.centery)
                self.rect.center = (int(self._position.x), int(self._position.y))
            return
        self.turn_timer += dt
        if self.turn_timer >= self.turn_interval:
            self.direction += random.uniform(-math.pi / 4, math.pi / 4)
            self.turn_timer = 0
            self.turn_interval = random.uniform(2, 5)
        proposed = pygame.Vector2(
            self._position.x + self.speed * dt * math.cos(self.direction),
            self._position.y + self.speed * dt * math.sin(self.direction),
        )
        max_x = bounds[0] - self.rect.width
        max_y = bounds[1] - self.rect.height
        if proposed.x < margin:
            self.direction = random.uniform(-math.pi / 2, math.pi / 2)
        elif proposed.x > max_x - margin:
            self.direction = random.uniform(math.pi / 2, 3 * math.pi / 2)
        if proposed.y < margin:
            self.direction = random.uniform(0, math.pi)
        elif proposed.y > max_y - margin:
            self.direction = random.uniform(-math.pi, 0)
        self._position.x = max(0, min(max_x, proposed.x))
        self._position.y = max(0, min(max_y, proposed.y))
        self.rect.topleft = (int(self._position.x), int(self._position.y))

    def draw(self, surface, offset=(0, 0)):
        base_rect = self.rect.move(offset)
        if self.image:
            draw_rect = self.image.get_rect(center=base_rect.center)
            surface.blit(self.image, draw_rect)
            if self.trapped:
                flash_on = int(self._trap_flash_time / self._trap_flash_interval) % 2 == 0
                if flash_on:
                    overlay = pygame.Surface(draw_rect.size, pygame.SRCALPHA)
                    overlay.fill((255, 60, 60, 120))
                    surface.blit(overlay, draw_rect)
        else:
            fallback_rect = pygame.Rect(0, 0, self.rect.width, self.rect.height)
            fallback_rect.center = base_rect.center
            pygame.draw.rect(surface, (0, 255, 0), fallback_rect)

    def trap(self, plastic):
        self.trapped = True
        self.trapped_plastic = plastic
        self._trap_flash_time = 0.0

    def release(self):
        self.trapped = False
        self.trapped_plastic = None
