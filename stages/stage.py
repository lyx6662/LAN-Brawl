"""Stage definition: platforms, blast zones, spawn points."""
import pygame
from config import (
    SCREEN_WIDTH, SCREEN_HEIGHT, COLOR_PLATFORM, COLOR_PLATFORM_TOP,
    BLAST_ZONE_MARGIN, COLOR_BG
)


class Platform:
    """A single platform."""

    def __init__(self, x, y, w, h, is_one_way=False, color=None):
        self.rect = pygame.Rect(x, y, w, h)
        self.is_one_way = is_one_way
        self.color = color or COLOR_PLATFORM


class Stage:
    """The fighting stage."""

    def __init__(self):
        self.name = "Arena"
        self.platforms = self._create_arena()
        self.spawn_points = [
            (440.0, 480.0),
            (840.0, 480.0)
        ]
        self.blast_rect = pygame.Rect(
            -BLAST_ZONE_MARGIN, -BLAST_ZONE_MARGIN,
            SCREEN_WIDTH + BLAST_ZONE_MARGIN * 2,
            SCREEN_HEIGHT + BLAST_ZONE_MARGIN * 2
        )

    def _create_arena(self):
        """Create the default arena layout."""
        platforms = []

        # Main platform (solid, wide)
        platforms.append(Platform(200, 520, 880, 30, is_one_way=False))

        # Floating platforms (one-way, can jump through from below)
        platforms.append(Platform(250, 400, 200, 15, is_one_way=True))
        platforms.append(Platform(830, 400, 200, 15, is_one_way=True))
        platforms.append(Platform(520, 300, 240, 15, is_one_way=True))

        return platforms

    def get_platforms(self):
        return self.platforms

    def get_spawn(self, player_id):
        if player_id < len(self.spawn_points):
            return self.spawn_points[player_id]
        return self.spawn_points[0]

    def draw(self, surface):
        """Draw the stage."""
        # Background
        surface.fill(COLOR_BG)

        # Background grid
        for x in range(0, SCREEN_WIDTH, 80):
            pygame.draw.line(surface, (35, 35, 50), (x, 0), (x, SCREEN_HEIGHT))
        for y in range(0, SCREEN_HEIGHT, 80):
            pygame.draw.line(surface, (35, 35, 50), (0, y), (SCREEN_WIDTH, y))

        # Platforms
        for platform in self.platforms:
            r = platform.rect
            # Platform body
            pygame.draw.rect(surface, platform.color, r)
            # Top highlight
            pygame.draw.rect(surface, COLOR_PLATFORM_TOP, (r.x, r.y, r.width, 3))
            # Edge lines
            pygame.draw.rect(surface, (80, 80, 100), r, 1)

        # Blast zone indicators (subtle red lines at edges)
        margin = 20
        # Left
        pygame.draw.line(surface, (60, 20, 20), (margin, 0), (margin, SCREEN_HEIGHT))
        # Right
        pygame.draw.line(surface, (60, 20, 20), (SCREEN_WIDTH - margin, 0), (SCREEN_WIDTH - margin, SCREEN_HEIGHT))
        # Top
        pygame.draw.line(surface, (60, 20, 20), (0, margin), (SCREEN_WIDTH, margin))
        # Bottom
        pygame.draw.line(surface, (60, 20, 20), (0, SCREEN_HEIGHT - margin), (SCREEN_WIDTH, SCREEN_HEIGHT - margin))
