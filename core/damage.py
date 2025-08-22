from __future__ import annotations
from typing import TYPE_CHECKING
from random import random, uniform, randint
from battle_effects.hit_check import HitCheck
from battle_effects.weather_check import WeatherCheck
from utils.data import TYPE_EFFECTIVENESS
# from utils.rules import WEATHER_EFFECTS, TERRAIN_EFFECTS, STAT_OVERRIDES

if TYPE_CHECKING:
    from core.pokemon import Pokemon
    from moves.base import DamagingMove
    from battle import Battle

hit_check = HitCheck()
weather_check = WeatherCheck()

def get_type_multiplier(move: DamagingMove, defender: Pokemon, battle: Battle):
    defender_types = defender.types

    if "freeze_dry_override" in getattr(move, "effect_overrides", []):
        multiplier = 1.0
        for dtype in defender_types:
            if dtype == "Water":
                multiplier *= 2.0
            else:
                multiplier *= TYPE_EFFECTIVENESS.get(move.get_type(battle), {}).get(dtype, 1.0)
        return multiplier
    
    if move.move_type == "Ground":
        if "ignore_flying" in getattr(move, "effect_overrides", []):
            if "Flying" in defender.types and not defender.is_grounded():
                return 1.0
            else:
                multiplier = 1.0
                for dtype in defender_types:
                    if dtype == "Flying":
                        multiplier *= 1.0
                    else:
                        multiplier *= TYPE_EFFECTIVENESS.get("Ground", {}).get(dtype, 1.0)
                return multiplier

        elif defender.is_grounded():
            multiplier = 1.0
            for dtype in defender_types:
                if dtype == "Flying":
                    multiplier *= 1.0
                else:
                    multiplier *= TYPE_EFFECTIVENESS.get("Ground", {}).get(dtype, 1.0)
            return multiplier
    
    if "flying_type_secondary" in getattr(move, "effect_overrides", []):
        combined_multiplier = 1.0
        secondary_type = "Flying"

        if not secondary_type:
            return 1.0

        for dtype in defender_types:
            m1 = TYPE_EFFECTIVENESS.get(move.get_type(battle), {}).get(dtype, 1.0)
            m2 = TYPE_EFFECTIVENESS.get(secondary_type, {}).get(dtype, 1.0)
            
            combined_multiplier *= m1 * m2

        return combined_multiplier

    multiplier = 1.0
    for dtype in defender_types:
        effectiveness = TYPE_EFFECTIVENESS.get(move.get_type(battle), {}).get(dtype, 1.0)
        multiplier *= effectiveness
    return multiplier

def get_weather_multiplier(move_type, weather):
    from utils.rules import WEATHER_EFFECTS

    weather_data = WEATHER_EFFECTS.get(weather, {})
    type_modifiers = weather_data.get("types_modified", {})

    weather_modifier = type_modifiers.get(move_type, 1.0)
    print(weather_modifier)

    return weather_modifier

def get_terrain_multiplier(move_type, terrain):
    from utils.rules import TERRAIN_EFFECTS

    terrain_data = TERRAIN_EFFECTS.get(terrain, {})
    type_modifiers = terrain_data.get("types_modified", {})

    terrain_modifier = type_modifiers.get(move_type, 1.0)

    return terrain_modifier

def determine_stats_to_use(attacker: Pokemon, defender: Pokemon, move: DamagingMove, is_crit: bool):
    effect_overrides = getattr(move, "effect_overrides", [])
    ignore_buffs = is_crit or "ignore_defense_buffs" in effect_overrides
    ignore_debuffs = is_crit

    for override in effect_overrides:
        from utils.rules import STAT_OVERRIDES

        if override in STAT_OVERRIDES:
            """
                * Foul Play uses the defender's attack stat and its current stage during calculation
                * atk_stat_owner ensures that we are getting the correct stat and current stage from the correct pokemon
                * Every other override (Foul Play and Body Press) is the usual attacker's stat vs defender's stat
            """
            rule = STAT_OVERRIDES[override]
            atk_val = rule["attacker_stat"](attacker, defender)
            atk_stage = rule["attacker_stage"]
            atk_stat_owner = attacker if rule["attacker_stage_owner"] == "attacker" else defender
            def_val = rule["defender_stat"](attacker, defender)
            def_stage = rule["defender_stage"]

            modified_atk = atk_stat_owner.stats.get_modified_stat(atk_val, atk_stage, ignore_debuffs=ignore_debuffs)
            modified_def = defender.stats.get_modified_stat(def_val, def_stage, ignore_buffs=ignore_buffs)
            return modified_atk, modified_def

    if move.category == "Physical":
        attack_stat = attacker.stats.get_modified_stat(
            attacker.stats.attack, "atk", ignore_debuffs=ignore_debuffs
            )
        
        defense_stat = defender.stats.get_modified_stat(
            defender.stats.defense, "def", ignore_buffs=ignore_buffs
            )
        
        return attack_stat, defense_stat

    if move.category == "Special":
        attack_stat = attacker.stats.get_modified_stat(
            attacker.stats.special_attack, "spatk", ignore_debuffs=ignore_debuffs
            )
        
        defense_stat = defender.stats.get_modified_stat(
            defender.stats.special_defense, "spdef", ignore_buffs=ignore_buffs
            )
        
        return attack_stat, defense_stat

    return attacker.stats.attack, defender.stats.defense

