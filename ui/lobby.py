"""LAN lobby screen: discovery results or waiting screen."""
import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_UI_TEXT, COLOR_BG,
    COLOR_GRAY, COLOR_WHITE, COLOR_DARK_GRAY, DISCOVERY_PORT, GAME_PORT
)


class LobbyScreen:
    """LAN lobby for hosting or joining."""

    def __init__(self, is_host, network_manager=None):
        self.is_host = is_host
        self.network_manager = network_manager
        self.font_title = pygame.font.SysFont("Arial", 42, bold=True)
        self.font_normal = pygame.font.SysFont("Arial", 28)
        self.font_small = pygame.font.SysFont("Arial", 20)
        self.selected = 0
        self.hosts = []
        self.status = "Waiting for opponent..." if is_host else "Searching for players..."
        self.connected = False
        self.frame = 0
        self.opponent_ip = None

    def handle_event(self, event):
        pass

    def update(self, dt):
        self.frame += 1

    def set_hosts(self, hosts):
        self.hosts = hosts
        if hosts and self.selected >= len(hosts):
            self.selected = 0

    def set_status(self, status):
        self.status = status

    def draw(self, screen):
        screen.fill(COLOR_BG)

        # Title
        title_text = "HOST GAME" if self.is_host else "JOIN GAME"
        title = self.font_title.render(title_text, True, COLOR_WHITE)
        screen.blit(title, (SCREEN_WIDTH // 2 - title.get_width() // 2, 60))

        if self.is_host:
            self._draw_host(screen)
        else:
            self._draw_client(screen)

        # Back hint
        hint = self.font_small.render("ESC: Back", True, COLOR_DARK_GRAY)
        screen.blit(hint, (SCREEN_WIDTH // 2 - hint.get_width() // 2, SCREEN_HEIGHT - 40))

    def _draw_host(self, screen):
        # Show local IP
        ip_text = self.font_normal.render(f"Your IP: {self.network_manager.local_ip if self.network_manager else '...'}", True, COLOR_GRAY)
        screen.blit(ip_text, (SCREEN_WIDTH // 2 - ip_text.get_width() // 2, 180))

        port_text = self.font_small.render(f"Port: {GAME_PORT}", True, COLOR_GRAY)
        screen.blit(port_text, (SCREEN_WIDTH // 2 - port_text.get_width() // 2, 220))

        # Status
        status = self.font_normal.render(self.status, True, COLOR_WHITE)
        screen.blit(status, (SCREEN_WIDTH // 2 - status.get_width() // 2, 300))

        # Animated dots
        dots = "." * (int(self.frame / 30) % 4)
        dots_text = self.font_normal.render(dots, True, COLOR_GRAY)
        screen.blit(dots_text, (SCREEN_WIDTH // 2 + status.get_width() // 2 + 5, 300))

    def _draw_client(self, screen):
        if not self.hosts:
            status = self.font_normal.render(self.status, True, COLOR_GRAY)
            screen.blit(status, (SCREEN_WIDTH // 2 - status.get_width() // 2, 300))
            dots = "." * (int(self.frame / 30) % 4)
            dots_text = self.font_normal.render(dots, True, COLOR_GRAY)
            screen.blit(dots_text, (SCREEN_WIDTH // 2 + status.get_width() // 2 + 5, 300))
        else:
            # Host list
            list_title = self.font_normal.render("Found Players:", True, COLOR_GRAY)
            screen.blit(list_title, (SCREEN_WIDTH // 2 - list_title.get_width() // 2, 160))

            for i, host in enumerate(self.hosts):
                y = 220 + i * 50
                if i == self.selected:
                    color = COLOR_WHITE
                    bar_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, y - 5, 400, 40)
                    pygame.draw.rect(screen, (50, 50, 70), bar_rect, border_radius=5)
                    pygame.draw.rect(screen, (100, 100, 140), bar_rect, 2, border_radius=5)
                    prefix = "> "
                else:
                    color = COLOR_GRAY
                    prefix = "  "

                text = self.font_normal.render(f"{prefix}{host['host_name']} ({host['ip']})", True, color)
                screen.blit(text, (SCREEN_WIDTH // 2 - text.get_width() // 2, y))

            # Instructions
            inst = self.font_small.render("W/S or Up/Down: Select  J/Enter: Challenge  ESC: Back", True, COLOR_DARK_GRAY)
            screen.blit(inst, (SCREEN_WIDTH // 2 - inst.get_width() // 2, SCREEN_HEIGHT - 80))
