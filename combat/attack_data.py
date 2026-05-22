"""Attack frame data definitions for each character type."""
from dataclasses import dataclass


@dataclass
class AttackData:
    name: str
    startup: int          # frames before hitbox is active
    active: int           # frames hitbox is active
    recovery: int         # frames after hitbox, cannot act
    damage: float
    knockback_force: float
    knockback_angle: float  # degrees (0=right, 90=up)
    self_recoil_x: float
    hitbox_offset_x: float  # relative to character center
    hitbox_offset_y: float  # relative to character center (y-axis down)
    hitbox_width: float
    hitbox_height: float


ATTACKS = {
    "sword": AttackData(
        name="slash", startup=8, active=6, recovery=12,
        damage=12, knockback_force=8, knockback_angle=15,
        self_recoil_x=2.5,
        hitbox_offset_x=40, hitbox_offset_y=-30,
        hitbox_width=80, hitbox_height=40
    ),
    "shield": AttackData(
        name="parry", startup=3, active=20, recovery=15,
        damage=0, knockback_force=0, knockback_angle=0,
        self_recoil_x=0,
        hitbox_offset_x=0, hitbox_offset_y=0,
        hitbox_width=0, hitbox_height=0
    ),
    "spin": AttackData(
        name="spin", startup=4, active=12, recovery=8,
        damage=8, knockback_force=10, knockback_angle=0,
        self_recoil_x=4.0,
        hitbox_offset_x=-50, hitbox_offset_y=-50,
        hitbox_width=100, hitbox_height=100
    ),
}

# Direction modifiers from W/S input
DIR_MOD_UP = 30    # degrees added when pressing W
DIR_MOD_DOWN = -20  # degrees added when pressing S
