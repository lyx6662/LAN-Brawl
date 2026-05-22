"""Screen shake, hit-stop, and flash effects."""
import random
import pygame
from config import SCREEN_WIDTH, SCREEN_HEIGHT


class ScreenEffects:
    """Manages visual effects: shake, hitstop, flash."""

    def __init__(self):
        self.shake_intensity = 0.0
        self.shake_offset_x = 0.0
        self.shake_offset_y = 0.0
        self.hitstop_frames = 0
        self.flash_alpha = 0
        self.flash_surface = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)

    def trigger_shake(self, intensity):
        self.shake_intensity = max(self.shake_intensity, intensity)

    def trigger_hitstop(self, frames):
        self.hitstop_frames = max(self.hitstop_frames, frames)

    def trigger_flash(self, alpha=100):
        self.flash_alpha = max(self.flash_alpha, alpha)

    def update(self):
        # Shake
        if self.shake_intensity > 0.5:
            self.shake_offset_x = random.uniform(-self.shake_intensity, self.shake_intensity)
            self.shake_offset_y = random.uniform(-self.shake_intensity, self.shake_intensity)
            self.shake_intensity *= 0.85
        else:
            self.shake_offset_x = 0
            self.shake_offset_y = 0
            self.shake_intensity = 0

        # Hitstop
        if self.hitstop_frames > 0:
            self.hitstop_frames -= 1

        # Flash
        if self.flash_alpha > 0:
            self.flash_alpha = max(0, self.flash_alpha - 15)

    def get_offset(self):
        return (int(self.shake_offset_x), int(self.shake_offset_y))

    def is_frozen(self):
        return self.hitstop_frames > 0

    def draw(self, surface):
        if self.flash_alpha > 0:
            self.flash_surface.fill((255, 255, 255, self.flash_alpha))
            surface.blit(self.flash_surface, (0, 0))
