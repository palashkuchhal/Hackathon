import math
import random
import pygame
import classes

class PlasticsManager:
    """
    Manage spawning, drawing and collecting plastics.
    Use spawn_interval (seconds) for spawn timing.

    Note: `plastic_rating` parameter kept for backwards compatibility and is
    treated as the plastic size. Actual collectible "rating" is now a random
    integer 1..3 assigned per plastic and returned as gold when collected.
    """

    def __init__(self, width, height, spawn_interval=1.0, plastic_rating=30, max_count=80, slow_factor=12):
        self.width = width
        self.height = height
        self.base_spawn_interval = max(0.05, spawn_interval)
        # Keep compatibility: plastic_rating parameter is treated as size
        self.plastic_size = plastic_rating
        self.plastic_rating_min = 1
        self.plastic_rating_max = 3
        self.max_count = max_count
        self.spawn_slow_factor = max(1, slow_factor)
        self.plastics = []
        self._spawn_accumulator = 0.0

    def spawn(self):
        x = random.randint(0, max(0, self.width - self.plastic_size))
        y = random.randint(0, max(0, self.height - self.plastic_size))
        rating = random.randint(self.plastic_rating_min, self.plastic_rating_max)
        p = classes.Plastic(x, y, self.plastic_size, rating=rating)
        self.plastics.append(p)

    def update(self, dt):
        """
        dt: seconds since last frame.
        Spawns plastics according to spawn_interval.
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

    def _current_spawn_interval(self):
        current_count = len(self.plastics)
        if current_count >= self.max_count:
            return math.inf
        return self.base_spawn_interval * (1 + current_count / self.spawn_slow_factor)

    def draw(self, surface, map_x=0, map_y=0):
        """
        Draw plastics taking map offset into account.
        map_x/map_y are added to each plastic's world position to get screen position.
        """
        for p in list(self.plastics):
            # temporarily offset the plastic rect, draw, then restore
            orig_x, orig_y = p.rect.x, p.rect.y
            p.rect.x += map_x
            p.rect.y += map_y
            try:
                p.draw(surface)
            finally:
                p.rect.x, p.rect.y = orig_x, orig_y

    def collect_collisions(self, rect, map_x=0, map_y=0, strength=1):
        """
        Check collisions with rect (e.g., player rect).
        The plastics are in world coordinates; convert them to screen coords by adding map offsets.

        Returns:
            tuple:
                total_value (int): sum of ratings of collected plastics (gold to add).
                freed_fish (list): fish released from trapped plastics.
        """
        total_value = 0
        freed_fish = []
        remaining = []
        for p in self.plastics:
            screen_rect = p.rect.copy()
            screen_rect.x += map_x
            screen_rect.y += map_y
            if rect.colliderect(screen_rect):
                # only collect if plastic rating is <= player's strength
                rating = getattr(p, 'rating', 1)
                if rating <= strength:
                    total_value += rating
                    if p.trapped_fish:
                        fish = p.release_trapped()
                        if fish:
                            fish.release()
                            freed_fish.append(fish)
                else:
                    # keep it if player isn't strong enough
                    remaining.append(p)
            else:
                remaining.append(p)
        self.plastics = remaining
        return total_value, freed_fish
