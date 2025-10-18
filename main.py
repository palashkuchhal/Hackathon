import builtins
import math
import sys

import pygame
import pygame.freetype

from player import Player
from plastics import PlasticsManager
from shop import Shop, SimpleButton
from fishes import FishesManager

pygame.init()
pygame.font.init()

SCREEN_WIDTH, SCREEN_HEIGHT = 1000, 800
WIN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Game Window")

FONT = pygame.font.Font(None, 26)
FREETYPE = pygame.freetype.SysFont("Comic Sans MS", 24)

DEFAULT_WORLD_SIZE = (2000, 1000)
try:
    BACKGROUND = pygame.image.load("background.png").convert()
    BACKGROUND = pygame.transform.smoothscale(BACKGROUND, DEFAULT_WORLD_SIZE)
except Exception:
    BACKGROUND = None

try:
    MENUBG = pygame.image.load("menubg.png").convert()
    MENUBG = pygame.transform.smoothscale(MENUBG, (SCREEN_WIDTH, SCREEN_HEIGHT))
except Exception:
    MENUBG = None

WIDTH, HEIGHT = (BACKGROUND.get_width(), BACKGROUND.get_height()) if BACKGROUND else DEFAULT_WORLD_SIZE

try:
    _FUEL_IMG = pygame.image.load("dockingstation.png").convert_alpha()
    _FUEL_IMG = pygame.transform.smoothscale(_FUEL_IMG, (220, 220))
    FUEL_STATION_IMG = _FUEL_IMG
except Exception:
    FUEL_STATION_IMG = None
