"""Physics engine for gravity, movement, and platform collision."""
import pygame
from config import (
    GRAVITY, MAX_FALL_SPEED, GROUND_FRICTION, AIR_FRICTION,
    MOVE_SPEED, BLAST_ZONE_MARGIN, SCREEN_WIDTH, SCREEN_HEIGHT
)


class PhysicsEngine:
    """Stateless physics engine operating on character objects."""

    def apply_gravity(self, character):
        if not character.on_ground:
            character.vel_y += GRAVITY
            if character.vel_y > MAX_FALL_SPEED:
                character.vel_y = MAX_FALL_SPEED

    def apply_movement(self, character, move_input):
        from config import InputBits
        if character.state in ("ATTACKING", "HITSTUN", "KNOCKED_BACK", "SHIELDED", "DEAD"):
            return

        speed = MOVE_SPEED
        if not character.on_ground:
            speed *= 0.7  # air control is reduced

        if move_input & InputBits.LEFT:
            character.vel_x = -speed
            if character.state != "ATTACKING":
                character.facing = -1
        elif move_input & InputBits.RIGHT:
            character.vel_x = speed
            if character.state != "ATTACKING":
                character.facing = 1

    def apply_friction(self, character):
        if character.state in ("KNOCKED_BACK", "HITSTUN"):
            friction = AIR_FRICTION
        elif character.on_ground:
            friction = GROUND_FRICTION
        else:
            friction = AIR_FRICTION
        character.vel_x *= friction
        if abs(character.vel_x) < 0.1:
            character.vel_x = 0.0

    def integrate(self, character):
        character.x += character.vel_x
        character.y += character.vel_y

    def resolve_platform_collisions(self, character, platforms):
        """Resolve platform collisions. Returns True if character landed."""
        character.on_ground = False
        landed = False
        char_rect = pygame.Rect(
            character.x - character.width // 2,
            character.y - character.height,
            character.width,
            character.height
        )

        for platform in platforms:
            plat_rect = platform.rect

            if not char_rect.colliderect(plat_rect):
                continue

            # One-way platforms: only resolve if falling onto from above
            if platform.is_one_way:
                if character.vel_y <= 0:
                    continue
                char_bottom = character.y
                plat_top = plat_rect.top
                if char_bottom - character.vel_y <= plat_top + 2:
                    character.y = plat_top
                    character.vel_y = 0
                    character.on_ground = True
                    landed = True
            else:
                # Solid platform: resolve from all sides
                overlap_top = char_rect.bottom - plat_rect.top
                overlap_bottom = plat_rect.bottom - char_rect.top
                overlap_left = char_rect.right - plat_rect.left
                overlap_right = plat_rect.right - char_rect.left

                min_overlap = min(overlap_top, overlap_bottom, overlap_left, overlap_right)

                if min_overlap == overlap_top and character.vel_y >= 0:
                    character.y = plat_rect.top
                    character.vel_y = 0
                    character.on_ground = True
                    landed = True
                elif min_overlap == overlap_bottom and character.vel_y < 0:
                    character.y = plat_rect.bottom + character.height
                    character.vel_y = 0
                elif min_overlap == overlap_left:
                    character.x = plat_rect.left - character.width // 2
                    character.vel_x = 0
                elif min_overlap == overlap_right:
                    character.x = plat_rect.right + character.width // 2
                    character.vel_x = 0

        return landed

    def check_blast_zone(self, character):
        """Check if character is outside the blast zone."""
        left = -BLAST_ZONE_MARGIN
        right = SCREEN_WIDTH + BLAST_ZONE_MARGIN
        top = -BLAST_ZONE_MARGIN
        bottom = SCREEN_HEIGHT + BLAST_ZONE_MARGIN

        return (character.x < left or character.x > right or
                character.y < top or character.y > bottom)
