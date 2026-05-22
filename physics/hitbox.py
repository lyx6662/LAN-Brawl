"""Hitbox and Hurtbox for collision detection."""
import pygame


class Hitbox:
    """An attack's active damage area."""

    def __init__(self, owner_id, x, y, w, h, damage, knockback_force, knockback_angle):
        self.owner_id = owner_id
        self.rect = pygame.Rect(x, y, w, h)
        self.damage = damage
        self.knockback_force = knockback_force
        self.knockback_angle = knockback_angle
        self.hit_set = set()

    def has_hit(self, target_id):
        return target_id in self.hit_set

    def register_hit(self, target_id):
        self.hit_set.add(target_id)


class Hurtbox:
    """A character's vulnerable area."""

    def __init__(self, owner_id, x, y, w, h):
        self.owner_id = owner_id
        self.rect = pygame.Rect(x, y, w, h)

    def update_position(self, x, y, w, h):
        self.rect.x = x
        self.rect.y = y
        self.rect.w = w
        self.rect.h = h


def check_hitbox_hurtbox(hitbox, hurtbox):
    """Check if a hitbox overlaps a hurtbox from a different owner."""
    if hitbox.owner_id == hurtbox.owner_id:
        return False
    if hitbox.has_hit(hurtbox.owner_id):
        return False
    return hitbox.rect.colliderect(hurtbox.rect)
