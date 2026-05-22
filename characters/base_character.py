"""Base character class with state machine and common logic."""
import pygame
from abc import ABC, abstractmethod
from config import (
    CHAR_WIDTH, CHAR_HEIGHT, DEFAULT_STOCKS, JUMP_FORCE,
    RESPAWN_INVULN_FRAMES, SCREEN_WIDTH, SCREEN_HEIGHT, InputBits
)
from physics.hitbox import Hitbox, Hurtbox
from combat.attack_data import ATTACKS
from utils.timer import FrameTimer


# Character states
IDLE = "IDLE"
WALKING = "WALKING"
JUMPING = "JUMPING"
FALLING = "FALLING"
ATTACKING = "ATTACKING"
HITSTUN = "HITSTUN"
KNOCKED_BACK = "KNOCKED_BACK"
SHIELDED = "SHIELDED"
DEAD = "DEAD"


class BaseCharacter(ABC):
    """Abstract base character with state machine."""

    def __init__(self, player_id, char_type, x, y, color):
        self.player_id = player_id
        self.char_type = char_type
        self.x = float(x)
        self.y = float(y)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.width = CHAR_WIDTH
        self.height = CHAR_HEIGHT
        self.facing = 1 if player_id == 0 else -1
        self.damage_pct = 0.0
        self.state = IDLE
        self.on_ground = False
        self.alive = True
        self.stocks = DEFAULT_STOCKS
        self.color = color
        self.attack_hitbox = None
        self.attack_data = ATTACKS.get(char_type)
        self.attack_frame = 0
        self.attack_duration = 0
        self.state_timer = FrameTimer()
        self.invuln_timer = FrameTimer()
        self.hitstun_timer = FrameTimer()
        self.spawn_x = float(x)
        self.spawn_y = float(y)

    def update(self, input_bits, opponent, physics_engine, platforms):
        """Main per-frame update."""
        if self.state == DEAD:
            return

        # Update facing towards opponent when not attacking
        if self.state not in (ATTACKING, HITSTUN, KNOCKED_BACK, SHIELDED):
            if opponent and opponent.state != DEAD:
                self.facing = 1 if self.x < opponent.x else -1

        # Invulnerability countdown
        if self.invuln_timer.is_active:
            self.invuln_timer.tick()

        # State machine
        if self.state == HITSTUN or self.state == KNOCKED_BACK:
            self._update_hitstun(physics_engine, platforms)
        elif self.state == SHIELDED:
            self._update_shield(input_bits)
        elif self.state == ATTACKING:
            self._update_attack(input_bits, physics_engine, platforms)
        else:
            self._update_normal(input_bits, physics_engine, platforms)

    def _update_normal(self, input_bits, physics_engine, platforms):
        """Update in IDLE, WALKING, JUMPING, FALLING states."""
        # Movement
        physics_engine.apply_movement(self, input_bits)

        # Jump
        if (input_bits & InputBits.JUMP) and self.on_ground:
            self.vel_y = JUMP_FORCE
            self.on_ground = False
            self.state = JUMPING

        # Attack
        if input_bits & InputBits.ATTACK:
            self.start_attack()
            return

        # Shield (only for shield character, but base handles the input)
        if input_bits & InputBits.DOWN and self.char_type == "shield" and self.on_ground:
            self.start_shield()
            return

        # Physics
        physics_engine.apply_gravity(self)
        physics_engine.apply_friction(self)
        physics_engine.integrate(self)
        landed = physics_engine.resolve_platform_collisions(self, platforms)

        # State transitions
        if self.on_ground:
            if abs(self.vel_x) > 0.5:
                self.state = WALKING
            else:
                self.state = IDLE
        else:
            if self.vel_y < 0:
                self.state = JUMPING
            else:
                self.state = FALLING

        if not self.on_ground and self.vel_y >= 0:
            self.on_ground = False

    def _update_hitstun(self, physics_engine, platforms):
        """Update during hitstun/knockback."""
        physics_engine.apply_gravity(self)
        physics_engine.apply_friction(self)
        physics_engine.integrate(self)
        physics_engine.resolve_platform_collisions(self, platforms)

        if self.hitstun_timer.tick():
            if self.on_ground:
                self.state = IDLE
            else:
                self.state = FALLING
            self.attack_hitbox = None

    def _update_shield(self, input_bits):
        """Update during shield/parry state."""
        self.state_timer.tick()
        if not self.state_timer.is_active:
            # Parry window ended, enter recovery
            self.state = IDLE

    def _update_attack(self, input_bits, physics_engine, platforms):
        """Update during attack animation."""
        self.attack_frame += 1
        physics_engine.apply_gravity(self)
        physics_engine.apply_friction(self)
        physics_engine.integrate(self)
        physics_engine.resolve_platform_collisions(self, platforms)

        if self.attack_frame >= self.attack_duration:
            self.attack_hitbox = None
            self.state = IDLE if self.on_ground else FALLING

    def start_attack(self):
        """Begin attack animation. Subclasses create specific hitboxes."""
        if self.state == ATTACKING:
            return
        self.state = ATTACKING
        self.attack_frame = 0
        ad = self.attack_data
        self.attack_duration = ad.startup + ad.active + ad.recovery

        # Create hitbox (positioned relative to character)
        ox = ad.hitbox_offset_x * self.facing
        if self.facing == -1:
            ox -= ad.hitbox_width
        hx = self.x + ox
        hy = self.y - self.height + ad.hitbox_offset_y

        if ad.hitbox_width > 0 and ad.hitbox_height > 0:
            self.attack_hitbox = Hitbox(
                self.player_id, hx, hy,
                ad.hitbox_width, ad.hitbox_height,
                ad.damage, ad.knockback_force, ad.knockback_angle
            )
        else:
            self.attack_hitbox = None

        self._on_attack_start()

    def start_shield(self):
        """Enter parry/shield stance. Override in shield character."""
        pass

    def _on_attack_start(self):
        """Hook for subclasses to add attack startup behavior."""
        pass

    def apply_knockback(self, kb_x, kb_y):
        """Apply knockback velocity."""
        self.vel_x = kb_x
        self.vel_y = kb_y
        self.state = KNOCKED_BACK
        self.on_ground = False

    def apply_hitstun(self, frames):
        """Apply hitstun duration."""
        self.hitstun_timer.reset(frames)

    def take_damage(self, amount):
        """Increase damage percentage."""
        self.damage_pct += amount

    def check_death(self):
        """Check if character is out of bounds."""
        from config import BLAST_ZONE_MARGIN, SCREEN_WIDTH, SCREEN_HEIGHT
        left = -BLAST_ZONE_MARGIN
        right = SCREEN_WIDTH + BLAST_ZONE_MARGIN
        top = -BLAST_ZONE_MARGIN
        bottom = SCREEN_HEIGHT + BLAST_ZONE_MARGIN
        if self.x < left or self.x > right or self.y < top or self.y > bottom:
            self.alive = False
            self.stocks -= 1
            self.state = DEAD
            return True
        return False

    def respawn(self):
        """Respawn at spawn point."""
        if self.stocks <= 0:
            return
        self.x = self.spawn_x
        self.y = self.spawn_y
        self.vel_x = 0
        self.vel_y = 0
        self.damage_pct = 0
        self.state = IDLE
        self.alive = True
        self.on_ground = False
        self.attack_hitbox = None
        self.invuln_timer.reset(RESPAWN_INVULN_FRAMES)

    def get_hurtbox(self):
        """Return hurtbox at current position."""
        return Hurtbox(
            self.player_id,
            self.x - self.width // 2,
            self.y - self.height,
            self.width,
            self.height
        )

    def get_rect(self):
        """Get the character's bounding rect."""
        return pygame.Rect(
            self.x - self.width // 2,
            self.y - self.height,
            self.width,
            self.height
        )

    @abstractmethod
    def draw(self, surface, offset=(0, 0)):
        """Draw the character. Subclasses implement visuals."""
        pass

    def serialize(self):
        """Serialize to dict for network transmission."""
        return {
            "id": self.player_id,
            "char_type": self.char_type,
            "x": round(self.x, 1),
            "y": round(self.y, 1),
            "vel_x": round(self.vel_x, 2),
            "vel_y": round(self.vel_y, 2),
            "damage": round(self.damage_pct, 1),
            "state": self.state,
            "facing": self.facing,
            "on_ground": self.on_ground,
            "stocks": self.stocks,
            "alive": self.alive,
            "attack_frame": self.attack_frame,
        }

    @classmethod
    def deserialize(cls, data):
        """Reconstruct character from dict. Returns appropriate subclass."""
        from characters.character_sword import CharacterSword
        from characters.character_shield import CharacterShield
        from characters.character_spin import CharacterSpin

        char_map = {
            "sword": CharacterSword,
            "shield": CharacterShield,
            "spin": CharacterSpin,
        }

        char_type = data["char_type"]
        klass = char_map.get(char_type, CharacterSword)
        char = klass(data["id"], data["x"], data["y"])
        char.vel_x = data["vel_x"]
        char.vel_y = data["vel_y"]
        char.damage_pct = data["damage"]
        char.state = data["state"]
        char.facing = data["facing"]
        char.on_ground = data["on_ground"]
        char.stocks = data["stocks"]
        char.alive = data["alive"]
        char.attack_frame = data.get("attack_frame", 0)

        # Reconstruct hitbox if attacking
        if char.state == ATTACKING and char.attack_data:
            ad = char.attack_data
            if char.attack_frame >= ad.startup and char.attack_frame < ad.startup + ad.active:
                ox = ad.hitbox_offset_x * char.facing
                if char.facing == -1:
                    ox -= ad.hitbox_width
                hx = char.x + ox
                hy = char.y - char.height + ad.hitbox_offset_y
                if ad.hitbox_width > 0:
                    char.attack_hitbox = Hitbox(
                        char.player_id, hx, hy,
                        ad.hitbox_width, ad.hitbox_height,
                        ad.damage, ad.knockback_force, ad.knockback_angle
                    )

        return char
