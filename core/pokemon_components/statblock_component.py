from math import floor
from utils.data import NATURES, STAT_CHANGE_DESCRIPTORS
from utils.rules import WEATHER_EFFECTS

class StatBlock:
    def __init__(self, base_stats, level, evs, ivs, nature, friendship, weight, owner):
        self.base_stats = base_stats
        self.stat_changes = {
            "attack": 0,
            "defense": 0,
            "special-attack": 0,
            "special-defense": 0,
            "speed": 0,
            "accuracy": 0,
            "evasion": 0,
        }
        self.crit_stage = 0

        self.level = level
        self.ivs = ivs or {"hp": 31, "atk": 31, "def": 31, "spatk": 31, "spdef": 31, "spd": 31}
        self.evs = evs or {"hp": 0, "atk": 0, "def": 0, "spatk": 0, "spdef": 0, "spd": 0}
        self.nature = nature
        self.nature_mod = NATURES.get(nature, (1.0, 1.0, 1.0 ,1.0, 1.0))
        self.owner = owner
        self.friendship = friendship

        self.original_weight = weight
        self.current_weight = weight

        self.max_hp = self.calculate_stat("hp")
        self.current_hp = self.max_hp

    @property
    def attack(self):
        if self.owner.battle_flags.has_effect("power_trick"):
            calculated_stat = self.calculate_stat("def")
        else:
            calculated_stat = self.calculate_stat("atk")
        
        if self.owner.status.is_burned():
            calculated_stat *= 0.5
        # TODO: Check for Huge Power
        return calculated_stat
    
    @property
    def defense(self):
        if self.owner.battle_flags.has_effect("power_trick"):
            calculated_stat = self.calculate_stat("atk")
        else:
            calculated_stat = self.calculate_stat("def")
            
        calculated_stat = self.get_weather_boosted_stat(calculated_stat, "def")
        return calculated_stat
    
    @property
    def special_attack(self):
        calculated_stat = self.calculate_stat("spatk")
        # TODO: Check for Solar Power
        return calculated_stat
    
    @property
    def special_defense(self):
        calculated_stat = self.calculate_stat("spdef")
        calculated_stat = self.get_weather_boosted_stat(calculated_stat, "spdef")
        return calculated_stat
    
    @property
    def speed(self):
        calculated_stat = self.calculate_stat("spd")
        if self.owner.status.is_paralyzed():
            calculated_stat *= 0.5
        # TODO: Check for speed boosting abilities (Sand Rush, Swift Swim, Chlorophyll)
        return calculated_stat

    def calculate_stat(self, stat_name: str):
        # * Calculates stats with base stat, level, IVs, EVs, and nature
        base = self.base_stats[stat_name]
        iv = self.ivs[stat_name]
        ev = self.evs[stat_name]
        level = self.level

        if stat_name == "hp":
            return floor(((2 * base + iv + (ev // 4)) * level // 100) + level + 10)
        else:
            nature_index = {"atk": 0, "def": 1, "spatk": 2, "spdef": 3, "spd": 4}
            nature_mod = self.nature_mod[nature_index[stat_name]]
            return floor((((2 * base + iv + (ev // 4)) * level // 100) + 5) * nature_mod)
        
    def modify_stat(self, stat: str, stage_change: int):
        current = self.stat_changes[stat]
        new = max(-6, min(6, current + stage_change))

        if current == new:
            direction = "higher" if stage_change > 0 else "lower"
            print(f"{self.owner.name}'s {stat.upper()} won't go any {direction}!")
        else:
            if stage_change > 0:
                self.owner.battle_flags.stats_raised = True
            else:
                self.owner.battle_flags.stats_dropped = True

            self.stat_changes[stat] = new

            change_desc = STAT_CHANGE_DESCRIPTORS.get(stage_change)
            if change_desc:
                print(f"{self.owner.name}'s {stat} {change_desc}!")
            else:
                print(f"{self.owner.name}'s {stat} was raised!")

    def get_modified_stat(self, base_stat: int, stat_name: str, ignore_buffs=False, ignore_debuffs=False):
        stage = self.stat_changes.get(stat_name, 0)
        stage = max(-6, min(6, stage))

        if (stage < 0 and ignore_debuffs) or (stage > 0 and ignore_buffs):
            return base_stat

        stage_multipliers = [2/8, 2/7, 2/6, 2/5, 2/4, 2/3, 2/2,
                            3/2, 4/2, 5/2, 6/2, 7/2, 8/2]
        return int(base_stat * stage_multipliers[stage + 6])

    def apply_stage_change(self, stat, change):
        self.stat_changes[stat] = max(-6, min (6, self.stat_changes[stat] + change))

    def get_weather_boosted_stat(self, stat_value, stat_name):
        # * Sandstorm boosts Rock types' Sp. Defense by 1.5x
        # * Snow boosts Ice types' Defense by 1.5x
        if not self.owner.battle or not self.owner.battle.weather_manager.weather:
            return stat_value
        
        weather = self.owner.battle.weather_manager.weather
        weather_rules = WEATHER_EFFECTS.get(weather.name, {})
        stat_boosts = weather_rules.get("stat_boost", {})

        for type_ in self.owner.types:
            if type_ in stat_boosts and stat_name in stat_boosts[type_]:
                stat_value *= stat_boosts[type_][stat_name]
                break

        return stat_value
    
    # * For debugging
    def to_dict(self):
        return {
            "hp": self.current_hp,
            "atk": self.attack,
            "def": self.defense,
            "spatk": self.special_attack,
            "spdef": self.special_defense,
            "spd": self.speed
        }