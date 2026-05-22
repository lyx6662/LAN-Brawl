"""Result screen: win/lose with play again option."""
import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_BG, COLOR_WHITE,
    COLOR_GRAY, COLOR_DARK_GRAY
)


class ResultScreen:
    """Shown when a player loses all stocks."""

    def __init__(self, winner_id, is_local_player):
        self.winner_id = winner_id
        self.is_local_player = is_local_player
        self.font_title = pygame.font.SysFont("Arial", 56, bold=True)
        self.font_menu = pygame.font.SysFont("Arial", 32)
        self.font_small = pygame.font.SysFont("Arial", 20)
        self.selected = 0
        self.options = ["Play Again", "Quit"]
        self.frame = 0

    def handle_event(self, event):
        pass

    def update(self, dt):
        self.frame += 1

    def draw(self, screen):
        screen.fill(COLOR_BG)

        # Result text
        if self.is_local_player:
            text = "YOU WIN!"
            color = (100, 255, 100)
        else:
            text = "YOU LOSE"
            color = (255, 100, 100)

        title = self.font_title.render(text, True, color)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 150))

        winner_text = self.font_menu.render(f"Player {self.winner_id + 1} Wins!", True, COLOR_WHITE)
        screen.blit(winner_text, (SCREEN_WIDTH // 2 - winner_text.get_width() // 2, 240))

        # Options
        for i, option in enumerate(self.options):
            if i == self.selected:
                color = COLOR_WHITE
                prefix = "> "
                bar_rect = pygame.Rect(SCREEN_WIDTH // 2 - 120, 350 + i * 55, 240, 45)
                pygame.draw.rect(screen, (50, 50, 70), bar_rect, border_radius=5)
                pygame.draw.rect(screen, (100, 100, 140), bar_rect, 2, border_radius=5)
            else:
                color = COLOR_GRAY
                prefix = "  "

            text = self.font_menu.render(prefix + option, True, color)
            screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, 355 + i * 55))

        # Controls
        hint = self.font_small.render("W/S or Up/Down: Navigate  J/Enter: Select", True, COLOR_DARK_GRAY)
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 50))
