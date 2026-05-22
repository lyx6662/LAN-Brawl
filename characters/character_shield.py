"""Character B: Shield - Parry/reflect stance."""
import pygame
from characters.base_character import BaseCharacter, SHIELDED, ATTACKING
from config import COLOR_SHIELD_CHAR, COLOR_SHIELD_EQUIP, COLOR_WHITE
from utils.timer import FrameTimer


class CharacterShield(BaseCharacter):
    """Shield character: blue body with light blue shield. Parry reflects attacks."""

    def __init__(self, player_id, x, y):
        super().__init__(player_id, "shield", x, y, COLOR_SHIELD_CHAR)
        self.width = 50  # wider than default
        self.parry_flash = 0

    def start_shield(self):
        """Enter parry stance."""
        if self.state == SHIELDED:
            return
        self.state = SHIELDED
        self.state_timer.reset(23)  # 3 startup + 20 active
        self.vel_x = 0

    def _update_shield(self, input_bits):
        """Update during shield/parry state."""
        self.state_timer.tick()
        if not self.state_timer.is_active:
            self.state = "IDLE"

        if self.parry_flash > 0:
            self.parry_flash -= 1

    def on_parry(self):
        """Called when a parry succeeds."""
        self.parry_flash = 8

    def start_attack(self):
        """Shield character uses parry instead of normal attack when on ground."""
        if self.on_ground:
            self.start_shield()
        else:
            # Air attack: small shield bash
            super().start_attack()

    def draw(self, surface, offset=(0, 0)):
        ox, oy = offset
        sx = int(self.x + ox)
        sy = int(self.y + oy)

        # Invulnerability flash
        if self.invuln_timer.is_active and self.invuln_timer.remaining % 4 < 2:
            return

        # Body (wider)
        body_rect = pygame.Rect(sx - self.width // 2, sy - self.height, self.width, self.height)
        pygame.draw.rect(surface, self.color, body_rect)

        # Head
        head_size = 16
        head_rect = pygame.Rect(sx - head_size // 2, sy - self.height - head_size + 4, head_size, head_size)
        pygame.draw.rect(surface, self.color, head_rect)

        # Eyes
        eye_y = sy - self.height - head_size + 8
        if self.facing == 1:
            pygame.draw.rect(surface, COLOR_WHITE, (sx + 4, eye_y, 4, 4))
        else:
            pygame.draw.rect(surface, COLOR_WHITE, (sx - 8, eye_y, 4, 4))

        # Shield
        shield_w = 8
        shield_h = 30
        if self.state == SHIELDED:
            # Shield is active, glow
            shield_w = 12
            shield_h = 36
            # Glow effect
            glow_surface = pygame.Surface((shield_w + 16, shield_h + 16), pygame.SRCALPHA)
            pygame.draw.rect(glow_surface, (100, 150, 255, 80),
                             (0, 0, shield_w + 16, shield_h + 16), border_radius=4)
            glow_x = sx + self.facing * (self.width // 2) - (shield_w + 16) // 2
            if self.facing == -1:
                glow_x = sx - self.width // 2 - shield_w - 4
            surface.blit(glow_surface, (glow_x, sy - self.height - 8))

        shield_x = sx + self.facing * (self.width // 2 + 2)
        if self.facing == -1:
            shield_x = sx - self.width // 2 - shield_w - 2
        shield_y = sy - self.height // 2 - shield_h // 2

        shield_color = COLOR_WHITE if self.parry_flash > 0 else COLOR_SHIELD_EQUIP
        pygame.draw.rect(surface, shield_color, (shield_x, shield_y, shield_w, shield_h))