FUEL_STATION_RECT = pygame.Rect(0, (HEIGHT // 2) - 60, 420, 420)

clock = pygame.time.Clock()


def create_purchase_handler(player):
    def on_purchase(item_name):
        if item_name == "Speed":
            player.increase_speed(25)
            print(f"Speed increased to {player.speed}")
        elif item_name == "Magnet":
            player.increase_size(10)
            print(f"Player size increased to {player.size}")
        elif item_name == "Strength":
            player.increase_strength(1)
            print(f"Strength increased to {player.strength}")
        elif item_name == "Fuel Tank":
            player.increase_fuel_capacity(25)
            print(f"Fuel capacity increased to {player.max_fuel}")
    return on_purchase
 

def handle_input(player, dt, camera_offset, world_size, screen_size):
    keys = pygame.key.get_pressed()
    raw_x = int(keys[pygame.K_d] or keys[pygame.K_RIGHT]) - int(keys[pygame.K_a] or keys[pygame.K_LEFT])
    raw_y = int(keys[pygame.K_s] or keys[pygame.K_DOWN]) - int(keys[pygame.K_w] or keys[pygame.K_UP])

    if raw_x > 0:
        player.set_direction("right")
    elif raw_x < 0:
        player.set_direction("left")

    x, y = raw_x, raw_y
    if x != 0 or y != 0:
        length = math.hypot(x, y)
        x /= length
        y /= length

    move_amount = player.speed * dt

    max_map_x = max(0, world_size[0] - screen_size[0])
    max_map_y = max(0, world_size[1] - screen_size[1])
    camera_x = -camera_offset[0]
    camera_y = -camera_offset[1]

    if y > 0:
        if camera_y < max_map_y and player.rect.y >= screen_size[1] // 2:
            camera_y += y * move_amount
        else:
            player.rect.y += int(y * move_amount)
    if y < 0:
        if camera_y > 0 and player.rect.y <= screen_size[1] // 2:
            camera_y += y * move_amount
        else:
            player.rect.y += int(y * move_amount)
    if x > 0:
        if camera_x < max_map_x and player.rect.x >= screen_size[0] // 2:
            camera_x += x * move_amount
        else:
            player.rect.x += int(x * move_amount)
    if x < 0:
        if camera_x > 0 and player.rect.x <= screen_size[0] // 2:
            camera_x += x * move_amount
        else:
            player.rect.x += int(x * move_amount)

    camera_x = max(0.0, min(float(max_map_x), camera_x))
    camera_y = max(0.0, min(float(max_map_y), camera_y))
    camera_offset[0] = -int(camera_x)
    camera_offset[1] = -int(camera_y)

    player.rect.clamp_ip(pygame.Rect(0, 0, screen_size[0], screen_size[1]))


def draw_fuel_bar(surface, player, pos, size):
    x, y = pos
    width, height = size
    pygame.draw.rect(surface, (40, 40, 40), (x, y, width, height), border_radius=6)
    fuel_ratio = 0 if player.max_fuel == 0 else player.fuel / player.max_fuel
    fuel_width = int(width * max(0.0, min(1.0, fuel_ratio)))
    inner_width = max(0, fuel_width - 4)
    if inner_width > 0:
        pygame.draw.rect(surface, (16, 12, 8), (x + 2, y + 2, inner_width, height - 4), border_radius=4)
    pygame.draw.rect(surface, (255, 255, 255), (x, y, width, height), 2, border_radius=6)


_heart_mask_cache = {}

def _heart_implicit(x, y):
    return (x * x + y * y - 1) ** 3 - (x * x) * (y ** 3)

def _build_heart_mask_and_outline(extent):
    if extent in _heart_mask_cache:
        return _heart_mask_cache[extent]
    inside = set()
    for gx in range(-extent, extent + 1):
        for gy in range(-extent, extent + 1):
            fx = gx / float(extent) * 1.2
            fy = -gy / float(extent) * 1.26
            if _heart_implicit(fx, fy) <= 0:
                inside.add((gx, gy))
    outline = set()
    for gx, gy in inside:
        for nx, ny in ((gx + 1, gy), (gx - 1, gy), (gx, gy + 1), (gx, gy - 1)):
            if (nx, ny) not in inside:
                outline.add((nx, ny))
    _heart_mask_cache[extent] = (inside, outline)
    return inside, outline

def _heart_grid_to_screen(gx, gy, cx, cy, extent, pixel_size):
    grid_w = extent * 2 + 1
    anchor_x = cx - (grid_w * pixel_size) // 2
    anchor_y = cy - (grid_w * pixel_size) // 2
    sx = anchor_x + (gx + extent) * pixel_size
    sy = anchor_y + (gy + extent) * pixel_size
    return sx, sy

def draw_heart(surface, cx, cy, size, pct):
    pct = max(0, min(100, int(pct)))
    extent = max(3, int(size))
    pixel_size = max(4, int(size * 3))
    inside, outline = _build_heart_mask_and_outline(extent)
    if not inside:
        return
    rows = sorted({gy for (_, gy) in inside})
    rows_bottom_up = sorted(rows, reverse=True)
    fill_count = int(len(rows_bottom_up) * pct / 100)
    fill_rows = set(rows_bottom_up[:max(1, fill_count)]) if pct > 0 else set()
    filled_cells = []
    for gx, gy in inside:
        if gy in fill_rows:
            sx, sy = _heart_grid_to_screen(gx, gy, cx, cy, extent, pixel_size)
            pygame.draw.rect(surface, (255, 0, 0), (sx, sy, pixel_size, pixel_size))
            filled_cells.append((gx, gy, sx, sy))
    for gx, gy in outline:
        sx, sy = _heart_grid_to_screen(gx, gy, cx, cy, extent, pixel_size)
        pygame.draw.rect(surface, (0, 0, 0), (sx, sy, pixel_size, pixel_size))
    if filled_cells:
        top_right = min(filled_cells, key=lambda c: (c[1], -c[0]))
        _, _, sx, sy = top_right
        hw = max(2, pixel_size // 3)
        hx = sx + pixel_size - hw - 1
        hy = sy + 1
        pygame.draw.rect(surface, (255, 255, 255), (hx, hy, hw, hw))


def draw_heart_scaled(surface, cx, cy, extent, pixel_size, pct):
    pct = max(0, min(100, int(pct)))
    extent = max(3, int(extent))
    pixel_size = max(1, int(pixel_size))
    inside, outline = _build_heart_mask_and_outline(extent)
    if not inside:
        return
    rows = sorted({gy for (_, gy) in inside})
    rows_bottom_up = sorted(rows, reverse=True)
    fill_count = int(len(rows_bottom_up) * pct / 100)
    fill_rows = set(rows_bottom_up[:max(1, fill_count)]) if pct > 0 else set()
    filled_cells = []
    for gx, gy in inside:
        if gy in fill_rows:
            sx, sy = _heart_grid_to_screen(gx, gy, cx, cy, extent, pixel_size)
            pygame.draw.rect(surface, (255, 0, 0), (sx, sy, pixel_size, pixel_size))
            filled_cells.append((gx, gy, sx, sy))
    for gx, gy in outline:
        sx, sy = _heart_grid_to_screen(gx, gy, cx, cy, extent, pixel_size)
        pygame.draw.rect(surface, (0, 0, 0), (sx, sy, pixel_size, pixel_size))
    if filled_cells:
        top_right = min(filled_cells, key=lambda c: (c[1], -c[0]))
        _, _, sx, sy = top_right
        hw = max(2, pixel_size // 3)
        hx = sx + pixel_size - hw - 1
        hy = sy + 1
        pygame.draw.rect(surface, (255, 255, 255), (hx, hy, hw, hw))


def draw_world(surface, player, plastics_mgr, fishes_mgr, shop, camera_offset, heart_score):
    if BACKGROUND:
        surface.blit(BACKGROUND, camera_offset)
    else:
        surface.fill((30, 30, 30))
    map_x, map_y = camera_offset
    fishes_mgr.draw(surface, map_x, map_y)
    plastics_mgr.draw(surface, map_x, map_y)
    player.draw(surface)
    FREETYPE.render_to(surface, (20, 20), "$" + str(shop.get_currency()), (0, 255, 0))
    draw_fuel_bar(surface, player, (20, 55), (220, 18))
    pct = max(0, min(100, int(heart_score)))
    extent = 6
    pixel_size = 5
    heart_w = (extent * 2 + 1) * pixel_size
    cx = 20 + heart_w // 2
    cy = 65 + 18 + 38
    draw_heart_scaled(surface, cx, cy, extent, pixel_size, pct)
    if FUEL_STATION_IMG:
        surface.blit(FUEL_STATION_IMG, (FUEL_STATION_RECT.x + camera_offset[0], FUEL_STATION_RECT.y + camera_offset[1]))
    shop.toggle_button.draw(surface)
    popup = getattr(builtins, "active_fish_info", None)
    if popup:
        try:
            popup.draw(surface)
        except Exception:
            builtins.active_fish_info = None


def show_main_menu():
    started = False
    def on_start():
        nonlocal started
        started = True
    btn_w, btn_h = 220, 220
    rect = pygame.Rect(0, 0, btn_w, btn_h)
    rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
    start_button = SimpleButton(rect, "", FONT, on_click=on_start, bg=(60, 120, 60))
    try:
        icon = pygame.image.load("Start button.png").convert_alpha()
        icon = pygame.transform.smoothscale(icon, (btn_w, btn_h))
        start_button.icon = icon
    except Exception:
        pass
    while not started:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            start_button.handle_event(event)
        if MENUBG:
            WIN.blit(MENUBG, (0, 0))
        else:
            WIN.fill((0, 0, 0))
        start_button.draw(WIN)
        pygame.display.flip()
        clock.tick(60)


def show_end_screen(message):
    overlay_running = True
    big_font = pygame.font.Font(None, 64)
    small_font = pygame.font.Font(None, 32)
    while overlay_running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                overlay_running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                overlay_running = False
        if MENUBG:
            WIN.blit(MENUBG, (0, 0))
        else:
            WIN.fill((15, 20, 35))
        title_surf = big_font.render(message, True, (255, 255, 255))
        hint_surf = small_font.render("Press ESC or close window to exit", True, (200, 200, 200))
        title_rect = title_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 20))
        hint_rect = hint_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + 30))
        WIN.blit(title_surf, title_rect)
        WIN.blit(hint_surf, hint_rect)
        pygame.display.flip()
        clock.tick(60)


