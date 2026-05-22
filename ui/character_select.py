"""Character selection screen."""
import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_BG, COLOR_UI_TEXT,
    COLOR_SWORD_CHAR, COLOR_SWORD_WEAPON,
    COLOR_SHIELD_CHAR, COLOR_SHIELD_EQUIP,
    COLOR_SPIN_CHAR, COLOR_SPIN_AURA,
    COLOR_WHITE, COLOR_GRAY, COLOR_DARK_GRAY
)


class CharacterSelectScreen:
    """Character selection: 3 cards, navigate with A/D, confirm with J."""

    def __init__(self):
        self.font_title = pygame.font.SysFont("Arial", 42, bold=True)
        self.font_name = pygame.font.SysFont("Arial", 32, bold=True)
        self.font_desc = pygame.font.SysFont("Arial", 18)
        self.font_small = pygame.font.SysFont("Arial", 20)
        self.selected = 0
        self.confirmed = False
        self.opponent_confirmed = False
        self.opponent_char = None
        self.frame = 0

        self.characters = [
            {
                "type": "sword",
                "name": "Sword",
                "color": COLOR_SWORD_CHAR,
                "desc": ["Forward slash attack", "Medium range, high damage", "W/S tilt knockback angle"],
            },
            {
                "type": "shield",
                "name": "Shield",
                "color": COLOR_SHIELD_CHAR,
                "desc": ["Parry & reflect stance", "Reflects enemy attacks", "1.2x reflected knockback"],
            },
            {
                "type": "spin",
                "name": "Spin",
                "color": COLOR_SPIN_CHAR,
                "desc": ["360 degree area attack", "Hits both sides", "Fast startup, wide range"],
            },
        ]

    def handle_event(self, event):
        pass

    def update(self, dt):
        self.frame += 1

    def get_selected_type(self):
        return self.characters[self.selected]["type"]

    def draw(self, screen):
        screen.fill(COLOR_BG)

        # Title
        title = self.font_title.render("SELECT CHARACTER", True, COLOR_WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 40))

        # Character cards
        card_width = 280
        card_height = 400
        total_width = card_width * 3 + 40 * 2
        start_x = (SCREEN_WIDTH - total_width) // 2

        for i, char in enumerate(self.characters):
            x = start_x + i * (card_width + 40)
            y = 120
            self._draw_card(screen, char, x, y, card_width, card_height, i == self.selected)

        # Confirmation status
        if self.confirmed:
            conf_text = self.font_small.render("Waiting for opponent...", True, COLOR_GRAY)
            screen.blit(conf_text, (SCREEN_WIDTH // 2 - conf_text.get_width() // 2, SCREEN_HEIGHT - 80))

        # Controls
        if not self.confirmed:
            hint = self.font_small.render("A/D or Left/Right: Select  J/Enter: Confirm", True, COLOR_DARK_GRAY)
        else:
            hint = self.font_small.render("Waiting...", True, COLOR_DARK_GRAY)
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 40))

    def _draw_card(self, screen, char, x, y, w, h, is_selected):
        # Card background
        card_rect = pygame.Rect(x, y, w, h)
        if is_selected:
            pygame.draw.rect(screen, (40, 40, 60), card_rect, border_radius=8)
            pygame.draw.rect(screen, char["color"], card_rect, 3, border_radius=8)
            # Glow
            glow = pygame.Surface((w + 10, h + 10), pygame.SRCALPHA)
            pygame.draw.rect(glow, (*char["color"], 30), (0, 0, w + 10, h + 10), border_radius=10)
            screen.blit(glow, (x - 5, y - 5))
        else:
            pygame.draw.rect(screen, (30, 30, 45), card_rect, border_radius=8)
            pygame.draw.rect(screen, (60, 60, 80), card_rect, 1, border_radius=8)

        # Character preview
        preview_x = x + w // 2
        preview_y = y + 100
        self._draw_character_preview(screen, char, preview_x, preview_y)

        # Name
        name = self.font_name.render(char["name"], True, char["color"])
        screen.blit(name, (x + w // 2 - name.get_width() // 2, y + 180))

        # Description
        for j, line in enumerate(char["desc"]):
            desc = self.font_desc.render(line, True, COLOR_GRAY)
            screen.blit(desc, (x + w // 2 - desc.get_width() // 2, y + 230 + j * 25))

        # Controls hint
        if is_selected:
            ctrl = self.font_desc.render("J to select", True, char["color"])
            screen.blit(ctrl, (x + w // 2 - ctrl.get_width() // 2, y + h - 40))

    def _draw_character_preview(self, screen, char, cx, cy):
        """Draw a preview of the character."""
        color = char["color"]
        char_type = char["type"]

        if char_type == "sword":
            # Red rectangle body
            pygame.draw.rect(screen, color, (cx - 20, cy - 30, 40, 60))
            # Head
            pygame.draw.rect(screen, color, (cx - 8, cy - 46, 16, 16))
            # Eyes
            pygame.draw.rect(screen, COLOR_WHITE, (cx + 2, cy - 42, 4, 4))
            # Sword
            points = [(cx + 20, cy - 15), (cx + 50, cy - 5), (cx + 20, cy + 5)]
            pygame.draw.polygon(screen, COLOR_SWORD_WEAPON, points)

        elif char_type == "shield":
            # Blue wider body
            pygame.draw.rect(screen, color, (cx - 25, cy - 27, 50, 55))
            # Head
            pygame.draw.rect(screen, color, (cx - 8, cy - 43, 16, 16))
            # Eyes
            pygame.draw.rect(screen, COLOR_WHITE, (cx + 4, cy - 39, 4, 4))
            # Shield
            pygame.draw.rect(screen, COLOR_SHIELD_EQUIP, (cx + 27, cy - 15, 8, 30))

        elif char_type == "spin":
            # Green circle body
            pygame.draw.circle(screen, color, (cx, cy), 20)
            # Head
            pygame.draw.circle(screen, color, (cx, cy - 30), 10)
            # Eyes
            pygame.draw.circle(screen, COLOR_WHITE, (cx + 3, cy - 31), 3)
            pygame.draw.circle(screen, COLOR_WHITE, (cx + 3, cy - 31), 1)
