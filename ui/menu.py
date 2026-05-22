"""Main menu screen."""
import pygame
import math
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_UI_TEXT, COLOR_BG,
    COLOR_DARK_GRAY, COLOR_GRAY, COLOR_WHITE
)


class MenuScreen:
    """Main menu: Host Game / Join Game / Quit."""

    def __init__(self):
        self.font_title = pygame.font.SysFont("Arial", 64, bold=True)
        self.font_menu = pygame.font.SysFont("Arial", 36)
        self.font_small = pygame.font.SysFont("Arial", 20)
        self.selected = 0
        self.options = ["Host Game", "Join Game", "Quit"]
        self.frame = 0

    def handle_event(self, event):
        pass

    def update(self, dt):
        self.frame += 1

    def get_input(self):
        """Check for menu input. Returns selected index or -1."""
        keys = pygame.key.get_pressed()
        return -1

    def draw(self, screen):
        screen.fill(COLOR_BG)

        # Animated background shapes
        t = self.frame * 0.02
        for i in range(5):
            x = int(SCREEN_WIDTH * (0.2 + 0.15 * i) + math.sin(t + i) * 30)
            y = int(SCREEN_HEIGHT * 0.3 + math.cos(t * 0.7 + i * 2) * 50)
            size = 30 + i * 10
            alpha = 30 + i * 5
            s = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            pygame.draw.circle(s, (60, 60, 80, alpha), (size, size), size)
            screen.blit(s, (x - size, y - size))

        # Title
        title = self.font_title.render("LAN BRAWL", True, COLOR_WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 120))

        # Subtitle
        sub = self.font_small.render("2-Player LAN Fighting Game", True, COLOR_GRAY)
        screen.blit(sub, (SCREEN_WIDTH // 2 - sub.get_width() // 2, 200))

        # Menu options
        for i, option in enumerate(self.options):
            if i == self.selected:
                color = COLOR_WHITE
                prefix = "> "
                # Highlight bar
                bar_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, 300 + i * 60, 300, 45)
                pygame.draw.rect(screen, (50, 50, 70), bar_rect, border_radius=5)
                pygame.draw.rect(screen, (100, 100, 140), bar_rect, 2, border_radius=5)
            else:
                color = COLOR_GRAY
                prefix = "  "

            text = self.font_menu.render(prefix + option, True, color)
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 305 + i * 60))

        # Controls hint
        hint = self.font_small.render("W/S or Up/Down: Navigate  J/Enter/Space: Select", True, COLOR_DARK_GRAY)
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 50))
