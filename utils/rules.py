from copy import deepcopy
from core.status import Paralysis, Sleep
from core.effects import apply_status, boost_or_drop_stat, cause_flinch, confuse_target, plant_seed, set_entry_hazard
from core.secondary_effect import SecondaryEffect
from moves.base import DamagingMove

from moves.damaging import *
from moves.utility import *
from moves.dynamic_power import (UserHPBasedMove, TargetHPBasedMove, StatChangeScalingMove,
                                 UserLowHPMove)
from moves.multistrike import RandomMultistrikeMove, FixedMultistrikeMove, SequentialMultistrikeMove
from moves.stealing import ItemSwapMove
from moves.healing import (HealingMove, WeatherHealingMove)

from utils.enums_data import Environment

# * Consider moving everything to YAML/JSON files

WEATHER_EFFECTS = {
    "Harsh Sunlight": {
        "types_modified": {"Fire": 1.5, "Water": 0.5},
        "abilities_activated": [
            "Chlorophyll", "Solar Power", "Dry Skin", "Flower Gift", "Leaf Guard",
            "Forecast", "Protosynthesis", "Orichalcum Pulse", "Harvest"
        ],
        "weather_ball_mod": ("Fire", 100), # (Type, Power)
        "instantly_charged_moves": ["Solar Beam", "Solar Blade"],
        "boosted_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "boosted_stat_boosters": ["Growth"],
        "move_nerf_immunity": ["Hydro Steam"],
        "status_immunities": ["Frozen"],
        "lower_accuracy_moves": ["Thunder", "Hurricane"],
        "extended_by": "Heat Rock"
    },
    "Rain": {
        "types_modified": {"Fire": 0.5, "Water": 1.5},
        "abilities_activated": [
            "Dry Skin", "Forecast", "Hydration", "Swift Swim", "Rain Dish"
        ],
        "weather_ball_mod": ("Water", 100),
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "instantly_charged_moves": ["Electro Shot"],
        "bypass_accuracy_checks": [
            "Thunder", "Hurricane", "Bleakwind Storm", "Windbolt Storm", "Sandsear Storm"
            ],
        "extended_by": "Damp Rock"
    },
    "Sandstorm": {
        "weather_damage": True,
        "weather_damage_immunity": ["Ground", "Rock", "Steel"],
        "abilities_activated": ["Sand Force", "Sand Rush", "Sand Veil"],
        "stat_boost": {"Rock": {"spdef": 1.5}}, # * Multiply, not add to the stat changes
        "weather_ball_mod": ("Rock", 100),
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "boosted_healing_moves": ["Shore Up"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "extended_by": "Smooth Rock"
    },
    "Hail": {
        "weather_damage": True,
        "weather_damage_immunity": ["Ice"],
        "abilities_activated": ["Forecast", "Ice Body", "Snow Cloak", "Slush Rush", "Ice Face"],
        "weather_ball_mod": ("Ice", 100),
        "bypass_accuracy_checks": ["Blizzard"],
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "unlocked_moves": ["Aurora Veil"],
        "extended_by": "Icy Rock"
    },
    "Snow": {
        "abilities_activated": ["Forecast", "Ice Body", "Snow Cloak", "Slush Rush", "Ice Face"],
        "stat_boost": {"Ice": {"def": 1.5}}, # * Multiply, not add to the stat changes
        "weather_ball_mod": ("Ice", 100),
        "bypass_accuracy_checks": ["Blizzard"],
        "nerfed_moves": ["Solar Beam", "Solar Blade"],
        "nerfed_healing_moves": ["Moonlight", "Synthesis", "Morning Sun"],
        "unlocked_moves": ["Aurora Veil"],
        "extended_by": "Icy Rock"
    },
    "Strong Winds": {

    }
}

EXTREMELY_HARSH_SUNLIGHT = deepcopy(WEATHER_EFFECTS["Harsh Sunlight"])
EXTREMELY_HARSH_SUNLIGHT["types_modified"] = {"Fire": 1.5, "Water": 0.0}
EXTREMELY_HARSH_SUNLIGHT["overrides_normal_weather"] = True

HEAVY_RAIN = deepcopy(WEATHER_EFFECTS["Rain"])
HEAVY_RAIN["types_modified"] = {"Fire": 0.0, "Water": 1.5}
HEAVY_RAIN["overrides_normal_weather"] = True

WEATHER_EFFECTS["Extremely Harsh Sunlight"] = EXTREMELY_HARSH_SUNLIGHT
WEATHER_EFFECTS["Heavy Rain"] = HEAVY_RAIN

TERRAIN_EFFECTS = {
    "Electric Terrain": {
        "grounded_only": True,
        "boosted_types": {"Electric": 1.3}, # * 30% stronger, 50% in Gen 7
        "status_immunities": ["Asleep"],
        "moves_that_fail": ["Yawn", "Rest"],
        "boosted_moves": ["Rising Voltage", "Psyblade"],
        "terrain_pulse_mod": ("Electric", 100), # * (Type change, new base power)
        "nature_power_move": ["Thunderbolt"],
        "secret_power_secondary": SecondaryEffect(30, apply_status, status=Paralysis()),
        "abilities_activated": ["Surge Surfer", "Hadron Engine", "Quark Drive"],
        "items_activated": ["Electric Seed"],
        "camouflage_and_mimicry_type": "Electric"
    },
    "Grassy Terrain": {
        "grounded_only": True,
        "boosted_types": {"Grass": 1.3}, # * 30% stronger, 50% in Gen 7
        "nerfed_moves": ["Earthquake", "Magnitude", "Bulldoze"],
        "increased_priority": ["Grassy Glide"],
        "terrain_pulse_mod": ("Grass", 100), # * (Type change, damage multiplier)
        "nature_power_move": ["Energy Ball"],
        "secret_power_secondary": SecondaryEffect(30, apply_status, status=Sleep()),
        "abilities_activated": ["Grass Pelt"],
        "items_activated": ["Grassy Seed"],
        "camouflage_and_mimicry_type": "Grass"
    },
    "Psychic Terrain": {
        "grounded_only": True,
        "boosted_types": {"Psychic": 1.3}, # * 30% stronger, 50% in Gen 7
        "priority_moves_fail": True,
        "terrain_pulse_mod": ("Psychic", 100), # * (Type change, damage multiplier)
        "nature_power_move": ["Psychic"],
        "secret_power_secondary": SecondaryEffect(30, boost_or_drop_stat, effect_type="stat", stats={"speed": -1}),
        "items_activated": ["Psychic Seed"],
        "camouflage_and_mimicry_type": "Psychic"
    },
    "Misty Terrain": {
        "grounded_only": True,
        "nerfed_types": {"Dragon": 0.5},
        "confusion_immunity": True,
        "boosted_moves": ["Misty Explosion"],
        "status_immunities": ["Asleep", "Burned", "Poisoned", "Paralyzed", "Frozen"],
        "moves_that_fail": ["Yawn", "Rest"],
        "terrain_pulse_mod": ("Fairy", 100), # * (Type change, damage multiplier)
        "nature_power_move": ["Moonblast"],
        "secret_power_secondary": SecondaryEffect(30, boost_or_drop_stat, effect_type="stat", stats={"special-attack": -1}),
        "items_activated": ["Psychic Seed"],
        "camouflage_and_mimicry_type": "Psychic"
    }
}

PROTECTION_RULES = {
    "Protect": {
        "condition": "always",
        "scope": "self",
        "extra_effect": None,
    },
    "Detect": {
        "condition": "always",
        "scope": "self",
        "extra_effect": None,
    },
    "Spiky Shield": {
        "condition": "always",
        "scope": "self",
        "extra_effect": "deals_damage_on_contact"
    },
    "Baneful Bunker": {
        "condition": "damaging_only",
        "scope": "self",
        "extra_effect": "poisons_on_contact"
    },
    "Burning Bulwark": {
        "condition": "damaging_only",
        "scope": "self",
        "extra_effect": "burns_on_contact"
    },
    "King's Shield": {
        "condition": "damaging_only",
        "scope": "self",
        "extra_effect": "lowers_attack_on_contact"
    },
    "Obstruct": {
        "condition": "damaging_only",
        "scope": "self",
        "extra_effect": "lowers_defense_on_contact"
    },
    "Silk Trap": {
        "condition": "damaging_only",
        "scope": "self",
        "extra_effect": "lowers_speed_on_contact"
    },
    "Crafty Shield": {
        "condition": "status_only",
        "scope": "team",
        "extra_effect": None
    },
    "Mat Block": {
        "condition": "damaging_only",
        "scope": "team",
        "extra_effect": None
    },
    "Wide Guard": {
        "condition": "spread_only",
        "scope": "team",
        "extra_effect": None,
    },
    "Quick Guard": {
        "condition": "priority_only",
        "scope": "team",
        "extra_effect": None,
    }
}

NATURE_POWER_MOVES = {
    (Environment.BUILDING, Environment.URBAN, Environment.GYM, Environment.BATTLEFIELD, Environment.LINK_BATTLE): "Tri Attack",
    (Environment.CAVE,): "Power Gem",
    (Environment.SAND, Environment.ROCK, Environment.DEN, Environment.CROWN_TUNDRA): "Earth Power",
    (Environment.WATER,): "Hydro Pump",
    (Environment.SNOW, Environment.ICE): "Ice Beam",
    (Environment.BRIDGE,): "Air Slash",
    (Environment.ELECTRIC_TERRAIN,): "Thunderbolt",
    (Environment.GRASSY_TERRAIN,): "Energy Ball",
    (Environment.PSYCHIC_TERRAIN,): "Psychic",
    (Environment.MISTY_TERRAIN,): "Moonblast",
}

TYPE_STATUS_IMMUNITIES = {
    "Electric": ["Paralyzed"],
    "Fire": ["Burned"],
    "Poison": ["Poisoned", "Badly Poisoned"],
    "Steel": ["Poisoned", "Badly Poisoned"],
    "Ice": ["Frozen"]
}

ABILITY_STATUS_IMMUNITIES = {
    "Immunity": ["Poisoned"],
    "Vital Spirit": ["Asleep"],
    "Insomnia": ["Asleep"],
    "Water Veil": ["Burned"],
    "Limber": ["Paralyzed"],
    "Comatose": ["Asleep", "Burned", "Poisoned", "Paralyzed", "Frozen"],    
    "Leaf Guard": ["Asleep", "Burned", "Poisoned", "Paralyzed", "Frozen"]
}

STAT_OVERRIDES = {
    "use_defender_attack": {
        "attacker_stat": lambda attacker, defender: defender.stats.attack,
        "defender_stat": lambda attacker, defender: defender.stats.defense,
        "attacker_stage": "atk",
        "attacker_stage_owner": "defender",
        "defender_stage": "def"
    },
    "use_def_over_spdef": {
        "attacker_stat": lambda attacker, defender: attacker.stats.special_attack,
        "defender_stat": lambda attacker, defender: defender.stats.defense,
        "attacker_stage": "spatk",
        "attacker_stage_owner": "attacker",
        "defender_stage": "def"
    },
    "use_def_as_atk": {
        "attacker_stat": lambda attacker, defender: attacker.stats.defense,
        "defender_stat": lambda attacker, defender: defender.stats.defense,
        "attacker_stage": "spatk",
        "attacker_stage_owner": "attacker",
        "defender_stage": "atk"
    }
}

SEMI_INVULNERABLE_STATES = {
    "Dig": {
        "required_effect": "hits_through_dig"
    },
    "Fly": {
        "required_effect": "hits_through_airborne"
    },
    "Bounce": {
        "required_effect": "hits_through_airborne"
    },
    "Sky Drop": {
        "required_effect": "hits_through_airborne"
    },
    "Dive": {
        "required_effect": "hits_through_underwater"
    },
    "Phantom Force": {
        "required_effect": None
    },
    "Shadow Force": {
        "required_effect": None
    }
}

MINIMIZE_BOOSTED_MOVES = ["Body Slam", "Stomp", "Astonish", "Extrasensory",
                          "Needle Arm", "Dragon Rush", "Shadow Force",
                          "Steamroller", "Heat Crash", "Heavy Slam",
                          "Phantom Force", "Flying Press", "Malicious Moonsault",
                          "Double Iron Bash", "Supercell Slam"]

# MOVE_ARCHETYPES = {
#     # * Damaging move archetypes
#     "binding": lambda info: "inflicts damage for" in info["short_effect"],
#     "multiturn": lambda info: "Hits every turn" in info["short_effect"],
#     "charging": lambda info: "Requires a turn to charge" in info["short_effect"],
#     "recharge": lambda info: "to recharge" in info["short_effect"],
#     "two_turn": lambda info: "hits next turn" in info["short_effect"],
#     "draining": lambda info: info["meta"]["drain"] > 0,
#     "recoil": lambda info: info["meta"]["drain"] < 0,
#     "recoil_if_miss": lambda info: "If the user misses" in info["short_effect"],
#     "flat_damage": lambda info: "points of damage" in info["short_effect"],
#     "level_based": lambda info: "equal to the user’s level" in info["short_effect"],
#     "delayed": lambda info: "two turns later" in info["short_effect"],
#     "force_switch_damaging": lambda info: "Forces trainers to switch" in info["short_effect"] and info["power"],
#     "pivot": lambda info: "User must switch out" in info["short_effect"],
#     "grounding": lambda info: any(phrase in info["short_effect"] for phrase in ["Grounds the target", "Removes any immunity to Ground"]),
#     "type_losing": lambda info: "Removes the user’s" in info["short_effect"],
#     "exploding": lambda info: "User faints" in info["short_effect"],
#     "false": lambda info: "Cannot lower the target’s HP below 1" in info["short_effect"],
#     "user_hp_based": lambda info: "when the user has more HP remaining" in info["short_effect"],
#     "target_hp_based": lambda info: "targets with more HP remaining" in info["short_effect"],
#     "low_hp_based": lambda info: "targets with less HP remaining" in info["short_effect"],
#     "stat_scaling": lambda info: "the more the user’s stats have been raised" in info["short_effect"],
#     "ohko": lambda info: info["meta"]["category"]["name"] == "ohko",

#     # * Utility
#     "protection": lambda info: any(
#         phrase in info["short_effect"]
#         for phrase in [
#             "Blocks damaging moves",
#             "Prevents any moves from hitting",
#             "Protects all friendly pokemon"]),
#     "status_applying": lambda info: info["meta"]["category"]["name"] == "ailment",
#     "stat_changing": lambda info: any(
#         phrase in info["short_effect"]
#         for phrase in ["Raises", "Lowers"]) and not info["power"],
#     "trapping": lambda info: "Prevents the target from leaving battle" in info["short_effect"],
#     "weather_setting": lambda info: "Changes the weather" in info["short_effect"],
#     "terrain_setting": lambda info: "Changes the terrain" in info["short_effect"],
#     # NOTE: Room setting moves must be manually edited in
#     # NOTE: Hazard setting moves must be manually edited
#     "screen_setting": lambda info: any(
#         phrase in info["short_effect"]
#         for phrase in [
#             "Reduces damage",
#             "from scoring critical hits",
#             "from major status ailments and confusion",
#             "from being changed by"]),
#     "healing": lambda info: "Heals the user" in info["short_effect"],
#     "weather_healing": lambda info: "Heals the user" in info and "Affected by weather" in info["short_effect"],
#     # NOTE: Timed flag moves must be manually edited
#     "force_switch_status": lambda info: "Forces trainers to switch" in info["short_effect"] and not info["power"],
#     "type_changing": lambda info:"Changes the target’s type" in info["short_effect"],
#     "type_adding": lambda info:"to the target’s types" in info["short_effect"],
#     "item_swap": lambda info: "swap items" in info["short_effect"],

#     # * Multistrike
#     "multistrike_random": lambda info: 
#         "Hits 2-5 times" in info["short_effect"]
#         and info["meta"]["min_hits"] != info["meta"]["max_hits"],
#     "multistrike_fixed": lambda info: (
#         info["meta"]["min_hits"] and info["meta"]["max_hits"])
#         and info["meta"]["min_hits"] == info["meta"]["max_hits"],
    
#     "damaging_move": lambda info: info["meta"] and info["meta"]["category"]["name"] in ["damage", "damage+ailment", "damage+lower", "damage+raise"]
# }

ARCHETYPES_CLASS_MAP = {
    "damaging_move": DamagingMove,
    "binding": BindingMove,
    "multiturn": MultiTurnMove,
    "charging": ChargingMove,
    "recharge": RechargeMove,
    "two_turn": TwoTurnMove,
    "draining": DrainingMove,
    "recoil": RecoilMove,
    "recoil_if_miss": RecoilIfMissMove,
    "flat_damage": FlatDamageMove,
    "level_based": LevelBasedDamageMove,
    "delayed": DelayedMove,
    "force_switch_damaging": ForceSwitchDamagingMove,
    "pivot": PivotMove,
    "grounding": GroundingMove,
    "type_losing": TypeLosingMove,
    "exploding": ExplodingMove,
    "false": FalseMove,
    "user_hp_based": UserHPBasedMove,
    "target_hp_based": TargetHPBasedMove,
    "low_hp_based": UserLowHPMove,
    "stat_scaling": StatChangeScalingMove,

    # * Utility
    "protection": ProtectionMove,
    "status_applying": StatusApplyingMove,
    "stat_changing": StatChangingMove,
    "identifying": IdentifyingMove,
    "trapping": TrappingMove,
    "weather_setting": WeatherSettingMove,
    "terrain_setting": TerrainSettingMove,
    "screen_setting": ScreenMove,
    "room_setting": RoomSettingMove,
    "hazard_setting": HazardSettingMove,
    "force_switch_status": ForceSwitchStatusMove,
    "timed_flag": TimedFlagMove,
    "healing": HealingMove,
    "weather_healing": WeatherHealingMove,
    "type_changing": TypeChangingMove,
    "type_adding": TypeAddingMove,
    "item_swap": ItemSwapMove,

    # * Multistrike
    "multistrike_random": RandomMultistrikeMove,
    "multistrike_fixed": FixedMultistrikeMove,
    "multistrike_sequential": SequentialMultistrikeMove
}

SECONDARY_EFFECTS_BUILD_MAP = {
    "damage+ailment": lambda info: SecondaryEffect(
        chance=info["chance"],
        effect_func=apply_status,
        target="opponent",
        effect_type="status",
        status=info["status"]
    ),
    "damage+raise": lambda info: SecondaryEffect(
        chance=info["chance"],
        effect_func=boost_or_drop_stat,
        target="user",
        effect_type="stat",
        stats=info["stat_changes"]
    ),
    "damage+lower": lambda info: SecondaryEffect(
        chance=info["chance"],
        effect_func=boost_or_drop_stat,
        target="opponent",
        effect_type="stat",
        stats=info["stat_changes"]
    ),
    "damage+confusion": lambda info: SecondaryEffect(
        chance=info["chance"],
        effect_func=confuse_target,
        target="opponent",
        effect_type="status",
    ),
    "damage+flinch": lambda info: SecondaryEffect(
        chance=info["chance"],
        effect_func=cause_flinch,
        target="opponent",
        effect_type="status",
    ),
    "damage+leech_seed": lambda info: SecondaryEffect(
        chance=info["chance"],
        effect_func=plant_seed,
        target="opponent",
        effect_type="status"
    ),
    "damage+hazard": lambda info: SecondaryEffect(
        chance=info["chance"],
        effect_func=set_entry_hazard,
        target="opponent",
        effect_type="hazard",
        hazard=info["hazard"]
    ),
}

EFFECT_OVERRIDES = {
    "use_defender_attack": ["Foul Play"],
    "use_def_over_spdef": ["Psyshock", "Psystrike", "Secret Sword"],
    "use_def_as_atk": ["Body Press"],
    
    "protection": ["Protect", "King's Shield", "Spiky Shield", "Obstruct", "Baneful Bunker"],
    "multiple_protection": ["Quick Guard", "Wide Guard"],
    "lower_attack_on_contact": ["King's Shield"],
    "lower_defense_on_contact": ["Obstruct"],
    "lower_speed_on_contact": ["Silk Trap"],
    "deals_damage_on_contact": ["Spiky Shield"],
    "burns_target_on_contact": ["Burning Bulwark"],
    "poisons_target_on_contact": ["Baneful Bunker"],
    "bypasses_protect": ["Sketch", "Mimic", "Copycat", "Mirror Move"],
    "block_damaging_only": ["King's Shield", "Burning Bulwark", "Silk Trap", "Obstruct", "Mat Block"],
    "block_priority_moves_only": ["Quick Guard"],
    "block_spread_moves_only": ["Wide Guard"],
    "block_status_moves_only": ["Crafty Shield"],

    "hits_through_dig": ["Earthquake", "Magnitude", "Bulldoze"],
    "hits_through_airborne": ["Sky Uppercut", "Hurricane", "Smack Down", "Thousand Arrows"],
    "hits_through_underwater": ["Surf"],

    "has_encore_immunity": ["Transform", "Mimic", "Sketch", "Mirror Move", "Encore", "Struggle"],
    "cannot_be_called_by_sleep_talk": [],
    "cannot_be_copied_by_mimic": [],
    "cannot_be_sketch_copied": ["Chatter", "Struggle", "Sketch", "Selfdestruct", "Explosion",
                                "Dark Void", "Hyperspace Fury", "Revival Blessing", "Tera Starstorm"], # * Add every z-move
    "cannot_be_mirrored": [],

    "ignores_defense": ["Darkest Lariat", "Sacred Sword"],
    "ignores_evasion": ["Darkets Lariat", "Sacred Sword"]
}

GRAVITY_DISABLED = [
    "Fly", "Bounce", "Flying Press",
    "High Jump Kick", "Jump Kick", "Sky Drop",
    "Magnet Rise", "Telekinesis", "Splash"
]