import pygame

import classes

class SimpleButton:
    def __init__(self, rect, text, font, on_click=None, bg=(100,100,100), fg=(255,255,255)):
        self.rect = pygame.Rect(rect)
        self.text = text
        self.font = font
        self.on_click = on_click
        self.bg = bg
        self.fg = fg
        self.hover = False
        self.icon = None
 
    def handle_event(self, event):
        if event.type == pygame.MOUSEMOTION:
            # update hover state on mouse move
            self.hover = self.rect.collidepoint(event.pos)
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # don't require a prior MOUSEMOTION — check the rect directly on click
            if self.rect.collidepoint(event.pos):
                if self.on_click:
                    self.on_click()

    def draw(self, surface):
        color = tuple(min(255, c+30) for c in self.bg) if self.hover else self.bg
        if self.icon:
            surface.blit(self.icon, self.rect.topleft)
        else:
            pygame.draw.rect(surface, color, self.rect)
            text_surf = self.font.render(self.text, True, self.fg)
            text_rect = text_surf.get_rect(center=self.rect.center)
            surface.blit(text_surf, text_rect)

class Shop:
    def __init__(self, screen_size, font, initial_gold=0, on_purchase=None):
        self.font = font
        self.items = [
            classes.Shop_Item("Speed", 5, "Increase your speed."),
            classes.Shop_Item("Magnet", 10, "Attract plastic from a distance."),
            classes.Shop_Item("Fuel Tank", 15, "Increase fuel capacity."),
            classes.Shop_Item("Strength", 20, "Pickup larger plastics."),
        ]
        self.inventory = {}
        self.gold = initial_gold
        self.open = False
        self.on_purchase = on_purchase  # callback(item_name) called after successful purchase
        btn_w, btn_h = 170, 170
        toggle_rect = (screen_size[0]-btn_w, -30, btn_w, btn_h)
        button = SimpleButton(toggle_rect, "", font, on_click=self.toggle, bg=(60,120,60))
        try:
            icon = pygame.image.load("shop.png").convert_alpha()
            icon = pygame.transform.smoothscale(icon, (btn_w, btn_h))
            button.icon = icon
        except Exception:
            pass
        self.toggle_button = button
        close_size = 40
        self.close_button = SimpleButton(
            (screen_size[0]-close_size-10, 10, close_size, close_size), 
            "X", 
            font, 
            on_click=self.toggle, 
            bg=(200,60,60),
            fg=(255,255,255)
        )
        self._item_rects = []
        self._icons = {}
        icon_map = {
            "Speed": "SpeedUp.png",
            "Magnet": "RangeUp.png",
            "Strength": "StrengthUp.png",
            "Fuel Tank": "FuelUp.png",
        }
        for name, path in icon_map.items():
            try:
                img = pygame.image.load(path).convert_alpha()
                self._icons[name] = img
            except Exception:
                self._icons[name] = None

    def toggle(self):
        self.open = not self.open

    # called by game when player collects plastics
    def add_currency(self, amount):
        if amount:
            self.gold += amount

    def get_currency(self):
        return self.gold

    def handle_event(self, event):
        self.toggle_button.handle_event(event)
        if not self.open:
            return
        self.close_button.handle_event(event)
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_pos = event.pos
            for idx, item_rect in enumerate(getattr(self, "_item_rects", [])):
                if item_rect.collidepoint(mouse_pos):
                    item = self.items[idx]
                    if self.gold >= item.cost:
                        self.gold -= item.cost
                        name = item.name
                        self.inventory[name] = self.inventory.get(name, 0) + 1
                        if self.on_purchase:
                            try:
                                self.on_purchase(name)
                            except Exception:
                                pass
                    else:
                        pass

    def draw(self, surface):
        self.toggle_button.draw(surface)
        if not self.open:
            return
        panel_margin = 40
        panel_rect = pygame.Rect(panel_margin, panel_margin, surface.get_width() - panel_margin*2, surface.get_height() - panel_margin*2)
        pygame.draw.rect(surface, (235, 238, 243), panel_rect, 0, border_radius=18)
        pygame.draw.rect(surface, (35, 90, 140), panel_rect, 4, border_radius=18)
        self.close_button.draw(surface)
        title_font = pygame.font.Font(None, 40)
        title = title_font.render("Shop", True, (20, 35, 60))
        surface.blit(title, (panel_rect.left + 24, panel_rect.top + 16))
        mouse_pos = pygame.mouse.get_pos()
        grid_left = panel_rect.left + 24
        grid_top = panel_rect.top + 70
        card_w, card_h = panel_rect.width - 48, 110
        gap_x, gap_y = 0, 16
        cols = 1
        self._item_rects = []
        for idx, item in enumerate(self.items):
            row = idx // cols
            col = idx % cols
            x = grid_left + col * (card_w + gap_x)
            y = grid_top + row * (card_h + gap_y)
            card_rect = pygame.Rect(x, y, card_w, card_h)
            self._item_rects.append(card_rect)
            hovered = card_rect.collidepoint(mouse_pos)
            bg = (250, 252, 255) if hovered else (245, 248, 252)
            pygame.draw.rect(surface, bg, card_rect, 0, border_radius=14)
            pygame.draw.rect(surface, (50, 120, 180), card_rect, 2, border_radius=14)
            icon = self._icons.get(item.name)
            if icon:
                icon_surf = pygame.transform.smoothscale(icon, (72, 72))
                surface.blit(icon_surf, (card_rect.left + 12, card_rect.centery - 36))
            name_color = (25, 45, 70)
            afford = self.gold >= item.cost
            text_color = (0, 0, 0) if afford else (150, 150, 150)
            name_surf = self.font.render(item.name, True, name_color)
            cost_surf = self.font.render(f"${item.cost}", True, text_color)
            desc_surf = self.font.render(item.description, True, text_color)
            tx = card_rect.left + 100
            ty = card_rect.top + 16
            surface.blit(name_surf, (tx, ty))
            surface.blit(desc_surf, (tx, ty + 28))
            surface.blit(cost_surf, (tx, ty + 56))
        gold_text = self.font.render(f"₽{self.gold}", True, (20, 35, 60))
        inv_title = self.font.render("Inventory", True, (20, 35, 60))
        inv_x = grid_left
        inv_y = grid_top + len(self.items) * (card_h + gap_y) + 20
        surface.blit(inv_title, (inv_x, inv_y))
        inv_y += 34
        line_h = 30
        for name, qty in self.inventory.items():
            icon = self._icons.get(name)
            if icon:
                icon_surf = pygame.transform.smoothscale(icon, (24, 24))
                surface.blit(icon_surf, (inv_x, inv_y))
            label = self.font.render(f"{name} x {qty}", True, (25, 45, 70))
            surface.blit(label, (inv_x + 30, inv_y + 2))
            inv_y += line_h
