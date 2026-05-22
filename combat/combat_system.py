"""Combat system: hit detection, damage, knockback, parry."""
import math
from dataclasses import dataclass
from config import KNOCKBACK_DAMAGE_MULTIPLIER, HITSTUN_BASE_FRAMES, HITSTUN_PER_DAMAGE, InputBits
from combat.attack_data import ATTACKS, DIR_MOD_UP, DIR_MOD_DOWN
from physics.hitbox import check_hitbox_hurtbox


@dataclass
class HitResult:
    damage: float
    knockback_x: float
    knockback_y: float
    hitstun_frames: int
    hit_position: tuple
    was_parried: bool
    attacker_id: int
    defender_id: int


class CombatSystem:
    """Processes attack collisions between players."""

    def __init__(self):
        self.hits_this_frame = []

    def check_attacks(self, players, attacker_input_map):
        """Check all active attacks against all hurtboxes.
        attacker_input_map: {player_id: input_bitmask} for W/S direction mod
        """
        self.hits_this_frame = []

        for attacker in players:
            if attacker.state != "ATTACKING" or attacker.attack_hitbox is None:
                continue
            if attacker.attack_frame < attacker.attack_data.startup:
                continue
            if attacker.attack_frame >= attacker.attack_data.startup + attacker.attack_data.active:
                continue

            for defender in players:
                if defender.player_id == attacker.player_id:
                    continue
                if defender.state == "DEAD":
                    continue

                hurtbox = defender.get_hurtbox()
                if not check_hitbox_hurtbox(attacker.attack_hitbox, hurtbox):
                    continue

                # Check for parry
                if defender.state == "SHIELDED" and defender.char_type == "shield":
                    hit_result = self._resolve_parry(attacker, defender, attacker_input_map)
                    self.hits_this_frame.append(hit_result)
                    attacker.attack_hitbox.register_hit(defender.player_id)
                    continue

                # Normal hit
                hit_result = self._resolve_hit(attacker, defender, attacker_input_map)
                self.hits_this_frame.append(hit_result)
                attacker.attack_hitbox.register_hit(defender.player_id)

        return self.hits_this_frame

    def _resolve_hit(self, attacker, defender, attacker_input_map):
        """Calculate and apply a normal hit."""
        atk_data = attacker.attack_data

        # Direction modifier
        angle = atk_data.knockback_angle
        inp = attacker_input_map.get(attacker.player_id, 0)
        if inp & InputBits.UP:
            angle += DIR_MOD_UP
        elif inp & InputBits.DOWN:
            angle += DIR_MOD_DOWN

        # Knockback scales with damage
        force = atk_data.knockback_force * (1 + defender.damage_pct * KNOCKBACK_DAMAGE_MULTIPLIER)

        # Knockback direction based on facing
        angle_rad = math.radians(angle)
        kb_x = math.cos(angle_rad) * force * attacker.facing
        kb_y = -math.sin(angle_rad) * force  # negative = up

        # Apply to defender
        defender.take_damage(atk_data.damage)
        defender.apply_knockback(kb_x, kb_y)

        # Hitstun
        hitstun = int(HITSTUN_BASE_FRAMES + defender.damage_pct * HITSTUN_PER_DAMAGE)
        defender.apply_hitstun(hitstun)

        # Self-recoil to attacker
        attacker.vel_x -= attacker.facing * atk_data.self_recoil_x

        hit_pos = (attacker.attack_hitbox.rect.centerx, attacker.attack_hitbox.rect.centery)

        return HitResult(
            damage=atk_data.damage,
            knockback_x=kb_x,
            knockback_y=kb_y,
            hitstun_frames=hitstun,
            hit_position=hit_pos,
            was_parried=False,
            attacker_id=attacker.player_id,
            defender_id=defender.player_id
        )

    def _resolve_parry(self, attacker, defender, attacker_input_map):
        """Handle a parry: reflect knockback to attacker."""
        atk_data = attacker.attack_data

        angle = atk_data.knockback_angle
        inp = attacker_input_map.get(attacker.player_id, 0)
        if inp & InputBits.UP:
            angle += DIR_MOD_UP
        elif inp & InputBits.DOWN:
            angle += DIR_MOD_DOWN

        # Reflected knockback is 1.2x
        force = atk_data.knockback_force * (1 + attacker.damage_pct * KNOCKBACK_DAMAGE_MULTIPLIER) * 1.2

        angle_rad = math.radians(angle)
        kb_x = math.cos(angle_rad) * force * attacker.facing
        kb_y = -math.sin(angle_rad) * force

        # Apply reflected knockback to attacker
        attacker.apply_knockback(kb_x, kb_y)
        hitstun = int(HITSTUN_BASE_FRAMES + attacker.damage_pct * HITSTUN_PER_DAMAGE)
        attacker.apply_hitstun(hitstun)

        # Minor recoil to defender
        defender.vel_x -= attacker.facing * 1.0

        hit_pos = (attacker.attack_hitbox.rect.centerx, attacker.attack_hitbox.rect.centery)

        return HitResult(
            damage=0,
            knockback_x=kb_x,
            knockback_y=kb_y,
            hitstun_frames=hitstun,
            hit_position=hit_pos,
            was_parried=True,
            attacker_id=attacker.player_id,
            defender_id=defender.player_id
        )
