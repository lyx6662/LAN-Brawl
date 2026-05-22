"""In-game HUD: damage display, stock icons, timer."""
import pygame
from config import (
    COLOR_UI_TEXT, COLOR_DAMAGE_LOW, COLOR_DAMAGE_HIGH,
    COLOR_SWORD_CHAR, COLOR_SHIELD_CHAR, COLOR_SPIN_CHAR,
    SCREEN_WIDTH, DEFAULT_STOCKS
)


CHAR_COLORS = {
    "sword": COLOR_SWORD_CHAR,
    "shield": COLOR_SHIELD_CHAR,
    "spin": COLOR_SPIN_CHAR,
}


class HUD:
    """Draws in-game HUD elements."""

    def __init__(self):
        self.font_large = None
        self.font_medium = None
        self.font_small = None
        self._initialized = False

    def _init_fonts(self):
        if self._initialized:
            return
        self.font_large = pygame.font.SysFont("Arial", 48, bold=True)
        self.font_medium = pygame.font.SysFont("Arial", 28, bold=True)
        self.font_small = pygame.font.SysFont("Arial", 18)
        self._initialized = True

    def draw(self, surface, player1, player2):
        self._init_fonts()

        # Player 1 (left side)
        self._draw_player_info(surface, player1, 30, "left")
        # Player 2 (right side)
        self._draw_player_info(surface, player2, SCREEN_WIDTH - 30, "right")

        # Center divider
        pygame.draw.line(surface, (60, 60, 80),
                         (SCREEN_WIDTH // 2, 10), (SCREEN_WIDTH // 2, 80), 2)

    def _draw_player_info(self, surface, player, x, side):
        # Damage percentage
        damage = int(player.damage_pct)
        # Color interpolation based on damage
        t = min(1.0, damage / 100.0)
        r = int(COLOR_DAMAGE_LOW[0] + (COLOR_DAMAGE_HIGH[0] - COLOR_DAMAGE_LOW[0]) * t)
        g = int(COLOR_DAMAGE_LOW[1] + (COLOR_DAMAGE_HIGH[1] - COLOR_DAMAGE_LOW[1]) * t)
        b = int(COLOR_DAMAGE_LOW[2] + (COLOR_DAMAGE_HIGH[2] - COLOR_DAMAGE_LOW[2]) * t)
        color = (r, g, b)

        dmg_text = self.font_large.render(f"{damage}%", True, color)
        if side == "left":
            surface.blit(dmg_text, (x, 15))
        else:
            surface.blit(dmg_text, (x - dmg_text.get_width(), 15))

        # Stock icons
        char_color = CHAR_COLORS.get(player.char_type, (200, 200, 200))
        stock_y = 70
        for i in range(player.stocks):
            if side == "left":
                sx = x + i * 25
            else:
                sx = x - (i + 1) * 25
            # Small character icon
            pygame.draw.circle(surface, char_color, (sx + 8, stock_y), 8)
            pygame.draw.rect(surface, char_color, (sx + 3, stock_y + 6, 10, 12))

        # Player label
        label = self.font_small.render(f"P{player.player_id + 1}", True, COLOR_UI_TEXT)
        if side == "left":
            surface.blit(label, (x, 0))
        else:
            surface.blit(label, (x - label.get_width(), 0))
