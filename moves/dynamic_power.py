from random import random
from moves.base import DamagingMove
from core.status import Sleep, Poison, BadlyPoisoned, Paralysis
from utils.decorators import register_move
from utils.enums_data import MoveBase

# * Eruption and Water Spout
class UserHPBasedMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        attacker_current_hp = attacker.stats.current_hp
        attacker_max_hp = attacker.stats.max_hp

        calculated_power = (150 * attacker_current_hp) // attacker_max_hp
        return calculated_power if calculated_power > 1 else 1

# * Crush Grip and Wring Out
class TargetHPBasedMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        target_current_hp = defender.stats.current_hp
        target_max_hp = defender.stats.max_hp

        calculated_power = 120 * (target_current_hp // target_max_hp)

        return calculated_power if calculated_power > 1 else 1
    
class UserLowHPMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)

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

@register_move("gyro-ball")
class GyroBall(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        try:
            attacker_spd = attacker.stats.get_modified_stat(attacker.stats.speed, "spd")
            defender_spd = defender.stats.get_modified_stat(defender.stats.speed, "spd")
            return min(150, ((25 * defender_spd) // attacker_spd) + 1)
        except ZeroDivisionError:
            return 1
    
@register_move("electro-ball")
class ElectroBall(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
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

@register_move("heavy-slam")
@register_move("heat-crash")
class HeavySlam(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        attacker_weight = attacker.stats.current_weight
        defender_weight = defender.stats.current_weight

        if attacker.stats.current_weight == 0:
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

@register_move("low-kick")  
class LowKick(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        defender_weight = defender.stats.current_weight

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

@register_move("magnitude")    
class Magnitude(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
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

@register_move("grav-apple")
class GravApple(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if battle.field_flags.gravity:
            return self.base_power * 1.5
        return self.base_power

@register_move("revenge")
class Revenge(DamagingMove):
    def __init__(
            self, name, move_type, category, pp=0,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, base_power=0, effect_overrides=None,
            makes_contact=True, bases=None):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target, accuracy,
            base_power, effect_overrides, makes_contact,
            bases)
        
    def get_base_power(self, attacker, defender, battle):
        if attacker.battle_flags.was_hit:
            return self.base_power * 2
        return self.base_power

@register_move("assurance")    
class Assurance(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if defender.battle_flags.was_hit:
            return self.base_power * 2
        return self.base_power  

# * Stored Power and Power Trip
class StatChangeScalingMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        final_power = self.base_power

        current_stat_changes = attacker.stats.stat_changes

        for change in current_stat_changes.values():
            if change > 0:
                final_power += (20 * change)

        return final_power
    
@register_move("punishment")
class Punishment(StatChangeScalingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        final_power = self.base_power

        current_stat_changes = defender.stats.stat_changes

        for change in current_stat_changes.values():
            if change < 0:
                final_power += (20 * change)

        return final_power
    
@register_move("return")
class Return(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        return max(1, int(attacker.stats.friendship / 2.5))

@register_move("frustration") 
class Frustration(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        return max(1, int((255 - attacker.stats.friendship) / 2.5))
    
@register_move("psywave")
class Psywave(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        return attacker.stats.level * random(0.5, 1.5)

@register_move("brine")
class Brine(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if defender.stats.current_hp <= defender.stats.max_hp // 2:
            return 2 * self.base_power
        
        return self.base_power
    
@register_move("wake-up-slap")
class WakeUpSlap(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if isinstance(defender.status.status, Sleep):
            return 2 * self.base_power    
        
        return self.base_power
    
@register_move("venoshock")
@register_move("barb-barrage")
class Venoshock(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if isinstance(defender.status.status, Poison) or isinstance(defender.status.status, BadlyPoisoned):
            return 2 * self.base_power    
        
        return self.base_power
    
@register_move("hex")
@register_move("infernal-parade")
class Hex(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if not defender.status.status:
            return 2 * self.base_power    
        
        return self.base_power
    
@register_move("trump-card")
class TrumpCard(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if self.current_pp >= 4:
            return 40
        elif self.current_pp == 3:
            return 50
        elif self.current_pp == 2:
            return 60
        elif self.current_pp == 1:
            return 80
        else:
            return 200
        
@register_move("grass-knot")
class GrassKnot(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if defender.stats.current_weight >= 200:
            return 120
        elif defender.stats.current_weight >= 100:
            return 100
        elif defender.stats.current_weight >= 50:
            return 80
        elif defender.stats.current_weight >= 25:
            return 60
        elif defender.stats.current_weight >= 10:
            return 40
        else:
            return 20
        
@register_move("acrobatics")
class Acrobatics(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if not attacker.held_item:
            return 2 * self.base_power
        
        return self.base_power
    
@register_move("fury-cutter")
class FuryCutter(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        state = attacker.battle_flags.effects["fury_cutter"]
        
        print("Fury Cutter's current counter:", state["counter"])
        print("Fury Cutter's current power:", state["current_power"])
        return state["current_power"]
    
    def execute(self, attacker, defender, battle, **kwargs):
        fury_cutter_state = {
            "counter": 1,
            "current_power": 40
        }

        if attacker.battle_flags.effects.get("fury_cutter", None):
            if not attacker.battle_flags.effects["fury_cutter"]["counter"] == 3:
                attacker.battle_flags.effects["fury_cutter"]["counter"] += 1
                attacker.battle_flags.effects["fury_cutter"]["current_power"] *= 2
        else:
            attacker.battle_flags.effects["fury_cutter"] = fury_cutter_state

        super().execute(attacker, defender, battle, **kwargs)

class SmellingSalts(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if isinstance(defender.status.status, Paralysis):
            return 2 * self.base_power
        
        return self.base_power
        
    def execute(self, attacker, defender, battle, **kwargs):
        success = super().execute(attacker, defender, battle, **kwargs)

        if not success:
            return
        
        if isinstance(defender.status.status, Paralysis):
            defender.status.status = None
            print(f"{defender.name} was cured of paralysis!")

@register_move("stomping-tantrum")
@register_move("temper-flare")
class StompingTantrum(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if attacker.move_failed_last_turn:
            return 2 * self.base_power
        
        return self.base_power
    
class DoubledIfLastMove(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        actions = battle.turn_manager.action_manager.actions

        # TODO: Expand in doubles
        if not actions:
            return 2 * self.base_power
        
        return self.base_power
    
@register_move("lash-out")
class LashOut(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        if attacker.battle_flags.stats_dropped:
            return 2 * self.base_power
        
        return self.base_power
    
@register_move("last-respects")
class LastRespects(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        trainer = battle.get_trainer_of(attacker)

        if trainer.battle_flags.stats_dropped:
            return self.base_power + (50 * min(trainer.faint_count, 100))
        
        return self.base_power
    
@register_move("rage-fist")
class RageFist(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        times_hit = defender.battle_flags.times_hit

        return self.base_power + (50 * min(times_hit, 6))

@register_move("fickle-beam")   
class FickleBeam(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        chance = random(0, 100)

        if chance <= 30:
            return 2 * self.base_power
        
        return self.base_power
    
@register_move("hard-press")
class HardPress(DamagingMove):
    def __init__(
            self, name, move_type, category, pp,
            crit_rate=0, priority=0, target="opponent",
            accuracy=100, bases=None, base_power=0,
            effect_overrides=None, makes_contact=False):
        super().__init__(
            name, move_type, category, pp,
            crit_rate, priority, target,
            accuracy, bases, base_power,
            effect_overrides, makes_contact)
        
    def get_base_power(self, attacker, defender, battle):
        return 100 * (defender.stats.current_hp // defender.stats.max_hp)