"""Character A: Sword - Forward slash attack."""
import pygame
from characters.base_character import BaseCharacter, ATTACKING
from config import COLOR_SWORD_CHAR, COLOR_SWORD_WEAPON, COLOR_WHITE


class CharacterSword(BaseCharacter):
    """Sword character: red body with gold sword."""

    def __init__(self, player_id, x, y):
        super().__init__(player_id, "sword", x, y, COLOR_SWORD_CHAR)

    def _on_attack_start(self):
        pass

    def draw(self, surface, offset=(0, 0)):
        ox, oy = offset
        sx = int(self.x + ox)
        sy = int(self.y + oy)

        # Invulnerability flash
        if self.invuln_timer.is_active and self.invuln_timer.remaining % 4 < 2:
            return

        # Body
        body_rect = pygame.Rect(sx - self.width // 2, sy - self.height, self.width, self.height)
        pygame.draw.rect(surface, self.color, body_rect)

        # Head
        head_size = 16
        head_rect = pygame.Rect(sx - head_size // 2, sy - self.height - head_size + 4, head_size, head_size)
        pygame.draw.rect(surface, self.color, head_rect)

        # Eyes
        eye_y = sy - self.height - head_size + 8
        if self.facing == 1:
            pygame.draw.rect(surface, COLOR_WHITE, (sx + 2, eye_y, 4, 4))
        else:
            pygame.draw.rect(surface, COLOR_WHITE, (sx - 6, eye_y, 4, 4))

        # Sword
        if self.state == ATTACKING and self.attack_frame >= self.attack_data.startup:
            # Extended sword during attack
            sword_len = 50
            sw = 6
        else:
            sword_len = 30
            sw = 4

        sword_x = sx + self.facing * (self.width // 2)
        sword_y = sy - self.height // 2 - 5
        sword_end_x = sword_x + self.facing * sword_len

        # Sword blade (triangle)
        points = [
            (sword_x, sword_y - sw),
            (sword_end_x, sword_y),
            (sword_x, sword_y + sw),
        ]
        pygame.draw.polygon(surface, COLOR_SWORD_WEAPON, points)

        # Attack arc effect
        if self.state == ATTACKING and self.attack_frame >= self.attack_data.startup:
            arc_progress = (self.attack_frame - self.attack_data.startup) / max(1, self.attack_data.active)
            arc_alpha = int(200 * (1 - arc_progress))
            if arc_alpha > 0:
                arc_surface = pygame.Surface((80, 80), pygame.SRCALPHA)
                arc_rect = pygame.Rect(0, 0, 80, 80)
                start_angle = -0.5 if self.facing == 1 else 2.5
                end_angle = start_angle + 1.5 * self.facing
                pygame.draw.arc(arc_surface, (255, 200, 50, arc_alpha),
                                arc_rect, start_angle, end_angle, 3)
                blit_x = sx - 40 + self.facing * 20
                blit_y = sy - self.height - 20
                surface.blit(arc_surface, (blit_x, blit_y))
