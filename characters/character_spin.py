"""Character C: Spin - 360 degree area attack."""
import pygame
import math
from characters.base_character import BaseCharacter, ATTACKING
from config import COLOR_SPIN_CHAR, COLOR_SPIN_AURA, COLOR_WHITE


class CharacterSpin(BaseCharacter):
    """Spin character: green circle body with aura ring attack."""

    def __init__(self, player_id, x, y):
        super().__init__(player_id, "spin", x, y, COLOR_SPIN_CHAR)
        self.radius = 20

    def _on_attack_start(self):
        pass

    def draw(self, surface, offset=(0, 0)):
        ox, oy = offset
        sx = int(self.x + ox)
        sy = int(self.y + oy)

        # Invulnerability flash
        if self.invuln_timer.is_active and self.invuln_timer.remaining % 4 < 2:
            return

        # Body (circle)
        pygame.draw.circle(surface, self.color, (sx, sy - self.height // 2), self.radius)

        # Head (smaller circle on top)
        head_y = sy - self.height - 2
        pygame.draw.circle(surface, self.color, (sx, head_y), 10)

        # Eyes
        eye_y = head_y
        if self.facing == 1:
            pygame.draw.circle(surface, COLOR_WHITE, (sx + 3, eye_y - 1), 3)
            pygame.draw.circle(surface, COLOR_WHITE, (sx + 3, eye_y - 1), 1)
        else:
            pygame.draw.circle(surface, COLOR_WHITE, (sx - 3, eye_y - 1), 3)
            pygame.draw.circle(surface, COLOR_WHITE, (sx - 3, eye_y - 1), 1)

        # Attack aura ring
        if self.state == ATTACKING and self.attack_frame >= self.attack_data.startup:
            active_frame = self.attack_frame - self.attack_data.startup
            progress = active_frame / max(1, self.attack_data.active)

            # Pulsing ring
            ring_radius = int(self.radius + 25 + 15 * math.sin(progress * math.pi))
            ring_alpha = int(180 * (1 - progress * 0.5))

            aura_surface = pygame.Surface((ring_radius * 2 + 4, ring_radius * 2 + 4), pygame.SRCALPHA)
            center = (ring_radius + 2, ring_radius + 2)
            pygame.draw.circle(aura_surface, (*COLOR_SPIN_AURA, ring_alpha), center, ring_radius, 3)
            surface.blit(aura_surface, (sx - ring_radius - 2, sy - self.height // 2 - ring_radius - 2))

        # Shadow/ground indicator
        shadow_y = sy + 2
        pygame.draw.ellipse(surface, (0, 0, 0, 80),
                            (sx - 15, shadow_y, 30, 6))
