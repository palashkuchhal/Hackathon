import math
import random

import pygame

import classes
from classes import FishInfo


class FishesManager:
    """
    Spawn and draw fish entities. Fish are NOT collectible by the player.
    There are 3 fish types (variants).
    """

    def __init__(self, width, height, spawn_interval=1.5, base_size=104, max_count=40, slow_factor=10):
        self.width = width
        self.height = height
        self.base_spawn_interval = max(0.05, spawn_interval)
        self.base_size = base_size
        self.type_sizes = [max(40, int(self.base_size * 0.75)),
                           self.base_size,
                           max(60, int(self.base_size * 1.4))]
        self.fishes = []
        self._spawn_accumulator = 0.0
        self._encountered_variants = set()
        self.max_count = max_count
        self.spawn_slow_factor = max(1, slow_factor)

    def spawn(self):
        size = random.choice(self.type_sizes)
        x = random.randint(0, max(0, self.width - size))
        y = random.randint(0, max(0, self.height - size))
        variant = random.randint(1, 5)
        fish = classes.Fish(x, y, size, variant)
        self.fishes.append(fish)

    def check_collision(self, player_rect, map_x=0, map_y=0):
        """Check if player collides with any fish and show popup if true"""
        for fish in self.fishes:
            screen_rect = fish.rect.move(map_x, map_y)
            if player_rect.colliderect(screen_rect) and fish.variant not in self._encountered_variants:
                self._encountered_variants.add(fish.variant)
                FishInfo(fish)
                break

    def entangle_with_plastics(self, plastics):
        for fish in self.fishes:
            if fish.trapped:
                continue
            for plastic in plastics:
                if plastic.trapped_fish:
                    continue
                if fish.rect.colliderect(plastic.rect):
                    fish.trap(plastic)
                    plastic.trap_fish(fish)
                    break

    def update(self, dt):
        """
        dt: seconds since last frame.
        Spawns fishes according to spawn_interval and updates their positions.
        """
        self._spawn_accumulator += dt
        while True:
            spawn_interval = self._current_spawn_interval()
            if not math.isfinite(spawn_interval) or self._spawn_accumulator < spawn_interval:
                break
            self.spawn()
            self._spawn_accumulator -= spawn_interval
            if self._spawn_accumulator < 0:
                self._spawn_accumulator = 0

        for fish in self.fishes:
            fish.update(dt, (self.width, self.height))

    def _current_spawn_interval(self):
        current_count = len(self.fishes)
        if current_count >= self.max_count:
            return math.inf
        return self.base_spawn_interval * (1 + current_count / self.spawn_slow_factor)

    def draw(self, surface, map_x=0, map_y=0):
        """
        Draw fishes taking map offset into account.
        map_x/map_y are added to each fish's world position to get screen position.
        """
        for fish in self.fishes:
            fish.draw(surface, (map_x, map_y))
