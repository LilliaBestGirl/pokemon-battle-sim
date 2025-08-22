from random import random
from .base import DamagingMove

# * Eruption and Water Spout
class UserHPBasedMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        attacker_current_hp = attacker.stats.current_hp
        attacker_max_hp = attacker.stats.max_hp

        calculated_power = (150 * attacker_current_hp) // attacker_max_hp
        return calculated_power if calculated_power > 1 else 1

# * Crush Grip and Wring Out
class TargetHPBasedMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        target_current_hp = defender.stats.current_hp
        target_max_hp = defender.stats.max_hp

        calculated_power = 120 * (target_current_hp // target_max_hp)

        return calculated_power if calculated_power > 1 else 1
    
class UserLowHPMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=True, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)

    def get_base_power(self, attacker, defender, battle):
        attacker_current_hp = attacker.stats.current_hp
        attacker_max_hp = attacker.stats.max_hp

        attacker_hp_percentage = attacker_current_hp / attacker_max_hp

        if attacker_hp_percentage <= 1/48:
            return 200
        elif attacker_hp_percentage <= 1/5:
            return 150
        elif attacker_hp_percentage <= 1/4:
            return 100
        elif attacker_hp_percentage <= 1/3:
            return 80
        elif attacker_hp_percentage <= 1/2:
            return 40
        else:
            return 20
        
class FriendshipMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None,
            friendship_base="positive"):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.friendship_base = friendship_base
        
    def get_base_power(self, attacker, defender, battle):
        if self.friendship_base == "positive":
            return max(1, int(attacker.stats.friendship / 2.5))
        elif self.friendship_base == "negative":
            return max(1, int((255 - attacker.stats.friendship) / 2.5))

class GyroBall(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=True, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        try:
            attacker_spd = attacker.stats.get_modified_stat(attacker.stats.speed, "spd")
            defender_spd = defender.stats.get_modified_stat(defender.stats.speed, "spd")
            return min(150, ((25 * defender_spd) // attacker_spd) + 1)
        except ZeroDivisionError:
            return 1
    
class ElectroBall(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        attacker_spd = attacker.stats.get_modified_stat(attacker.stats.speed, "spd")
        defender_spd = defender.stats.get_modified_stat(defender.stats.speed, "spd")

        if attacker_spd == 0:
            return 40

        ratio = defender_spd / attacker_spd

        if ratio >= 1.0:
            return 40
        elif ratio >= 0.5:
            return 60
        elif ratio >= 0.33:
            return 80
        elif ratio >= 0.25:
            return 120
        else:
            return 150

class HeavySlam(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        attacker_weight = attacker.stats.weight
        defender_weight = defender.stats.weight

        if attacker.weight == 0:
            return 40
        
        ratio = defender_weight / attacker_weight

        if ratio >= 1.0:
            return 40
        elif ratio >= 0.5:
            return 60
        elif ratio >= 0.33:
            return 80
        elif ratio >= 0.25:
            return 100
        else:
            return 120
    
class LowKick(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=True, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        defender_weight = defender.stats.weight

        if defender_weight >= 200:
            return 120
        elif defender_weight >= 100:
            return 100
        elif defender_weight >= 50:
            return 80
        elif defender_weight >= 25:
            return 60
        elif defender_weight >= 10:
            return 40
        else:
            return 20
    
class Magnitude(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
        self.effect_overrides = effect_overrides or []
        self.magnitude_level = 0

    def get_base_power(self, attacker, defender, battle):
        roll = random()

        if roll < 0.05:
            self.magnitude_level = 10
            return 150
        elif roll < 0.15:
            self.magnitude_level = 9
            return 110
        elif roll < 0.35:
            self.magnitude_level = 8
            return 90
        elif roll < 0.65:
            self.magnitude_level = 7
            return 70
        elif roll < 0.85:
            self.magnitude_level = 6
            return 50
        elif roll < 0.95:
            self.magnitude_level = 5
            return 30
        else:
            self.magnitude_level = 4
            return 10
        
    def execute(self, attacker, defender, battle, **kwargs):
        print(f"Magnitude {self.magnitude_level}!")
        super().execute(attacker, defender, battle, **kwargs)

class GravApple(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=80, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        if battle.field_flags.gravity:
            return self.base_power * 1.5
        return self.base_power
    
class RevengeMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=0, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        if attacker.battle_flags.was_hit:
            return self.base_power * 2
        return self.base_power

# * Stored Power and Power Trip
class StatChangeScalingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            priority=0, target="opponent", accuracy=100,
            base_power=20, effect_overrides=None,
            makes_contact=False, bases=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy, base_power,
            effect_overrides, makes_contact, bases)
        
    def get_base_power(self, attacker, defender, battle):
        final_power = self.base_power

        current_stat_changes = attacker.stats.stat_changes

        for change in current_stat_changes.values():
            if change > 0:
                final_power += (20 * change)

        return final_power