def main():
    show_main_menu()
    player = Player((SCREEN_WIDTH, SCREEN_HEIGHT))
    plastics_mgr = PlasticsManager(WIDTH, HEIGHT, spawn_interval=5.0, plastic_rating=28)
    fishes_mgr = FishesManager(WIDTH, HEIGHT, spawn_interval=5.5, base_size=24)
    shop = Shop((SCREEN_WIDTH, SCREEN_HEIGHT), FONT, initial_gold=0, on_purchase=create_purchase_handler(player))
    camera_offset = [0, 0]
    running = True
    heart_score = 0
    fuel_timer = 0.0
    refuel_locked = False

    while running:
        dt = clock.tick(60) / 1000.0
        fuel_timer += dt
        if fuel_timer >= 1.0:
            player.consume_fuel(1)
            fuel_timer -= 1.0
            if player.fuel <= 0:
                show_end_screen("You Ran Out of Fuel & Drowned :(")
                running = False
                continue

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                running = False
            shop.handle_event(event)
            popup = getattr(builtins, "active_fish_info", None)
            if popup:
                try:
                    popup.handle_event(event)
                except Exception:
                    builtins.active_fish_info = None

        fishes_mgr.update(dt)
        popup = getattr(builtins, "active_fish_info", None)
        if popup:
            try:
                popup.update(dt)
                if not popup.open:
                    builtins.active_fish_info = None
            except Exception:
                builtins.active_fish_info = None

        popup_active = getattr(builtins, "active_fish_info", None)
        if not shop.open and not popup_active:
            handle_input(player, dt, camera_offset, (WIDTH, HEIGHT), (SCREEN_WIDTH, SCREEN_HEIGHT))
            plastics_mgr.update(dt)
            fishes_mgr.entangle_with_plastics(plastics_mgr.plastics)
            collected_value, freed_fish = plastics_mgr.collect_collisions(
                player.rect,
                camera_offset[0],
                camera_offset[1],
                strength=player.strength,
            )
            if collected_value:
                shop.add_currency(collected_value)
            if freed_fish:
                heart_score += len(freed_fish)
                print(f"Heart score: {heart_score}")
                if heart_score >= 100:
                    show_end_screen("You saved 100 Fish and Won! :)")
                    running = False
                    continue
            fishes_mgr.check_collision(player.rect, camera_offset[0], camera_offset[1])
            player_world_rect = player.rect.move(-camera_offset[0], -camera_offset[1])
            if player_world_rect.colliderect(FUEL_STATION_RECT):
                if not refuel_locked and shop.get_currency() >= 10:
                    shop.gold -= 10
                    player.refuel()
                    refuel_locked = True
            else:
                refuel_locked = False
        else:
            fishes_mgr.entangle_with_plastics(plastics_mgr.plastics)

        if shop.open:
            shop.draw(WIN)
        else:
            draw_world(WIN, player, plastics_mgr, fishes_mgr, shop, camera_offset, heart_score)

        pygame.display.flip()

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"An error occurred: {exc}")
        pygame.quit()
        sys.exit()