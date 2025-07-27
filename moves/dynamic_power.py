from random import random
from .base import DynamicPowerMove

# * Eruption and Water Spout
class UserHPBasedMove(DynamicPowerMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100):
       super().__init__(name, move_type, category, pp, priority, target, accuracy)
        
    def calculate_base_power(self, attacker, defender):
        attacker_current_hp = attacker.stats.current_hp
        attacker_max_hp = attacker.stats.max_hp

        calculated_power = (150 * attacker_current_hp) // attacker_max_hp
        return calculated_power if calculated_power > 1 else 1

# * Crush Grip and Wring Out
class TargetHPBasedMove(DynamicPowerMove):
    def __init__(
            self, name, type, category, pp=0, priority=0,
            target="opponent",base_power=0, accuracy=100):
        super().__init__(
            name, type, category, pp, priority, target,
            base_power, accuracy)
        
    def calculate_base_power(self, attacker, defender):
        target_current_hp = defender.stats.current_hp
        target_max_hp = defender.stats.max_hp

        calculated_power = 120 * (target_current_hp // target_max_hp)

        return calculated_power if calculated_power > 1 else 1

class GyroBall(DynamicPowerMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            makes_contact=True):
        super().__init__(name, move_type, category, pp, priority, target, accuracy)

        self.makes_contact = makes_contact

    def calculate_base_power(self, attacker, defender):
        try:
            attacker_spd = attacker.stats.get_modified_stat(attacker.stats.speed, "spd")
            defender_spd = defender.stats.get_modified_stat(defender.stats.speed, "spd")
            return min(150, ((25 * defender_spd) // attacker_spd) + 1)
        except ZeroDivisionError:
            return 1
    
class ElectroBall(DynamicPowerMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100):
        super().__init__(name, move_type, category, pp, priority, target, accuracy)
        
    def calculate_base_power(self, attacker, defender):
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

class HeavySlam(DynamicPowerMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            makes_contact=True):
        super().__init__(name, move_type, category, pp, priority, target, accuracy)

        self.makes_contact = makes_contact
        
    def calculate_base_power(self, attacker, defender):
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
    
class LowKick(DynamicPowerMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            makes_contact=True):
        super().__init__(name, move_type, category, pp, priority, target, accuracy)

        self.makes_contact = makes_contact
        
    def calculate_base_power(self, attacker, defender):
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
    
class Magnitude(DynamicPowerMove):
    def __init__(
            self, name, move_type, category, pp,
            priority=0, target="opponent", accuracy=100,
            effect_overrides=None):
        super().__init__(
            name, move_type, category, pp,
            priority, target, accuracy)
        
        self.effect_overrides = effect_overrides or []
        self.magnitude_level = 0

    def calculate_base_power(self, attacker, defender):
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
        super().execute(attacker, defender, **kwargs)
            
# ! Depends on how well an effect override will do, may be removed  
# class FlyingPress(Move):
#     def __init__(self, name, type, category, pp=0, priority=0, target="opponent",
#                  base_power=0, accuracy=100):
#         super().__init__(
#             name, type, category, pp, priority, target,
#             base_power, accuracy)
        
#     def execute(self, attacker, defender, **kwargs):
#         return super().execute(attacker, defender, **kwargs)
    
# class FreezeDry(Move):
#     def __init__(
#             self, name, type, category, pp=0, priority=0, target="opponent",
#             base_power=0, accuracy=100):
#         super().__init__(
#             name, type, category, pp, priority, target,
#             base_power, accuracy)