def get_crit_stage(attacker: Pokemon, move: DamagingMove):
    crit_stage = attacker.stats.crit_stage

    if getattr(move, "crit_stage", 0):
        crit_stage += move.crit_stage

    if attacker.ability == "Super Luck":
        crit_stage += 1
    
    return crit_stage

def crit_chance(crit_stage):
    if crit_stage <= 0:
        return 1 / 24
    elif crit_stage == 1:
        return 1 / 8
    elif crit_stage == 2:
        return 1 / 2
    else:
        return 1.0

def stage_to_multiplier(stage):
    stage = max(-6, min(6, stage))
    if stage > 0:
        return (3 + stage) / 3
    else:
        return 3 / (3 - stage)

def does_move_hit(attacker: Pokemon, defender: Pokemon, move: DamagingMove, battle: Battle):
    weather = getattr(battle.weather_manager.weather, "name", "Clear")
    gravity_active = battle.field_flags.gravity

    if not hit_check.semi_invulnerable_hit_check(attacker, defender, move):
        return False
    
    if hit_check.check_always_hits(attacker, defender, move):
        return True
    
    if defender.battle_flags.timed_flags["telekinesis"]["active"]:
        return True
    
    base_accuracy = weather_check.modify_accuracy(attacker, defender, move, weather)
    effective_accuracy = int((base_accuracy * (5 / 3))) if gravity_active else base_accuracy
    acc_stage = attacker.stats.stat_changes.get("accuracy", 0)
    eva_stage = defender.stats.stat_changes.get("evasion", 0)

    if "ignore_accuracy" in getattr(move, "effect_overrides", []):
        acc_stage = 0
    if "ignore_evasion" in getattr(move, "effect_overrides", []):
        eva_stage = 0

    acc_mod = stage_to_multiplier(acc_stage)
    eva_mod = stage_to_multiplier(eva_stage)

    final_accuracy = min(max(effective_accuracy * (acc_mod / eva_mod), 1), 100)
    return uniform(0, 100) <= final_accuracy

def calculate_damage(attacker: Pokemon, defender: Pokemon, move: DamagingMove, battle: Battle, **kwargs):
    weather = getattr(battle.weather_manager.weather, "name", None)
    terrain = getattr(battle.terrain_manager.terrain, "name", None)
    screens = battle.screen_manager.screens[battle.get_trainer_of(attacker)]
    crit_stage = get_crit_stage(attacker, move)
    is_crit = random() < crit_chance(crit_stage)

    # TODO: Eventually, cancel this out if defender's ability has Shell Armor or Battle Armor
    if "always_crits" in getattr(move, "effect_overrides", []):
        is_crit = True

    if "Lucky Chant" in screens:
        is_crit = False
    
    A, D = determine_stats_to_use(attacker, defender, move, is_crit)

    power = move.get_base_power(attacker, defender, battle) # TODO: Eventually, check if attacker has Sheer Force

    modifier = get_type_multiplier(move, defender, battle)
    stab_multiplier = 1.5 if move.get_type(battle) in attacker.types else 1.0
    weather_multiplier = weather_check.get_weather_multiplier(move.get_type(battle), weather)
    terrain_multiplier = get_terrain_multiplier(move.get_type(battle), terrain)
    crit_multiplier = 1.5 if is_crit else 1.0
    damage_roll = randint(85, 100) / 100

    # TODO: Add more variables once implemented (ex. weather boosts)
    damage = (((2 * attacker.stats.level / 5 + 2) * power * A / D) / 50 + 2) * modifier * weather_multiplier * terrain_multiplier * stab_multiplier * crit_multiplier * damage_roll

    if "Aurora Veil" in screens:
        damage *= 0.5
    elif "Reflect" in screens and move.category == "Physical":
        damage *= 0.5
    elif "Light Screen" in screens and move.category == "Special":
        damage *= 0.5


    return int(damage), modifier, is_crit